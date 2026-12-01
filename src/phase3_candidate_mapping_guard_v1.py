"""Read-only guards for integrating prospective evidence with frozen G0-05 rules.

This module validates prerequisites only. It never creates candidates or orders.
"""
from __future__ import annotations

G0_05_FAMILY_DIRECTIONS = {
    "SUPPORT_REJECTION": ("LOWER", "LONG"),
    "RESISTANCE_REJECTION": ("UPPER", "SHORT"),
    "BREAKOUT_CONTINUATION_UPPER": ("UPPER", "LONG"),
    "BREAKOUT_CONTINUATION_LOWER": ("LOWER", "SHORT"),
    "FAILED_UPPER_BREAKOUT": ("UPPER", "SHORT"),
    "FAILED_LOWER_BREAKOUT": ("LOWER", "LONG"),
}

STAGE_C_GENERIC_SIGNAL_TYPES = frozenset({
    "pivot_high_confirmed", "pivot_low_confirmed",
    "bullish_engulfing", "bearish_engulfing",
    "bullish_pinbar", "bearish_pinbar",
    "support_rejection", "resistance_rejection",
    "support_zone_touch", "resistance_zone_touch",
    "bullish_ob_created", "bearish_ob_created",
    "bullish_ob_first_retest", "bearish_ob_first_retest",
})


def validate_family_direction(family: str, boundary_side: str, side: str) -> None:
    """Fail closed unless family, boundary and direction match frozen G0-05."""
    try:
        expected_boundary, expected_side = G0_05_FAMILY_DIRECTIONS[family]
    except KeyError as exc:
        raise ValueError(f"unknown G0-05 family: {family}") from exc
    if (boundary_side, side) != (expected_boundary, expected_side):
        raise ValueError(
            f"{family} requires boundary_side={expected_boundary}, side={expected_side}"
        )


def reject_direct_stage_c_mapping(signal_type: str, family: str) -> None:
    """Stage C generic flags are not G0-05 candidate events."""
    if signal_type not in STAGE_C_GENERIC_SIGNAL_TYPES:
        raise ValueError(f"unknown Stage C generic signal type: {signal_type}")
    if family not in G0_05_FAMILY_DIRECTIONS:
        raise ValueError(f"unknown G0-05 family: {family}")
    raise ValueError(
        "DIRECT_MAPPING_FORBIDDEN: Stage C generic detector flags are not "
        "G0-05 source events; rebuild the family-specific causal source contract"
    )


def validate_prospective_origin(event_origin: str, execution_mode: str) -> None:
    """Prevent historical bootstrap signals from entering prospective candidate flow."""
    if event_origin != "PROSPECTIVE_MARKET_OBSERVATION":
        raise ValueError("NON_PROSPECTIVE_ORIGIN: historical/bootstrap evidence is not live observation")
    if execution_mode != "NONE":
        raise ValueError("UNEXPECTED_EXECUTION_MODE: candidate readiness check must be pre-execution")


def validate_availability(signal_candle_open_ms: int, signal_available_ms: int,
                          first_eligible_minute_open_ms: int,
                          confirmation_interval_ms: int = 900_000) -> None:
    """Require completed confirmation and exact first post-confirmation minute."""
    if confirmation_interval_ms <= 0:
        raise ValueError("confirmation interval must be positive")
    expected_available = signal_candle_open_ms + confirmation_interval_ms
    if signal_available_ms != expected_available:
        raise ValueError("SIGNAL_AVAILABILITY_MISMATCH: availability must equal completed candle close")
    if first_eligible_minute_open_ms != signal_available_ms:
        raise ValueError("FIRST_MINUTE_MISMATCH: no shifting to a nearby minute is allowed")
