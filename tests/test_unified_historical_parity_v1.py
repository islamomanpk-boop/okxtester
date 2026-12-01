import unittest

from src.unified_historical_parity_v1 import _Bucket
from src.unified_historical_parity_v1 import MINUTE_MS, _cascade_equal, _digest_normalized


def minute(ts, n):
    op = 100.0 + n / 1000.0
    return {
        "open": op, "high": op + 2.0, "low": op - 1.0,
        "close": op + 0.5, "vol": 1.0,
        "vol_ccy": 2.0, "vol_ccy_quote": 3.0,
    }


class HistoricalParityOracleTests(unittest.TestCase):
    def test_cascade_volume_tolerance_is_explicit_and_bounded(self):
        reference = {
            "bar_open_ts_ms": 1_767_225_600_000,
            "available_ts_ms": 1_767_225_840_000,
            "open": 100.0, "high": 105.0, "low": 98.0, "close": 103.0,
            "vol": 123456.789012345,
            "vol_ccy": 9876.543210987,
            "vol_ccy_quote": 12345678.9012345,
            "component_minute_count": 240,
        }
        rounding_only = dict(reference)
        rounding_only["vol"] += 1e-8
        self.assertTrue(_cascade_equal(reference, rounding_only))
        too_large = dict(reference)
        too_large["vol"] += 1.0
        self.assertFalse(_cascade_equal(reference, too_large))
        self.assertEqual(
            _digest_normalized(reference),
            _digest_normalized(rounding_only),
        )

    def test_direct_15m_4h_1d_and_two_stage_4h_match(self):
        start = 1_767_225_600_000
        direct_15m = _Bucket("15m", MINUTE_MS)
        direct_4h = _Bucket("4h", MINUTE_MS)
        daily = _Bucket("1d", MINUTE_MS)
        cascade_4h = _Bucket("4h", 15 * MINUTE_MS)
        counts = {"15m": 0, "4h": 0, "1d": 0, "cascade": 0}
        for i in range(1440):
            ts = start + i * MINUTE_MS
            row = minute(ts, i)
            bar15 = direct_15m.push(ts, row)
            bar4 = direct_4h.push(ts, row)
            bar1d = daily.push(ts, row)
            if bar15:
                counts["15m"] += 1
                cascaded = cascade_4h.push(bar15["bar_open_ts_ms"], bar15)
                if cascaded:
                    counts["cascade"] += 1
                    self.assertIsNotNone(bar4)
                    self.assertEqual(cascaded, bar4)
            if bar4:
                counts["4h"] += 1
            if bar1d:
                counts["1d"] += 1
        self.assertEqual(counts, {"15m": 96, "4h": 6, "1d": 1, "cascade": 6})

    def test_missing_minute_invalidates_affected_buckets_without_repair(self):
        start = 1_767_225_600_000
        direct_15m = _Bucket("15m", MINUTE_MS)
        direct_4h = _Bucket("4h", MINUTE_MS)
        bars15, bars4 = [], []
        for i in list(range(1440)):
            if i == 7:
                continue
            ts = start + i * MINUTE_MS
            row = minute(ts, i)
            b15 = direct_15m.push(ts, row)
            b4 = direct_4h.push(ts, row)
            if b15:
                bars15.append(b15)
            if b4:
                bars4.append(b4)
        self.assertEqual(len(bars15), 95)
        self.assertEqual(len(bars4), 5)
        self.assertGreater(direct_15m.discarded, 0)
        self.assertGreater(direct_4h.discarded, 0)


if __name__ == "__main__":
    unittest.main()
