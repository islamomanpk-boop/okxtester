import hashlib
import unittest

from src.phase3_candidate_event_adapter_v1 import (
    CANDIDATE_RULE_VERSION,
    CandidateEventError,
    build_breakout_candidate_event,
    build_failed_breakout_candidate_event,
    build_rejection_candidate_event,
    candidate_ledger_event_id,
    resolve_first_minute_candidate,
    validate_candidate_event,
)
from src.phase3_range_context_v1 import EXPECTED_FEATURE_GIT_BLOBS

BASE = 1_796_112_000_000
FOUR_HOURS = 14_400_000
FIFTEEN_MIN = 900_000
MANIFEST = "a" * 64
SOURCE_PATHS = [
    "reports/sideways_detector_original_v1/BTC_features_original_v1.csv",
    "data/paper_evidence/confirmed_candles.jsonl",
]


def rejection_context(*, width=1.2, p25=1.5, p40=2.5):
    return {
        "asset": "BTC",
        "snapshot_id": f"BTC|{BASE}",
        "snapshot_index": BASE // FOUR_HOURS,
        "snapshot_ms": BASE,
        "snapshot_available_at_ts_ms": BASE,
        "snapshot_next_available_ts_ms": BASE + FOUR_HOURS,
        "upper": 101.0,
        "lower": 99.0,
        "channel_width_pct": width,
        "efficiency": 0.1,
        "overlap": 0.8,
        "threshold_p25": p25,
        "threshold_p40": p40,
        "threshold_policy_id": "EXPANDING_PRIOR",
        "threshold_population_id": "UNIQUE_4H_FEATURE_ROWS",
        "threshold_prior_observation_count": 200,
        "threshold_calibration_start_ts_ms": BASE - 200 * FOUR_HOURS,
        "threshold_calibration_end_ts_ms": BASE - FOUR_HOURS,
        "source_sha256_manifest_id": MANIFEST,
        "context_source_manifest_sha256": "b" * 64,
        "context_source_bar_timestamps_ms": [
            BASE - (12 - i) * FOUR_HOURS for i in range(13)
        ],
        "source_file_paths": SOURCE_PATHS,
        "context_kind": "SIDEWAYS_DETECTOR_ORIGINAL_V1",
    }


def rejection_row(definition="broad", *, direction="lower", start=None):
    if start is None:
        start = BASE + 30 * 60_000
    return {
        "asset": "BTC",
        "definition": definition,
        "direction": direction,
        "snapshot_index": BASE // FOUR_HOURS,
        "snapshot_available_at_ts_ms": BASE,
        "snapshot_next_available_at_ts_ms": BASE + FOUR_HOURS,
        "segment_id": 2,
        "test_rank": 3,
        "test_start_ts_ms": start - FIFTEEN_MIN,
        "test_end_ts_ms": start,
        "first_strong_rejection_ts_ms": start,
        "rejection_open": 99.2,
        "rejection_high": 100.1,
        "rejection_low": 98.8,
        "rejection_close": 99.8,
    }


def breakout_raw_event(*, label="STRICT_P25", width=1.2, direction="UPPER"):
    signal_close = BASE + 30 * 60_000
    return {
        "event_id": hashlib.sha256(b"raw-crossing-row").hexdigest(),
        "asset": "BTC",
        "direction": direction,
        "signal_time_ms": signal_close,
        "signal_available_at_ts_ms": signal_close,
        "context_snapshot_ms": BASE,
        "signal_candle_open_ms": signal_close - FIFTEEN_MIN,
        "signal_candle_open": 100.0,
        "signal_candle_high": 102.0,
        "signal_candle_low": 99.5,
        "signal_candle_close": 101.5,
        "frozen_upper_boundary": 101.0,
        "frozen_lower_boundary": 99.0,
        "channel_width_pct": width,
        "efficiency": 0.1,
        "overlap": 0.8,
        "threshold_p25": 1.5,
        "threshold_p40": 2.5,
        "threshold_policy_id": "EXPANDING_PRIOR",
        "threshold_population_id": "UNIQUE_4H_FEATURE_ROWS",
        "threshold_prior_observation_count": 200,
        "threshold_calibration_start_ts_ms": BASE - 200 * FOUR_HOURS,
        "threshold_calibration_end_ts_ms": BASE - FOUR_HOURS,
        "source_sha256_manifest_id": MANIFEST,
        "context_source_manifest_sha256": "c" * 64,
        "context_source_bar_timestamps_ms": [
            BASE - (13 - i) * FOUR_HOURS for i in range(13)
        ],
        "source_file_paths": SOURCE_PATHS,
        "causal_cohort_label": label,
    }


