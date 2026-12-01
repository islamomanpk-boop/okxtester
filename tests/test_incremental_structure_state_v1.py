import copy
import unittest

import numpy as np

from src.incremental_structure_state_v1 import IncrementalStructureState
from research.phase1_uptrend_causal_structure_v1 import build_structure_labels as phase1_labels
from research.phase2_downtrend_causal_structure_v1 import build_structure_labels as phase2_labels
from research.phase4_choppy_high_vol_causal_structure_v1 import structure_labels

H4 = 4 * 60 * 60 * 1000


def make_bars(n=80, interval=H4, seed=23):
    rng = np.random.default_rng(seed)
    close = 100 + np.cumsum(rng.normal(0, 1.2, n))
    high = close + rng.uniform(0.2, 2.0, n)
    low = close - rng.uniform(0.2, 2.0, n)
    ts = np.arange(1, n + 1, dtype=np.int64) * interval
    bars = [{
        "bar_ts_ms": int(ts[i]),
        "available_ts_ms": int(ts[i] + interval),
        "high": float(high[i]), "low": float(low[i]), "close": float(close[i]),
    } for i in range(n)]
    return bars, high, low, ts


class IncrementalStructureStateTests(unittest.TestCase):
    def test_incremental_labels_and_pivot_times_match_frozen_batch(self):
        bars, high, low, ts = make_bars()
        expected = structure_labels(high, low, ts, H4)
        state = IncrementalStructureState("BTC", H4)
        actual = [state.observe(bar) for bar in bars]
        self.assertEqual([x["structure_state"] for x in actual],
                         expected["structure_state"].tolist())
        for key in (
            "high_pivot_1_ts_ms", "high_pivot_2_ts_ms",
            "high_pivot_1_confirmed_ts_ms", "high_pivot_2_confirmed_ts_ms",
            "low_pivot_1_ts_ms", "low_pivot_2_ts_ms",
            "low_pivot_1_confirmed_ts_ms", "low_pivot_2_confirmed_ts_ms",
        ):
            for actual_value, expected_value in zip((x[key] for x in actual), expected[key].tolist()):
                if np.isnan(expected_value):
                    self.assertIsNone(actual_value)
                else:
                    self.assertEqual(actual_value, int(expected_value))

    def test_phase1_and_phase2_projections_match_frozen_batch_labels(self):
        bars, high, low, ts = make_bars()
        state = IncrementalStructureState("ETH", H4)
        actual = [state.observe(x) for x in bars]
        p1 = phase1_labels(high, low, ts, H4)["state"].tolist()
        p2 = phase2_labels(high, low, ts, H4)["state"].tolist()
        for row, bullish, bearish in zip(actual, p1, p2):
            label = row["structure_state"]
            expected_bullish = ("INSUFFICIENT_STRUCTURE" if label == "INSUFFICIENT_STRUCTURE"
                                else "BULLISH_STRUCTURE" if label == "BULLISH_STRUCTURE"
                                else "NOT_BULLISH_STRUCTURE")
            expected_bearish = ("INSUFFICIENT_STRUCTURE" if label == "INSUFFICIENT_STRUCTURE"
                                else "BEARISH_STRUCTURE" if label == "BEARISH_STRUCTURE"
                                else "NOT_BEARISH_STRUCTURE")
            self.assertEqual(bullish, expected_bullish)
            self.assertEqual(bearish, expected_bearish)

    def test_daily_interval_is_supported(self):
        interval = 86_400_000
        bars, _, _, _ = make_bars(n=40, interval=interval)
        state = IncrementalStructureState("AVAX", interval)
        outputs = [state.observe(x) for x in bars]
        self.assertEqual(outputs[-1]["available_ts_ms"], bars[-1]["available_ts_ms"])

    def test_strict_equal_high_and_low_ties_do_not_create_pivots(self):
        state = IncrementalStructureState("BTC", H4)
        highs = [5, 6, 10, 10, 5, 5, 5]
        lows = [4, 3, 1, 1, 4, 4, 4]
        outputs = []
        for i, (high, low) in enumerate(zip(highs, lows), 1):
            ts = i * H4
            outputs.append(state.observe({
                "bar_ts_ms": ts, "available_ts_ms": ts + H4,
                "high": float(high), "low": float(low), "close": 5.0,
            }))
        self.assertIsNone(outputs[-1]["high_pivot_2_ts_ms"])
        self.assertIsNone(outputs[-1]["low_pivot_2_ts_ms"])

    def test_confirmation_waits_for_exactly_two_right_bars(self):
        n, interval = 9, H4
        high = np.array([5, 6, 10, 6, 5, 5, 5, 5, 5], dtype=float)
        low = np.array([3, 4, 5, 4, 3, 3, 3, 3, 3], dtype=float)
        state = IncrementalStructureState("ETH", interval)
        outputs = []
        for i in range(n):
            ts = (i + 1) * interval
            outputs.append(state.observe({
                "bar_ts_ms": ts, "available_ts_ms": ts + interval,
                "high": float(high[i]), "low": float(low[i]), "close": 5.0,
            }))
        self.assertIsNone(outputs[3]["high_pivot_2_ts_ms"])
        self.assertEqual(outputs[4]["high_pivot_2_ts_ms"], 3 * interval)
        self.assertEqual(outputs[4]["high_pivot_2_confirmed_ts_ms"], 6 * interval)

    def test_future_bars_do_not_change_past_observation(self):
        bars, _, _, _ = make_bars()
        full = IncrementalStructureState("SOL", H4)
        full_out = [full.observe(x) for x in bars]
        cutoff = 31
        prefix = IncrementalStructureState("SOL", H4)
        prefix_out = [prefix.observe(x) for x in bars[:cutoff + 1]]
        self.assertEqual(full_out[cutoff], prefix_out[cutoff])

    def test_checkpoint_restore_is_bitwise_deterministic(self):
        bars, _, _, _ = make_bars()
        original = IncrementalStructureState("DOGE", H4)
        before = [original.observe(x) for x in bars[:47]]
        restored = IncrementalStructureState.restore(
            original.checkpoint(), expected_asset="DOGE", expected_interval_ms=H4
        )
        a = [original.observe(x) for x in bars[47:]]
        b = [restored.observe(x) for x in bars[47:]]
        self.assertEqual(a, b)
        self.assertEqual(before[-1]["bar_ts_ms"], bars[46]["bar_ts_ms"])

    def test_duplicate_is_idempotent_but_conflict_and_out_of_order_fail(self):
        bars, _, _, _ = make_bars(8)
        state = IncrementalStructureState("AVAX", H4)
        first = state.observe(bars[0])
        self.assertEqual(state.observe(bars[0]), first)
        conflict = dict(bars[0], high=bars[0]["high"] + 1.0)
        with self.assertRaisesRegex(ValueError, "conflicting duplicate"):
            state.observe(conflict)
        state.observe(bars[1])
        with self.assertRaisesRegex(ValueError, "out-of-order"):
            state.observe(bars[0])

    def test_gap_resets_pivots_and_marks_observation(self):
        bars, _, _, _ = make_bars(30)
        state = IncrementalStructureState("BTC", H4)
        for bar in bars[:20]:
            state.observe(bar)
        gap_bar = dict(bars[21])
        output = state.observe(gap_bar)
        self.assertEqual(output["observation_status"], "GAP_RESET")
        self.assertEqual(output["structure_state"], "INSUFFICIENT_STRUCTURE")
        self.assertIsNone(output["high_pivot_1_ts_ms"])
        self.assertIsNone(output["low_pivot_1_ts_ms"])

    def test_checkpoint_tampering_and_wrong_asset_are_rejected(self):
        bars, _, _, _ = make_bars(20)
        state = IncrementalStructureState("ETH", H4)
        for bar in bars:
            state.observe(bar)
        checkpoint = state.checkpoint()
        with self.assertRaisesRegex(ValueError, "asset mismatch"):
            IncrementalStructureState.restore(checkpoint, expected_asset="BTC")
        tampered = copy.deepcopy(checkpoint)
        tampered["window"][-1]["close"] += 0.01
        with self.assertRaisesRegex(ValueError, "integrity hash"):
            IncrementalStructureState.restore(tampered)

    def test_invalid_geometry_is_rejected(self):
        state = IncrementalStructureState("SOL", H4)
        with self.assertRaisesRegex(ValueError, "OHLC geometry"):
            state.observe({
                "bar_ts_ms": H4, "available_ts_ms": 2 * H4,
                "high": 9.0, "low": 10.0, "close": 9.5,
            })


if __name__ == "__main__":
    unittest.main()
