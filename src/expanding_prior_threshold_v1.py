"""Causal expanding-prior P25/P40 threshold state, matching accepted G0-04/G0-05.

This module computes threshold metadata only. It does not classify signals or
create candidates, orders, fills, or performance records.
"""
from __future__ import annotations

import math
from typing import Any

FOUR_HOURS_MS = 14_400_000
FIFTEEN_MINUTES_PER_CONTEXT = 16
POLICY_ID = "EXPANDING_PRIOR"
POPULATION_ID = "UNIQUE_4H_FEATURE_ROWS"
SCHEMA_VERSION = "EXPANDING_PRIOR_THRESHOLD_STATE_V1"


def _integer(value: Any, field: str) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{field} must be an integer timestamp/count")
    try:
        result = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{field} must be an integer timestamp/count") from exc
    if result != value:
        raise ValueError(f"{field} must be an exact integer")
    return result


def _linear_quantile(values: list[float], q: float) -> float:
    """NumPy quantile(method='linear') equivalent: interpolation at (n - 1)q."""
    if not values:
        raise ValueError("quantile requires at least one observation")
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    lower_index = math.floor(position)
    upper_index = math.ceil(position)
    if lower_index == upper_index:
        return float(ordered[lower_index])
    fraction = position - lower_index
    lower_value = ordered[lower_index]
    upper_value = ordered[upper_index]
    return float(lower_value + (upper_value - lower_value) * fraction)


class ExpandingPriorThresholdState:
    """Per-asset prior-context history; evaluate current snapshot before committing a matured prior context."""

    def __init__(self, asset: str, minimum_prior_contexts: int = 180):
        if not isinstance(asset, str) or not asset.strip():
            raise ValueError("asset must be a non-empty string")
        minimum = _integer(minimum_prior_contexts, "minimum_prior_contexts")
        if minimum < 1:
            raise ValueError("minimum_prior_contexts must be positive")
        self.asset = asset.strip().upper()
        self.minimum_prior_contexts = minimum
        self._prior: list[tuple[int, float]] = []
        self._last_observed_snapshot_ms: int | None = None

    @property
    def prior_context_count(self) -> int:
        return len(self._prior)

    def threshold_for(self, snapshot_ms: int) -> dict | None:
        """Return exact prior-only thresholds for this snapshot; None during warm-up."""
        snapshot = _integer(snapshot_ms, "snapshot_ms")
        if snapshot <= 0 or snapshot % FOUR_HOURS_MS:
            raise ValueError("snapshot_ms must be a positive epoch-aligned 4H timestamp")
        if (self._last_observed_snapshot_ms is not None
                and snapshot <= self._last_observed_snapshot_ms):
            raise ValueError("threshold snapshot must follow every previously observed context")
        if len(self._prior) < self.minimum_prior_contexts:
            return None

        timestamps = [item[0] for item in self._prior]
        widths = [item[1] for item in self._prior]
        if timestamps[-1] >= snapshot:
            raise ValueError("threshold calibration must end strictly before current snapshot")

        return {
            "asset": self.asset,
            "snapshot_ms": snapshot,
            "policy": POLICY_ID,
            "population": POPULATION_ID,
            "p25": _linear_quantile(widths, 0.25),
            "p40": _linear_quantile(widths, 0.40),
            "prior_context_count": len(widths),
            "prior_15m_row_count": len(widths) * FIFTEEN_MINUTES_PER_CONTEXT,
            "first_prior_context_ms": timestamps[0],
            "last_prior_context_ms": timestamps[-1],
        }

    def observe_context(
        self,
        snapshot_ms: int,
        calibration_width_pct: float,
        completed_15m_rows: int,
    ) -> bool:
        """Commit a matured prior context after threshold evaluation.

        calibration_width_pct must be the G0-04 historical_breakout_context width
        at snapshot_ms (one 4H bar lagged), not the current detector feature width.
        completed_15m_rows counts the 16 joined 15M bars whose close labels lie
        in [snapshot_ms, snapshot_ms + 4H), equivalently open labels in
        [snapshot_ms - 15M, snapshot_ms + 4H - 15M). At current snapshot t,
        commit every earlier context whose 4H coverage window has completed
        before calling threshold_for(t); do not commit context t until later.
        """
        snapshot = _integer(snapshot_ms, "snapshot_ms")
        rows = _integer(completed_15m_rows, "completed_15m_rows")
        if snapshot <= 0 or snapshot % FOUR_HOURS_MS:
            raise ValueError("snapshot_ms must be a positive epoch-aligned 4H timestamp")
        if self._last_observed_snapshot_ms is not None and snapshot <= self._last_observed_snapshot_ms:
            raise ValueError("observed contexts must be strictly increasing and unique")

        width = float(calibration_width_pct)
        if not math.isfinite(width) or width < 0:
            raise ValueError("calibration_width_pct must be finite and non-negative")
        if rows < 0:
            raise ValueError("completed_15m_rows cannot be negative")

        self._last_observed_snapshot_ms = snapshot
        if rows != FIFTEEN_MINUTES_PER_CONTEXT:
            return False
        self._prior.append((snapshot, width))
        return True

    def to_dict(self) -> dict:
        return {
            "schema_version": SCHEMA_VERSION,
            "asset": self.asset,
            "minimum_prior_contexts": self.minimum_prior_contexts,
            "last_observed_snapshot_ms": self._last_observed_snapshot_ms,
            "prior_contexts": [
                {"snapshot_ms": timestamp, "calibration_width_pct": width}
                for timestamp, width in self._prior
            ],
        }

    @classmethod
    def from_dict(cls, payload: dict) -> "ExpandingPriorThresholdState":
        if not isinstance(payload, dict) or payload.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("unsupported threshold state schema")
        state = cls(payload.get("asset", ""), payload.get("minimum_prior_contexts", 180))
        raw = payload.get("prior_contexts")
        if not isinstance(raw, list):
            raise ValueError("prior_contexts must be a list")
        previous = None
        for item in raw:
            if not isinstance(item, dict):
                raise ValueError("prior context must be an object")
            timestamp = _integer(item.get("snapshot_ms"), "prior snapshot_ms")
            try:
                width = float(item.get("calibration_width_pct"))
            except (TypeError, ValueError, OverflowError) as exc:
                raise ValueError("prior calibration width must be numeric") from exc
            if timestamp <= 0 or timestamp % FOUR_HOURS_MS:
                raise ValueError("prior snapshot must be positive and 4H aligned")
            if previous is not None and timestamp <= previous:
                raise ValueError("prior contexts must be strictly increasing")
            if not math.isfinite(width) or width < 0:
                raise ValueError("prior width must be finite and non-negative")
            state._prior.append((timestamp, width))
            previous = timestamp

        last_observed = payload.get("last_observed_snapshot_ms")
        if last_observed is not None:
            last_observed = _integer(last_observed, "last_observed_snapshot_ms")
            if last_observed <= 0 or last_observed % FOUR_HOURS_MS:
                raise ValueError("last observed snapshot must be positive and 4H aligned")
            if previous is not None and previous > last_observed:
                raise ValueError("prior context cannot follow last observed snapshot")
        elif state._prior:
            raise ValueError("prior contexts require a last observed snapshot")
        state._last_observed_snapshot_ms = last_observed
        return state
