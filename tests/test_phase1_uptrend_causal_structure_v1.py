import unittest
import numpy as np
import pandas as pd

from research.phase1_uptrend_causal_structure_v1 import (
    MINUTE_MS,
    aggregate_complete_bars,
    build_structure_labels,
    measure_horizon,
)


class Phase1CausalStructureTests(unittest.TestCase):
    def synthetic_structure(self):
        n = 18
        ts = np.arange(n, dtype=np.int64) * 4 * 60 * MINUTE_MS
        high = np.full(n, 5.0)
        low = np.full(n, 3.0)
        high[2], high[6], high[10], high[14] = 10.0, 11.0, 12.0, 13.0
        low[4], low[8], low[12], low[16] = 1.0, 2.0, 2.5, 3.0
        return high, low, ts

    def test_higher_high_and_higher_low_label_waits_for_confirmation(self):
        high, low, ts = self.synthetic_structure()
        labels = build_structure_labels(high, low, ts, 4 * 60 * MINUTE_MS)
        # The second low pivot (index 8) is not confirmed until bar 10 closes.
        self.assertNotEqual(labels.iloc[9]["state"], "BULLISH_STRUCTURE")
        self.assertEqual(labels.iloc[10]["state"], "BULLISH_STRUCTURE")
        self.assertEqual(
            labels.iloc[10]["low_pivot_2_confirmed_ts_ms"],
            int(ts[10] + 4 * 60 * MINUTE_MS),
        )

    def test_future_data_does_not_change_past_label(self):
        high, low, ts = self.synthetic_structure()
        full = build_structure_labels(high, low, ts, 4 * 60 * MINUTE_MS)
        cutoff = 10
        prefix = build_structure_labels(
            high[:cutoff + 1], low[:cutoff + 1], ts[:cutoff + 1],
            4 * 60 * MINUTE_MS,
        )
        self.assertEqual(full.iloc[cutoff]["state"], prefix.iloc[cutoff]["state"])
        self.assertEqual(
            full.iloc[cutoff]["high_pivot_2_confirmed_ts_ms"],
            prefix.iloc[cutoff]["high_pivot_2_confirmed_ts_ms"],
        )

    def test_equal_high_is_not_a_strict_pivot(self):
        n = 9
        ts = np.arange(n, dtype=np.int64) * 4 * 60 * MINUTE_MS
        high = np.full(n, 5.0)
        low = np.full(n, 3.0)
        high[2] = 10.0
        high[3] = 10.0  # tie invalidates the candidate at index 2
        labels = build_structure_labels(high, low, ts, 4 * 60 * MINUTE_MS)
        self.assertIsNone(labels.iloc[4]["high_pivot_2_ts_ms"])
        self.assertEqual(labels.iloc[4]["state"], "INSUFFICIENT_STRUCTURE")

    def test_only_complete_aggregation_buckets_are_retained(self):
        n = 241
        df = pd.DataFrame({
            "ts": np.arange(n, dtype=np.int64) * MINUTE_MS,
            "open": np.full(n, 10.0),
            "high": np.full(n, 11.0),
            "low": np.full(n, 9.0),
            "close": np.full(n, 10.0),
            "vol": np.ones(n),
        })
        bars = aggregate_complete_bars(df, 240)
        self.assertEqual(len(bars), 1)
        self.assertEqual(int(bars.iloc[0]["source_count"]), 240)

    def test_first_passage_does_not_scan_before_episode_reference(self):
        n = 20
        ts = np.arange(n, dtype=np.int64) * MINUTE_MS
        op = np.full(n, 100.0)
        high = np.full(n, 100.5)
        low = np.full(n, 99.5)
        high[0] = 120.0  # pre-reference spike must not count
        minute = pd.DataFrame({
            "ts": ts, "open": op, "high": high, "low": low,
            "close": op, "vol": np.ones(n),
        })
        result = measure_horizon("BTC", "BTC-UP-0001", 5, minute, 168)
        self.assertIsNone(result["first_up_1pct_minutes"])
        self.assertEqual(result["reference_ts_ms"], int(ts[5]))

if __name__ == "__main__":
    unittest.main()
