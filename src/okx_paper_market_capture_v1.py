#!/usr/bin/env python3
"""Bounded public-only OKX market WebSocket evidence capture.

OKX candles use the business WebSocket endpoint; tickers, trades and
instrument metadata use the public endpoint. No account/order endpoints.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import select
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import websocket

from okx_instrument_ws_monitor import (
    INST_IDS,
    fetch_rest_baseline,
    is_okx_heartbeat_ping,
    is_okx_heartbeat_pong,
)
from paper_evidence_ledger_v1 import PaperEvidenceLedger, utc_now
from paper_capture_session_v1 import mark_interrupted_capture_sessions

PUBLIC_WS_URL = "wss://ws.okx.com/ws/v5/public"
BUSINESS_WS_URL = "wss://ws.okx.com:8443/ws/v5/business"
PUBLIC_MARKET_CHANNELS = ("tickers", "trades")
BUSINESS_MARKET_CHANNELS = ("candle1m",)
INSTRUMENT_CHANNEL = "instruments"
DEFAULT_MAX_BYTES = 2 * 1024 * 1024 * 1024


class StorageLimitReached(RuntimeError):
    """Raised when the configured evidence storage ceiling is reached."""


def sha256_hex(value: str | bytes) -> str:
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def decode_json_object(raw: str | bytes) -> dict[str, Any]:
    try:
        value = json.loads(raw)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("WebSocket message is not valid JSON") from exc
    if not isinstance(value, dict):
        raise ValueError("WebSocket message must be a JSON object")
    return value


def build_subscription_args(
    inst_ids: tuple[str, ...] = INST_IDS,
    channels: tuple[str, ...] = (
        *PUBLIC_MARKET_CHANNELS, *BUSINESS_MARKET_CHANNELS
    ),
    *,
    include_instruments: bool = True,
) -> list[dict[str, str]]:
    args = [
        {"channel": channel, "instId": inst_id}
        for inst_id in inst_ids
        for channel in channels
    ]
    if include_instruments:
        args.append({"channel": INSTRUMENT_CHANNEL, "instType": "SWAP"})
    return args


def subscriptions_by_endpoint() -> dict[str, list[dict[str, str]]]:
    return {
        PUBLIC_WS_URL: build_subscription_args(
            channels=PUBLIC_MARKET_CHANNELS, include_instruments=True
        ),
        BUSINESS_WS_URL: build_subscription_args(
            channels=BUSINESS_MARKET_CHANNELS, include_instruments=False
        ),
    }


def subscription_key(message: dict[str, Any]) -> tuple[str, str] | None:
    arg = message.get("arg")
    if not isinstance(arg, dict):
        return None
    channel = arg.get("channel")
    scope = arg.get("instId") or arg.get("instType")
    if not isinstance(channel, str) or not isinstance(scope, str):
        return None
    return channel, scope


def _timestamp_from_ms(value: Any) -> str | None:
    try:
        stamp = int(value)
        if stamp <= 0:
            return None
        return datetime.fromtimestamp(
            stamp / 1000, tz=timezone.utc
        ).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def iter_market_events(
    message: dict[str, Any],
    raw: str,
    received_at_utc: str,
) -> list[dict[str, Any]]:
    """Convert one channel message into auditable ledger event inputs."""
    arg = message.get("arg")
    rows = message.get("data")
    if not isinstance(arg, dict) or not isinstance(rows, list):
        return []
    channel = arg.get("channel")
    allowed = (
        *PUBLIC_MARKET_CHANNELS, *BUSINESS_MARKET_CHANNELS,
        INSTRUMENT_CHANNEL,
    )
    if channel not in allowed:
        return []

    raw_hash = sha256_hex(raw)
    output: list[dict[str, Any]] = []
    for row in rows:
        if channel == "candle1m":
            if not isinstance(row, list) or len(row) < 9:
                continue
            inst_id = arg.get("instId")
            if inst_id not in INST_IDS:
                continue
            event_ms = row[0]
            payload = {
                "channel": channel,
                "raw_payload": raw,
                "raw_sha256": raw_hash,
                "candle_row": row,
                "bar_open_ts_ms": str(row[0]),
                "confirmed": str(row[8]) == "1",
                "confirmation_flag": str(row[8]),
            }
            event_type = "market_candle"
        else:
            if not isinstance(row, dict):
                continue
            inst_id = row.get("instId")
            if inst_id not in INST_IDS:
                continue
            event_ms = row.get("ts")
            payload = {
                "channel": channel,
                "raw_payload": raw,
                "raw_sha256": raw_hash,
                "data": row,
            }
            event_type = (
                "instrument_metadata"
                if channel == INSTRUMENT_CHANNEL
                else "market_snapshot"
            )
        output.append({
            "event_type": event_type,
            "instrument": inst_id,
            "event_time_utc": _timestamp_from_ms(event_ms) or received_at_utc,
            "received_at_utc": received_at_utc,
            "payload": payload,
        })
    return output


class DailyLedgerRouter:
    """Single-writer daily JSONL ledgers with a total storage ceiling."""

    def __init__(self, output_dir: Path, max_bytes: int):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.max_bytes = int(max_bytes)
        if self.max_bytes <= 1024 * 1024:
            raise ValueError("max_bytes must exceed the 1 MiB safety margin")
        self.ledger: PaperEvidenceLedger | None = None
        self.ledger_date: str | None = None
        self._lock_handle = (self.output_dir / ".paper-evidence.lock").open("a+")
        try:
            fcntl.flock(
                self._lock_handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB
            )
        except BlockingIOError as exc:
            self._lock_handle.close()
            raise RuntimeError(
                "Evidence directory is already held by another collector"
            ) from exc
        try:
            self._lock_handle.seek(0)
            self._lock_handle.truncate()
            self._lock_handle.write(json.dumps({
                "pid": __import__("os").getpid(),
                "purpose": "exclusive paper evidence collector writer lock",
            }, sort_keys=True) + "\\n")
            self._lock_handle.flush()
            __import__("os").fsync(self._lock_handle.fileno())
            self.total_bytes = sum(
                p.stat().st_size for p in self.output_dir.glob("events_*.jsonl")
            )
            if self.total_bytes >= self.max_bytes:
                raise StorageLimitReached(
                    "Existing evidence has reached storage ceiling"
                )
        except Exception:
            self.close()
            raise

    def close(self) -> None:
        """Release the exclusive directory writer lock."""
        handle = getattr(self, "_lock_handle", None)
        if handle is not None and not handle.closed:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
            handle.close()


    def append(self, event: dict[str, Any]) -> dict[str, Any]:
        received = event.get("received_at_utc") or utc_now()
        day = received[:10].replace("-", "")
        if day != self.ledger_date:
            self.ledger = PaperEvidenceLedger(
                self.output_dir / f"events_{day}.jsonl"
            )
            self.ledger_date = day
        if self.ledger is None:
            raise RuntimeError("Daily ledger was not initialized")
        if self.total_bytes >= self.max_bytes - 1024 * 1024:
            raise StorageLimitReached("Evidence storage safety margin reached")

        current_file_bytes = (
            self.ledger.path.stat().st_size if self.ledger.path.exists() else 0
        )
        other_file_bytes = self.total_bytes - current_file_bytes
        # Keep the existing 1 MiB reserve, but enforce it against the exact
        # prospective encoded record before the ledger writes any bytes.
        max_current_file_bytes = self.max_bytes - 1024 * 1024 - other_file_bytes
        record = self.ledger.append(
            event["event_type"],
            event["payload"],
            event_time_utc=event.get("event_time_utc"),
            received_at_utc=received,
            instrument=event.get("instrument"),
            max_file_bytes=max_current_file_bytes,
        )
        encoded = json.dumps(
            record, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8") + b"\n"
        self.total_bytes += len(encoded)
        return record


def _record_lifecycle(
    router: DailyLedgerRouter,
    event: str,
    payload: dict[str, Any],
    counts: dict[str, int],
) -> None:
    now = utc_now()
    router.append({
        "event_type": "connection",
        "event_time_utc": now,
        "received_at_utc": now,
        "instrument": None,
        "payload": {"event": event, **payload},
    })
    if event == "connected":
        counts["connections"] += 1
    elif event == "subscription_ack":
        counts["subscription_acks"] += 1
    elif event == "connection_gap":
        counts["connection_gaps"] += 1
    elif event.startswith("heartbeat_"):
        counts["heartbeat_events"] += 1


def _subscribe(
    endpoint: str,
    worker_name: str,
    args: list[dict[str, str]],
    router: DailyLedgerRouter,
    counts: dict[str, int],
    compactor: MarketEventCompactor | None = None,
) -> dict[str, Any]:
    ws = websocket.create_connection(endpoint, timeout=8)
    ws.settimeout(1)
    _record_lifecycle(router, "connected", {
        "worker": worker_name, "endpoint": endpoint,
    }, counts)

    expected = {
        (arg["channel"], arg.get("instId") or arg.get("instType"))
        for arg in args
    }
    ws.send(json.dumps({
        "id": worker_name,
        "op": "subscribe",
        "args": args,
    }, separators=(",", ":")))
    _record_lifecycle(router, "subscription_request_sent", {
        "worker": worker_name, "subscriptions": len(args),
    }, counts)

    acknowledged: set[tuple[str, str]] = set()
    ack_deadline = time.monotonic() + 25
    while time.monotonic() < ack_deadline and acknowledged != expected:
        try:
            raw = ws.recv()
        except websocket.WebSocketTimeoutException:
            continue
        if not raw:
            continue
        if is_okx_heartbeat_ping(raw):
            ws.send("pong")
            _record_lifecycle(router, "heartbeat_ping_pong", {
                "worker": worker_name,
            }, counts)
            continue
        if is_okx_heartbeat_pong(raw):
            continue

        parsed = decode_json_object(raw)
        if parsed.get("event") == "error":
            raise RuntimeError(
                f"OKX {worker_name} subscription error "
                f"{parsed.get('code')}: {parsed.get('msg')}"
            )
        if parsed.get("event") == "subscribe":
            key = subscription_key(parsed)
            if key in expected:
                acknowledged.add(key)
                _record_lifecycle(router, "subscription_ack", {
                    "worker": worker_name,
                    "channel": key[0],
                    "scope": key[1],
                    "connection_id": parsed.get("connId"),
                }, counts)
        else:
            _record_market_message(router, parsed, raw, utc_now(), counts, compactor)

    if acknowledged != expected:
        raise TimeoutError(
            f"{worker_name} missing subscription acknowledgements: "
            f"{sorted(expected - acknowledged)[:5]}"
        )
    _record_lifecycle(router, "subscribed", {
        "worker": worker_name, "acknowledged": len(acknowledged),
    }, counts)
    return {
        "ws": ws,
        "worker": worker_name,
        "last_message": time.monotonic(),
        "heartbeat_sent": None,
    }


def _record_market_message(
    router: DailyLedgerRouter,
    message: dict[str, Any],
    raw: str,
    received: str,
    counts: dict[str, int],
    compactor: MarketEventCompactor | None = None,
) -> None:
    channel = (message.get("arg") or {}).get("channel")
    if compactor is not None and channel in {"candle1m", "tickers", "trades"}:
        events = compactor.ingest(message, raw, received)
    else:
        events = iter_market_events(message, raw, received)
    for event in events:
        router.append(event)
        counts[event["event_type"]] += 1


def capture(
    duration_seconds: int,
    output_dir: Path,
    *,
    max_reconnects: int = 0,
    max_bytes: int = DEFAULT_MAX_BYTES,
    compact_market_data: bool = False,
) -> dict[str, Any]:
    max_duration = 1800 if compact_market_data else 600
    if not 30 <= duration_seconds <= max_duration:
        raise ValueError(
            f"duration_seconds must be between 30 and {max_duration} "
            "for the selected storage mode"
        )
    if max_reconnects != 0:
        raise ValueError("This bounded pilot version uses explicit gaps; set max_reconnects=0")

    router = DailyLedgerRouter(output_dir, max_bytes)
    if compact_market_data:
        from okx_paper_event_compactor_v1 import MarketEventCompactor
        compactor = MarketEventCompactor()
    else:
        compactor = None
    started = utc_now()
    deadline = time.monotonic() + duration_seconds
    counts = {
        "connections": 0,
        "subscription_acks": 0,
        "market_candle": 0,
        "market_snapshot": 0,
        "instrument_metadata": 0,
        "heartbeat_events": 0,
        "connection_gaps": 0,
        "rest_baselines": 0,
    }
    errors: list[str] = []
    sessions: list[dict[str, Any]] = []
    session_id = str(uuid.uuid4())
    session_started = False

    try:
        mark_interrupted_capture_sessions(
            output_dir, router.append, received_at_utc=started
        )
        router.append({
            "event_type": "connection",
            "event_time_utc": started,
            "received_at_utc": started,
            "instrument": None,
            "payload": {
                "event": "capture_session_started",
                "session_id": session_id,
                "storage_mode": "compact_v2" if compact_market_data else "raw_v1",
                "coverage_policy": "gaps_are_explicit; no_restart_backfill",
            },
        })
        session_started = True
        endpoints = subscriptions_by_endpoint()
        for endpoint, args in endpoints.items():
            worker = "business" if endpoint == BUSINESS_WS_URL else "public"
            try:
                session = _subscribe(endpoint, worker, args, router, counts, compactor)
                sessions.append(session)
            except Exception as exc:
                errors.append(
                    f"{worker}: {type(exc).__name__}: {str(exc)[:400]}"
                )
                _record_lifecycle(router, "connection_gap", {
                    "worker": worker,
                    "endpoint": endpoint,
                    "error_type": type(exc).__name__,
                    "error": str(exc)[:400],
                    "coverage_gap": True,
                }, counts)
                raise

            if worker == "public":
                for inst_id in INST_IDS:
                    baseline = fetch_rest_baseline(inst_id)
                    router.append({
                        "event_type": "instrument_metadata",
                        "event_time_utc": baseline["captured_at_utc"],
                        "received_at_utc": baseline["captured_at_utc"],
                        "instrument": inst_id,
                        "payload": {
                            "source": "public_rest_baseline",
                            **baseline,
                        },
                    })
                    counts["rest_baselines"] += 1
                    counts["instrument_metadata"] += 1

        sockets = {}
        for session in sessions:
            underlying = session["ws"].sock
            if underlying is None:
                raise RuntimeError("WebSocket underlying socket is unavailable")
            sockets[underlying] = session

        while time.monotonic() < deadline:
            ready, _, _ = select.select(list(sockets), [], [], 1.0)
            now = time.monotonic()
            for sock, session in list(sockets.items()):
                if session["heartbeat_sent"] is not None:
                    if now - session["heartbeat_sent"] > 10:
                        raise TimeoutError(
                            f"{session['worker']} heartbeat pong timed out"
                        )
                elif now - session["last_message"] >= 15:
                    session["ws"].send("ping")
                    session["heartbeat_sent"] = now
                    _record_lifecycle(router, "heartbeat_ping_sent", {
                        "worker": session["worker"],
                    }, counts)

            for sock in ready:
                session = sockets[sock]
                try:
                    raw = session["ws"].recv()
                except websocket.WebSocketTimeoutException:
                    continue
                if not raw:
                    continue
                received = utc_now()
                now = time.monotonic()
                if is_okx_heartbeat_pong(raw):
                    _record_lifecycle(router, "heartbeat_pong_received", {
                        "worker": session["worker"],
                        "round_trip_ms": (
                            round((now - session["heartbeat_sent"]) * 1000)
                            if session["heartbeat_sent"] is not None else None
                        ),
                    }, counts)
                    session["heartbeat_sent"] = None
                    session["last_message"] = now
                    continue
                if is_okx_heartbeat_ping(raw):
                    session["ws"].send("pong")
                    _record_lifecycle(router, "heartbeat_ping_pong", {
                        "worker": session["worker"],
                    }, counts)
                    session["last_message"] = now
                    continue

                parsed = decode_json_object(raw)
                if parsed.get("event") == "error":
                    raise RuntimeError(
                        f"OKX {session['worker']} WebSocket error "
                        f"{parsed.get('code')}: {parsed.get('msg')}"
                    )
                _record_market_message(router, parsed, raw, received, counts, compactor)
                session["last_message"] = now

    except Exception as exc:
        if not errors:
            errors.append(f"{type(exc).__name__}: {str(exc)[:500]}")
        for session in sessions:
            try:
                _record_lifecycle(router, "connection_gap", {
                    "worker": session["worker"],
                    "error_type": type(exc).__name__,
                    "error": str(exc)[:400],
                    "coverage_gap": True,
                }, counts)
            except StorageLimitReached:
                pass
    finally:
        if compactor is not None:
            try:
                for event in compactor.flush():
                    router.append(event)
                    counts[event["event_type"]] += 1
            except Exception as exc:
                errors.append(
                    f"compactor_flush: {type(exc).__name__}: {str(exc)[:400]}"
                )
        for session in sessions:
            try:
                session["ws"].close()
            except Exception:
                pass

    ended = utc_now()
    expected_acks = sum(len(args) for args in subscriptions_by_endpoint().values())
    status = (
        "CAPTURE_COMPLETED"
        if not errors
        and counts["connections"] == 2
        and counts["subscription_acks"] == expected_acks
        and counts["rest_baselines"] == len(INST_IDS)
        and counts["market_candle"] > 0
        and counts["market_snapshot"] > 0
        else "CAPTURE_INCOMPLETE"
    )
    if session_started:
        try:
            router.append({
                "event_type": "connection",
                "event_time_utc": ended,
                "received_at_utc": ended,
                "instrument": None,
                "payload": {
                    "event": "capture_session_ended",
                    "session_id": session_id,
                    "status": status,
                    "coverage_gap": status != "CAPTURE_COMPLETED",
                    "counts": counts,
                },
            })
        except Exception as exc:
            errors.append(
                f"session_end_marker: {type(exc).__name__}: {str(exc)[:400]}"
            )
            status = "CAPTURE_INCOMPLETE"
    summary = {
        "schema_version": "paper-evidence-capture-summary-v2" if compact_market_data else "paper-evidence-capture-summary-v1",
        "status": status,
        "capture_session_id": session_id,
        "started_at_utc": started,
        "ended_at_utc": ended,
        "duration_seconds_requested": duration_seconds,
        "source": "OKX public and business WebSocket channels plus public instruments REST",
        "endpoints": {
            "public": PUBLIC_WS_URL,
            "business": BUSINESS_WS_URL,
        },
        "instruments": list(INST_IDS),
        "channels": {
            "public": list(PUBLIC_MARKET_CHANNELS) + [INSTRUMENT_CHANNEL],
            "business": list(BUSINESS_MARKET_CHANNELS),
        },
        "counts": counts,
        "storage_mode": "compact_v2" if compact_market_data else "raw_v1",
        "compactor_counts": compactor.counts if compactor is not None else None,
        "compactor_config": {
            "ticker_policy": "latest exchange timestamp per instrument per second",
            "trade_policy": "deterministic exchange-time one-second aggregation per instrument",
            "trade_numeric_policy": "decimal arithmetic; numeric outputs encoded as decimal strings",
            "source_evidence": "ordered source WebSocket message SHA-256 hashes; raw tick payloads are not retained in compact aggregates",
            "interim_candles": "omitted; confirmed candles only",
            "max_pending_buckets": compactor.max_pending_buckets,
            "max_tracked_trade_ids": compactor.max_tracked_trade_ids,
            "overflow_policy": "stop capture with an explicit error; never silently drop",
        } if compactor is not None else None,
        "errors": errors,
        "ledger_files": sorted(p.name for p in output_dir.glob("events_*.jsonl")),
        "ledger_bytes": router.total_bytes,
        "max_ledger_bytes": max_bytes,
        "limitations": [
            "Only messages observed while connected are captured; no pre-start history is recovered.",
            "Any disconnect is an explicit evidence gap; this bounded pilot does not reconnect.",
            "Only candle rows with confirm=1 may be used as completed candle inputs.",
            "Raw tickers and trades are observations, not guaranteed order-book or fill evidence.",
            "The ledger records no actual exchange orders and no account information.",
            "Paper order intents and modelled fills require a separate frozen paper-order protocol.",
        ],
    }
    summary_name = (
        f"capture_summary_{started[:10]}_{started[11:19].replace(':', '')}.json"
    )
    (output_dir / summary_name).write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    router.close()
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration-seconds", type=int, default=300)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path.home() / "okx_paper_evidence_v1",
    )
    parser.add_argument("--max-reconnects", type=int, default=0)
    parser.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    parser.add_argument("--compact-market-data", action="store_true")
    args = parser.parse_args(argv)
    summary = capture(
        args.duration_seconds,
        args.output_dir,
        max_reconnects=args.max_reconnects,
        max_bytes=args.max_bytes,
        compact_market_data=args.compact_market_data,
    )
    print("OKX PUBLIC PAPER EVIDENCE CAPTURE")
    print(f"Status: {summary['status']}")
    print(f"Connections: {summary['counts']['connections']}")
    print(f"Subscription acknowledgements: {summary['counts']['subscription_acks']}")
    print(f"1m candle events: {summary['counts']['market_candle']}")
    print(f"Ticker/trade events: {summary['counts']['market_snapshot']}")
    print(f"Instrument metadata events: {summary['counts']['instrument_metadata']}")
    print(f"Ledger bytes: {summary['ledger_bytes']}")
    if summary["errors"]:
        for error in summary["errors"]:
            print(f"ERROR: {error}")
    return 0 if summary["status"] == "CAPTURE_COMPLETED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