def failure_result(source, status="CONFIRMED"):
    available = source["signal_available_at_ts_ms"]
    horizon = available + 12 * 60 * 60_000
    base = {
        "event_type": "FAILED_BREAKOUT_OBSERVATION",
        "source_breakout_candidate_id": source["candidate_id"],
        "source_breakout_source_event_id": source["source_event_id"],
        "asset": source["asset"],
        "source_direction": source["boundary_side"],
        "signal_time_ms": available,
        "signal_available_at_ts_ms": available,
        "horizon_end_ts_ms": horizon,
        "repeated_signal_group_id": source["repeated_signal_group_id"],
        "confirmation_status": status,
        "disposition_reason": None if status == "CONFIRMED" else (
            "FULL_12H_WINDOW_NO_RETURN" if status == "NOT_CONFIRMED" else "MISSING_OR_GAPPED_MINUTES"
        ),
        "event_observed_at_ts_ms": available + FIFTEEN_MIN if status == "CONFIRMED" else (
            horizon if status == "NOT_CONFIRMED" else available + 3 * FIFTEEN_MIN
        ),
        "execution_mode": "NONE",
    }
    if status == "CONFIRMED":
        base.update({
            "confirmation_candle_open_ts_ms": available,
            "confirmation_available_at_ts_ms": available + FIFTEEN_MIN,
            "confirmation_open": 102.0,
            "confirmation_high": 103.0,
            "confirmation_low": 100.0,
            "confirmation_close": 100.5,
            "side": "SHORT",
            "ambiguity_flags": ["CONFIRMATION_CANDLE_OPEN_OUTSIDE_CLOSE_INSIDE"],
            "original_boundary": 101.0,
        })
    return base


