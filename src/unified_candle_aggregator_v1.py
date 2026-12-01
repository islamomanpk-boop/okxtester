"""Shared direct 1M -> 15M/4H/1D aggregation for five-phase observation.

Consumes only validated confirmed market-candle ledger records. Emits complete
epoch-aligned bars with explicit open/availability timestamps and source hashes.
It does not classify regimes or create orders, fills, PnL, or trading signals.
"""
from __future__ import annotations

import hashlib
import math
from typing import Any

from src.phase3_candle_aggregator_v1 import (
    ASSETS,
    CandleAggregationError,
    MINUTE_MS,
    _minute_row_from_record,
)
from src.paper_evidence_ledger_v1 import canonical_bytes

TIMEFRAMES = {
    "15m": (15 * MINUTE_MS, 15),
    "4h": (240 * MINUTE_MS, 240),
    "1d": (1440 * MINUTE_MS, 1440),
}
SCHEMA_VERSION = "UNIFIED_CANDLE_AGGREGATOR_V1"


def _sha256(value: bytes | str) -> str:
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


class UnifiedCandleAggregator:
    """Per-asset direct timeframe aggregator with fail-closed gap handling."""

    def __init__(self, asset: str):
        if asset not in ASSETS:
            raise ValueError("asset is outside the frozen five-asset universe")
        self.asset = asset
        self.instrument = f"{asset}-USDT-SWAP"
        self.last_minute_open_ms: int | None = None
        self.gap_count = 0
        self.discarded_minutes = {name: 0 for name in TIMEFRAMES}
        self.completed_counts = {name: 0 for name in TIMEFRAMES}
        self._buckets: dict[str, dict | None] = {
            name: None for name in TIMEFRAMES
        }

    def _reset_buckets(self) -> None:
        for name in TIMEFRAMES:
            self._buckets[name] = None

    def _append(self, timeframe: str, minute: dict) -> dict | None:
        width_ms, expected_count = TIMEFRAMES[timeframe]
        ts = minute["ts"]
        bucket_open = (ts // width_ms) * width_ms
        bucket = self._buckets[timeframe]

        if bucket is None:
            if ts != bucket_open:
                self.discarded_minutes[timeframe] += 1
                return None
            bucket = {
                "bar_open_ts_ms": bucket_open,
                "rows": [],
            }
            self._buckets[timeframe] = bucket

        rows = bucket["rows"]
        expected_ts = bucket["bar_open_ts_ms"] + len(rows) * MINUTE_MS
        if ts != expected_ts:
            self._buckets[timeframe] = None
            if ts != bucket_open:
                self.discarded_minutes[timeframe] += 1
                return None
            bucket = {"bar_open_ts_ms": bucket_open, "rows": []}
            self._buckets[timeframe] = bucket
            rows = bucket["rows"]

        rows.append(minute)
        if len(rows) < expected_count:
            return None
        if len(rows) != expected_count:
            raise CandleAggregationError(
                f"{timeframe} constituent count exceeded its contract"
            )

        open_ts = bucket["bar_open_ts_ms"]
        source_ids = [row["source_event_id"] for row in rows]
        source_hashes = [row["source_event_hash"] for row in rows]
        source_types = [row["source_type"] for row in rows]
        source_identities = [row["source_identity"] for row in rows]
        manifest_schema = f"UNIFIED_{timeframe.upper()}_SOURCE_MANIFEST_V1"
        manifest = _sha256(canonical_bytes({
            "schema": manifest_schema,
            "asset": self.asset,
            "bar_open_ts_ms": open_ts,
            "source_event_ids": source_ids,
            "source_event_hashes": source_hashes,
            "source_types": source_types,
            "source_identities": source_identities,
            "source_minute_event_count": expected_count,
        }))
        bar = {
            "schema_version": SCHEMA_VERSION,
            "asset": self.asset,
            "instrument": self.instrument,
            "timeframe": timeframe,
            "bar_open_ts_ms": open_ts,
            "available_ts_ms": open_ts + width_ms,
            "open": rows[0]["open"],
            "high": max(row["high"] for row in rows),
            "low": min(row["low"] for row in rows),
            "close": rows[-1]["close"],
            "vol": sum(row["vol"] for row in rows),
            "vol_ccy": sum(row["vol_ccy"] for row in rows),
            "vol_ccy_quote": sum(row["vol_ccy_quote"] for row in rows),
            "volume_semantics": {
                "vol": "OKX contract volume",
                "vol_ccy": "OKX base-currency volume",
                "vol_ccy_quote": "OKX quote-currency volume",
            },
            "component_minute_count": expected_count,
            "source_minute_event_ids": source_ids,
            "source_minute_event_hashes": source_hashes,
            "source_minute_source_types": source_types,
            "source_minute_source_identities": source_identities,
            "source_manifest_sha256": manifest,
            "complete": True,
            "gap_detected": False,
        }
        self.completed_counts[timeframe] += 1
        self._buckets[timeframe] = None
        return bar

    def observe_minute(self, normalized_minute: dict) -> dict:
        """Consume a validated, source-neutral confirmed 1M candle.

        Source adapters verify immutable input before calling this interface.
        The aggregator independently validates normalized values/provenance.
        """
        if not isinstance(normalized_minute, dict):
            raise CandleAggregationError("normalized minute must be an object")
        required = {
            "asset", "instrument", "ts", "open", "high", "low", "close",
            "vol", "vol_ccy", "vol_ccy_quote", "confirmed", "source_type",
            "source_event_id", "source_event_hash", "source_identity",
        }
        if not required.issubset(normalized_minute):
            raise CandleAggregationError("normalized minute is missing required fields")
        if (normalized_minute["asset"] != self.asset
                or normalized_minute["instrument"] != self.instrument):
            raise CandleAggregationError("normalized minute asset/instrument mismatch")
        if normalized_minute["confirmed"] is not True:
            raise CandleAggregationError("only confirmed minutes may be aggregated")
        source_type = normalized_minute["source_type"]
        allowed_sources = {
            "OKX_BUSINESS_WS", "OKX_VPS_CONFIRMED_CSV",
            "OKX_REST_HISTORY_CANDLES",
        }
        if source_type not in allowed_sources:
            raise CandleAggregationError("normalized minute source type is not allowed")
        ts = normalized_minute["ts"]
        if (isinstance(ts, bool) or not isinstance(ts, int)
                or ts <= 0 or ts % MINUTE_MS):
            raise CandleAggregationError("normalized minute timestamp is invalid")
        for field in ("source_event_id", "source_event_hash", "source_identity"):
            value = normalized_minute[field]
            if not isinstance(value, str) or not value:
                raise CandleAggregationError(f"normalized minute {field} is required")
        for field in ("source_event_hash", "source_identity"):
            value = normalized_minute[field]
            if len(value) != 64 or any(ch not in "0123456789abcdef" for ch in value):
                raise CandleAggregationError(f"normalized minute {field} must be SHA-256")
        minute = {"ts": ts}
        for field in ("open", "high", "low", "close", "vol", "vol_ccy", "vol_ccy_quote"):
            value = normalized_minute[field]
            if isinstance(value, bool):
                raise CandleAggregationError(f"normalized minute {field} is invalid")
            try:
                number = float(value)
            except (TypeError, ValueError, OverflowError) as exc:
                raise CandleAggregationError(f"normalized minute {field} is invalid") from exc
            if not math.isfinite(number):
                raise CandleAggregationError(f"normalized minute {field} must be finite")
            if field in ("open", "high", "low", "close") and number <= 0:
                raise CandleAggregationError(f"normalized minute {field} must be positive")
            if field in ("vol", "vol_ccy", "vol_ccy_quote") and number < 0:
                raise CandleAggregationError(f"normalized minute {field} cannot be negative")
            minute[field] = number
        if (minute["high"] < max(minute["open"], minute["close"], minute["low"])
                or minute["low"] > min(minute["open"], minute["close"], minute["high"])):
            raise CandleAggregationError("normalized minute OHLC geometry is invalid")
        minute.update({
            "source_type": source_type,
            "source_event_id": normalized_minute["source_event_id"],
            "source_event_hash": normalized_minute["source_event_hash"],
            "source_identity": normalized_minute["source_identity"],
        })
        if self.last_minute_open_ms is not None and ts <= self.last_minute_open_ms:
            raise CandleAggregationError("duplicate or out-of-order 1m candle")
        gap = (
            self.last_minute_open_ms is not None
            and ts - self.last_minute_open_ms != MINUTE_MS
        )
        if gap:
            self.gap_count += 1
            self._reset_buckets()
        self.last_minute_open_ms = ts
        completed = {name: self._append(name, minute) for name in TIMEFRAMES}
        return {
            "asset": self.asset,
            "minute_open_ts_ms": ts,
            "gap_detected": gap,
            "completed_bars": completed,
        }

    def observe_record(self, record: dict) -> dict:
        """Validate a prospective WebSocket ledger record, then normalize it."""
        minute = _minute_row_from_record(record, self.asset)
        raw_row = record["payload"]["candle_row"]
        try:
            vol_ccy = float(raw_row[6])
            vol_ccy_quote = float(raw_row[7])
        except (TypeError, ValueError, IndexError) as exc:
            raise CandleAggregationError("OKX volume-unit fields are invalid") from exc
        return self.observe_minute({
            "asset": self.asset,
            "instrument": self.instrument,
            "ts": minute["ts"],
            "open": minute["open"],
            "high": minute["high"],
            "low": minute["low"],
            "close": minute["close"],
            "vol": minute["vol"],
            "vol_ccy": vol_ccy,
            "vol_ccy_quote": vol_ccy_quote,
            "confirmed": True,
            "source_type": "OKX_BUSINESS_WS",
            "source_event_id": minute["source_event_id"],
            "source_event_hash": minute["source_event_hash"],
            "source_identity": record["event_hash"],
        })

    def checkpoint(self) -> dict:
        payload = {
            "schema_version": SCHEMA_VERSION,
            "asset": self.asset,
            "last_minute_open_ms": self.last_minute_open_ms,
            "gap_count": self.gap_count,
            "discarded_minutes": dict(self.discarded_minutes),
            "completed_counts": dict(self.completed_counts),
            "buckets": {
                name: None if bucket is None else {
                    "bar_open_ts_ms": bucket["bar_open_ts_ms"],
                    "rows": [dict(row) for row in bucket["rows"]],
                }
                for name, bucket in self._buckets.items()
            },
        }
        payload["checkpoint_sha256"] = _sha256(canonical_bytes(payload))
        return payload

    @classmethod
    def restore(cls, payload: dict) -> "UnifiedCandleAggregator":
        if not isinstance(payload, dict) or payload.get("schema_version") != SCHEMA_VERSION:
            raise CandleAggregationError("unsupported unified aggregator checkpoint")
        supplied_hash = payload.get("checkpoint_sha256")
        unhashed = dict(payload)
        unhashed.pop("checkpoint_sha256", None)
        if (not isinstance(supplied_hash, str) or len(supplied_hash) != 64
                or supplied_hash != _sha256(canonical_bytes(unhashed))):
            raise CandleAggregationError("checkpoint integrity hash mismatch")
        state = cls(payload.get("asset", ""))
        last = payload.get("last_minute_open_ms")
        if last is not None and (
            isinstance(last, bool) or not isinstance(last, int)
            or last <= 0 or last % MINUTE_MS
        ):
            raise CandleAggregationError("checkpoint last-minute timestamp is invalid")
        state.last_minute_open_ms = last
        for field in ("gap_count",):
            value = payload.get(field)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise CandleAggregationError(f"checkpoint {field} is invalid")
            setattr(state, field, value)
        for field in ("discarded_minutes", "completed_counts"):
            values = payload.get(field)
            if not isinstance(values, dict) or set(values) != set(TIMEFRAMES):
                raise CandleAggregationError(f"checkpoint {field} is invalid")
            for name, value in values.items():
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    raise CandleAggregationError(f"checkpoint {field}.{name} is invalid")
            setattr(state, field, dict(values))
        buckets = payload.get("buckets")
        if not isinstance(buckets, dict) or set(buckets) != set(TIMEFRAMES):
            raise CandleAggregationError("checkpoint buckets are invalid")
        for name, bucket in buckets.items():
            if bucket is None:
                state._buckets[name] = None
                continue
            width_ms, expected_count = TIMEFRAMES[name]
            if not isinstance(bucket, dict):
                raise CandleAggregationError(f"checkpoint {name} bucket is invalid")
            open_ts = bucket.get("bar_open_ts_ms")
            rows = bucket.get("rows")
            if (isinstance(open_ts, bool) or not isinstance(open_ts, int)
                    or open_ts <= 0 or open_ts % width_ms
                    or not isinstance(rows, list) or not 0 < len(rows) < expected_count):
                raise CandleAggregationError(f"checkpoint {name} partial bucket is invalid")
            if state.last_minute_open_ms is None:
                raise CandleAggregationError("partial bucket requires a last-minute timestamp")
            expected_last = open_ts + (len(rows) - 1) * MINUTE_MS
            if expected_last != state.last_minute_open_ms:
                raise CandleAggregationError(f"checkpoint {name} rows do not end at last minute")
            state._buckets[name] = {
                "bar_open_ts_ms": open_ts,
                "rows": [dict(row) for row in rows],
            }
        return state
