import sys
import unittest
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
import phase3_resistance_rejection_strategy_test_v1 as strategy


class SyntheticBars:
    def __init__(self, rows):
        self.ts = array("q", [r[0] for r in rows])
        self.o = array("d", [r[1] for r in rows])
        self.h = array("d", [r[2] for r in rows])
        self.l = array("d", [r[3] for r in rows])
        self.c = array("d", [r[4] for r in rows])

    def index(self, ts):
        from bisect import bisect_left
        return bisect_left(self.ts, ts)


class StopTargetExecutionAccountingTests(unittest.TestCase):
    def run_one(self, row, stop=101.0, target=99.0):
        bars = SyntheticBars([row])
        return strategy.simulate(bars, 0, row[0], row[1], stop, target, 1000.0)

    def test_same_minute_stop_and_target_collision_is_stop_first(self):
        result = self.run_one((0, 100.0, 101.2, 98.8, 100.0))
        self.assertEqual(result["exit_reason"], "STOP")
        self.assertEqual(result["raw_exit"], 101.0)

    def test_stop_gap_uses_adverse_bar_open_not_stop_price(self):
        # Entry candle stays below the stop; the following candle gaps above it.
        bars = SyntheticBars([
            (0, 100.0, 100.4, 99.6, 100.1),
            (60_000, 102.0, 102.5, 101.5, 102.1),
        ])
        result = strategy.simulate(bars, 0, 0, 100.0, 101.0, 99.0, 1000.0)
        self.assertEqual(result["exit_reason"], "STOP_GAP")
        self.assertEqual(result["raw_exit"], 102.0)
        self.assertGreater(result["raw_exit"], result["stop_price"])

    def test_target_gap_is_capped_at_target_not_assumed_better_open(self):
        result = self.run_one((0, 98.0, 100.0, 97.5, 98.5))
        self.assertEqual(result["exit_reason"], "TARGET_GAP")
        self.assertEqual(result["raw_exit"], 99.0)
        self.assertGreater(result["raw_exit"], 98.0)

    def test_entry_and_exit_slippage_are_adverse_for_short(self):
        result = self.run_one((0, 100.0, 100.5, 98.8, 99.0))
        slip = strategy.SLIPPAGE_BPS / 10000.0
        self.assertAlmostEqual(result["entry_fill"], result["raw_entry"] * (1 - slip))
        self.assertAlmostEqual(result["exit_fill"], result["raw_exit"] * (1 + slip))
        self.assertGreater(result["slippage_cost"], 0)

    def test_fees_apply_to_both_entry_and_exit_fills(self):
        result = self.run_one((0, 100.0, 100.5, 98.8, 99.0))
        expected = strategy.FEE_RATE * result["quantity"] * (
            result["entry_fill"] + result["exit_fill"]
        )
        self.assertAlmostEqual(result["fees"], expected, places=10)
        self.assertGreater(result["fees"], 0)

    def test_net_pnl_reconciles_gross_less_slippage_and_fees(self):
        result = self.run_one((0, 100.0, 100.5, 98.8, 99.0))
        expected = result["gross_pnl"] - result["slippage_cost"] - result["fees"]
        self.assertAlmostEqual(result["net_pnl_before_funding"], expected, places=10)


if __name__ == "__main__":
    unittest.main()
