#!/usr/bin/env python3
"""Read-only, bounded OKX Instruments WebSocket metadata recorder.

This records only future events observed while connected. It cannot recover
parameter changes that occurred before the capture started or during outages.
No API credentials or private/account endpoints are used.
"""
import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import websocket

BASE_URL = "https://www.okx.com"
WS_URL = "wss://ws.okx.com/ws/v5/public"
ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
INST_IDS = tuple(f"{asset}-USDT-SWAP" for asset in ASSETS)
USER_AGENT = "okxtester-g0-08-instrument-ws-monitor/1.0"
CHANNEL = "instruments"


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def sha256_hex(value):
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def is_okx_heartbeat_ping(raw):
    return raw == "ping" or raw == b"ping"


def is_okx_heartbeat_pong(raw):
    return raw == "pong" or raw == b"pong"


def respond_to_okx_heartbeat(ws, raw, lifecycle_handle=None, connection_number=None):
    if not is_okx_heartbeat_ping(raw):
        return False
    ws.send("pong")
    if lifecycle_handle is not None:
        write_jsonl(lifecycle_handle, {
            "event": "heartbeat_ping_pong",
            "at_utc": utc_now(),
            "connection_number": connection_number,
        })
    return True


def decode_json_object(raw):
    try:
        value = json.loads(raw)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("WebSocket message is not valid JSON") from exc
    if not isinstance(value, dict):
        raise ValueError("WebSocket message must be a JSON object")
    return value


def message_targets_project_instruments(message, inst_ids=INST_IDS):
    if not isinstance(message, dict):
        return False
    # Keep control/error/notice messages so connection state is auditable.
    if "event" in message:
        return True
    rows = message.get("data")
    if not isinstance(rows, list):
        return False
    return any(
        isinstance(row, dict) and row.get("instId") in inst_ids
        for row in rows
    )


def instrument_request_path(inst_id):
    return "/api/v5/public/instruments?" + urlencode(
        {"instType": "SWAP", "instId": inst_id}
    )


def fetch_rest_baseline(inst_id, timeout=15):
    path = instrument_request_path(inst_id)
    request = Request(
        BASE_URL + path,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        method="GET",
    )
    with urlopen(request, timeout=timeout) as response:
        raw_bytes = response.read()
    raw_text = raw_bytes.decode("utf-8")
    payload = decode_json_object(raw_text)
    if payload.get("code") != "0":
        raise RuntimeError(
            f"REST baseline failed for {inst_id}: "
            f"code={payload.get('code')} msg={payload.get('msg')}"
        )
    rows = payload.get("data")
    if not isinstance(rows, list) or len(rows) != 1:
        raise ValueError(f"Expected one REST row for {inst_id}")
    if rows[0].get("instId") != inst_id:
        raise ValueError(f"REST identity mismatch for {inst_id}")
    return {
        "record_type": "rest_baseline",
        "captured_at_utc": utc_now(),
        "request_path": path,
        "inst_id": inst_id,
        "raw_payload": raw_text,
        "raw_sha256": sha256_hex(raw_bytes),
    }


def write_jsonl(handle, row):
    handle.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    handle.flush()


def record_ws_message(handle, raw, connection_number):
    parsed = decode_json_object(raw)
    if not message_targets_project_instruments(parsed):
        return False
    write_jsonl(handle, {
        "record_type": "websocket_message",
        "received_at_utc": utc_now(),
        "connection_number": connection_number,
        "connection_id": parsed.get("connId"),
        "event": parsed.get("event"),
        "raw_payload": raw,
        "raw_sha256": sha256_hex(raw),
    })
    return True


def wait_for_subscription_ack(ws, raw_handle, connection_number, deadline):
    while time.monotonic() < deadline:
        try:
            raw = ws.recv()
        except websocket.WebSocketTimeoutException:
            continue
        if not raw:
            continue
        if respond_to_okx_heartbeat(ws, raw):
            continue
        parsed = decode_json_object(raw)
        record_ws_message(raw_handle, raw, connection_number)
        if parsed.get("event") == "error":
            raise RuntimeError(
                f"OKX subscription error {parsed.get('code')}: {parsed.get('msg')}"
            )
        if (
            parsed.get("event") == "subscribe"
            and parsed.get("arg", {}).get("channel") == CHANNEL
            and parsed.get("arg", {}).get("instType") == "SWAP"
        ):
            return parsed.get("connId")
    raise TimeoutError("Timed out waiting for OKX Instruments subscription acknowledgement")


