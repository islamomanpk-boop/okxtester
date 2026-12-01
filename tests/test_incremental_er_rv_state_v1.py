import copy
import unittest

import numpy as np

from src.incremental_er_rv_state_v1 import BAR_MS, IncrementalERVState
from research.phase4_choppy_high_vol_causal_structure_v1 import regime_metrics


class IncrementalERVStateTests(unittest.TestCase):
    def make_bars(self, n=620, seed=41):
        rng = np.random.default_rng(seed)
        closes = 100 * np.exp(np.cumsum(rng.normal(0.0001, 0.012, n)))
        bars = [{
            "bar_ts_ms": int((i + 1) * BAR_MS),
            "available_ts_ms": int((i + 2) * BAR_MS),
            "close": float(closes[i]),
        } for i in range(n)]
        return bars, closes

    def test_incremental_er_rv_prior_q75_matches_frozen_batch(self):
        bars, closes = self.make_bars()
        expected = regime_metrics(closes)
        state = IncrementalERVState("BTC")
        actual = [state.observe(x) for x in bars]
        self.assertEqual(actual[563]["regime"], "INSUFFICIENT_HISTORY")
        self.assertEqual(actual[564]["regime"], "READY")
        self.assertEqual(actual[564]["prior_rv_count"], 540)
        for i, row in enumerate(actual):
            for field, expected_field in (
                ("er", "er"), ("rv", "rv"),
                ("rv_threshold", "rv_threshold"),
                ("rv_percentile_rank", "rv_percentile_rank"),
            ):
                target = expected.iloc[i][expected_field]
                if np.isnan(target):
                    self.assertIsNone(row[field], f"{field} at {i}")
                else:
                    self.assertAlmostEqual(row[field], float(target), delta=1e-12,
                                           msg=f"{field} at {i}")
            self.assertEqual(row["regime"], expected.iloc[i]["regime"])

    def test_checkpoint_restore_matches_uninterrupted_stream(self):
        bars, _ = self.make_bars()
        original = IncrementalERVState("ETH")
        for bar in bars[:590]:
            original.observe(bar)
        restored = IncrementalERVState.restore(original.checkpoint(), expected_asset="ETH")
        a = [original.observe(x) for x in bars[590:]]
        b = [restored.observe(x) for x in bars[590:]]
        self.assertEqual(a, b)

    def test_gap_resets_all_rolling_history_and_threshold_seed(self):
        bars, _ = self.make_bars()
        state = IncrementalERVState("SOL")
        for bar in bars[:580]:
            state.observe(bar)
        gap_bar = dict(bars[581])
        out = state.observe(gap_bar)
        self.assertEqual(out["observation_status"], "GAP_RESET")
        self.assertEqual(out["regime"], "INSUFFICIENT_HISTORY")
        self.assertEqual(out["prior_rv_count"], 0)
        self.assertIsNone(out["rv_threshold"])

    def test_duplicate_idempotency_and_order_guards(self):
        bars, _ = self.make_bars(40)
        state = IncrementalERVState("DOGE")
        first = state.observe(bars[0])
        self.assertEqual(state.observe(bars[0]), first)
        with self.assertRaisesRegex(ValueError, "conflicting duplicate"):
            state.observe(dict(bars[0], close=bars[0]["close"] + 1))
        state.observe(bars[1])
        with self.assertRaisesRegex(ValueError, "out-of-order"):
            state.observe(bars[0])

    def test_checkpoint_tampering_and_asset_mismatch_fail_closed(self):
        bars, _ = self.make_bars(50)
        state = IncrementalERVState("AVAX")
        for bar in bars:
            state.observe(bar)
        checkpoint = state.checkpoint()
        with self.assertRaisesRegex(ValueError, "asset mismatch"):
            IncrementalERVState.restore(checkpoint, expected_asset="BTC")
        altered = copy.deepcopy(checkpoint)
        altered["prior_rv"][0] += 0.001
        with self.assertRaisesRegex(ValueError, "integrity hash"):
            IncrementalERVState.restore(altered)


if __name__ == "__main__":
    unittest.main()
