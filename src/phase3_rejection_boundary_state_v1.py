"""Prospective, checkpointable 15m rejection-boundary identity state machine.

This module emits boundary-rejection observations only. It does not create
G0-05 candidate rows, orders, fills, trades, or performance records.
"""
from __future__ import annotations

import copy
import math
from typing import Any

FIFTEEN_MIN_MS = 900_000
SCHEMA_VERSION = "PHASE3_REJECTION_BOUNDARY_STATE_V1"


def _integer(value: Any, field: str) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{field} must be an integer")
    try:
        result = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{field} must be an integer") from exc
    if result != value:
        raise ValueError(f"{field} must be an exact integer")
    return result


def _finite(value: Any, field: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{field} must be numeric") from exc
    if not math.isfinite(result):
        raise ValueError(f"{field} must be finite")
    return result


def rejection_physical_identity(row: dict) -> str:
    required = ("asset", "direction", "snapshot_index", "segment_id", "test_rank", "test_start_ts_ms")
    if any(key not in row or row[key] is None for key in required):
        raise ValueError("rejection physical identity is incomplete")
    return "|".join((
        str(row["asset"]), str(row["direction"]).upper(),
        str(int(row["snapshot_index"])), str(int(row["segment_id"])),
        str(int(row["test_rank"])), str(int(row["test_start_ts_ms"])),
    ))


class RejectionBoundarySnapshotState:
    """Incremental equivalent of the accepted historical process_snapshot state machine."""

    def __init__(
        self,
        asset: str,
        definition: str,
        snapshot_index: int,
        snapshot_available_at_ts_ms: int,
        snapshot_next_available_at_ts_ms: int,
        upper: float,
        lower: float,
        first_bar_suppressed: bool,
    ):
        if not isinstance(asset, str) or not asset.strip():
            raise ValueError("asset must be non-empty")
        if definition not in ("broad", "strict"):
            raise ValueError("definition must be broad or strict")
        self.asset = asset.strip().upper()
        self.definition = definition
        self.snapshot_index = _integer(snapshot_index, "snapshot_index")
        if self.snapshot_index < 0:
            raise ValueError("snapshot_index must be non-negative")
        self.available = _integer(snapshot_available_at_ts_ms, "snapshot_available_at_ts_ms")
        self.next_available = _integer(snapshot_next_available_at_ts_ms, "snapshot_next_available_at_ts_ms")
        if self.available <= 0 or self.next_available <= self.available:
            raise ValueError("snapshot validity interval must be positive")
        self.upper = _finite(upper, "upper")
        self.lower = _finite(lower, "lower")
        if self.lower <= 0 or self.upper <= self.lower:
            raise ValueError("snapshot boundaries are invalid")
        self.width = self.upper - self.lower
        if not isinstance(first_bar_suppressed, bool):
            raise ValueError("first_bar_suppressed must be boolean")
        self.first_bar_suppressed = first_bar_suppressed
        self.active = {"upper": None, "lower": None}
        self.rank = {"upper": 0, "lower": 0}
        self.segment_id = 1
        self.last_ts: int | None = None
        self.processed_bars = 0
        self.gap_count = 0
        self.closed_tests: list[dict] = []
        self.finalized = False

    def _close(self, direction: str, end_ts: int, reason: str) -> None:
        current = self.active[direction]
        if current is None:
            return
        current["test_end_ts_ms"] = int(end_ts)
        current["closure_reason"] = reason
        self.closed_tests.append(copy.deepcopy(current))
        self.active[direction] = None

    def observe_bar(self, bar: dict) -> list[dict]:
        if self.finalized:
            raise ValueError("cannot observe bars after snapshot finalization")
        if not isinstance(bar, dict):
            raise ValueError("bar must be an object")
        ts = _integer(bar.get("ts"), "bar.ts")
        if ts % FIFTEEN_MIN_MS:
            raise ValueError("15m timestamp is not epoch-grid aligned")
        if ts < self.available or ts >= self.next_available:
            raise ValueError("bar open is outside the frozen snapshot validity interval")
        if self.processed_bars == 0 and self.first_bar_suppressed and ts < self.available + FIFTEEN_MIN_MS:
            raise ValueError("first snapshot 15m candle must be suppressed before processing")
        values = {key: _finite(bar.get(key), f"bar.{key}") for key in ("open", "high", "low", "close")}
        o, high, low, close = values["open"], values["high"], values["low"], values["close"]
        if min(o, high, low, close) <= 0 or high < max(o, low, close) or low > min(o, high, close):
            raise ValueError("invalid 15m OHLC")
        if self.last_ts is not None and ts <= self.last_ts:
            raise ValueError("15m bars must be strictly increasing")
        if self.last_ts is not None and ts - self.last_ts != FIFTEEN_MIN_MS:
            self.gap_count += 1
            for direction in ("upper", "lower"):
                self._close(direction, self.last_ts, "15m_gap")
                self.rank[direction] = 0
            self.segment_id += 1

        emitted = []
        for direction in ("upper", "lower"):
            if direction == "upper":
                touched = high >= self.upper - 0.10 * self.width
                rejection = touched and close < self.upper - 0.10 * self.width and close > self.lower
                separated = (not touched) and close <= self.upper - 0.20 * self.width
            else:
                touched = low <= self.lower + 0.10 * self.width
                rejection = touched and close > self.lower + 0.10 * self.width and close < self.upper
                separated = (not touched) and close >= self.lower + 0.20 * self.width

            current = self.active[direction]
            if current is None:
                if touched:
                    self.rank[direction] += 1
                    current = {
                        "asset": self.asset,
                        "definition": self.definition,
                        "direction": direction,
                        "snapshot_index": self.snapshot_index,
                        "snapshot_available_at_ts_ms": self.available,
                        "snapshot_next_available_at_ts_ms": self.next_available,
                        "segment_id": self.segment_id,
                        "test_rank": self.rank[direction],
                        "test_start_ts_ms": ts,
                        "test_end_ts_ms": ts,
                        "test_start_open": o,
                        "test_start_high": high,
                        "test_start_low": low,
                        "test_start_close": close,
                        "first_strong_rejection_ts_ms": None,
                        "rejection_open": None,
                        "rejection_high": None,
                        "rejection_low": None,
                        "rejection_close": None,
                        "closure_reason": "snapshot_end",
                    }
                    self.active[direction] = current
                    if rejection:
                        current.update({
                            "first_strong_rejection_ts_ms": ts,
                            "rejection_open": o,
                            "rejection_high": high,
                            "rejection_low": low,
                            "rejection_close": close,
                        })
                        emitted.append(copy.deepcopy(current))
            else:
                current["test_end_ts_ms"] = ts
                if current["first_strong_rejection_ts_ms"] is None and rejection:
                    current.update({
                        "first_strong_rejection_ts_ms": ts,
                        "rejection_open": o,
                        "rejection_high": high,
                        "rejection_low": low,
                        "rejection_close": close,
                    })
                    emitted.append(copy.deepcopy(current))
                if separated:
                    self._close(direction, ts, "separated")
        self.last_ts = ts
        self.processed_bars += 1
        return emitted

    def finalize(self) -> list[dict]:
        if self.finalized:
            return []
        if self.last_ts is not None:
            for direction in ("upper", "lower"):
                self._close(direction, self.last_ts, "snapshot_end")
        self.finalized = True
        return copy.deepcopy(self.closed_tests)

    def to_dict(self) -> dict:
        return {
            "schema_version": SCHEMA_VERSION,
            "asset": self.asset,
            "definition": self.definition,
            "snapshot_index": self.snapshot_index,
            "snapshot_available_at_ts_ms": self.available,
            "snapshot_next_available_at_ts_ms": self.next_available,
            "upper": self.upper,
            "lower": self.lower,
            "first_bar_suppressed": self.first_bar_suppressed,
            "active": copy.deepcopy(self.active),
            "rank": dict(self.rank),
            "segment_id": self.segment_id,
            "last_ts": self.last_ts,
            "processed_bars": self.processed_bars,
            "gap_count": self.gap_count,
            "closed_tests": copy.deepcopy(self.closed_tests),
            "finalized": self.finalized,
        }

    @classmethod
    def from_dict(cls, payload: dict) -> "RejectionBoundarySnapshotState":
        if not isinstance(payload, dict) or payload.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("unsupported rejection boundary state schema")
        state = cls(
            payload.get("asset", ""),
            payload.get("definition", ""),
            payload.get("snapshot_index"),
            payload.get("snapshot_available_at_ts_ms"),
            payload.get("snapshot_next_available_at_ts_ms"),
            payload.get("upper"),
            payload.get("lower"),
            payload.get("first_bar_suppressed"),
        )
        active = payload.get("active")
        rank = payload.get("rank")
        closed = payload.get("closed_tests")
        if not isinstance(active, dict) or set(active) != {"upper", "lower"}:
            raise ValueError("invalid active boundary state")
        if not isinstance(rank, dict) or set(rank) != {"upper", "lower"}:
            raise ValueError("invalid boundary rank state")
        if not isinstance(closed, list):
            raise ValueError("closed_tests must be a list")
        state.active = copy.deepcopy(active)
        state.rank = {key: _integer(rank[key], f"rank.{key}") for key in ("upper", "lower")}
        if any(value < 0 for value in state.rank.values()):
            raise ValueError("boundary ranks must be non-negative")
        state.segment_id = _integer(payload.get("segment_id"), "segment_id")
        state.last_ts = None if payload.get("last_ts") is None else _integer(payload["last_ts"], "last_ts")
        state.processed_bars = _integer(payload.get("processed_bars"), "processed_bars")
        state.gap_count = _integer(payload.get("gap_count"), "gap_count")
        state.closed_tests = copy.deepcopy(closed)
        state.finalized = payload.get("finalized")
        if state.segment_id < 1 or state.processed_bars < 0 or state.gap_count < 0:
            raise ValueError("invalid boundary checkpoint counters")
        if not isinstance(state.finalized, bool):
            raise ValueError("finalized must be boolean")
        if state.processed_bars == 0 and state.last_ts is not None:
            raise ValueError("empty checkpoint cannot have last_ts")
        if state.processed_bars > 0 and state.last_ts is None:
            raise ValueError("non-empty checkpoint must have last_ts")
        for direction in ("upper", "lower"):
            current = state.active[direction]
            if current is not None:
                if not isinstance(current, dict) or current.get("direction") != direction:
                    raise ValueError("invalid active boundary test")
                if current.get("first_strong_rejection_ts_ms") is not None:
                    _integer(current["first_strong_rejection_ts_ms"], "first_strong_rejection_ts_ms")
        if state.finalized and any(state.active.values()):
            raise ValueError("finalized checkpoint cannot contain active tests")
        return state