def capture(duration_seconds, output_dir, max_reconnects=5):
    output_dir.mkdir(parents=True, exist_ok=True)
    raw_path = output_dir / "instrument_ws_messages.jsonl"
    baseline_path = output_dir / "instrument_rest_baselines.jsonl"
    lifecycle_path = output_dir / "monitor_lifecycle.jsonl"
    started = utc_now()
    deadline = time.monotonic() + duration_seconds
    counts = {
        "connections": 0,
        "websocket_records": 0,
        "ignored_non_project_messages": 0,
        "rest_baselines": 0,
        "reconnects": 0,
        "connection_gaps": 0,
    }
    errors = []

    with raw_path.open("w", encoding="utf-8") as raw_file, \
         baseline_path.open("w", encoding="utf-8") as baseline_file, \
         lifecycle_path.open("w", encoding="utf-8") as lifecycle_file:
        connection_number = 0
        while time.monotonic() < deadline:
            if connection_number > max_reconnects + 1:
                errors.append("maximum reconnect attempts exceeded")
                break
            connection_number += 1
            ws = None
            try:
                write_jsonl(lifecycle_file, {
                    "event": "connect_attempt",
                    "at_utc": utc_now(),
                    "connection_number": connection_number,
                })
                ws = websocket.create_connection(WS_URL, timeout=5)
                ws.settimeout(1)
                counts["connections"] += 1
                subscribe = {
                    "id": f"g008{connection_number}",
                    "op": "subscribe",
                    "args": [{"channel": CHANNEL, "instType": "SWAP"}],
                }
                ws.send(json.dumps(subscribe, separators=(",", ":")))
                ack_deadline = min(deadline, time.monotonic() + 20)
                conn_id = wait_for_subscription_ack(
                    ws, raw_file, connection_number, ack_deadline
                )
                write_jsonl(lifecycle_file, {
                    "event": "subscribed",
                    "at_utc": utc_now(),
                    "connection_number": connection_number,
                    "connection_id": conn_id,
                    "channel": CHANNEL,
                    "inst_type": "SWAP",
                })

                # Establish a fresh REST reference after subscription. Events
                # received before this point remain in the raw log but are not
                # silently merged into the baseline.
                for inst_id in INST_IDS:
                    baseline = fetch_rest_baseline(inst_id)
                    baseline["connection_number"] = connection_number
                    write_jsonl(baseline_file, baseline)
                    counts["rest_baselines"] += 1

                # OKX closes an otherwise healthy connection after 30 seconds
                # without inbound traffic. The instruments channel is quiet
                # most of the time, so send the documented text "ping" after
                # 15 seconds of silence and require the matching "pong".
                last_message_at = time.monotonic()
                heartbeat_sent_at = None
                while time.monotonic() < deadline:
                    try:
                        raw = ws.recv()
                    except websocket.WebSocketTimeoutException:
                        now = time.monotonic()
                        if heartbeat_sent_at is not None and now - heartbeat_sent_at > 10:
                            raise TimeoutError("Timed out waiting for OKX heartbeat pong")
                        if heartbeat_sent_at is None and now - last_message_at >= 15:
                            ws.send("ping")
                            heartbeat_sent_at = now
                            write_jsonl(lifecycle_file, {
                                "event": "heartbeat_ping_sent",
                                "at_utc": utc_now(),
                                "connection_number": connection_number,
                            })
                        continue
                    if not raw:
                        continue
                    now = time.monotonic()
                    if is_okx_heartbeat_pong(raw):
                        round_trip_ms = (
                            round((now - heartbeat_sent_at) * 1000)
                            if heartbeat_sent_at is not None else None
                        )
                        write_jsonl(lifecycle_file, {
                            "event": "heartbeat_pong_received",
                            "at_utc": utc_now(),
                            "connection_number": connection_number,
                            "round_trip_ms": round_trip_ms,
                        })
                        heartbeat_sent_at = None
                        last_message_at = now
                        continue
                    last_message_at = now
                    if respond_to_okx_heartbeat(ws, raw, lifecycle_file, connection_number):
                        continue
                    parsed = decode_json_object(raw)
                    if message_targets_project_instruments(parsed):
                        record_ws_message(raw_file, raw, connection_number)
                        counts["websocket_records"] += 1
                    else:
                        counts["ignored_non_project_messages"] += 1
                    if parsed.get("event") == "error":
                        raise RuntimeError(
                            f"OKX WebSocket error {parsed.get('code')}: {parsed.get('msg')}"
                        )
                break
            except Exception as exc:
                errors.append(f"connection {connection_number}: {type(exc).__name__}: {exc}")
                counts["connection_gaps"] += 1
                if connection_number <= max_reconnects and time.monotonic() < deadline:
                    counts["reconnects"] += 1
                write_jsonl(lifecycle_file, {
                    "event": "connection_gap",
                    "at_utc": utc_now(),
                    "connection_number": connection_number,
                    "error_type": type(exc).__name__,
                    "error": str(exc)[:500],
                    "coverage_gap": True,
                })
                if time.monotonic() < deadline:
                    time.sleep(min(2 ** min(connection_number - 1, 4), 10))
            finally:
                if ws is not None:
                    try:
                        ws.close()
                    except Exception:
                        pass
        ended = utc_now()
        write_jsonl(lifecycle_file, {
            "event": "capture_finished",
            "at_utc": ended,
            "started_at_utc": started,
            "duration_seconds_requested": duration_seconds,
            "counts": counts,
            "errors": errors,
        })

    summary = {
        "audit_id": "G0-08_OKX_INSTRUMENTS_WS_CAPTURE_V1",
        "status": "CAPTURE_COMPLETED" if not errors else "CAPTURE_INCOMPLETE",
        "started_at_utc": started,
        "ended_at_utc": ended,
        "duration_seconds_requested": duration_seconds,
        "source": "OKX public WebSocket instruments channel and public instruments REST endpoint",
        "websocket_url": WS_URL,
        "subscription": {"channel": CHANNEL, "instType": "SWAP"},
        "filtered_instrument_ids": list(INST_IDS),
        "counts": counts,
        "errors": errors,
        "files": {
            "websocket_messages": raw_path.name,
            "rest_baselines": baseline_path.name,
            "lifecycle": lifecycle_path.name,
        },
        "limitations": [
            "Captures only messages observed during connected capture windows; no pre-start history recovery.",
            "Any connection gap is an explicit evidence gap; reconnect baselines do not reconstruct missed events.",
            "The channel documents parameter changes for tickSz, minSz and maxMktSz; it does not establish historical ctVal, ctMult, maxStopSz or maxTriggerSz.",
            "Local UTC receipt time is recorded; do not mislabel it as an exchange event timestamp.",
            "This is public read-only market metadata capture; no credentials, account endpoints or trading actions are used.",
        ],
    }
    summary_path = output_dir / "instrument_ws_capture_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration-seconds", type=int, default=300)
    parser.add_argument("--output-dir", type=Path, default=Path("reports/g0_08_instrument_ws_capture_v1"))
    args = parser.parse_args(argv)
    if not 30 <= args.duration_seconds <= 600:
        parser.error("--duration-seconds must be between 30 and 600")
    summary = capture(args.duration_seconds, args.output_dir)
    print("G0-08 PUBLIC INSTRUMENTS WEBSOCKET CAPTURE")
    print(f"Status: {summary['status']}")
    print(f"Connections: {summary['counts']['connections']}")
    print(f"REST baselines: {summary['counts']['rest_baselines']}")
    print(f"Captured WebSocket records: {summary['counts']['websocket_records']}")
    print(f"Connection gaps: {summary['counts']['connection_gaps']}")
    print(f"Summary: {args.output_dir / 'instrument_ws_capture_summary.json'}")
    if summary["errors"]:
        print("Connection diagnostics:")
        for error in summary["errors"]:
            print(f"  - {error}")
    if summary["status"] != "CAPTURE_COMPLETED":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
