import math
import unittest

from src.expanding_prior_threshold_v1 import (
    ExpandingPriorThresholdState,
    FOUR_HOURS_MS,
    POPULATION_ID,
    POLICY_ID,
)


class ExpandingPriorThresholdTests(unittest.TestCase):
    def add_contexts(self, state, count, start=1):
        for index in range(start, start + count):
            state.observe_context(index * FOUR_HOURS_MS, float(index), 16)

    def test_179_prior_contexts_is_warmup_180_is_first_threshold(self):
        state = ExpandingPriorThresholdState("BTC")
        self.add_contexts(state, 179)
        self.assertIsNone(state.threshold_for(180 * FOUR_HOURS_MS))
        state.observe_context(180 * FOUR_HOURS_MS, 180.0, 16)
        result = state.threshold_for(181 * FOUR_HOURS_MS)
        self.assertIsNotNone(result)
        self.assertEqual(result["prior_context_count"], 180)
        self.assertEqual(result["prior_15m_row_count"], 2880)

    def test_expanding_policy_uses_all_prior_unique_contexts(self):
        state = ExpandingPriorThresholdState("ETH")
        self.add_contexts(state, 181)
        result = state.threshold_for(182 * FOUR_HOURS_MS)
        self.assertEqual(result["policy"], POLICY_ID)
        self.assertEqual(result["population"], POPULATION_ID)
        self.assertEqual(result["prior_context_count"], 181)
        self.assertEqual(result["first_prior_context_ms"], FOUR_HOURS_MS)
        self.assertEqual(result["last_prior_context_ms"], 181 * FOUR_HOURS_MS)
        self.assertAlmostEqual(result["p25"], 46.0)
        self.assertAlmostEqual(result["p40"], 73.0)

    def test_current_context_is_not_in_its_own_threshold(self):
        state = ExpandingPriorThresholdState("SOL")
        self.add_contexts(state, 180)
        result = state.threshold_for(181 * FOUR_HOURS_MS)
        self.assertEqual(result["prior_context_count"], 180)
        self.assertLess(result["last_prior_context_ms"], result["snapshot_ms"])
        self.assertNotEqual(result["p25"], 100000.0)

    def test_incomplete_15m_context_is_not_added_to_calibration(self):
        state = ExpandingPriorThresholdState("DOGE")
        self.add_contexts(state, 180)
        self.assertFalse(state.observe_context(181 * FOUR_HOURS_MS, 9999.0, 15))
        self.assertEqual(state.prior_context_count, 180)
        result = state.threshold_for(182 * FOUR_HOURS_MS)
        self.assertEqual(result["prior_context_count"], 180)
        self.assertEqual(result["last_prior_context_ms"], 180 * FOUR_HOURS_MS)

    def test_restart_round_trip_preserves_thresholds(self):
        state = ExpandingPriorThresholdState("AVAX")
        self.add_contexts(state, 183)
        before = state.threshold_for(184 * FOUR_HOURS_MS)
        restored = ExpandingPriorThresholdState.from_dict(state.to_dict())
        after = restored.threshold_for(184 * FOUR_HOURS_MS)
        self.assertEqual(before, after)

    def test_duplicate_or_out_of_order_observations_fail_closed(self):
        state = ExpandingPriorThresholdState("BTC")
        state.observe_context(2 * FOUR_HOURS_MS, 2.0, 16)
        with self.assertRaises(ValueError):
            state.observe_context(2 * FOUR_HOURS_MS, 2.0, 16)
        with self.assertRaises(ValueError):
            state.observe_context(FOUR_HOURS_MS, 1.0, 16)

    def test_non_finite_width_and_invalid_alignment_fail_closed(self):
        state = ExpandingPriorThresholdState("BTC")
        with self.assertRaises(ValueError):
            state.observe_context(FOUR_HOURS_MS, math.nan, 16)
        with self.assertRaises(ValueError):
            state.observe_context(FOUR_HOURS_MS + 1, 1.0, 16)
        with self.assertRaises(ValueError):
            state.threshold_for(FOUR_HOURS_MS + 1)

    def test_state_rejects_future_or_unordered_checkpoint_rows(self):
        state = ExpandingPriorThresholdState("BTC")
        payload = state.to_dict()
        payload["prior_contexts"] = [
            {"snapshot_ms": 2 * FOUR_HOURS_MS, "calibration_width_pct": 2.0},
            {"snapshot_ms": FOUR_HOURS_MS, "calibration_width_pct": 1.0},
        ]
        payload["last_observed_snapshot_ms"] = 2 * FOUR_HOURS_MS
        with self.assertRaises(ValueError):
            ExpandingPriorThresholdState.from_dict(payload)


if __name__ == "__main__":
    unittest.main()