class RejectionCandidateAdapterTests(unittest.TestCase):
    def test_strict_rejection_collapses_broad_and_strict_source_rows(self):
        context = rejection_context()
        rows = [rejection_row("broad"), rejection_row("strict")]
        event = build_rejection_candidate_event(rows, context)
        self.assertEqual(event["family"], "SUPPORT_REJECTION")
        self.assertEqual(event["side"], "LONG")
        self.assertEqual(event["boundary_side"], "LOWER")
        self.assertEqual(event["causal_cohort_label"], "STRICT_P25")
        self.assertEqual(event["causal_cohort_memberships"], ["BROAD_P40", "STRICT_P25"])
        self.assertEqual(event["source_definition_rows"], ["BROAD_P40", "STRICT_P25"])
        self.assertEqual(len(event["source_event_row_ids"]), 2)
        self.assertEqual(event["candidate_state"], "PENDING_FIRST_MINUTE")
        self.assertIsNotNone(event["candidate_source_observed_event_id"])
        self.assertIsNone(event["candidate_available_event_id"])
        self.assertEqual(event["repeated_signal_group_id"],
                         f"BTC|rejection|lower|snapshot_{BASE // FOUR_HOURS}|segment_2")
        validate_candidate_event(event)

    def test_rejection_becomes_eligible_only_after_exact_first_minute(self):
        signal_close = BASE + 45 * 60_000
        event = build_rejection_candidate_event(
            [rejection_row("broad"), rejection_row("strict")],
            rejection_context(),
            first_minute_status="PRESENT",
            first_minute_observed_at_ts_ms=signal_close + 60_000,
        )
        self.assertEqual(event["candidate_state"], "ELIGIBLE")
        self.assertEqual(event["candidate_status"], "ELIGIBLE_FOR_FURTHER_VALIDATION")
        self.assertEqual(event["first_eligible_minute_open_ts_ms"], signal_close)
        self.assertEqual(event["first_eligible_execution_bar_open_ts_ms"], signal_close)
        self.assertIsNotNone(event["candidate_available_event_id"])

    def test_broad_only_rejection_keeps_only_broad_membership(self):
        event = build_rejection_candidate_event(
            [rejection_row("broad")],
            rejection_context(width=2.0),
        )
        self.assertEqual(event["causal_cohort_label"], "BROAD_ONLY")
        self.assertEqual(event["causal_cohort_memberships"], ["BROAD_P40"])
        self.assertEqual(event["source_definition_rows"], ["BROAD_P40"])

    def test_pending_rejection_resolves_only_on_exact_first_minute(self):
        pending = build_rejection_candidate_event(
            [rejection_row("broad"), rejection_row("strict")],
            rejection_context(),
        )
        expected = pending["first_eligible_minute_open_ts_ms"]
        eligible = resolve_first_minute_candidate(
            pending, status="PRESENT", observed_at_ts_ms=expected + 60_000
        )
        self.assertEqual(eligible["candidate_state"], "ELIGIBLE")
        self.assertEqual(eligible["first_eligible_minute_status"], "PRESENT")
        censored = resolve_first_minute_candidate(
            pending, status="MISSING", observed_at_ts_ms=expected + 2 * 60_000
        )
        self.assertEqual(censored["candidate_state"], "CENSORED")
        self.assertEqual(
            censored["censoring_reason"],
            "MISSING_OR_GAPPED_FIRST_ELIGIBLE_MINUTE",
        )
        with self.assertRaises(CandidateEventError):
            resolve_first_minute_candidate(
                pending, status="PRESENT", observed_at_ts_ms=expected + 30_000
            )

    def test_strict_rejection_cannot_drop_broad_source_row(self):
        with self.assertRaises(CandidateEventError):
            build_rejection_candidate_event(
                [rejection_row("strict")], rejection_context()
            )

    def test_rejection_confirmation_at_snapshot_endpoint_is_expired(self):
        event = build_rejection_candidate_event(
            [rejection_row("broad", start=BASE + FOUR_HOURS - FIFTEEN_MIN)],
            rejection_context(width=2.0),
        )
        self.assertEqual(event["candidate_state"], "EXPIRED")
        self.assertEqual(event["exclusion_reason"], "SNAPSHOT_EXPIRED_BEFORE_CONFIRMATION")


class BreakoutCandidateAdapterTests(unittest.TestCase):
    def test_breakout_candidate_maps_upper_to_long_and_preserves_lagged_context(self):
        raw = breakout_raw_event()
        event = build_breakout_candidate_event(
            raw,
            first_minute_status="PRESENT",
            first_minute_observed_at_ts_ms=raw["signal_time_ms"] + 60_000,
        )
        self.assertEqual(event["family"], "BREAKOUT_CONTINUATION")
        self.assertEqual(event["boundary_side"], "UPPER")
        self.assertEqual(event["side"], "LONG")
        self.assertEqual(event["regime_definition_version"], "HISTORICAL_BREAKOUT_CONTEXT_V1")
        self.assertEqual(event["threshold_value"], 1.5)
        self.assertEqual(event["causal_cohort_memberships"], ["BROAD_P40", "STRICT_P25"])
        self.assertEqual(event["candidate_state"], "ELIGIBLE")
        self.assertEqual(event["repeated_signal_group_id"],
                         f"BTC|breakout|UPPER|snapshot_{BASE}")

    def test_breakout_above_broad_threshold_is_rejected_not_silently_dropped(self):
        raw = breakout_raw_event(label="ABOVE_BROAD_THRESHOLD", width=3.0)
        event = build_breakout_candidate_event(raw)
        self.assertEqual(event["candidate_state"], "REJECTED")
        self.assertEqual(event["candidate_status"], "REJECTED")
        self.assertEqual(event["exclusion_reason"], "CAUSAL_REGIME_NOT_ELIGIBLE")
        self.assertEqual(event["causal_cohort_memberships"], [])

    def test_breakout_lower_boundary_maps_to_short(self):
        raw = breakout_raw_event(direction="LOWER")
        event = build_breakout_candidate_event(raw)
        self.assertEqual(event["side"], "SHORT")
        self.assertEqual(event["boundary_side"], "LOWER")


