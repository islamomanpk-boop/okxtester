#!/usr/bin/env python3
"""Bounded, public-only OKX market WebSocket evidence capture.

This is a data recorder, not a trading bot. It uses public market channels,
stores raw messages in the hash-chained paper evidence ledger, and never
connects to account or order endpoints.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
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

WS_URL = "wss://ws.okx.com/ws/v5/public"
MARKET_CHANNELS = ("candle1m", "tickers", "trades")
INSTRUMENT_CHANNEL = "instruments"
DEFAULT_MAX_BYTES = 2 * 1024 * 1024 * 1024
USER_AGENT = "okxtester-paper-evidence-capture/1.0"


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
) -> list[dict[str, str]]:
    args = [
        {"channel": channel, "instId": inst_id}
        for inst_id in inst_ids
        for channel in MARKET_CHANNELS
    ]
    args.append({"channel": INSTRUMENT_CHANNEL, "instType": "SWAP"})
    return args


def subscription_key(message: dict[str, Any]) -> tuple[str, str] | None:
    arg = message.get("arg")
    if not isinstance(arg, dict):
        return None
    channel = arg.get("channel")
    if not isinstance(channel, str):
        return None
    scope = arg.get("instId") or arg.get("instType")
    if not isinstance(scope, str):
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


def _row_instrument(channel: str, row: Any) -> str | None:
    if channel == "candle1m":
        return None
    if not isinstance(row, dict):
        return None
    inst_id = row.get("instId")
    return inst_id if inst_id in INST_IDS else None


def iter_market_events(
    message: dict[str, Any],
    raw: str,
    received_at_utc: str,
) -> list[dict[str, Any]]:
    """Convert a validated channel message to auditable ledger event inputs."""
    arg = message.get("arg")
    rows = message.get("data")
    if not isinstance(arg, dict) or not isinstance(rows, list):
        return []

    channel = arg.get("channel")
    if channel not in (*MARKET_CHANNELS, INSTRUMENT_CHANNEL):
        return []

    raw_hash = sha256_hex(raw)
    output: list[dict[str, Any]] = []

    for row in rows:
        if channel == "candle1m":
            if not isinstance(row, list) or len(row) < 9:
                continue
            event_ms = row[0]
            inst_id = arg.get("instId")
            if inst_id not in INST_IDS:
                continue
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
            if channel == INSTRUMENT_CHANNEL:
                inst_id = row.get("instId")
                if inst_id not in INST_IDS:
                    continue
            else:
                inst_id = _row_instrument(channel, row)
                if inst_id is None:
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
    """Routes one writer to daily ledgers and enforces a total byte ceiling."""

    def __init__(self, output_dir: Path, max_bytes: int):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.max_bytes = int(max_bytes)
        self.ledger: PaperEvidenceLedger | None = None
        self.ledger_date: str | None = None
        self.total_bytes = sum(
            p.stat().st_size for p in self.output_dir.glob("events_*.jsonl")
        )
        if self.max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        if self.total_bytes >= self.max_bytes:
            raise StorageLimitReached("Existing evidence has reached storage ceiling")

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

        record = self.ledger.append(
            event["event_type"],
            event["payload"],
            event_time_utc=event.get("event_time_utc"),
            received_at_utc=received,
            instrument=event.get("instrument"),
        )
        encoded = json.dumps(
            record, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8") + b"\n"
        self.total_bytes += len(encoded)
        return record


def _record_connection(router: DailyLedgerRouter, event: str, **payload: Any) -> None:
    now = utc_now()
    router.append({
        "event_type": "connection",
        "event_time_utc": now,
        "received_at_utc": now,
        "instrument": None,
        "payload": {"event": event, **payload},
    })


def _record_message(
    router: DailyLedgerRouter,
    message: dict[str, Any],
    raw: str,
    counts: dict[str, int],
) -> None:
    received = utc_now()
    events = iter_market_events(message, raw, received)
    for event in events:
        router.append(event)
        event_type = event["event_type"]
        counts[event_type] = counts.get(event_type, 0) + 1


def capture(
    duration_seconds: int,
    output_dir: Path,
    *,
    max_reconnects: int = 5,
    max_bytes: int = DEFAULT_MAX_BYTES,
) -> dict[str, Any]:
    if not 30 <= duration_seconds <= 600:
        raise ValueError("duration_seconds must be between 30 and 600")
    if not 0 <= max_reconnects <= 10:
        raise ValueError("max_reconnects must be between 0 and 10")

    router = DailyLedgerRouter(output_dir, max_bytes)
    started = utc_now()
    deadline = time.monotonic() + duration_seconds
    counts: dict[str, int] = {
        "connections": 0,
        "subscription_acks": 0,
        "market_candle": 0,
        "market_snapshot": 0,
        "instrument_metadata": 0,
        "heartbeat_ping_pong": 0,
        "connection_gaps": 0,
        "rest_baselines": 0,
    }
    errors: list[str] = []
    expected = {
        (arg["channel"], arg.get("instId") or arg.get("instType"))
        for arg in build_subscription_args()
    }
    connection_number = 0

    while time.monotonic() < deadline:
        connection_number += 1
        if connection_number > max_reconnects + 1:
            errors.append("maximum reconnect attempts exceeded")
            break

        ws = None
        try:
            _record_connection(
                router, "connect_attempt", connection_number=connection_number,
                websocket_url=WS_URL,
            )
            ws = websocket.create_connection(WS_URL, timeout=8)
            ws.settimeout(1)
            counts["connections"] += 1

            request = {
                "id": f"paper{connection_number}",
                "op": "subscribe",
                "args": build_subscription_args(),
            }
            ws.send(json.dumps(request, separators=(",", ":")))
            _record_connection(
                router, "subscription_request_sent",
                connection_number=connection_number,
                subscriptions=len(request["args"]),
            )

            acknowledged: set[tuple[str, str]] = set()
            ack_deadline = min(deadline, time.monotonic() + 25)
            while time.monotonic() < ack_deadline and acknowledged != expected:
                try:
                    raw = ws.recv()
                except websocket.WebSocketTimeoutException:
                    continue
                if not raw:
                    continue
                if is_okx_heartbeat_ping(raw):
                    ws.send("pong")
                    counts["heartbeat_ping_pong"] += 1
                    _record_connection(
                        router, "heartbeat_ping_pong",
                        connection_number=connection_number,
                    )
                    continue
                if is_okx_heartbeat_pong(raw):
                    continue

                parsed = decode_json_object(raw)
                if parsed.get("event") == "error":
                    raise RuntimeError(
                        f"OKX subscription error {parsed.get('code')}: "
                        f"{parsed.get('msg')}"
                    )
                if parsed.get("event") == "subscribe":
                    key = subscription_key(parsed)
                    if key in expected:
                        acknowledged.add(key)
                        counts["subscription_acks"] += 1
                        _record_connection(
                            router, "subscription_ack",
                            connection_number=connection_number,
                            channel=key[0], scope=key[1],
                            connection_id=parsed.get("connId"),
                        )
                else:
                    _record_message(router, parsed, raw, counts)

            if acknowledged != expected:
                missing = sorted(expected - acknowledged)
                raise TimeoutError(
                    f"subscription acknowledgements missing: {missing[:5]}"
                )

            _record_connection(
                router, "subscribed",
                connection_number=connection_number,
                acknowledged=len(acknowledged),
            )

            # Reuse the already-tested public REST baseline recorder.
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

            last_message = time.monotonic()
            heartbeat_sent: float | None = None
            while time.monotonic() < deadline:
                try:
                    raw = ws.recv()
                except websocket.WebSocketTimeoutException:
                    now = time.monotonic()
                    if heartbeat_sent is not None and now - heartbeat_sent > 10:
                        raise TimeoutError("heartbeat pong timed out")
                    if heartbeat_sent is None and now - last_message >= 15:
                        ws.send("ping")
                        heartbeat_sent = now
                        _record_connection(
                            router, "heartbeat_ping_sent",
                            connection_number=connection_number,
                        )
                    continue

                if not raw:
                    continue
                now = time.monotonic()
                if is_okx_heartbeat_pong(raw):
                    counts["heartbeat_ping_pong"] += 1
                    _record_connection(
                        router, "heartbeat_pong_received",
                        connection_number=connection_number,
                        round_trip_ms=(
                            round((now - heartbeat_sent) * 1000)
                            if heartbeat_sent is not None else None
                        ),
                    )
                    heartbeat_sent = None
                    last_message = now
                    continue
                if is_okx_heartbeat_ping(raw):
                    ws.send("pong")
                    counts["heartbeat_ping_pong"] += 1
                    _record_connection(
                        router, "heartbeat_ping_pong",
                        connection_number=connection_number,
                    )
                    last_message = now
                    continue

                parsed = decode_json_object(raw)
                if parsed.get("event") == "error":
                    raise RuntimeError(
                        f"OKX WebSocket error {parsed.get('code')}: "
                        f"{parsed.get('msg')}"
                    )
                _record_message(router, parsed, raw, counts)
                last_message = now
            break

        except StorageLimitReached as exc:
            errors.append(str(exc))
            counts["storage_limit_stops"] = counts.get("storage_limit_stops", 0) + 1
            break
        except Exception as exc:
            errors.append(
                f"connection {connection_number}: {type(exc).__name__}: {str(exc)[:400]}"
            )
            counts["connection_gaps"] += 1
            try:
                _record_connection(
                    router, "connection_gap",
                    connection_number=connection_number,
                    error_type=type(exc).__name__,
                    error=str(exc)[:400],
                    coverage_gap=True,
                )
            except StorageLimitReached:
                counts["storage_limit_stops"] = counts.get("storage_limit_stops", 0) + 1
                break
            if connection_number <= max_reconnects and time.monotonic() < deadline:
                time.sleep(min(2 ** min(connection_number - 1, 4), 10))
        finally:
            if ws is not None:
                try:
                    ws.close()
                except Exception:
                    pass

    ended = utc_now()
    status = "CAPTURE_COMPLETED" if not errors else "CAPTURE_INCOMPLETE"
    summary = {
        "schema_version": "paper-evidence-capture-summary-v1",
        "status": status,
        "started_at_utc": started,
        "ended_at_utc": ended,
        "duration_seconds_requested": duration_seconds,
        "source": "OKX public WebSocket and public instruments REST only",
        "websocket_url": WS_URL,
        "instruments": list(INST_IDS),
        "channels": list(MARKET_CHANNELS) + [INSTRUMENT_CHANNEL],
        "counts": counts,
        "errors": errors,
        "ledger_files": sorted(p.name for p in output_dir.glob("events_*.jsonl")),
        "ledger_bytes": router.total_bytes,
        "max_ledger_bytes": max_bytes,
        "limitations": [
            "Only messages observed while connected are captured; no pre-start history is recovered.",
            "All disconnects are explicit evidence gaps; reconnects do not bridge missing data.",
            "Only candle rows with confirm=1 may be used as completed candle inputs.",
            "Raw tickers and trades are observations, not guaranteed order-book or fill evidence.",
            "The ledger records no actual exchange orders and no account information.",
            "Paper order intents and modelled fills require a separate frozen paper-order protocol.",
        ],
    }
    summary_path = output_dir / f"capture_summary_{started[:10]}_{started[11:19].replace(':', '')}.json"
    summary_path.write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration-seconds", type=int, default=300)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path.home() / "okx_paper_evidence_v1",
    )
    parser.add_argument("--max-reconnects", type=int, default=5)
    parser.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    args = parser.parse_args(argv)

    summary = capture(
        args.duration_seconds,
        args.output_dir,
        max_reconnects=args.max_reconnects,
        max_bytes=args.max_bytes,
    )
    print("OKX PUBLIC PAPER EVIDENCE CAPTURE")
    print(f"Status: {summary['status']}")
    print(f"Connections: {summary['counts']['connections']}")
    print(f"Subscription acknowledgements: {summary['counts']['subscription_acks']}")
    print(f"1m candle events: {summary['counts']['market_candle']}")
    print(f"Ticker/trade events: {summary['counts']['market_snapshot']}")
    print(f"Instrument metadata events: {summary['counts']['instrument_metadata']}")
    print(f"Ledger bytes: {summary['ledger_bytes']}")
    print(f"Summary: {args.output_dir / summary_path_name(summary)}")
    if summary["errors"]:
        for error in summary["errors"]:
            print(f"ERROR: {error}")
    return 0 if summary["status"] == "CAPTURE_COMPLETED" else 1


def summary_path_name(summary: dict[str, Any]) -> str:
    started = summary["started_at_utc"]
    return f"capture_summary_{started[:10]}_{started[11:19].replace(':', '')}.json"


if __name__ == "__main__":
    raise SystemExit(main())
