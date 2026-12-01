"""Prospective Phase 3 breakout/failure observation state machines.

Pure, deterministic, checkpointable logic. This module emits observations only:
it never creates G0-05 candidates, orders, fills, trades, or PnL.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
from typing import Any

MINUTE_MS = 60_000
FIFTEEN_MIN_MS = 15 * MINUTE_MS
FOUR_HOUR_MS = 4 * 60 * 60_000
FAILURE_HORIZON_MS = 12 * 60 * MINUTE_MS
SCHEMA_VERSION = "PHASE3_BREAKOUT_FAILURE_OBSERVER_V2"


def _integer(value: Any, field: str) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{field} must be an exact integer")
    try:
        result = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{field} must be an exact integer") from exc
    if result != value:
        raise ValueError(f"{field} must be an exact integer")
    return result


def _finite(value: Any, field: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{field} must be finite numeric")
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{field} must be finite numeric") from exc
    if not math.isfinite(result):
        raise ValueError(f"{field} must be finite numeric")
    return result


def _canonical_id(payload: dict) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def complete_15m_bar(minute_rows: list[dict], bar_open_ms: int) -> dict:
    """Aggregate exactly 15 consecutive 1m opens; incomplete bars are rejected."""
    start = _integer(bar_open_ms, "bar_open_ms")
    if start % FIFTEEN_MIN_MS:
        raise ValueError("15m bar open must be epoch-grid aligned")
    expected = [start + i * MINUTE_MS for i in range(15)]
    if not isinstance(minute_rows, list) or len(minute_rows) != 15:
        raise ValueError("15m bar requires exactly 15 consecutive component minutes")
    timestamps = [_integer(row.get("ts"), "minute.ts") for row in minute_rows]
    if timestamps != expected:
        raise ValueError("15m bar requires exactly 15 consecutive minute opens")
    parsed = []
    for row in minute_rows:
        values = {k: _finite(row.get(k), f"minute.{k}") for k in ("open", "high", "low", "close", "vol")}
        o, h, l, c, v = (values[k] for k in ("open", "high", "low", "close", "vol"))
        if min(o, h, l, c) <= 0 or v < 0 or h < max(o, l, c) or l > min(o, h, c):
            raise ValueError("invalid minute OHLCV geometry")
        parsed.append(values)
    return {
        "ts": start,
        "open": parsed[0]["open"],
        "high": max(x["high"] for x in parsed),
        "low": min(x["low"] for x in parsed),
        "close": parsed[-1]["close"],
        "vol": sum(x["vol"] for x in parsed),
        "available_at_ts_ms": start + FIFTEEN_MIN_MS,
        "component_minute_count": 15,
    }


class BreakoutContinuationObserver:
    """Detect raw crossings only across consecutive bars sharing one frozen context."""

    def __init__(self, asset: str):
        if not isinstance(asset, str) or not asset.strip():
            raise ValueError("asset must be non-empty")
        self.asset = asset.strip().upper()
        self.previous_bar: dict | None = None
        self.previous_context: dict | None = None
        self.last_bar_open_ms: int | None = None
        self.gap_count = 0
        self.events: list[dict] = []

    @staticmethod
    def _context(context: dict, signal_available_at_ts_ms: int) -> dict:
        if not isinstance(context, dict):
            raise ValueError("context must be an object")
        snapshot = _integer(context.get("snapshot_ms"), "context.snapshot_ms")
        next_snapshot = _integer(
            context.get("snapshot_next_available_ts_ms"),
            "context.snapshot_next_available_ts_ms",
        )
        signal_available = _integer(signal_available_at_ts_ms, "signal_available_at_ts_ms")
        if (snapshot <= 0 or snapshot % FOUR_HOUR_MS
                or next_snapshot != snapshot + FOUR_HOUR_MS
                or not snapshot <= signal_available < next_snapshot):
            raise ValueError("context snapshot is invalid or outside its half-open validity interval")
        upper = _finite(context.get("upper"), "context.upper")
        lower = _finite(context.get("lower"), "context.lower")
        width = _finite(context.get("channel_width_pct"), "context.channel_width_pct")
        efficiency = _finite(context.get("efficiency"), "context.efficiency")
        overlap = _finite(context.get("overlap"), "context.overlap")
        p25 = context.get("threshold_p25")
        p40 = context.get("threshold_p40")
        p25 = None if p25 is None else _finite(p25, "context.threshold_p25")
        p40 = None if p40 is None else _finite(p40, "context.threshold_p40")
        if lower <= 0 or upper <= lower or width <= 0:
            raise ValueError("invalid frozen range geometry")
        if (p25 is None) != (p40 is None):
            raise ValueError("both causal threshold quantiles must be present")
        if p25 is not None and (p25 < 0 or p40 < p25):
            raise ValueError("invalid causal threshold ordering")
        policy = context.get("threshold_policy_id")
        population = context.get("threshold_population_id")
        prior_count = _integer(context.get("threshold_prior_observation_count"), "context.threshold_prior_observation_count")
        manifest_id = context.get("source_sha256_manifest_id")
        source_paths = context.get("source_file_paths")
        if policy != "EXPANDING_PRIOR" or population != "UNIQUE_4H_FEATURE_ROWS":
            raise ValueError("unsupported causal threshold policy or population")
        calibration_start_raw = context.get("threshold_calibration_start_ts_ms")
        calibration_end_raw = context.get("threshold_calibration_end_ts_ms")
        if prior_count < 0:
            raise ValueError("causal threshold prior observation count cannot be negative")
        if prior_count < 180:
            if p25 is not None or p40 is not None or calibration_start_raw is not None or calibration_end_raw is not None:
                raise ValueError("pre-warmup context cannot carry threshold values or calibration bounds")
            calibration_start = None
            calibration_end = None
        else:
            if p25 is None or p40 is None:
                raise ValueError("mature causal context requires both threshold quantiles")
            calibration_start = _integer(calibration_start_raw, "context.threshold_calibration_start_ts_ms")
            calibration_end = _integer(calibration_end_raw, "context.threshold_calibration_end_ts_ms")
            if (calibration_start <= 0 or calibration_start % FOUR_HOUR_MS
                    or calibration_end % FOUR_HOUR_MS or calibration_end < calibration_start
                    or calibration_end >= snapshot):
                raise ValueError("causal threshold calibration must be strictly prior to snapshot")
        if not isinstance(manifest_id, str) or len(manifest_id) != 64 or any(ch not in "0123456789abcdef" for ch in manifest_id):
            raise ValueError("source SHA-256 manifest identity is invalid")
        if not isinstance(source_paths, list) or not source_paths or any(not isinstance(x, str) or not x.strip() for x in source_paths):
            raise ValueError("source file provenance paths are required")
        if not 0 <= efficiency <= 1 or not 0 <= overlap <= 1:
            raise ValueError("efficiency and overlap must be within [0, 1]")
        return {
            "snapshot_ms": snapshot, "snapshot_next_available_ts_ms": next_snapshot,
            "upper": upper, "lower": lower,
            "channel_width_pct": width, "efficiency": efficiency,
            "overlap": overlap, "threshold_p25": p25, "threshold_p40": p40,
            "threshold_policy_id": policy, "threshold_population_id": population,
            "threshold_prior_observation_count": prior_count,
            "threshold_calibration_start_ts_ms": calibration_start,
            "threshold_calibration_end_ts_ms": calibration_end,
            "source_sha256_manifest_id": manifest_id,
            "source_file_paths": list(source_paths),
        }

    @staticmethod
    def _bar(bar: dict) -> dict:
        if not isinstance(bar, dict):
            raise ValueError("bar must be an object")
        ts = _integer(bar.get("ts"), "bar.ts")
        if ts % FIFTEEN_MIN_MS:
            raise ValueError("15m bar open is not epoch-grid aligned")
        component_count = _integer(bar.get("component_minute_count"), "bar.component_minute_count")
        available = _integer(bar.get("available_at_ts_ms"), "bar.available_at_ts_ms")
        if component_count != 15 or available != ts + FIFTEEN_MIN_MS:
            raise ValueError("15m bar must carry exact 15-minute component and close-availability metadata")
        values = {k: _finite(bar.get(k), f"bar.{k}") for k in ("open", "high", "low", "close")}
        o, h, l, c = (values[k] for k in ("open", "high", "low", "close"))
        if min(o, h, l, c) <= 0 or h < max(o, l, c) or l > min(o, h, c):
            raise ValueError("invalid 15m OHLC geometry")
        return {"ts": ts, **values, "available_at_ts_ms": ts + FIFTEEN_MIN_MS}

    def observe_minutes(self, minute_rows: list[dict], bar_open_ms: int, context: dict) -> list[dict]:
        """Build the exact completed 15m bar from its 15 source minutes before observing."""
        return self.observe(complete_15m_bar(minute_rows, bar_open_ms), context)

    def observe(self, bar: dict, context: dict) -> list[dict]:
        """Observe a completed bar carrying the exact-minute aggregation metadata."""
        current = self._bar(bar)
        ctx = self._context(context, current["available_at_ts_ms"])
        ts = current["ts"]
        if self.last_bar_open_ms is not None and ts <= self.last_bar_open_ms:
            raise ValueError("duplicate or out-of-order 15m bar")
        gap = self.last_bar_open_ms is not None and ts - self.last_bar_open_ms != FIFTEEN_MIN_MS
        if gap:
            self.gap_count += 1
            self.previous_bar = None
            self.previous_context = None

        emitted = []
        previous = self.previous_bar
        prior_ctx = self.previous_context
        if previous is not None and prior_ctx is not None and prior_ctx["snapshot_ms"] == ctx["snapshot_ms"]:
            regime_eligible = ctx["efficiency"] <= 0.30 and ctx["overlap"] >= 0.70
            threshold_mature = ctx["threshold_p25"] is not None and ctx["threshold_p40"] is not None
            broad_eligible = (
                regime_eligible and threshold_mature
                and ctx["channel_width_pct"] <= ctx["threshold_p40"]
            )
            strict_eligible = (
                broad_eligible and ctx["channel_width_pct"] <= ctx["threshold_p25"]
            )
            if not threshold_mature:
                cohort = "THRESHOLD_WARMUP"
            elif not regime_eligible:
                cohort = "REGIME_INELIGIBLE"
            elif not broad_eligible:
                cohort = "ABOVE_BROAD_THRESHOLD"
            elif strict_eligible:
                cohort = "STRICT_P25"
            else:
                cohort = "BROAD_ONLY"

            # Preserve every raw crossing first; cohort/regime classification is
            # descriptive metadata and must never suppress the source event.
            for direction, crossed in (
                ("UPPER", previous["close"] <= ctx["upper"] and current["close"] > ctx["upper"]),
                ("LOWER", previous["close"] >= ctx["lower"] and current["close"] < ctx["lower"]),
            ):
                if crossed:
                    identity = {
                        "asset": self.asset, "direction": direction,
                        "signal_time_ms": current["available_at_ts_ms"],
                        "context_snapshot_ms": ctx["snapshot_ms"],
                    }
                    event = {
                        "event_id": _canonical_id(identity),
                        **identity,
                        "event_type": "RAW_BREAKOUT_CROSSING",
                        "signal_candle_open_ts_ms": ts,
                        "signal_candle_close_ts_ms": current["available_at_ts_ms"],
                        "signal_available_at_ts_ms": current["available_at_ts_ms"],
                        "signal_candle_open": current["open"],
                        "signal_candle_high": current["high"],
                        "signal_candle_low": current["low"],
                        "signal_candle_close": current["close"],
                        "previous_close": previous["close"],
                        "frozen_upper_boundary": ctx["upper"],
                        "frozen_lower_boundary": ctx["lower"],
                        "channel_width_pct": ctx["channel_width_pct"],
                        "efficiency": ctx["efficiency"],
                        "overlap": ctx["overlap"],
                        "threshold_p25": ctx["threshold_p25"],
                        "threshold_p40": ctx["threshold_p40"],
                        "threshold_policy_id": ctx["threshold_policy_id"],
                        "threshold_population_id": ctx["threshold_population_id"],
                        "threshold_prior_observation_count": ctx["threshold_prior_observation_count"],
                        "threshold_calibration_start_ts_ms": ctx["threshold_calibration_start_ts_ms"],
                        "threshold_calibration_end_ts_ms": ctx["threshold_calibration_end_ts_ms"],
                        "source_sha256_manifest_id": ctx["source_sha256_manifest_id"],
                        "source_file_paths": list(ctx["source_file_paths"]),
                        "regime_eligible": regime_eligible,
                        "threshold_mature": threshold_mature,
                        "broad_eligible": broad_eligible,
                        "strict_eligible": strict_eligible,
                        "causal_cohort_label": cohort,
                        "source_context_snapshot_ms": ctx["snapshot_ms"],
                        "execution_mode": "NONE",
                    }
                    self.events.append(event)
                    emitted.append(copy.deepcopy(event))
        self.previous_bar = current
        self.previous_context = ctx
        self.last_bar_open_ms = ts
        return emitted

    def checkpoint(self) -> dict:
        return {
            "schema_version": SCHEMA_VERSION,
            "observer": "BREAKOUT_CONTINUATION",
            "asset": self.asset,
            "previous_bar": copy.deepcopy(self.previous_bar),
            "previous_context": copy.deepcopy(self.previous_context),
            "last_bar_open_ms": self.last_bar_open_ms,
            "gap_count": self.gap_count,
            "events": copy.deepcopy(self.events),
        }

    @classmethod
    def restore(cls, state: dict) -> "BreakoutContinuationObserver":
        if not isinstance(state, dict) or state.get("schema_version") != SCHEMA_VERSION or state.get("observer") != "BREAKOUT_CONTINUATION":
            raise ValueError("unsupported breakout observer checkpoint")
        obj = cls(state.get("asset"))
        obj.previous_bar = copy.deepcopy(state.get("previous_bar"))
        obj.previous_context = copy.deepcopy(state.get("previous_context"))
        last = state.get("last_bar_open_ms")
        obj.last_bar_open_ms = None if last is None else _integer(last, "last_bar_open_ms")
        obj.gap_count = _integer(state.get("gap_count", 0), "gap_count")
        obj.events = copy.deepcopy(state.get("events", []))
        if obj.gap_count < 0 or not isinstance(obj.events, list):
            raise ValueError("invalid breakout observer checkpoint contents")
        if (obj.previous_bar is None) != (obj.previous_context is None):
            raise ValueError("incomplete breakout observer checkpoint")
        if obj.previous_bar is not None and obj.previous_bar.get("ts") != obj.last_bar_open_ms:
            raise ValueError("checkpoint previous bar does not match last timestamp")
        return obj


class FailedBreakoutObserver:
    """Link reversals to exact source crossings and preserve original boundaries."""

    def __init__(self, asset: str):
        if not isinstance(asset, str) or not asset.strip():
            raise ValueError("asset must be non-empty")
        self.asset = asset.strip().upper()
        self.sources: dict[str, dict] = {}
        self.last_bar_open_ms: int | None = None
        self.results: list[dict] = []
        self.censored_source_ids: set[str] = set()

    def add_source_breakout(self, source: dict) -> None:
        if not isinstance(source, dict):
            raise ValueError("source breakout must be an object")
        source_id = source.get("candidate_id")
        source_event_id = source.get("source_event_id")
        direction = source.get("boundary_side")
        if not isinstance(source_id, str) or len(source_id) != 64 or any(ch not in "0123456789abcdef" for ch in source_id):
            raise ValueError("eligible source breakout candidate_id must be a SHA-256 identity")
        if not isinstance(source_event_id, str) or not source_event_id:
            raise ValueError("source breakout source_event_id is required")
        if source.get("family") != "BREAKOUT_CONTINUATION":
            raise ValueError("failed-breakout source must be a BREAKOUT_CONTINUATION candidate")
        if source.get("candidate_status") != "ELIGIBLE_FOR_FURTHER_VALIDATION":
            raise ValueError("failed-breakout source candidate is not eligible")
        if not isinstance(source.get("repeated_signal_group_id"), str) or not source["repeated_signal_group_id"]:
            raise ValueError("failed-breakout source must inherit a repeated-signal group")
        candidate_rule_version = source.get("candidate_rule_version")
        if candidate_rule_version != "G0_05_CANDIDATE_RULE_V1":
            raise ValueError("unsupported G0-05 source candidate rule version")
        expected_candidate_id = hashlib.sha256(
            "\x1f".join((source_event_id, "BREAKOUT_CONTINUATION", candidate_rule_version)).encode("utf-8")
        ).hexdigest()
        if source_id != expected_candidate_id:
            raise ValueError("source breakout candidate_id does not match its canonical identity")
        if direction not in ("UPPER", "LOWER"):
            raise ValueError("source breakout direction must be UPPER or LOWER")
        expected_side = "LONG" if direction == "UPPER" else "SHORT"
        if source.get("boundary_side") != direction or source.get("side") != expected_side:
            raise ValueError("source breakout candidate direction/side mapping mismatch")
        if source_id in self.sources:
            raise ValueError("duplicate source breakout candidate identity")
        if source.get("asset") != self.asset:
            raise ValueError("source breakout asset mismatch")
        signal_open = _integer(source.get("signal_candle_open_ts_ms"), "source.signal_candle_open_ts_ms")
        signal_time = _integer(source.get("signal_candle_close_ts_ms"), "source.signal_candle_close_ts_ms")
        available = _integer(source.get("signal_available_at_ts_ms"), "source.signal_available_at_ts_ms")
        if (signal_time <= 0 or signal_time % FIFTEEN_MIN_MS
                or signal_open + FIFTEEN_MIN_MS != signal_time or available != signal_time):
            raise ValueError("source breakout timestamps must describe one completed 15m candle close")
        upper = _finite(source.get("frozen_upper_boundary"), "source.frozen_upper_boundary")
        lower = _finite(source.get("frozen_lower_boundary"), "source.frozen_lower_boundary")
        if available <= 0 or lower <= 0 or upper <= lower:
            raise ValueError("invalid source breakout timing or boundaries")
        if self.last_bar_open_ms is not None and available <= self.last_bar_open_ms:
            raise ValueError("source breakout was added after its first eligible observation bar")
        self.sources[source_id] = {
            "candidate_id": source_id, "source_event_id": source_event_id,
            "asset": self.asset, "direction": direction,
            "signal_time_ms": signal_time,
            "signal_available_at_ts_ms": available,
            "horizon_end_ts_ms": signal_time + FAILURE_HORIZON_MS,
            "upper": upper, "lower": lower,
            "repeated_signal_group_id": source.get("repeated_signal_group_id"),
            "status": "PENDING",
        }

    def observe_minutes(self, minute_rows: list[dict], bar_open_ms: int) -> list[dict]:
        """Build the exact completed 15m bar from its 15 source minutes before observing."""
        return self.observe(complete_15m_bar(minute_rows, bar_open_ms))

    def observe(self, bar: dict) -> list[dict]:
        """Observe a completed bar carrying the exact-minute aggregation metadata."""
        current = BreakoutContinuationObserver._bar(bar)
        ts = current["ts"]
        if self.last_bar_open_ms is not None and ts <= self.last_bar_open_ms:
            raise ValueError("duplicate or out-of-order 15m bar")
        gap = self.last_bar_open_ms is not None and ts - self.last_bar_open_ms != FIFTEEN_MIN_MS
        emitted = []
        if gap:
            for source_id, source in self.sources.items():
                if source["status"] == "PENDING" and ts >= source["signal_available_at_ts_ms"]:
                    source["status"] = "CENSORED"
                    self.censored_source_ids.add(source_id)
                    result = self._result(
                        source, "CENSORED", "MISSING_OR_GAPPED_MINUTES",
                        event_observed_at_ts_ms=current["available_at_ts_ms"],
                    )
                    self.results.append(result)
                    emitted.append(copy.deepcopy(result))
        # The first post-signal 15m bar must open exactly when the source
        # breakout becomes available. Without a prior stream bar, a late
        # first observation cannot prove that the intervening window existed.
        if self.last_bar_open_ms is None:
            for source_id, source in self.sources.items():
                if source["status"] == "PENDING" and ts > source["signal_available_at_ts_ms"]:
                    source["status"] = "CENSORED"
                    self.censored_source_ids.add(source_id)
                    result = self._result(
                    source, "CENSORED", "MISSING_OR_GAPPED_MINUTES",
                    event_observed_at_ts_ms=current["available_at_ts_ms"],
                )
                    self.results.append(result)
                    emitted.append(copy.deepcopy(result))
        for source_id, source in self.sources.items():
            if source["status"] != "PENDING":
                continue
            close_available = current["available_at_ts_ms"]
            if close_available <= source["signal_available_at_ts_ms"]:
                continue
            if close_available >= source["horizon_end_ts_ms"]:
                source["status"] = "NOT_CONFIRMED"
                result = self._result(
                    source, "NOT_CONFIRMED", "FULL_12H_WINDOW_NO_RETURN",
                    event_observed_at_ts_ms=source["horizon_end_ts_ms"],
                )
                self.results.append(result)
                emitted.append(copy.deepcopy(result))
                continue
            returned = (
                current["close"] <= source["upper"]
                if source["direction"] == "UPPER"
                else current["close"] >= source["lower"]
            )
            if returned:
                open_outside = (
                    current["open"] > source["upper"]
                    if source["direction"] == "UPPER"
                    else current["open"] < source["lower"]
                )
                wick_outside = (
                    current["high"] > source["upper"]
                    if source["direction"] == "UPPER"
                    else current["low"] < source["lower"]
                )
                flags = []
                if open_outside:
                    flags.append("CONFIRMATION_CANDLE_OPEN_OUTSIDE_CLOSE_INSIDE")
                if wick_outside:
                    flags.append("CONFIRMATION_CANDLE_WICK_OUTSIDE_CLOSE_INSIDE")
                if not flags:
                    flags.append("NONE")
                source["status"] = "CONFIRMED"
                result = self._result(
                    source, "CONFIRMED", None,
                    event_observed_at_ts_ms=close_available,
                )
                result.update({
                    "confirmation_candle_open_ts_ms": ts,
                    "confirmation_available_at_ts_ms": close_available,
                    "confirmation_open": current["open"],
                    "confirmation_high": current["high"],
                    "confirmation_low": current["low"],
                    "confirmation_close": current["close"],
                    "side": "SHORT" if source["direction"] == "UPPER" else "LONG",
                    "ambiguity_flags": flags,
                    "original_boundary": source["upper"] if source["direction"] == "UPPER" else source["lower"],
                })
                self.results.append(result)
                emitted.append(copy.deepcopy(result))
        self.last_bar_open_ms = ts
        return emitted

    @staticmethod
    def _result(
        source: dict, status: str, reason: str | None,
        *, event_observed_at_ts_ms: int,
    ) -> dict:
        result = {
            "event_type": "FAILED_BREAKOUT_OBSERVATION",
            "source_breakout_candidate_id": source["candidate_id"],
            "source_breakout_source_event_id": source["source_event_id"],
            "asset": source["asset"],
            "source_direction": source["direction"],
            "signal_time_ms": source["signal_time_ms"],
            "signal_available_at_ts_ms": source["signal_available_at_ts_ms"],
            "horizon_end_ts_ms": source["horizon_end_ts_ms"],
            "repeated_signal_group_id": source["repeated_signal_group_id"],
            "confirmation_status": status,
            "disposition_reason": reason,
            "event_observed_at_ts_ms": int(event_observed_at_ts_ms),
            "execution_mode": "NONE",
        }
        return result

    def finalize(self, observed_through_ms: int, coverage_complete: bool) -> list[dict]:
        through = _integer(observed_through_ms, "observed_through_ms")
        if not isinstance(coverage_complete, bool):
            raise ValueError("coverage_complete must be boolean")
        emitted = []
        for source_id, source in self.sources.items():
            if source["status"] != "PENDING":
                continue
            if coverage_complete and through >= source["horizon_end_ts_ms"]:
                status, reason = "NOT_CONFIRMED", "FULL_12H_WINDOW_NO_RETURN"
            else:
                status, reason = "CENSORED", "SOURCE_END_BEFORE_RESOLUTION"
                self.censored_source_ids.add(source_id)
            source["status"] = status
            result = self._result(
                source, status, reason,
                event_observed_at_ts_ms=(
                    source["horizon_end_ts_ms"]
                    if status == "NOT_CONFIRMED" else through
                ),
            )
            self.results.append(result)
            emitted.append(copy.deepcopy(result))
        return emitted

    def checkpoint(self) -> dict:
        return {
            "schema_version": SCHEMA_VERSION,
            "observer": "FAILED_BREAKOUT",
            "asset": self.asset,
            "sources": copy.deepcopy(self.sources),
            "last_bar_open_ms": self.last_bar_open_ms,
            "results": copy.deepcopy(self.results),
            "censored_source_ids": sorted(self.censored_source_ids),
        }

    @classmethod
    def restore(cls, state: dict) -> "FailedBreakoutObserver":
        if not isinstance(state, dict) or state.get("schema_version") != SCHEMA_VERSION or state.get("observer") != "FAILED_BREAKOUT":
            raise ValueError("unsupported failed-breakout checkpoint")
        obj = cls(state.get("asset"))
        obj.sources = copy.deepcopy(state.get("sources", {}))
        last = state.get("last_bar_open_ms")
        obj.last_bar_open_ms = None if last is None else _integer(last, "last_bar_open_ms")
        obj.results = copy.deepcopy(state.get("results", []))
        obj.censored_source_ids = set(state.get("censored_source_ids", []))
        if not isinstance(obj.sources, dict) or not isinstance(obj.results, list):
            raise ValueError("invalid failed-breakout checkpoint contents")
        for source_id, source in obj.sources.items():
            if source.get("candidate_id") != source_id or source.get("asset") != obj.asset:
                raise ValueError("failed-breakout checkpoint source identity mismatch")
        return obj
