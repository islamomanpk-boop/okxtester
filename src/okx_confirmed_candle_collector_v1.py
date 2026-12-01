#!/usr/bin/env python3
"""Bounded, public-only OKX confirmed 1-minute candle evidence collector.

Only the OKX business WebSocket candle1m channel is subscribed. No ticker,
trade, order-book, account, private, or order-placement endpoint is used.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import shutil
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

try:
    from .paper_evidence_ledger_v1 import (
        PaperEvidenceLedger, canonical_bytes, utc_now, verify_ledger,
    )
except ImportError:
    from paper_evidence_ledger_v1 import (
        PaperEvidenceLedger, canonical_bytes, utc_now, verify_ledger,
    )

BUSINESS_WS_URL = "wss://ws.okx.com:8443/ws/v5/business"
ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
INST_IDS = tuple(f"{asset}-USDT-SWAP" for asset in ASSETS)
CHANNEL = "candle1m"
DEFAULT_DURATION_SECONDS = 120
MAX_DURATION_SECONDS = 300
DEFAULT_MAX_BYTES = 32 * 1024 * 1024
MAX_ALLOWED_BYTES = 64 * 1024 * 1024
DEFAULT_MIN_FREE_BYTES = 100 * 1024 * 1024
MAX_CONFIRMED_CANDLE_LAG_SECONDS = 180
MIN_CONFIRMED_CANDLE_AGE_SECONDS = 55


class CaptureSafetyError(RuntimeError):
    """Fail-closed condition that prevents or stops capture."""


def sha256_hex(value: bytes | str) -> str:
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def timestamp_ms_to_utc(value: str | int) -> str:
    try:
        stamp = int(value)
        if stamp <= 0 or stamp % 60_000:
            raise ValueError
        return datetime.fromtimestamp(
            stamp / 1000, tz=timezone.utc
        ).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    except (TypeError, ValueError, OverflowError, OSError) as exc:
        raise ValueError("Candle timestamp must be a positive UTC minute boundary") from exc


def validate_candle_receipt(bar_open_ms: str, received_at_utc: str) -> None:
    bar_open = datetime.fromtimestamp(int(bar_open_ms) / 1000, tz=timezone.utc)
    try:
        received = datetime.fromisoformat(received_at_utc.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("Candle receipt timestamp is invalid") from exc
    age_seconds = (received.astimezone(timezone.utc) - bar_open).total_seconds()
    if not MIN_CONFIRMED_CANDLE_AGE_SECONDS <= age_seconds <= MAX_CONFIRMED_CANDLE_LAG_SECONDS:
        raise CaptureSafetyError(
            f"Confirmed candle is outside the allowed receipt-age window: {age_seconds:.1f}s"
        )


def validate_candle_row(row: Any) -> list[str]:
    if not isinstance(row, list) or len(row) < 9:
        raise ValueError("candle1m row must contain at least 9 fields")
    values = [str(value) for value in row[:9]]
    timestamp_ms_to_utc(values[0])
    if values[8] != "1":
        raise ValueError("Only confirmed candles (confirm=1) may be recorded")
    from decimal import Decimal, InvalidOperation
    for index in range(1, 8):
        try:
            number = Decimal(values[index])
        except (InvalidOperation, ValueError) as exc:
            raise ValueError(f"Candle numeric field {index} is invalid") from exc
        if not number.is_finite():
            raise ValueError(f"Candle numeric field {index} is not finite")
    return values


def parse_candle_message(message: dict[str, Any]) -> list[tuple[str, list[str]]]:
    """Return project-asset rows; unconfirmed rows remain visible for counters."""
    if not isinstance(message, dict):
        raise ValueError("WebSocket message must be a JSON object")
    arg = message.get("arg")
    if not isinstance(arg, dict) or arg.get("channel") != CHANNEL:
        return []
    inst_id = arg.get("instId")
    if inst_id not in INST_IDS:
        return []
    rows = message.get("data")
    if not isinstance(rows, list):
        raise ValueError("candle1m message data must be a list")
    output: list[tuple[str, list[str]]] = []
    for row in rows:
        if not isinstance(row, list) or len(row) != 9:
            raise ValueError("Malformed candle1m row: expected exactly 9 fields")
        if str(row[8]) == "1":
            output.append((inst_id, validate_candle_row(row)))
        else:
            output.append((inst_id, [str(value) for value in row[:9]]))
    return output


def event_identity(inst_id: str, bar_open_ms: str) -> str:
    return "okx-candle1m-" + sha256_hex(f"{inst_id}|{bar_open_ms}")


class CandleLedgerTracker:
    """Deduplicate exact candle replays and reject conflicting/out-of-order rows."""

    def __init__(self, ledger: PaperEvidenceLedger):
        self.ledger = ledger
        self.seen: dict[tuple[str, str], str] = {}
        self.last_timestamp: dict[str, int] = {}
        if ledger.path.exists():
            with ledger.path.open("r", encoding="utf-8") as handle:
                for line in handle:
                    record = json.loads(line)
                    if record["event_type"] != "market_candle":
                        continue
                    payload = record["payload"]
                    if payload.get("channel") != CHANNEL:
                        raise CaptureSafetyError(
                            "Existing ledger contains a non-candle market event"
                        )
                    inst_id = record.get("instrument")
                    row = payload.get("candle_row")
                    if inst_id not in INST_IDS:
                        raise CaptureSafetyError(
                            "Existing ledger contains an unapproved instrument"
                        )
                    values = validate_candle_row(row)
                    validate_candle_receipt(values[0], record["received_at_utc"])
                    key = (inst_id, values[0])
                    row_hash = sha256_hex(canonical_bytes({"row": values}))
                    if key in self.seen:
                        raise CaptureSafetyError(
                            "Existing ledger contains duplicate candle identity"
                        )
                    self.seen[key] = row_hash
                    stamp = int(values[0])
                    previous = self.last_timestamp.get(inst_id, 0)
                    if stamp < previous:
                        raise CaptureSafetyError(
                            "Existing ledger contains out-of-order candle timestamps"
                        )
                    self.last_timestamp[inst_id] = stamp

    def add(
        self, inst_id: str, row: list[str], raw_message: str, received_at_utc: str
    ) -> str:
        if inst_id not in INST_IDS:
            raise CaptureSafetyError("Refusing to record an unapproved instrument")
        values = validate_candle_row(row)
        bar_open_ms = values[0]
        validate_candle_receipt(bar_open_ms, received_at_utc)
        key = (inst_id, bar_open_ms)
        row_hash = sha256_hex(canonical_bytes({"row": values}))
        prior_hash = self.seen.get(key)
        if prior_hash is not None:
            if prior_hash == row_hash:
                return "duplicate"
            raise CaptureSafetyError(
                f"Conflicting confirmed candle for {inst_id} at {bar_open_ms}"
            )
        stamp = int(bar_open_ms)
        last = self.last_timestamp.get(inst_id, 0)
        if stamp < last:
            raise CaptureSafetyError(
                f"Out-of-order candle for {inst_id}: {stamp} follows {last}"
            )
        raw_hash = sha256_hex(raw_message)
        payload = {
            "source": "OKX business WebSocket",
            "source_url": BUSINESS_WS_URL,
            "channel": CHANNEL,
            "bar_open_ts_ms": bar_open_ms,
            "confirmed": True,
            "confirmation_flag": "1",
            "candle_row": values,
            "candle_sha256": row_hash,
            "raw_message_sha256": raw_hash,
            "raw_message": raw_message,
        }
        self.ledger.append(
            "market_candle", payload,
            event_time_utc=timestamp_ms_to_utc(bar_open_ms),
            received_at_utc=received_at_utc,
            instrument=inst_id,
            event_id=event_identity(inst_id, bar_open_ms),
        )
        self.seen[key] = row_hash
        self.last_timestamp[inst_id] = stamp
        return "recorded"


def check_storage_preflight(
    output_dir: Path, max_bytes: int, min_free_bytes: int
) -> None:
    if not 1 * 1024 * 1024 <= max_bytes <= MAX_ALLOWED_BYTES:
        raise ValueError("max_bytes must be between 1 MiB and 64 MiB")
    if min_free_bytes < 0:
        raise ValueError("min_free_bytes cannot be negative")
    output_dir.mkdir(parents=True, exist_ok=True)
    free_bytes = shutil.disk_usage(output_dir).free
    if free_bytes < min_free_bytes:
        raise CaptureSafetyError(
            f"Insufficient free disk: {free_bytes} bytes; "
            f"required reserve is {min_free_bytes}"
        )


@contextmanager
def exclusive_capture_lock(output_dir: Path) -> Iterator[None]:
    lock_path = output_dir / ".candle-capture.lock"
    handle = lock_path.open("a+", encoding="utf-8")
    try:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise CaptureSafetyError(
                "Another candle collector already holds the lock"
            ) from exc
        yield
    finally:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        finally:
            handle.close()


def _append_lifecycle(
    ledger: PaperEvidenceLedger, event_type: str, status: str,
    details: dict[str, Any], max_bytes: int,
) -> None:
    now = utc_now()
    payload = {"component": "okx_confirmed_candle_collector_v1",
               "status": status, **details}
    current = ledger.path.stat().st_size if ledger.path.exists() else 0
    if current + len(canonical_bytes(payload)) + 4096 > max_bytes:
        raise CaptureSafetyError("Ledger storage ceiling reached before lifecycle write")
    ledger.append(
        event_type, payload,
        event_time_utc=now, received_at_utc=now,
    )


def _decode_message(raw: str | bytes) -> tuple[str, dict[str, Any]]:
    raw_text = raw.decode("utf-8") if isinstance(raw, bytes) else raw
    try:
        parsed = json.loads(raw_text)
    except (TypeError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise CaptureSafetyError("Received invalid JSON from WebSocket") from exc
    if not isinstance(parsed, dict):
        raise CaptureSafetyError("WebSocket message must be a JSON object")
    return raw_text, parsed


def _ensure_storage_headroom(ledger_path: Path, raw_text: str, row: list[str],
                             max_bytes: int) -> None:
    estimate = len(canonical_bytes({"payload": row, "raw_message": raw_text})) + 4096
    current = ledger_path.stat().st_size if ledger_path.exists() else 0
    if current + estimate > max_bytes:
        raise CaptureSafetyError("Ledger storage ceiling reached; capture stopped")


def capture(
    duration_seconds: int,
    output_dir: Path,
    *,
    max_bytes: int = DEFAULT_MAX_BYTES,
    min_free_bytes: int = DEFAULT_MIN_FREE_BYTES,
    websocket_module: Any | None = None,
) -> dict[str, Any]:
    if not 30 <= duration_seconds <= MAX_DURATION_SECONDS:
        raise ValueError(
            f"duration_seconds must be between 30 and {MAX_DURATION_SECONDS}"
        )
    output_dir = Path(output_dir)
    check_storage_preflight(output_dir, max_bytes, min_free_bytes)
    ledger_path = output_dir / "confirmed_candles.jsonl"
    started = utc_now()
    counts = {
        "subscription_acknowledgements": 0,
        "confirmed_candles_recorded": 0,
        "unconfirmed_candles_ignored": 0,
        "exact_duplicates_ignored": 0,
    }
    errors: list[str] = []
    ws = None
    status = "CAPTURE_INCOMPLETE"

    try:
        with exclusive_capture_lock(output_dir):
            if ledger_path.exists() and ledger_path.stat().st_size > max_bytes:
                raise CaptureSafetyError("Existing ledger already exceeds max_bytes")
            existing = verify_ledger(ledger_path)
            if not existing["valid"]:
                raise CaptureSafetyError(
                    "Existing evidence ledger failed integrity verification"
                )
            ledger = PaperEvidenceLedger(ledger_path)
            tracker = CandleLedgerTracker(ledger)
            _append_lifecycle(ledger, "connection", "CONNECTING", {
                "endpoint": BUSINESS_WS_URL, "instruments": list(INST_IDS),
                "channel": CHANNEL, "reconnect_policy": "DISABLED",
            }, max_bytes)
            if websocket_module is None:
                import websocket as websocket_module
            ws = websocket_module.create_connection(BUSINESS_WS_URL, timeout=8)
            ws.settimeout(1)
            args = [{"channel": CHANNEL, "instId": inst_id} for inst_id in INST_IDS]
            ws.send(json.dumps(
                {"id": "paper-candle-v1", "op": "subscribe", "args": args},
                separators=(",", ":"),
            ))
            expected = {(CHANNEL, inst_id) for inst_id in INST_IDS}
            acknowledged: set[tuple[str, str]] = set()
            ack_deadline = time.monotonic() + 25
            while time.monotonic() < ack_deadline and acknowledged != expected:
                try:
                    raw = ws.recv()
                except websocket_module.WebSocketTimeoutException:
                    continue
                if raw in ("ping", b"ping"):
                    ws.send("pong")
                    continue
                if raw in ("pong", b"pong"):
                    continue
                raw_text, parsed = _decode_message(raw)
                if parsed.get("event") == "error":
                    raise CaptureSafetyError(
                        f"OKX subscription error {parsed.get('code')}: {parsed.get('msg')}"
                    )
                if parsed.get("event") == "subscribe":
                    arg = parsed.get("arg") or {}
                    key = (arg.get("channel"), arg.get("instId"))
                    if key in expected:
                        acknowledged.add(key)
                        counts["subscription_acknowledgements"] = len(acknowledged)
                    continue
                received = utc_now()
                for inst_id, row in parse_candle_message(parsed):
                    if str(row[8]) != "1":
                        counts["unconfirmed_candles_ignored"] += 1
                        continue
                    _ensure_storage_headroom(ledger_path, raw_text, row, max_bytes)
                    result = tracker.add(inst_id, row, raw_text, received)
                    if result == "recorded":
                        counts["confirmed_candles_recorded"] += 1
                    else:
                        counts["exact_duplicates_ignored"] += 1
            if acknowledged != expected:
                raise CaptureSafetyError(
                    f"Missing subscription acknowledgements: {sorted(expected - acknowledged)}"
                )
            _append_lifecycle(ledger, "connection", "SUBSCRIBED", {
                "acknowledged": len(acknowledged),
                "instruments": list(INST_IDS), "channel": CHANNEL,
            }, max_bytes)
            deadline = time.monotonic() + duration_seconds
            last_message_at = time.monotonic()
            ping_sent_at = None
            while time.monotonic() < deadline:
                try:
                    raw = ws.recv()
                except websocket_module.WebSocketTimeoutException:
                    now = time.monotonic()
                    if ping_sent_at is not None and now - ping_sent_at > 10:
                        raise CaptureSafetyError("OKX WebSocket heartbeat pong timed out")
                    if ping_sent_at is None and now - last_message_at >= 20:
                        ws.send("ping")
                        ping_sent_at = now
                    continue
                last_message_at = time.monotonic()
                if raw in ("ping", b"ping"):
                    ws.send("pong")
                    ping_sent_at = None
                    continue
                if raw in ("pong", b"pong"):
                    ping_sent_at = None
                    continue
                raw_text, parsed = _decode_message(raw)
                if parsed.get("event") == "error":
                    raise CaptureSafetyError(
                        f"OKX WebSocket error {parsed.get('code')}: {parsed.get('msg')}"
                    )
                received = utc_now()
                for inst_id, row in parse_candle_message(parsed):
                    if str(row[8]) != "1":
                        counts["unconfirmed_candles_ignored"] += 1
                        continue
                    _ensure_storage_headroom(ledger_path, raw_text, row, max_bytes)
                    result = tracker.add(inst_id, row, raw_text, received)
                    if result == "recorded":
                        counts["confirmed_candles_recorded"] += 1
                    else:
                        counts["exact_duplicates_ignored"] += 1
            status = (
                "CAPTURE_COMPLETED"
                if counts["confirmed_candles_recorded"] > 0
                else "CAPTURE_NO_NEW_CONFIRMED_CANDLES"
            )
            _append_lifecycle(ledger, "connection", "CAPTURE_FINISHED", {
                "status": status, "counts": counts,
            }, max_bytes)
    except Exception as exc:
        errors.append(f"{type(exc).__name__}: {str(exc)[:500]}")
        status = "CAPTURE_INCOMPLETE"
    finally:
        if ws is not None:
            try:
                ws.close()
            except Exception:
                pass

    ended = utc_now()
    try:
        integrity = verify_ledger(ledger_path)
    except Exception as exc:
        integrity = {
            "valid": False,
            "error": f"{type(exc).__name__}: {str(exc)[:300]}",
        }
        status = "CAPTURE_INCOMPLETE"
        errors.append(integrity["error"])
    summary = {
        "schema_version": "okx-confirmed-candle-capture-summary-v1",
        "status": status,
        "started_at_utc": started,
        "ended_at_utc": ended,
        "duration_seconds_requested": duration_seconds,
        "source_endpoint": BUSINESS_WS_URL,
        "channel": CHANNEL,
        "instruments": list(INST_IDS),
        "market_channels_subscribed": [CHANNEL],
        "private_or_order_endpoints_used": False,
        "order_submission_enabled": False,
        "reconnect_policy": "DISABLED; any disconnect is an explicit coverage gap",
        "counts": counts,
        "ledger_path": str(ledger_path),
        "ledger_bytes": ledger_path.stat().st_size if ledger_path.exists() else 0,
        "ledger_integrity": integrity,
        "max_ledger_bytes": max_bytes,
        "min_free_bytes_required": min_free_bytes,
        "errors": errors,
        "limitations": [
            "Only future messages observed while connected are captured.",
            "No reconnect or gap repair is attempted; outages remain explicit gaps.",
            "Only confirm=1 completed 1m candles are stored.",
            "No ticker, trade, order-book, funding, fee, account or order channel is used.",
            "No signals, paper orders, fills, PnL or strategy conclusions are generated.",
        ],
    }
    (output_dir / "capture_summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration-seconds", type=int, default=DEFAULT_DURATION_SECONDS)
    parser.add_argument("--output-dir", type=Path, default=Path.home() / "okx_paper_evidence_v1")
    parser.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    parser.add_argument("--min-free-bytes", type=int, default=DEFAULT_MIN_FREE_BYTES)
    args = parser.parse_args(argv)
    summary = capture(
        args.duration_seconds, args.output_dir,
        max_bytes=args.max_bytes, min_free_bytes=args.min_free_bytes,
    )
    print("OKX CONFIRMED 1M CANDLE EVIDENCE CAPTURE")
    print(f"Status: {summary['status']}")
    print(f"Recorded candles: {summary['counts']['confirmed_candles_recorded']}")
    print(f"Exact duplicates ignored: {summary['counts']['exact_duplicates_ignored']}")
    print(f"Ledger bytes: {summary['ledger_bytes']}")
    print(f"Ledger integrity: {summary['ledger_integrity']['valid']}")
    for error in summary["errors"]:
        print(f"ERROR: {error}")
    return 0 if summary["status"] == "CAPTURE_COMPLETED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
