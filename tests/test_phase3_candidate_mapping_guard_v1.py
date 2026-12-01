import pytest

from src.phase3_candidate_mapping_guard_v1 import (
    G0_05_FAMILY_DIRECTIONS,
    STAGE_C_GENERIC_SIGNAL_TYPES,
    reject_direct_stage_c_mapping,
    validate_availability,
    validate_family_direction,
    validate_prospective_origin,
)


@pytest.mark.parametrize("family,boundary,side", [
    ("SUPPORT_REJECTION", "LOWER", "LONG"),
    ("RESISTANCE_REJECTION", "UPPER", "SHORT"),
    ("BREAKOUT_CONTINUATION_UPPER", "UPPER", "LONG"),
    ("BREAKOUT_CONTINUATION_LOWER", "LOWER", "SHORT"),
    ("FAILED_UPPER_BREAKOUT", "UPPER", "SHORT"),
    ("FAILED_LOWER_BREAKOUT", "LOWER", "LONG"),
])
def test_frozen_family_direction_mappings(family, boundary, side):
    validate_family_direction(family, boundary, side)


def test_all_frozen_families_are_explicit():
    assert len(G0_05_FAMILY_DIRECTIONS) == 6


@pytest.mark.parametrize("family,boundary,side", [
    ("SUPPORT_REJECTION", "UPPER", "LONG"),
    ("RESISTANCE_REJECTION", "LOWER", "SHORT"),
    ("BREAKOUT_CONTINUATION_UPPER", "UPPER", "SHORT"),
    ("FAILED_UPPER_BREAKOUT", "UPPER", "LONG"),
])
def test_direction_mismatch_fails_closed(family, boundary, side):
    with pytest.raises(ValueError):
        validate_family_direction(family, boundary, side)


@pytest.mark.parametrize("signal_type", sorted(STAGE_C_GENERIC_SIGNAL_TYPES))
def test_generic_stage_c_flags_cannot_map_directly(signal_type):
    with pytest.raises(ValueError, match="DIRECT_MAPPING_FORBIDDEN"):
        reject_direct_stage_c_mapping(signal_type, "SUPPORT_REJECTION")


@pytest.mark.parametrize("origin", ["HISTORICAL_BOOTSTRAP", "BACKFILL", "UNKNOWN"])
def test_non_prospective_origins_are_rejected(origin):
    with pytest.raises(ValueError, match="NON_PROSPECTIVE_ORIGIN"):
        validate_prospective_origin(origin, "NONE")


def test_prospective_origin_passes_pre_execution_gate():
    validate_prospective_origin("PROSPECTIVE_MARKET_OBSERVATION", "NONE")


@pytest.mark.parametrize("args", [
    (1_000_000, 1_900_000, 1_900_000),
    (1_000_000, 1_900_000, 1_900_000),
])
def test_exact_15m_availability_and_first_minute_pass(args):
    validate_availability(*args)


def test_future_or_early_availability_fails():
    with pytest.raises(ValueError, match="SIGNAL_AVAILABILITY_MISMATCH"):
        validate_availability(1_000_000, 1_899_999, 1_899_999)


def test_shifted_first_minute_fails():
    with pytest.raises(ValueError, match="FIRST_MINUTE_MISMATCH"):
        validate_availability(1_000_000, 1_900_000, 1_960_000)


def test_unknown_family_fails_closed():
    with pytest.raises(ValueError, match="unknown G0-05 family"):
        validate_family_direction("UNKNOWN", "UPPER", "LONG")
