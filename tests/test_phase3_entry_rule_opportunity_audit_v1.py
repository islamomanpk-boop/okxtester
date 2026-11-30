import csv
import tempfile
import unittest
from pathlib import Path

from research.phase3_entry_rule_opportunity_audit_v1 import (
    MinuteBars, confirmation_entry, family_invalidated, limit_opportunity,
    percentile, side_adjusted_distance_bps,
)


class EntryOpportunityAuditTests(unittest.TestCase):
    def make_bars(self, rows):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "bars.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["ts", "open", "high", "low", "close", "vol"])
            for row in rows:
                writer.writerow([*row, 1])
        return MinuteBars(path)

    def candidate(self, family="SUPPORT_REJECTION", side="LONG", boundary_side="LOWER"):
        return {
            "family": family, "side": side, "boundary_side": boundary_side,
            "frozen_upper_boundary": "110", "frozen_lower_boundary": "100",
        }

    def test_side_adjusted_price_distance_sign(self):
        self.assertAlmostEqual(side_adjusted_distance_bps(101, 100, "LONG"), 100)
        self.assertAlmostEqual(side_adjusted_distance_bps(99, 100, "SHORT"), 100)
        self.assertAlmostEqual(side_adjusted_distance_bps(99, 100, "LONG"), -100)
        self.assertAlmostEqual(side_adjusted_distance_bps(101, 100, "SHORT"), -100)

    def test_percentile_interpolation(self):
        self.assertAlmostEqual(percentile([0, 10, 20, 30], 50), 15)
        self.assertEqual(percentile([], 50), None)

    def test_family_aware_invalidation(self):
        self.assertTrue(family_invalidated(self.candidate(), 99.9))
        self.assertTrue(family_invalidated(
            self.candidate("RESISTANCE_REJECTION", "SHORT", "UPPER"), 110.1))
        self.assertTrue(family_invalidated(
            self.candidate("BREAKOUT_CONTINUATION", "LONG", "UPPER"), 100.0))
        self.assertTrue(family_invalidated(
            self.candidate("BREAKOUT_CONTINUATION", "SHORT", "LOWER"), 100.0))
        self.assertTrue(family_invalidated(
            self.candidate("FAILED_BREAKOUT_REVERSAL", "SHORT", "UPPER"), 110.1))
        self.assertTrue(family_invalidated(
            self.candidate("FAILED_BREAKOUT_REVERSAL", "LONG", "LOWER"), 99.9))

    def test_limit_touch_without_open_through(self):
        bars = self.make_bars([
            (900000, 100, 101, 99.5, 100),
            (960000, 100, 100.5, 98.9, 99.8),
        ])
        result = limit_opportunity(bars, self.candidate(), 99.0, 0, 1020000)
        self.assertEqual(result["status"], "TOUCH_OPPORTUNITY")
        self.assertFalse(result["gap_crossed"])
        self.assertEqual(result["touch_ts_ms"], 960000)

    def test_limit_open_through_is_not_claimed_as_fill(self):
        bars = self.make_bars([
            (900000, 98.5, 100.2, 98, 100.1),
        ])
        result = limit_opportunity(bars, self.candidate(), 99.0, 0, 960000)
        self.assertEqual(result["status"], "TOUCH_OPPORTUNITY")
        self.assertTrue(result["gap_crossed"])
        self.assertEqual(result["ambiguity"], "OPEN_THROUGH_LIMIT")

    def test_invalidation_without_touch(self):
        bars = self.make_bars([
            (900000, 100.5, 101, 99.8, 99.9),
        ])
        result = limit_opportunity(bars, self.candidate(), 98.0, 0, 960000)
        self.assertEqual(result["status"], "INVALIDATED_NO_TOUCH")

    def test_gap_before_touch_is_censored(self):
        bars = self.make_bars([
            (900000, 100, 101, 99.5, 100),
            (1020000, 100, 101, 98.5, 100),
        ])
        result = limit_opportunity(bars, self.candidate(), 99.0, 0, 1080000)
        self.assertEqual(result["status"], "CENSORED_DATA_GAP")

    def test_completed_three_minute_confirmation(self):
        bars = self.make_bars([
            (900000, 100, 100.5, 99.8, 100.1),
            (960000, 100.1, 100.8, 100, 100.6),
            (1020000, 100.6, 101.2, 100.5, 101.1),
            (1080000, 101.1, 101.4, 101, 101.2),
        ])
        row = {"side": "LONG", "signal_available_at_ts_ms": "900000"}
        result = confirmation_entry(bars, row, 100.0, 0, 3)
        self.assertEqual(result["status"], "CONFIRMED_REFERENCE_ENTRY")
        self.assertEqual(result["confirmation_ts_ms"], 1080000)
        self.assertEqual(result["entry_ts_ms"], 1080000)
        self.assertEqual(result["entry_price"], 101.1)

    def test_confirmation_bar_gap_is_censored(self):
        bars = self.make_bars([
            (900000, 100, 100.5, 99.8, 100.1),
            (1020000, 100.6, 101.2, 100.5, 101.1),
            (1080000, 101.1, 101.4, 101, 101.2),
        ])
        row = {"side": "LONG", "signal_available_at_ts_ms": "900000"}
        result = confirmation_entry(bars, row, 100.0, 0, 3)
        self.assertEqual(result["status"], "CENSORED_DATA_GAP")


if __name__ == "__main__":
    unittest.main()
