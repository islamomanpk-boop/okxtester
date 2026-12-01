"""Read-only adapter joining the four frozen Phase 3 observation families.

This adapter normalizes already-emitted state-machine observations. It does not
re-detect events, alter G0-05 definitions, create candidates, or execute trades.
"""
from __future__ import annotations

import hashlib
import json
from typing import Iterable

from src.phase3_candidate_mapping_guard_v1 import validate_family_direction, validate_prospective_origin
from src.phase3_dependence_metadata_v1 import (
    breakout_repeated_signal_group_id,
    failed_breakout_repeated_signal_group_id,
    rejection_repeated_signal_group_id,
)
from src.phase3_rejection_boundary_state_v1 import rejection_physical_identity

FIFTEEN_MIN_MS = 900_000
SCHEMA_VERSION = "PHASE3_FAMILY_OBSERVATION_ADAPTER_V1"
FAMILIES = frozenset({
    "SUPPORT_REJECTION",
    "RESISTANCE_REJECTION",
    "BREAKOUT_CONTINUATION",
    "FAILED_BREAKOUT_REVERSAL",
})


class FamilyAdapterError(ValueError):
    """Invalid family observation or source identity."""


def _observation_id(family: str, source_event_id: str, observed_at: int | None) -> str:
    payload = {
        "family": family,
        "source_event_id": source_event_id,
        "observed_at_ts_ms": observed_at,
        "schema_version": SCHEMA_VERSION,
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _common(
    *, family: str, asset: str, boundary_side: str, side: str,
    source_event_id: str, observed_at: int | None,
    event_origin: str, repeated_signal_group_id: str,
    source_candidate_id: str | None = None,
    signal_candle_open_ts_ms: int | None = None,
    signal_available_at_ts_ms: int | None = None,
    observation_status: str = "OBSERVED",
    disposition_reason: str | None = None,
) -> dict:
    validate_prospective_origin(event_origin, "NONE")
    if family not in FAMILIES:
        raise FamilyAdapterError(f"unsupported Phase 3 family: {family}")
    if not isinstance(asset, str) or not asset:
        raise FamilyAdapterError("asset is required")
    if not isinstance(source_event_id, str) or not source_event_id:
        raise FamilyAdapterError("source_event_id is required")
    if not isinstance(repeated_signal_group_id, str) or not repeated_signal_group_id:
        raise FamilyAdapterError("repeated_signal_group_id is required")
    if signal_candle_open_ts_ms is not None:
        if signal_available_at_ts_ms != signal_candle_open_ts_ms + FIFTEEN_MIN_MS:
            raise FamilyAdapterError("signal availability must equal the completed 15m candle close")
    validate_family_direction(
        {
            "SUPPORT_REJECTION": "SUPPORT_REJECTION",
            "RESISTANCE_REJECTION": "RESISTANCE_REJECTION",
            "BREAKOUT_CONTINUATION": (
                "BREAKOUT_CONTINUATION_UPPER" if boundary_side == "UPPER"
                else "BREAKOUT_CONTINUATION_LOWER"
            ),
            "FAILED_BREAKOUT_REVERSAL": (
                "FAILED_UPPER_BREAKOUT" if boundary_side == "UPPER"
                else "FAILED_LOWER_BREAKOUT"
            ),
        }[family],
        boundary_side,
        side,
    )
    return {
        "schema_version": SCHEMA_VERSION,
        "observation_id": _observation_id(family, source_event_id, observed_at),
        "family": family,
        "asset": asset,
        "boundary_side": boundary_side,
        "side": side,
        "source_event_id": source_event_id,
        "source_candidate_id": source_candidate_id,
        "repeated_signal_group_id": repeated_signal_group_id,
        "signal_candle_open_ts_ms": signal_candle_open_ts_ms,
        "signal_available_at_ts_ms": signal_available_at_ts_ms,
        "observed_at_ts_ms": observed_at,
        "observation_status": observation_status,
        "disposition_reason": disposition_reason,
        "event_origin": event_origin,
        "execution_mode": "NONE",
        "candidate_created": False,
        "orders_created": False,
        "fills_created": False,
        "pnl_created": False,
    }


def adapt_rejection_observation(
    event: dict, *, event_origin: str = "PROSPECTIVE_MARKET_OBSERVATION",
) -> dict:
    """Normalize one first-strong-rejection event from the accepted boundary state."""
    if not isinstance(event, dict):
        raise FamilyAdapterError("rejection event must be an object")
    direction = str(event.get("direction", "")).upper()
    if direction not in {"UPPER", "LOWER"}:
        raise FamilyAdapterError("rejection direction must be upper or lower")
    family = "RESISTANCE_REJECTION" if direction == "UPPER" else "SUPPORT_REJECTION"
    side = "SHORT" if direction == "UPPER" else "LONG"
    try:
        opened = int(event["first_strong_rejection_ts_ms"])
        available = opened + FIFTEEN_MIN_MS
        group = rejection_repeated_signal_group_id(
            event["asset"], direction, event["snapshot_index"], event["segment_id"]
        )
        source_id = rejection_physical_identity(event)
    except (KeyError, TypeError, ValueError) as exc:
        raise FamilyAdapterError(f"invalid rejection source identity/timing: {exc}") from exc
    return _common(
        family=family, asset=event["asset"], boundary_side=direction, side=side,
        source_event_id=source_id, observed_at=available,
        event_origin=event_origin, repeated_signal_group_id=group,
        signal_candle_open_ts_ms=opened, signal_available_at_ts_ms=available,
    )


def adapt_breakout_observation(
    event: dict, *, event_origin: str = "PROSPECTIVE_MARKET_OBSERVATION",
) -> dict:
    """Normalize one raw breakout crossing without applying eligibility filters."""
    if not isinstance(event, dict) or event.get("event_type") != "RAW_BREAKOUT_CROSSING":
        raise FamilyAdapterError("expected RAW_BREAKOUT_CROSSING observation")
    direction = event.get("direction")
    if direction not in {"UPPER", "LOWER"}:
        raise FamilyAdapterError("breakout direction must be UPPER or LOWER")
    opened = event.get("signal_candle_open_ts_ms")
    available = event.get("signal_available_at_ts_ms")
    if available != event.get("signal_candle_close_ts_ms"):
        raise FamilyAdapterError("breakout availability and completed candle close differ")
    group = breakout_repeated_signal_group_id(
        event.get("asset"), direction, event.get("source_context_snapshot_ms")
    )
    return _common(
        family="BREAKOUT_CONTINUATION", asset=event.get("asset"),
        boundary_side=direction, side="LONG" if direction == "UPPER" else "SHORT",
        source_event_id=event.get("event_id"), observed_at=available,
        event_origin=event_origin, repeated_signal_group_id=group,
        signal_candle_open_ts_ms=opened, signal_available_at_ts_ms=available,
        observation_status=event.get("causal_cohort_label", "RAW_CROSSING"),
    )


def adapt_failed_breakout_observation(
    event: dict, *, event_origin: str = "PROSPECTIVE_MARKET_OBSERVATION",
) -> dict:
    """Normalize a failed-breakout result while preserving its exact source candidate."""
    if not isinstance(event, dict) or event.get("event_type") != "FAILED_BREAKOUT_OBSERVATION":
        raise FamilyAdapterError("expected FAILED_BREAKOUT_OBSERVATION")
    direction = event.get("source_direction")
    if direction not in {"UPPER", "LOWER"}:
        raise FamilyAdapterError("failed-breakout source direction must be UPPER or LOWER")
    source_candidate_id = event.get("source_breakout_candidate_id")
    source_event_id = event.get("source_breakout_source_event_id")
    group = failed_breakout_repeated_signal_group_id(
        event.get("repeated_signal_group_id")
    )
    status = event.get("confirmation_status")
    if status not in {"CONFIRMED", "NOT_CONFIRMED", "CENSORED"}:
        raise FamilyAdapterError("failed-breakout confirmation status is invalid")
    observed_at = event.get("confirmation_available_at_ts_ms")
    return _common(
        family="FAILED_BREAKOUT_REVERSAL", asset=event.get("asset"),
        boundary_side=direction, side="SHORT" if direction == "UPPER" else "LONG",
        source_event_id=source_event_id, source_candidate_id=source_candidate_id,
        observed_at=observed_at, event_origin=event_origin,
        repeated_signal_group_id=group,
        signal_candle_open_ts_ms=event.get("signal_time_ms", 0) - FIFTEEN_MIN_MS,
        signal_available_at_ts_ms=event.get("signal_available_at_ts_ms"),
        observation_status=status, disposition_reason=event.get("disposition_reason"),
    )


def adapt_four_family_observations(
    *, rejection_events: Iterable[dict] = (),
    breakout_events: Iterable[dict] = (),
    failed_breakout_events: Iterable[dict] = (),
    event_origin: str = "PROSPECTIVE_MARKET_OBSERVATION",
) -> list[dict]:
    """Return a deterministic unified view; source events and family rules stay unchanged."""
    rows = []
    rows.extend(adapt_rejection_observation(x, event_origin=event_origin) for x in rejection_events)
    rows.extend(adapt_breakout_observation(x, event_origin=event_origin) for x in breakout_events)
    rows.extend(adapt_failed_breakout_observation(x, event_origin=event_origin) for x in failed_breakout_events)
    rows.sort(key=lambda x: (
        x["asset"], x["signal_available_at_ts_ms"] or 0,
        x["family"], x["observation_id"],
    ))
    if len({x["observation_id"] for x in rows}) != len(rows):
        raise FamilyAdapterError("duplicate unified family observation identity")
    return rows