class FailedBreakoutCandidateAdapterTests(unittest.TestCase):
    def eligible_source(self):
        raw = breakout_raw_event(direction="UPPER")
        return build_breakout_candidate_event(
            raw,
            first_minute_status="PRESENT",
            first_minute_observed_at_ts_ms=raw["signal_time_ms"] + 60_000,
        )

    def test_confirmed_failed_breakout_inherits_source_identity_and_group(self):
        source = self.eligible_source()
        result = failure_result(source)
        event = build_failed_breakout_candidate_event(
            source, result,
            first_minute_status="PRESENT",
            first_minute_observed_at_ts_ms=result["confirmation_available_at_ts_ms"] + 60_000,
        )
        self.assertEqual(event["family"], "FAILED_BREAKOUT_REVERSAL")
        self.assertEqual(event["side"], "SHORT")
        self.assertEqual(event["source_breakout_candidate_id"], source["candidate_id"])
        self.assertEqual(event["repeated_signal_group_id"], source["repeated_signal_group_id"])
        self.assertEqual(event["candidate_state"], "ELIGIBLE")
        self.assertEqual(event["confirmation_status"], "CONFIRMED")
        self.assertEqual(event["expiry_rule_id"], "SOURCE_BREAKOUT_12H_RETURN_INSIDE_V1")
        self.assertEqual(event["ambiguity_flags"],
                         ["CONFIRMATION_CANDLE_OPEN_OUTSIDE_CLOSE_INSIDE"])

    def test_unconfirmed_failed_breakout_is_expired_not_profitable_or_lost(self):
        source = self.eligible_source()
        result = failure_result(source, "NOT_CONFIRMED")
        event = build_failed_breakout_candidate_event(source, result)
        self.assertEqual(event["candidate_state"], "EXPIRED")
        self.assertEqual(event["candidate_status"], "EXPIRED")
        self.assertEqual(event["exclusion_reason"], "EXPIRED_NO_RETURN_INSIDE_WITHIN_12H")
        self.assertEqual(event["signal_available_at_ts_ms"], None)

    def test_gapped_failed_breakout_is_censored(self):
        source = self.eligible_source()
        result = failure_result(source, "CENSORED")
        event = build_failed_breakout_candidate_event(source, result)
        self.assertEqual(event["candidate_state"], "CENSORED")
        self.assertEqual(event["censoring_reason"], "MISSING_OR_GAPPED_MINUTES")

    def test_failed_breakout_cannot_link_to_ineligible_source(self):
        raw = breakout_raw_event(label="ABOVE_BROAD_THRESHOLD", width=3.0)
        source = build_breakout_candidate_event(raw)
        with self.assertRaises(CandidateEventError):
            build_failed_breakout_candidate_event(source, failure_result(source))

    def test_candidate_ledger_event_ids_are_deterministic(self):
        candidate = "c" * 64
        self.assertEqual(
            candidate_ledger_event_id(candidate, "candidate_available", BASE),
            candidate_ledger_event_id(candidate, "candidate_available", BASE),
        )
        self.assertNotEqual(
            candidate_ledger_event_id(candidate, "candidate_available", BASE),
            candidate_ledger_event_id(candidate, "candidate_disposition", BASE),
        )


if __name__ == "__main__":
    unittest.main()
