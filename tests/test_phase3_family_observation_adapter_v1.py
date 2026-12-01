import unittest

from src.phase3_family_observation_adapter_v1 import (
    FamilyAdapterError,
    adapt_breakout_observation,
    adapt_failed_breakout_observation,
    adapt_four_family_observations,
    adapt_rejection_observation,
)

T = 1_800_000_000_000


class FamilyObservationAdapterTests(unittest.TestCase):
    def rejection(self, direction):
        return {
            "asset": "BTC", "direction": direction.lower(),
            "snapshot_index": 10, "segment_id": 2, "test_rank": 1,
            "test_start_ts_ms": T, "first_strong_rejection_ts_ms": T + 900_000,
        }

    def breakout(self, direction):
        return {
            "event_type": "RAW_BREAKOUT_CROSSING", "event_id": "a" * 64,
            "asset": "BTC", "direction": direction,
            "source_context_snapshot_ms": T,
            "signal_candle_open_ts_ms": T + 900_000,
            "signal_candle_close_ts_ms": T + 1_800_000,
            "signal_available_at_ts_ms": T + 1_800_000,
            "causal_cohort_label": "THRESHOLD_WARMUP",
        }

    def failed(self, direction):
        return {
            "event_type": "FAILED_BREAKOUT_OBSERVATION",
            "source_breakout_candidate_id": "b" * 64,
            "source_breakout_source_event_id": "c" * 64,
            "asset": "BTC", "source_direction": direction,
            "signal_time_ms": T + 1_800_000,
            "signal_available_at_ts_ms": T + 1_800_000,
            "repeated_signal_group_id": f"BTC|breakout|{direction}|snapshot_{T}",
            "confirmation_status": "CONFIRMED",
            "confirmation_available_at_ts_ms": T + 3_600_000,
            "disposition_reason": None,
        }

    def test_rejection_upper_and_lower_map_to_resistance_and_support(self):
        upper = adapt_rejection_observation(self.rejection("UPPER"))
        lower = adapt_rejection_observation(self.rejection("LOWER"))
        self.assertEqual((upper["family"], upper["boundary_side"], upper["side"]),
                         ("RESISTANCE_REJECTION", "UPPER", "SHORT"))
        self.assertEqual((lower["family"], lower["boundary_side"], lower["side"]),
                         ("SUPPORT_REJECTION", "LOWER", "LONG"))
        self.assertEqual(upper["repeated_signal_group_id"],
                         "BTC|rejection|upper|snapshot_10|segment_2")

    def test_breakout_upper_and_lower_keep_frozen_direction_mapping(self):
        upper = adapt_breakout_observation(self.breakout("UPPER"))
        lower_event = self.breakout("LOWER")
        lower_event["event_id"] = "d" * 64
        lower = adapt_breakout_observation(lower_event)
        self.assertEqual((upper["family"], upper["side"]), ("BREAKOUT_CONTINUATION", "LONG"))
        self.assertEqual((lower["family"], lower["side"]), ("BREAKOUT_CONTINUATION", "SHORT"))
        self.assertEqual(upper["repeated_signal_group_id"],
                         f"BTC|breakout|UPPER|snapshot_{T}")

    def test_failed_breakout_inherits_source_and_reverses_side(self):
        upper = adapt_failed_breakout_observation(self.failed("UPPER"))
        lower = adapt_failed_breakout_observation(self.failed("LOWER"))
        self.assertEqual((upper["family"], upper["side"]), ("FAILED_BREAKOUT_REVERSAL", "SHORT"))
        self.assertEqual((lower["family"], lower["side"]), ("FAILED_BREAKOUT_REVERSAL", "LONG"))
        self.assertEqual(upper["source_candidate_id"], "b" * 64)
        self.assertEqual(upper["source_event_id"], "c" * 64)

    def test_unified_adapter_emits_all_four_families_without_candidates_or_execution(self):
        failure = self.failed("UPPER")
        failure["source_breakout_candidate_id"] = "e" * 64
        failure["source_breakout_source_event_id"] = "f" * 64
        rows = adapt_four_family_observations(
            rejection_events=[self.rejection("UPPER"), self.rejection("LOWER")],
            breakout_events=[self.breakout("UPPER")],
            failed_breakout_events=[failure],
        )
        self.assertEqual({x["family"] for x in rows}, {
            "SUPPORT_REJECTION", "RESISTANCE_REJECTION",
            "BREAKOUT_CONTINUATION", "FAILED_BREAKOUT_REVERSAL",
        })
        self.assertTrue(all(x["candidate_created"] is False for x in rows))
        self.assertTrue(all(x["execution_mode"] == "NONE" for x in rows))
        self.assertTrue(all(x["orders_created"] is False and x["fills_created"] is False
                            and x["pnl_created"] is False for x in rows))

    def test_historical_origin_and_wrong_event_types_fail_closed(self):
        with self.assertRaises(ValueError):
            adapt_rejection_observation(self.rejection("UPPER"),
                                        event_origin="HISTORICAL_BOOTSTRAP")
        with self.assertRaises(FamilyAdapterError):
            adapt_breakout_observation({"event_type": "SOMETHING_ELSE"})
        with self.assertRaises(FamilyAdapterError):
            adapt_failed_breakout_observation({"event_type": "OTHER"})


if __name__ == "__main__":
    unittest.main()
