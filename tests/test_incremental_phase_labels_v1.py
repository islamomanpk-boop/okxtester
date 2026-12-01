import unittest

import numpy as np
import pandas as pd

from src.incremental_structure_state_v1 import IncrementalStructureState
from src.incremental_er_rv_state_v1 import BAR_MS, IncrementalERVState
from src.incremental_phase_labels_v1 import project_observation
from research.phase1_uptrend_causal_structure_v1 import build_structure_labels as phase1_labels
from research.phase2_downtrend_causal_structure_v1 import build_structure_labels as phase2_labels
from research.phase4_choppy_high_vol_causal_structure_v1 import (
    structure_labels, label_regimes,
)
from research.phase5_transition_expansion_causal_structure_v1 import label_expansions


class IncrementalPhaseProjectionTests(unittest.TestCase):
    def test_all_four_phase_projections_match_frozen_batch_labels(self):
        rng = np.random.default_rng(91)
        n = 640
        close = 100 * np.exp(np.cumsum(rng.normal(0.0002, 0.014, n)))
        high = close + rng.uniform(0.1, 1.5, n)
        low = close - rng.uniform(0.1, 1.5, n)
        ts = np.arange(1, n + 1, dtype=np.int64) * BAR_MS
        bars = pd.DataFrame({
            "ts": ts, "open": close, "high": high, "low": low,
            "close": close, "vol": np.ones(n),
        })
        s4 = structure_labels(high, low, ts, BAR_MS)
        p1 = phase1_labels(high, low, ts, BAR_MS)["state"].tolist()
        p2 = phase2_labels(high, low, ts, BAR_MS)["state"].tolist()
        p4 = label_regimes(bars, s4)["regime_label"].tolist()
        p5 = label_expansions(bars, s4)["regime_label"].tolist()
        structure = IncrementalStructureState("BTC", BAR_MS)
        metrics = IncrementalERVState("BTC")
        actual = []
        for i in range(n):
            so = structure.observe({
                "bar_ts_ms": int(ts[i]), "available_ts_ms": int(ts[i] + BAR_MS),
                "high": float(high[i]), "low": float(low[i]), "close": float(close[i]),
            })
            mo = metrics.observe({
                "bar_ts_ms": int(ts[i]), "available_ts_ms": int(ts[i] + BAR_MS),
                "close": float(close[i]),
            })
            actual.append(project_observation(so, mo))
        self.assertEqual([x["phase4_label"] for x in actual], p4)
        self.assertEqual([x["phase5_label"] for x in actual], p5)
        for row, expected1, expected2 in zip(actual, p1, p2):
            self.assertEqual(row["phase1_label"], expected1)
            self.assertEqual(row["phase2_label"], expected2)

    def test_projection_rejects_mismatched_asset_or_timestamps(self):
        structure = {
            "asset": "BTC", "bar_ts_ms": BAR_MS, "available_ts_ms": 2 * BAR_MS,
            "structure_state": "NEUTRAL_STRUCTURE", "observation_status": "OK",
        }
        metrics = {
            "asset": "BTC", "bar_ts_ms": 2 * BAR_MS, "available_ts_ms": 3 * BAR_MS,
            "regime": "INSUFFICIENT_HISTORY", "observation_status": "OK",
        }
        with self.assertRaisesRegex(ValueError, "bar_ts_ms mismatch"):
            project_observation(structure, metrics)

    def test_gap_reset_propagates_and_blocks_regime_label(self):
        structure = IncrementalStructureState("ETH", BAR_MS)
        metrics = IncrementalERVState("ETH")
        outputs = []
        for i in range(30):
            ts = (i + 1) * BAR_MS
            if i >= 15:
                ts += BAR_MS
            close = 100.0 + i * 0.1
            so = structure.observe({
                "bar_ts_ms": ts, "available_ts_ms": ts + BAR_MS,
                "high": close + 2.0, "low": close - 2.0, "close": close,
            })
            mo = metrics.observe({
                "bar_ts_ms": ts, "available_ts_ms": ts + BAR_MS,
                "close": close,
            })
            outputs.append(project_observation(so, mo))
        reset = outputs[15]
        self.assertEqual(reset["observation_status"], "GAP_RESET")
        self.assertEqual(reset["phase4_label"], "INSUFFICIENT_HISTORY")
        self.assertEqual(reset["phase5_label"], "INSUFFICIENT_HISTORY")


if __name__ == "__main__":
    unittest.main()
