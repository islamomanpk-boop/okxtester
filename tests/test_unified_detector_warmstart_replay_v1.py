import copy
import unittest

import numpy as np

from src.unified_detector_warmstart_replay_v1 import DetectorReplayCollector, audit_asset
from src.unified_historical_replay_v1 import TIMEFRAMES
from src.incremental_phase_context_v1 import DAY_MS
from src.incremental_er_rv_state_v1 import BAR_MS


def bar(open_ts, interval, close, source_hash):
    return {
        "bar_open_ts_ms": int(open_ts),
        "available_ts_ms": int(open_ts + interval),
        "high": float(close + 1.5),
        "low": float(close - 1.5),
        "close": float(close),
        "source_manifest_sha256": source_hash,
    }


class DetectorWarmstartReplayTests(unittest.TestCase):
    def build_confirmed_only_fixture(self):
        collector = DetectorReplayCollector()
        rng = np.random.default_rng(2026)
        close = 100.0
        daily_close = 200.0
        for i in range(1, 901):
            if i == 100:  # one missing 4H bucket, representing a confirmed-minute gap
                continue
            close *= float(np.exp(rng.normal(0.0001, 0.009)))
            completed = {"15m": None, "4h": bar(i * BAR_MS, BAR_MS, close, "a" * 64), "1d": None}
            available = (i + 1) * BAR_MS
            if available % DAY_MS == 0:
                day = available // DAY_MS - 1
                if day >= 1 and day != 16:  # the affected daily interval is not emitted
                    daily_close *= float(np.exp(rng.normal(0.0002, 0.02)))
                    completed["1d"] = bar(day * DAY_MS, DAY_MS, daily_close, "b" * 64)
            collector("BTC", completed)
        return collector

    def test_gap_aware_historical_batch_reference_matches_incremental_stream(self):
        collector = self.build_confirmed_only_fixture()
        result = audit_asset(
            "BTC", collector.bars_4h["BTC"], collector.bars_1d["BTC"],
            collector.observations["BTC"],
        )
        self.assertTrue(result["historical_parity_pass"], result["first_mismatch_examples"])
        self.assertEqual(result["mismatch_count"], 0)
        self.assertEqual(result["four_hour_gap_reset_count"], 1)
        self.assertEqual(result["observation_count"], result["complete_4h_bars"])
        self.assertGreater(result["phase4_label_counts"].get("INSUFFICIENT_HISTORY", 0), 0)

    def test_reference_audit_detects_a_changed_label(self):
        collector = self.build_confirmed_only_fixture()
        observations = copy.deepcopy(collector.observations["BTC"])
        observations[25]["phase1_label"] = "FORGED_LABEL"
        result = audit_asset("BTC", collector.bars_4h["BTC"], collector.bars_1d["BTC"], observations)
        self.assertFalse(result["historical_parity_pass"])
        self.assertGreater(result["mismatch_counts_by_field"]["phase1_label"], 0)


if __name__ == "__main__":
    unittest.main()
