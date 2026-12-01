"""Exact no-forward-fill 1m -> 15m -> 4h OHLCV aggregation for Phase 3.

Consumes only verified prospective confirmed-candle ledger records. It never
repairs missing minutes and emits a 4H bar only from exactly 16 consecutive
completed 15M bars.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from src.phase3_breakout_failure_observer_v1 import (
    complete_15m_bar, FIFTEEN_MIN_MS, FOUR_HOUR_MS, MINUTE_MS,
)
from src.phase3_range_context_v1 import ASSETS
from src.okx_confirmed_candle_collector_v1 import (
    INST_IDS, CHANNEL, BUSINESS_WS_URL, event_identity,
    validate_candle_receipt,
)
from src.paper_evidence_ledger_v1 import canonical_bytes


SCHEMA_VERSION = "PHASE3_CANDLE_AGGREGATOR_V1"


class CandleAggregationError(RuntimeError):
    """Fail-closed candle provenance or aggregation error."""


def _sha256(value: bytes | str) -> str:
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def _minute_row_from_record(record: dict, expected_asset: str) -> dict:
    if not isinstance(record, dict) or record.get("event_type") != "market_candle":
        raise CandleAggregationError("only market_candle ledger events may be aggregated")
    instrument = record.get("instrument")
    if instrument != f"{expected_asset}-USDT-SWAP" or instrument not in INST_IDS:
        raise CandleAggregationError("candle ledger instrument/asset mismatch")
    payload = record.get("payload")
    if not isinstance(payload, dict):
        raise CandleAggregationError("candle ledger payload is missing")
    if (payload.get("source") != "OKX business WebSocket"
            or payload.get("source_url") != BUSINESS_WS_URL
            or payload.get("channel") != CHANNEL
            or payload.get("confirmed") is not True
            or payload.get("confirmation_flag") != "1"):
        raise CandleAggregationError("candle source/channel/confirmation provenance mismatch")
    row = payload.get("candle_row")
    if not isinstance(row, list) or len(row) != 9 or str(row[8]) != "1":
        raise CandleAggregationError("confirmed candle row must contain exactly 9 fields")
    values = [str(value) for value in row]
    try:
        ts = int(values[0])
    except (TypeError, ValueError) as exc:
        raise CandleAggregationError("candle timestamp is invalid") from exc
    if ts <= 0 or ts % MINUTE_MS:
        raise CandleAggregationError("candle timestamp is not on the 1m UTC grid")
    if record.get("event_id") != event_identity(instrument, values[0]):
        raise CandleAggregationError("candle event identity does not match its instrument/time")
    source_event_id = record.get("event_id")
    source_event_hash = record.get("event_hash")
    if (not isinstance(source_event_id, str)
            or not source_event_id.startswith("okx-candle1m-")
            or len(source_event_id.removeprefix("okx-candle1m-")) != 64
            or any(ch not in "0123456789abcdef" for ch in source_event_id.removeprefix("okx-candle1m-"))
            or not isinstance(source_event_hash, str) or len(source_event_hash) != 64
            or any(ch not in "0123456789abcdef" for ch in source_event_hash)):
        raise CandleAggregationError("verified candle ledger event ID/hash is required")
    if payload.get("candle_sha256") != _sha256(canonical_bytes({"row": values})):
        raise CandleAggregationError("candle row hash mismatch")
    raw_message = payload.get("raw_message")
    if not isinstance(raw_message, str) or payload.get("raw_message_sha256") != _sha256(raw_message):
        raise CandleAggregationError("raw WebSocket message hash mismatch")
    try:
        raw = json.loads(raw_message)
    except json.JSONDecodeError as exc:
        raise CandleAggregationError("raw WebSocket message is invalid JSON") from exc
    arg = raw.get("arg") if isinstance(raw, dict) else None
    if not isinstance(arg, dict) or arg.get("channel") != CHANNEL or arg.get("instId") != instrument:
        raise CandleAggregationError("raw WebSocket channel/instrument does not match ledger record")
    if str(payload.get("bar_open_ts_ms")) != values[0]:
        raise CandleAggregationError("candle bar timestamp provenance mismatch")
    if record.get("event_time_utc") != timestamp_ms_to_utc(values[0]):
        raise CandleAggregationError("ledger event time does not match candle open")
    try:
        validate_candle_receipt(values[0], record.get("received_at_utc"))
    except (ValueError, RuntimeError) as exc:
        raise CandleAggregationError("candle receipt-age validation failed") from exc
    raw_rows = raw.get("data")
    if not isinstance(raw_rows, list) or not any(
        isinstance(item, list) and [str(value) for value in item] == values
        for item in raw_rows
    ):
        raise CandleAggregationError("raw WebSocket candle row does not match ledger candle row")
    numeric = {}
    for name, value in zip(("open", "high", "low", "close", "vol"), values[1:6]):
        try:
            numeric[name] = float(value)
        except ValueError as exc:
            raise CandleAggregationError(f"candle {name} is invalid") from exc
    return {
        "ts": ts, **numeric,
        "source_event_id": source_event_id,
        "source_event_hash": source_event_hash,
    }


def timestamp_ms_to_utc(value: str | int) -> str:
    from datetime import datetime, timezone
    stamp = int(value)
    return datetime.fromtimestamp(stamp / 1000, tz=timezone.utc).isoformat(
        timespec="milliseconds"
    ).replace("+00:00", "Z")


class Phase3CandleAggregator:
    """Per-asset streaming exact 1m/15m/4h aggregation with restart checkpoints."""

    def __init__(self, asset: str):
        if asset not in ASSETS:
            raise ValueError("asset is not in the approved five-asset universe")
        self.asset = asset
        self.instrument = f"{asset}-USDT-SWAP"
        self.last_minute_open_ms: int | None = None
        self.current_15m_open_ms: int | None = None
        self.minute_rows: list[dict] = []
        self.current_4h_open_ms: int | None = None
        self.bars_15m: list[dict] = []
        self.gap_count = 0
        self.discarded_minutes_until_boundary = 0
        self.completed_15m_count = 0
        self.completed_4h_count = 0

    def _reset_partial_bars(self) -> None:
        self.current_15m_open_ms = None
        self.minute_rows = []
        self.current_4h_open_ms = None
        self.bars_15m = []

    def _append_15m_to_4h(self, bar: dict) -> dict | None:
        ts = bar["ts"]
        expected_4h_open = (ts // FOUR_HOUR_MS) * FOUR_HOUR_MS
        if self.current_4h_open_ms is None:
            if ts != expected_4h_open:
                return None
            self.current_4h_open_ms = expected_4h_open
            self.bars_15m = []
        expected_ts = self.current_4h_open_ms + len(self.bars_15m) * FIFTEEN_MIN_MS
        if ts != expected_ts:
            self.current_4h_open_ms = None
            self.bars_15m = []
            if ts != expected_4h_open:
                return None
            self.current_4h_open_ms = expected_4h_open
        self.bars_15m.append(bar)
        if len(self.bars_15m) < 16:
            return None
        if len(self.bars_15m) != 16:
            raise CandleAggregationError("4H component count exceeded 16")
        rows = self.bars_15m
        if [row["ts"] for row in rows] != [
            self.current_4h_open_ms + i * FIFTEEN_MIN_MS for i in range(16)
        ]:
            raise CandleAggregationError("4H component 15M bars are not consecutive")
        source_15m_manifest_ids = [
            row["source_minute_event_manifest_sha256"] for row in rows
        ]
        if len(source_15m_manifest_ids) != 16 or any(
            not isinstance(item, str) or len(item) != 64 for item in source_15m_manifest_ids
        ):
            raise CandleAggregationError("4H source provenance requires 16 complete 15M manifests")
        source_manifest = _sha256(canonical_bytes({
            "schema": "PHASE3_4H_SOURCE_MANIFEST_V1",
            "four_hour_open_ts_ms": self.current_4h_open_ms,
            "source_15m_manifest_ids": source_15m_manifest_ids,
            "source_minute_event_count": 240,
        }))
        result = {
            "ts": self.current_4h_open_ms + FOUR_HOUR_MS,
            "open": rows[0]["open"],
            "high": max(row["high"] for row in rows),
            "low": min(row["low"] for row in rows),
            "close": rows[-1]["close"],
            "vol": sum(row["vol"] for row in rows),
            "component_15m_count": 16,
            "source_15m_bar_manifest_ids": source_15m_manifest_ids,
            "source_15m_bar_count": 16,
            "source_minute_event_count": 240,
            "source_minute_event_manifest_sha256": source_manifest,
        }
        self.current_4h_open_ms = None
        self.bars_15m = []
        self.completed_4h_count += 1
        return result

    def observe_record(self, record: dict) -> dict:
        minute = _minute_row_from_record(record, self.asset)
        ts = minute["ts"]
        if self.last_minute_open_ms is not None and ts <= self.last_minute_open_ms:
            raise CandleAggregationError("duplicate or out-of-order 1m candle")
        gap = (
            self.last_minute_open_ms is not None
            and ts - self.last_minute_open_ms != MINUTE_MS
        )
        if gap:
            self.gap_count += 1
            self._reset_partial_bars()
        self.last_minute_open_ms = ts

        if self.current_15m_open_ms is None:
            if ts % FIFTEEN_MIN_MS != 0:
                self.discarded_minutes_until_boundary += 1
                return {
                    "asset": self.asset, "minute_ts": ts, "gap_detected": gap,
                    "discarded_until_15m_boundary": True,
                    "completed_15m_bar": None, "completed_4h_bar": None,
                }
            self.current_15m_open_ms = ts
            self.minute_rows = []

        expected_minute = self.current_15m_open_ms + len(self.minute_rows) * MINUTE_MS
        if ts != expected_minute:
            self._reset_partial_bars()
            if ts % FIFTEEN_MIN_MS == 0:
                self.current_15m_open_ms = ts
                self.minute_rows = []
            else:
                self.discarded_minutes_until_boundary += 1
                return {
                    "asset": self.asset, "minute_ts": ts, "gap_detected": True,
                    "discarded_until_15m_boundary": True,
                    "completed_15m_bar": None, "completed_4h_bar": None,
                }

        self.minute_rows.append(minute)
        completed_15m = None
        completed_4h = None
        if len(self.minute_rows) == 15:
            completed_15m = complete_15m_bar(
                self.minute_rows, self.current_15m_open_ms
            )
            minute_event_ids = [row["source_event_id"] for row in self.minute_rows]
            minute_event_hashes = [row["source_event_hash"] for row in self.minute_rows]
            completed_15m["source_minute_event_ids"] = minute_event_ids
            completed_15m["source_minute_event_hashes"] = minute_event_hashes
            completed_15m["source_minute_event_count"] = 15
            completed_15m["source_minute_event_manifest_sha256"] = _sha256(
                canonical_bytes({
                    "schema": "PHASE3_15M_SOURCE_MANIFEST_V1",
                    "bar_open_ts_ms": self.current_15m_open_ms,
                    "source_event_ids": minute_event_ids,
                    "source_event_hashes": minute_event_hashes,
                })
            )
            self.completed_15m_count += 1
            completed_4h = self._append_15m_to_4h(completed_15m)
            self.current_15m_open_ms = None
            self.minute_rows = []

        return {
            "asset": self.asset,
            "minute_ts": ts,
            "gap_detected": gap,
            "discarded_until_15m_boundary": False,
            "completed_15m_bar": completed_15m,
            "completed_4h_bar": completed_4h,
        }

    def checkpoint(self) -> dict:
        return {
            "schema_version": SCHEMA_VERSION,
            "asset": self.asset,
            "last_minute_open_ms": self.last_minute_open_ms,
            "current_15m_open_ms": self.current_15m_open_ms,
            "minute_rows": list(self.minute_rows),
            "current_4h_open_ms": self.current_4h_open_ms,
            "bars_15m": list(self.bars_15m),
            "gap_count": self.gap_count,
            "discarded_minutes_until_boundary": self.discarded_minutes_until_boundary,
            "completed_15m_count": self.completed_15m_count,
            "completed_4h_count": self.completed_4h_count,
        }

    @classmethod
    def restore(cls, payload: dict) -> "Phase3CandleAggregator":
        if not isinstance(payload, dict) or payload.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("unsupported candle aggregator checkpoint")
        obj = cls(payload.get("asset"))
        last = payload.get("last_minute_open_ms")
        obj.last_minute_open_ms = None if last is None else int(last)
        open_15m = payload.get("current_15m_open_ms")
        obj.current_15m_open_ms = None if open_15m is None else int(open_15m)
        rows = payload.get("minute_rows")
        if not isinstance(rows, list) or len(rows) > 14:
            raise ValueError("invalid partial 15m minute buffer")
        obj.minute_rows = list(rows)
        if (obj.current_15m_open_ms is None) != (len(obj.minute_rows) == 0):
            raise ValueError("partial 15m open/buffer state mismatch")
        if obj.minute_rows:
            expected = [obj.current_15m_open_ms + i * MINUTE_MS for i in range(len(obj.minute_rows))]
            if [int(row["ts"]) for row in obj.minute_rows] != expected:
                raise ValueError("partial 15m minute buffer is not consecutive")
            if any(
                not str(row.get("source_event_id", "")).startswith("okx-candle1m-")
                or len(str(row.get("source_event_id", "")).removeprefix("okx-candle1m-")) != 64
                or len(row.get("source_event_hash", "")) != 64
                for row in obj.minute_rows
            ):
                raise ValueError("partial 15M checkpoint has invalid minute source provenance")
            if obj.last_minute_open_ms != expected[-1]:
                raise ValueError("partial 15m buffer does not end at last minute")
        open_4h = payload.get("current_4h_open_ms")
        obj.current_4h_open_ms = None if open_4h is None else int(open_4h)
        bars = payload.get("bars_15m")
        if not isinstance(bars, list) or len(bars) > 15:
            raise ValueError("invalid partial 4H 15m buffer")
        obj.bars_15m = list(bars)
        if (obj.current_4h_open_ms is None) != (len(obj.bars_15m) == 0):
            raise ValueError("partial 4H open/buffer state mismatch")
        if obj.bars_15m:
            expected = [obj.current_4h_open_ms + i * FIFTEEN_MIN_MS for i in range(len(obj.bars_15m))]
            if [int(row["ts"]) for row in obj.bars_15m] != expected:
                raise ValueError("partial 4H 15m buffer is not consecutive")
            for row in obj.bars_15m:
                if (row.get("component_minute_count") != 15
                        or len(row.get("source_minute_event_ids", [])) != 15
                        or len(row.get("source_minute_event_hashes", [])) != 15
                        or len(row.get("source_minute_event_manifest_sha256", "")) != 64):
                    raise ValueError("partial 4H checkpoint has invalid 15M source provenance")
        for name in ("gap_count", "discarded_minutes_until_boundary",
                     "completed_15m_count", "completed_4h_count"):
            value = int(payload.get(name, 0))
            if value < 0:
                raise ValueError(f"{name} cannot be negative")
            setattr(obj, name, value)
        return obj
