#!/usr/bin/env python3
"""Bounded, public-only OKX SWAP market observation collector.

No credentials, private endpoints, order methods, or trading actions are used.
Raw messages are preserved as received; derived integrity events never rewrite them.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import websocket

from paper_observation_manifest_chain import append_daily_chain_record
from paper_observation_storage_guard import assess_storage
from paper_observation_segment_lifecycle import create_incomplete_marker, finalize_segment_marker

BASE_URL = "https://www.okx.com"
WS_URL = "wss://ws.okx.com/ws/v5/public"
ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
EXPECTED_IDS = tuple(f"{asset}-USDT-SWAP" for asset in ASSETS)
CHANNELS = ("books", "trades", "mark-price", "funding-rate")
INSTRUMENTS_CHANNEL = "instruments"
USER_AGENT = "okxtester-paper-observation-v1/1.0"


class CaptureStop(Exception):
    """Raised when a configured safe capture limit is reached."""


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def clock_health_snapshot():
    """Capture host clock-sync evidence without assuming a particular time daemon."""
    snapshot = {
        "captured_at_utc": utc_now(),
        "wall_time_ns": time.time_ns(),
        "monotonic_ns": time.monotonic_ns(),
        "ntp_synchronized": None,
        "clock_offset_seconds": None,
        "clock_uncertainty_seconds": None,
        "clock_status_source": "unavailable",
    }
    if shutil.which("timedatectl"):
        try:
            result = subprocess.run(
                ["timedatectl", "show", "-p", "NTPSynchronized", "--value"],
                capture_output=True, text=True, timeout=3, check=False,
            )
            if result.returncode == 0:
                value = result.stdout.strip().lower()
                snapshot["ntp_synchronized"] = value == "yes"
                snapshot["clock_status_source"] = "timedatectl"
        except (OSError, subprocess.TimeoutExpired):
            pass
    if shutil.which("chronyc"):
        try:
            result = subprocess.run(
                ["chronyc", "tracking"], capture_output=True, text=True,
                timeout=3, check=False,
            )
            if result.returncode == 0:
                text = result.stdout
                offset = re.search(
                    r"System time\s*:\s*([+-]?[0-9.]+)\s+seconds\s+(fast|slow)",
                    text, re.IGNORECASE,
                )
                dispersion = re.search(
                    r"Root dispersion\s*:\s*([0-9.]+)\s+seconds",
                    text, re.IGNORECASE,
                )
                if offset:
                    amount = float(offset.group(1))
                    snapshot["clock_offset_seconds"] = amount if offset.group(2).lower() == "fast" else -amount
                if dispersion:
                    snapshot["clock_uncertainty_seconds"] = float(dispersion.group(1))
                snapshot["clock_status_source"] = "chronyc_tracking"
        except (OSError, subprocess.TimeoutExpired, ValueError):
            pass
    return snapshot


def capture_provenance(duration_seconds, max_bytes, min_free_bytes=None, hard_free_bytes=None):
    """Return immutable effective configuration and source revision fingerprints."""
    config = {
        "protocol": "PAPER_OBSERVATION_V1",
        "endpoint": WS_URL,
        "assets": list(ASSETS),
        "expected_instrument_ids": list(EXPECTED_IDS),
        "channels": list(CHANNELS) + [INSTRUMENTS_CHANNEL],
        "duration_seconds": int(duration_seconds),
        "max_bytes": int(max_bytes),
        "min_free_bytes": min_free_bytes,
        "hard_free_bytes": hard_free_bytes,
        "max_reconnects": 5,
    }
    canonical = json.dumps(config, sort_keys=True, separators=(",", ":"))
    revision = os.environ.get("GITHUB_SHA") or os.environ.get("OKX_COLLECTOR_REVISION")
    if not revision and shutil.which("git"):
        try:
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"], capture_output=True,
                text=True, timeout=3, check=False,
            )
            if result.returncode == 0:
                revision = result.stdout.strip() or None
        except (OSError, subprocess.TimeoutExpired):
            pass
    revision = revision or "UNRECORDED"
    return {
        "effective_config": config,
        "config_sha256": sha256_hex(canonical),
        "software_revision": revision,
        "software_revision_sha256": sha256_hex(revision),
    }


def sha256_hex(value):
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def decode_object(raw):
    try:
        value = json.loads(raw)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("WebSocket payload is not valid JSON") from exc
    if not isinstance(value, dict):
        raise ValueError("WebSocket payload must be a JSON object")
    return value


def parse_instrument_response(payload, expected_ids=EXPECTED_IDS):
    if not isinstance(payload, dict) or str(payload.get("code")) != "0":
        raise ValueError("OKX instruments response code is not 0")
    rows = payload.get("data")
    if not isinstance(rows, list):
        raise ValueError("OKX instruments data must be a list")
    by_id = {str(row.get("instId")): row for row in rows if isinstance(row, dict)}
    missing = [inst_id for inst_id in expected_ids if inst_id not in by_id]
    if missing:
        raise ValueError("Missing expected instruments: " + ",".join(missing))
    return [by_id[inst_id] for inst_id in expected_ids]


def build_subscriptions(inst_ids=EXPECTED_IDS):
    args = []
    for inst_id in inst_ids:
        for channel in CHANNELS:
            args.append({"channel": channel, "instId": inst_id})
    args.append({"channel": INSTRUMENTS_CHANNEL, "instType": "SWAP"})
    return args


def classify_book_sequence(previous_seq_id, prev_seq_id, seq_id, action):
    """Return status and next sequence state; checksum is deliberately unused."""
    if action == "snapshot":
        return "SNAPSHOT_RESET", seq_id
    if action != "update":
        return "UNCLASSIFIED_ACTION", previous_seq_id
    if previous_seq_id is None or prev_seq_id is None or seq_id is None:
        return "SEQUENCE_UNAVAILABLE", seq_id
    try:
        previous = int(previous_seq_id)
        prior = int(prev_seq_id)
        current = int(seq_id)
    except (TypeError, ValueError):
        return "SEQUENCE_INVALID", previous_seq_id
    if current < prior:
        return "SEQUENCE_RESET", current
    if prior != previous:
        return "SEQUENCE_GAP", current
    return "SEQUENCE_OK", current


def instrument_request(inst_id):
    query = urlencode({"instType": "SWAP", "instId": inst_id})
    path = "/api/v5/public/instruments?" + query
    request = Request(BASE_URL + path, headers={
        "User-Agent": USER_AGENT, "Accept": "application/json"
    })
    with urlopen(request, timeout=15) as response:
        raw = response.read()
    payload = decode_object(raw.decode("utf-8"))
    rows = parse_instrument_response(payload, (inst_id,))
    return path, raw, rows[0]


class JsonlWriter:
    def __init__(self, path, max_bytes, min_free_bytes=None, hard_free_bytes=None):
        self.path = Path(path)
        self.handle = self.path.open("x", encoding="utf-8")
        self.max_bytes = int(max_bytes)
        self.min_free_bytes = min_free_bytes
        self.hard_free_bytes = hard_free_bytes
        self.bytes_written = 0
        self.records = 0

    def write(self, row, enforce_limit=True):
        line = json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n"
        size = len(line.encode("utf-8"))
        if enforce_limit and self.bytes_written + size > self.max_bytes:
            raise CaptureStop("raw segment reached configured byte limit")
        if self.min_free_bytes is not None:
            try:
                disk = shutil.disk_usage(self.path.parent)
                assessment = assess_storage(
                    disk.free, disk.total, self.min_free_bytes, self.hard_free_bytes
                )
            except OSError as exc:
                raise CaptureStop("disk-space check failed: " + str(exc)) from exc
            if assessment["safe_stop"]:
                raise CaptureStop("disk-space safe stop: " + assessment["reason"])
        self.handle.write(line)
        self.handle.flush()
        self.bytes_written += size
        self.records += 1

    def close(self):
        self.handle.flush()
        os.fsync(self.handle.fileno())
        self.handle.close()


def fetch_and_record_baselines(writer, connection_number):
    for inst_id in EXPECTED_IDS:
        path, raw, row = instrument_request(inst_id)
        writer.write({
            "record_type": "rest_instrument_baseline",
            "captured_at_utc": utc_now(),
            "connection_number": connection_number,
            "inst_id": inst_id,
            "request_path": path,
            "instrument": row,
            "raw_payload": raw.decode("utf-8"),
            "raw_sha256": sha256_hex(raw),
        })


def record_message(writer, raw, connection_number, book_state, counts):
    parsed = decode_object(raw)
    now = utc_now()
    if "event" in parsed:
        writer.write({
            "record_type": "websocket_control",
            "received_at_utc": now,
            "connection_number": connection_number,
            "connection_id": parsed.get("connId"),
            "raw_payload": raw,
            "raw_sha256": sha256_hex(raw),
        })
        if parsed.get("event") == "error":
            raise RuntimeError(
                "OKX WebSocket error " + str(parsed.get("code")) + ": " + str(parsed.get("msg"))
            )
        return parsed

    arg = parsed.get("arg") or {}
    channel = arg.get("channel")
    rows = parsed.get("data")
    if not isinstance(rows, list):
        writer.write({
            "record_type": "websocket_unclassified",
            "received_at_utc": now,
            "connection_number": connection_number,
            "raw_payload": raw,
            "raw_sha256": sha256_hex(raw),
        })
        counts["unclassified_messages"] += 1
        return parsed

    for row in rows:
        if not isinstance(row, dict):
            continue
        inst_id = row.get("instId")
        if inst_id is None and channel != INSTRUMENTS_CHANNEL:
            inst_id = arg.get("instId")
        if channel != INSTRUMENTS_CHANNEL and inst_id not in EXPECTED_IDS:
            continue
        if channel == INSTRUMENTS_CHANNEL and inst_id not in EXPECTED_IDS:
            continue
        sequence_status = None
        if channel == "books":
            action = parsed.get("action")
            previous = book_state.get(inst_id)
            sequence_status, next_seq = classify_book_sequence(
                previous, row.get("prevSeqId"), row.get("seqId"), action
            )
            book_state[inst_id] = next_seq
            if sequence_status == "SEQUENCE_RESET":
                # OKX documents sequence resets during maintenance; preserve
                # them distinctly from a continuity gap.
                counts["book_sequence_resets"] += 1
            elif sequence_status == "SEQUENCE_GAP":
                counts["book_sequence_gaps"] += 1
                counts["book_sequence_anomalies"] += 1
            elif sequence_status == "SEQUENCE_UNAVAILABLE":
                counts["book_sequence_unavailable"] += 1
                counts["book_sequence_anomalies"] += 1
            elif sequence_status == "SEQUENCE_INVALID":
                counts["book_sequence_invalid"] += 1
                counts["book_sequence_anomalies"] += 1
            if sequence_status not in ("SNAPSHOT_RESET", "SEQUENCE_OK"):
                writer.write({
                    "record_type": "integrity_event",
                    "received_at_utc": now,
                    "connection_number": connection_number,
                    "channel": channel,
                    "inst_id": inst_id,
                    "status": sequence_status,
                    "previous_seq_id": previous,
                    "prev_seq_id": row.get("prevSeqId"),
                    "seq_id": row.get("seqId"),
                    "raw_sha256": sha256_hex(raw),
                })
        event_ts = row.get("ts")
        writer.write({
            "record_type": "market_data",
            "received_at_utc": now,
            "received_monotonic_ns": time.monotonic_ns(),
            "connection_number": connection_number,
            "connection_id": parsed.get("connId"),
            "channel": channel,
            "inst_id": inst_id,
            "exchange_ts": event_ts,
            "action": parsed.get("action"),
            "book_sequence_status": sequence_status,
            "raw_payload": raw,
            "raw_sha256": sha256_hex(raw),
        })
        # Manifest message counts describe successfully persisted market-data
        # rows, not messages rejected by the byte/disk guard.
        if channel == "books":
            counts["books_messages"] += 1
        elif channel == "trades":
            counts["trade_messages"] += 1
        elif channel == "mark-price":
            counts["mark_price_messages"] += 1
        elif channel == "funding-rate":
            counts["funding_rate_messages"] += 1
        elif channel == INSTRUMENTS_CHANNEL:
            counts["instrument_messages"] += 1
    return parsed


def capture(duration_seconds, output_dir, max_bytes=100_000_000, max_reconnects=5,
             min_free_bytes=None, hard_free_bytes=None):
    if not 30 <= int(duration_seconds) <= 600:
        raise ValueError("duration_seconds must be between 30 and 600")
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or max_bytes <= 0:
        raise ValueError("max_bytes must be a positive integer")
    if (not isinstance(max_reconnects, int) or isinstance(max_reconnects, bool)
            or max_reconnects < 0):
        raise ValueError("max_reconnects must be a non-negative integer")
    if (min_free_bytes is None) != (hard_free_bytes is None):
        raise ValueError("both disk-space thresholds must be supplied together")
    if min_free_bytes is not None:
        if (not isinstance(min_free_bytes, int) or isinstance(min_free_bytes, bool)
                or not isinstance(hard_free_bytes, int) or isinstance(hard_free_bytes, bool)
                or hard_free_bytes < 0 or min_free_bytes < hard_free_bytes):
            raise ValueError("invalid disk-space thresholds")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    raw_path = output_dir / f"market_events_{stamp}.jsonl"
    writer = JsonlWriter(raw_path, max_bytes, min_free_bytes, hard_free_bytes)
    started = utc_now()
    try:
        create_incomplete_marker(raw_path, started)
    except Exception:
        writer.close()
        raise
    provenance = capture_provenance(duration_seconds, max_bytes, min_free_bytes, hard_free_bytes)
    clock_start = clock_health_snapshot()
    deadline = time.monotonic() + int(duration_seconds)
    counts = {
        "books_messages": 0, "trade_messages": 0, "mark_price_messages": 0,
        "funding_rate_messages": 0, "instrument_messages": 0,
        "book_sequence_anomalies": 0, "book_sequence_gaps": 0,
        "book_sequence_resets": 0, "book_sequence_unavailable": 0,
        "book_sequence_invalid": 0, "unclassified_messages": 0,
        "connections": 0, "reconnects": 0, "connection_gaps": 0,
    }
    errors = []
    book_state = {}
    last_channel_seen = {}
    connection_number = 0
    stop_reason = "duration_elapsed"
    shutdown_signals = []
    previous_signal_handlers = {}
    for sig in (signal.SIGTERM, signal.SIGHUP):
        previous_signal_handlers[sig] = signal.getsignal(sig)
        signal.signal(sig, lambda signum, frame: shutdown_signals.append(signum))

    try:
        while time.monotonic() < deadline and not shutdown_signals:
            connection_number += 1
            if connection_number > int(max_reconnects) + 1:
                stop_reason = "maximum_reconnects_exceeded"
                break
            ws = None
            try:
                writer.write({
                    "record_type": "connection_lifecycle",
                    "event": "connect_attempt",
                    "at_utc": utc_now(),
                    "connection_number": connection_number,
                })
                ws = websocket.create_connection(WS_URL, timeout=8)
                ws.settimeout(1)
                counts["connections"] += 1
                args = build_subscriptions()
                ws.send(json.dumps({
                    "id": f"pobs{connection_number}",
                    "op": "subscribe",
                    "args": args,
                }, separators=(",", ":")))
                expected = {
                    (item["channel"], item.get("instId"), item.get("instType"))
                    for item in args
                }
                acknowledged = set()
                ack_deadline = min(deadline, time.monotonic() + 25)
                while (expected - acknowledged
                       and time.monotonic() < ack_deadline
                       and not shutdown_signals):
                    try:
                        raw = ws.recv()
                    except websocket.WebSocketTimeoutException:
                        continue
                    if not raw:
                        continue
                    if raw == "ping":
                        ws.send("pong")
                        continue
                    parsed = record_message(writer, raw, connection_number, book_state, counts)
                    if parsed.get("event") == "subscribe":
                        arg = parsed.get("arg") or {}
                        acknowledged.add((arg.get("channel"), arg.get("instId"), arg.get("instType")))
                if shutdown_signals:
                    break
                if expected - acknowledged:
                    raise TimeoutError(f"subscription acknowledgements missing: {len(expected - acknowledged)}")
                writer.write({
                    "record_type": "connection_lifecycle",
                    "event": "subscriptions_ready",
                    "at_utc": utc_now(),
                    "connection_number": connection_number,
                    "subscription_count": len(expected),
                })
                fetch_and_record_baselines(writer, connection_number)
                last_channel_seen = {
                    (channel, inst_id): time.monotonic()
                    for inst_id in EXPECTED_IDS
                    for channel in ("books", "mark-price", "funding-rate")
                }
                last_message = time.monotonic()
                heartbeat_sent = None
                while time.monotonic() < deadline and not shutdown_signals:
                    try:
                        raw = ws.recv()
                    except websocket.WebSocketTimeoutException:
                        now = time.monotonic()
                        if heartbeat_sent is not None and now - heartbeat_sent > 10:
                            raise TimeoutError("heartbeat pong timeout")
                        if heartbeat_sent is None and now - last_message >= 15:
                            ws.send("ping")
                            heartbeat_sent = now
                        # Books normally emit unchanged keepalive updates around 60s;
                        # mark-price emits at least every 10s; funding-rate 30-90s.
                        if any(now - last_channel_seen.get((ch, iid), now) > limit
                               for ch, limit in (("books", 90), ("mark-price", 25), ("funding-rate", 130))
                               for iid in EXPECTED_IDS):
                            raise TimeoutError("public market feed became stale")
                        continue
                    if not raw:
                        continue
                    if raw == "pong":
                        heartbeat_sent = None
                        last_message = time.monotonic()
                        continue
                    if raw == "ping":
                        ws.send("pong")
                        continue
                    parsed = record_message(writer, raw, connection_number, book_state, counts)
                    last_message = time.monotonic()
                    channel = (parsed.get("arg") or {}).get("channel")
                    for row in parsed.get("data", []) if isinstance(parsed.get("data"), list) else []:
                        inst_id = row.get("instId") if isinstance(row, dict) else None
                        if (channel, inst_id) in last_channel_seen:
                            last_channel_seen[(channel, inst_id)] = last_message
                break
            except CaptureStop as exc:
                stop_reason = str(exc)
                break
            except Exception as exc:
                errors.append(f"{type(exc).__name__}: {str(exc)[:300]}")
                counts["connection_gaps"] += 1
                if connection_number <= max_reconnects and time.monotonic() < deadline:
                    counts["reconnects"] += 1
                try:
                    writer.write({
                        "record_type": "connection_lifecycle",
                        "event": "connection_gap",
                        "at_utc": utc_now(),
                        "connection_number": connection_number,
                        "error_type": type(exc).__name__,
                        "error": str(exc)[:300],
                        "coverage_gap": True,
                    })
                except CaptureStop as stop_exc:
                    stop_reason = str(stop_exc) + " during gap logging"
                    break
                if time.monotonic() < deadline:
                    time.sleep(min(2 ** min(connection_number - 1, 4), 10))
            finally:
                if ws is not None:
                    try:
                        ws.close()
                    except Exception:
                        pass
    finally:
        try:
            writer.close()
        finally:
            if shutdown_signals:
                stop_reason = "graceful_shutdown_" + signal.Signals(shutdown_signals[0]).name
            for sig, previous_handler in previous_signal_handlers.items():
                signal.signal(sig, previous_handler)

    clock_end = clock_health_snapshot()
    manifest = {
        "protocol": "PAPER_OBSERVATION_V1",
        **provenance,
        "clock_start": clock_start,
        "clock_end": clock_end,
        "collector": "okx_public_market_observation_collector.py",
        "endpoint": WS_URL,
        "authentication": "public_unauthenticated",
        "started_at_utc": started,
        "ended_at_utc": utc_now(),
        "duration_requested_seconds": int(duration_seconds),
        "stop_reason": stop_reason,
        "raw_segment": raw_path.name,
        "raw_segment_bytes": writer.bytes_written,
        "raw_segment_sha256": sha256_hex(raw_path.read_bytes()),
        "raw_record_count": writer.records,
        "max_raw_bytes": int(max_bytes),
        "counts": counts,
        "errors": errors,
        "instruments": list(EXPECTED_IDS),
        "channels": list(CHANNELS) + [INSTRUMENTS_CHANNEL],
        "limitations": [
            "Prospective public market data only; not historical fills or account records.",
            "Trades channel may aggregate multiple matches; count and tradeId are preserved in raw payload.",
            "Only books seqId/prevSeqId continuity is assessed; deprecated checksum is not used.",
            "No private account endpoints, credentials, orders, fills, or trading actions.",
            "A bounded smoke capture is not a 30-day pilot or a trading-system gate pass.",
        ],
    }
    manifest_path = output_dir / f"manifest_{stamp}.json"
    with manifest_path.open("x", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    chain_day = str(manifest["ended_at_utc"])[:10]
    chain_path = output_dir / f"manifest_chain_{chain_day}.jsonl"
    append_daily_chain_record(chain_path, manifest)
    finalize_segment_marker(raw_path, manifest_path)
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration-seconds", type=int, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--max-bytes", type=int, default=100_000_000)
    parser.add_argument("--min-free-bytes", type=int)
    parser.add_argument("--hard-free-bytes", type=int)
    args = parser.parse_args(argv)
    report = capture(args.duration_seconds, args.output_dir, args.max_bytes,
                     min_free_bytes=args.min_free_bytes,
                     hard_free_bytes=args.hard_free_bytes)
    print(json.dumps({
        "stop_reason": report["stop_reason"],
        "raw_segment_bytes": report["raw_segment_bytes"],
        "raw_segment_sha256": report["raw_segment_sha256"],
        "raw_record_count": report["raw_record_count"],
        "counts": report["counts"],
    }, indent=2, sort_keys=True))
    if (report["stop_reason"] != "duration_elapsed"
            or report["errors"] or report["counts"]["book_sequence_anomalies"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
