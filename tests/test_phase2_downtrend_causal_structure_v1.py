import unittest
import numpy as np
import pandas as pd

from research.phase2_downtrend_causal_structure_v1 import (
    MINUTE_MS,
    aggregate_complete_bars,
    build_structure_labels,
    measure_horizon,
    first_passage,
    build_calendar_coverage,
    overlap_diagnostics,
    summarize,
    summarize_daily_context,
    count_state_runs,
)


class Phase2CausalStructureTests(unittest.TestCase):
    def synthetic_structure(self):
        n = 18
        ts = np.arange(n, dtype=np.int64) * 4 * 60 * MINUTE_MS
        high = np.full(n, 5.0)
        low = np.full(n, 4.0)
        high[2], high[6], high[10], high[14] = 13.0, 12.0, 11.0, 10.0
        low[4], low[8], low[12], low[16] = 3.0, 2.5, 2.0, 1.0
        return high, low, ts

    def test_lower_high_and_lower_low_label_waits_for_confirmation(self):
        high, low, ts = self.synthetic_structure()
        labels = build_structure_labels(high, low, ts, 4 * 60 * MINUTE_MS)
        # The second lower-low pivot (index 8) is not confirmed until bar 10 closes.
        self.assertNotEqual(labels.iloc[9]["state"], "BEARISH_STRUCTURE")
        self.assertEqual(labels.iloc[10]["state"], "BEARISH_STRUCTURE")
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
        low[0] = 80.0  # pre-reference downward spike must not count
        minute = pd.DataFrame({
            "ts": ts, "open": op, "high": high, "low": low,
            "close": op, "vol": np.ones(n),
        })
        result = measure_horizon("BTC", "BTC-DN-0001", 5, minute, 168)
        self.assertIsNone(result["first_down_1pct_minutes"])
        self.assertEqual(result["reference_ts_ms"], int(ts[5]))


    def test_first_passage_uses_downward_as_favourable_and_upward_as_adverse(self):
        ts = np.arange(8, dtype=np.int64) * MINUTE_MS
        high = np.full(8, 100.2)
        low = np.full(8, 99.8)
        low[2] = 94.0
        high[3] = 102.0
        result = first_passage(high, low, ts, 100.0, int(ts[0]), len(ts))
        self.assertEqual(result["first_down_5pct_minutes"], 2)
        self.assertEqual(result["first_up_1pct_minutes"], 3)

    def test_insufficient_structure_runs_count_transitions_not_bars(self):
        states = [
            "INSUFFICIENT_STRUCTURE", "INSUFFICIENT_STRUCTURE",
            "BEARISH_STRUCTURE", "NOT_BEARISH_STRUCTURE",
            "INSUFFICIENT_STRUCTURE", "INSUFFICIENT_STRUCTURE",
            "BEARISH_STRUCTURE", "INSUFFICIENT_STRUCTURE",
        ]
        self.assertEqual(count_state_runs(states, "INSUFFICIENT_STRUCTURE"), 3)

    def test_calendar_coverage_reports_asset_and_period_counts(self):
        episodes = pd.DataFrame([
            {"asset": "BTC", "episode_id": "BTC-1", "start_utc_month": "2026-01",
             "start_utc_quarter": "2026-Q1", "start_utc_week": "2026-W01"},
            {"asset": "ETH", "episode_id": "ETH-1", "start_utc_month": "2026-01",
             "start_utc_quarter": "2026-Q1", "start_utc_week": "2026-W01"},
            {"asset": "BTC", "episode_id": "BTC-2", "start_utc_month": "2026-02",
             "start_utc_quarter": "2026-Q1", "start_utc_week": "2026-W05"},
        ])
        coverage = build_calendar_coverage(episodes)
        jan = coverage[(coverage["period_type"] == "month") & (coverage["period"] == "2026-01")]
        self.assertEqual(len(jan), 2)
        self.assertTrue((jan["all_asset_episode_starts_in_period"] == 2).all())
        self.assertTrue((jan["assets_with_episode_starts_in_period"] == 2).all())

    def test_overlap_diagnostics_counts_cross_asset_overlaps(self):
        episodes = pd.DataFrame([
            {"asset": "BTC", "episode_id": "BTC-1", "start_available_ts_ms": 0,
             "end_available_ts_ms": 10, "start_utc_week": "2026-W01"},
            {"asset": "ETH", "episode_id": "ETH-1", "start_available_ts_ms": 5,
             "end_available_ts_ms": 15, "start_utc_week": "2026-W01"},
            {"asset": "SOL", "episode_id": "SOL-1", "start_available_ts_ms": 20,
             "end_available_ts_ms": 30, "start_utc_week": "2026-W02"},
        ])
        result = overlap_diagnostics(episodes, {"BTC": 40, "ETH": 40, "SOL": 40})
        self.assertEqual(result["cross_asset_overlapping_episode_pairs"], 1)
        self.assertEqual(result["peak_concurrent_bearish_episodes_across_assets"], 2)
        self.assertEqual(result["utc_iso_weeks_with_multiple_assets_starting_episodes"], 1)

    def test_first_passage_hit_rate_uses_complete_horizons_only(self):
        paths = pd.DataFrame([
            {"asset": "BTC", "episode_id": "BTC-1", "horizon_hours": 168,
             "horizon_complete": True, "close_return_pct": 1.0, "mfe_pct": 5.0,
             "mae_pct": 1.0, "minutes_to_mfe": 10, "minutes_to_mae": 20,
             "first_down_5pct_minutes": 10},
            {"asset": "BTC", "episode_id": "BTC-2", "horizon_hours": 168,
             "horizon_complete": True, "close_return_pct": 0.0, "mfe_pct": 2.0,
             "mae_pct": 2.0, "minutes_to_mfe": 30, "minutes_to_mae": 40,
             "first_down_5pct_minutes": None},
            {"asset": "BTC", "episode_id": "BTC-3", "horizon_hours": 168,
             "horizon_complete": False, "close_return_pct": None, "mfe_pct": 4.0,
             "mae_pct": 3.0, "minutes_to_mfe": 50, "minutes_to_mae": 60,
             "first_down_5pct_minutes": 5},
        ])
        result = summarize(paths).iloc[0]
        self.assertEqual(result["first_down_5pct_minutes_complete_hit_count"], 1)
        self.assertEqual(result["first_down_5pct_minutes_complete_denominator"], 2)
        self.assertEqual(result["first_down_5pct_minutes_hit_rate_pct_of_complete_horizons"], 50.0)
        self.assertEqual(result["first_down_5pct_minutes_partial_observed_hit_count"], 1)
        self.assertEqual(result["mfe_pct_median"], 3.5)

    def test_daily_context_is_reported_separately_per_asset(self):
        episodes = pd.DataFrame([
            {"asset": "BTC", "episode_id": "BTC-1", "daily_context": "BEARISH_STRUCTURE"},
            {"asset": "BTC", "episode_id": "BTC-2", "daily_context": "NOT_BEARISH_STRUCTURE"},
            {"asset": "ETH", "episode_id": "ETH-1", "daily_context": "INSUFFICIENT_STRUCTURE"},
        ])
        result = summarize_daily_context(episodes)
        btc = result[result["asset"] == "BTC"]
        self.assertEqual(int(btc["asset_episode_denominator"].iloc[0]), 2)
        self.assertEqual(set(btc["daily_context"]), {"BEARISH_STRUCTURE", "NOT_BEARISH_STRUCTURE"})
        self.assertTrue((btc["pct_of_asset_episodes"] == 50.0).all())

    def test_forward_summary_keeps_daily_context_strata_separate(self):
        paths = pd.DataFrame([
            {"asset": "BTC", "episode_id": "BTC-1", "horizon_hours": 168,
             "horizon_complete": True, "daily_context": "BEARISH_STRUCTURE",
             "close_return_pct": 2.0, "mfe_pct": 5.0, "mae_pct": 1.0,
             "minutes_to_mfe": 10, "minutes_to_mae": 20,
             "first_down_5pct_minutes": 10},
            {"asset": "BTC", "episode_id": "BTC-2", "horizon_hours": 168,
             "horizon_complete": True, "daily_context": "NOT_BEARISH_STRUCTURE",
             "close_return_pct": -2.0, "mfe_pct": 2.0, "mae_pct": 5.0,
             "minutes_to_mfe": 30, "minutes_to_mae": 40,
             "first_down_5pct_minutes": None},
        ])
        result = summarize(paths, by_daily_context=True)
        self.assertEqual(len(result), 2)
        self.assertEqual(set(result["daily_context"]), {"BEARISH_STRUCTURE", "NOT_BEARISH_STRUCTURE"})
        self.assertTrue((result["episodes"] == 1).all())

if __name__ == "__main__":
    unittest.main()
