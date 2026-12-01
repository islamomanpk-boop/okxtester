import tempfile
import unittest
from pathlib import Path

from src.unified_historical_replay_v1 import _validate_bridge_manifest


ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")


def fixture():
    pins = {
        "bridge": {
            "common_latest_confirmed_ts_ms": 123000,
            "assets": {},
        }
    }
    report = {
        "all_five_assets_bridge_passed": True,
        "all_five_have_common_latest": True,
        "common_latest_confirmed_ts_ms": 123000,
        "assets": {},
    }
    for index, asset in enumerate(ASSETS):
        pin = {
            "file": f"{asset}_bridge.csv",
            "rows": 10 + index,
            "sha256": f"{index:064x}",
            "first_ts_ms": 60000,
            "last_ts_ms": 123000,
            "vps_last_ts_ms": 0,
            "overlap_rows": 5,
        }
        pins["bridge"]["assets"][asset] = pin
        report["assets"][asset] = {
            "bridge_csv": pin["file"],
            "bridge_confirmed_rows": pin["rows"],
            "bridge_csv_sha256": pin["sha256"],
            "bridge_first_ts_ms": pin["first_ts_ms"],
            "bridge_last_confirmed_ts_ms": pin["last_ts_ms"],
            "vps_last_confirmed_ts_ms": pin["vps_last_ts_ms"],
            "api_overlap_rows_compared": pin["overlap_rows"],
            "bridge_contiguous": True,
            "overlap_ohlc_mismatch_fields": 0,
            "overlap_volCcy_mismatch_rows": 0,
        }
    return report, pins


class UnifiedHistoricalReplayTests(unittest.TestCase):
    def test_accepts_exact_five_asset_bridge_manifest(self):
        report, pins = fixture()
        _validate_bridge_manifest(report, pins)

    def test_rejects_wrong_common_endpoint(self):
        report, pins = fixture()
        report["common_latest_confirmed_ts_ms"] += 60_000
        with self.assertRaises(ValueError):
            _validate_bridge_manifest(report, pins)

    def test_rejects_overlap_mismatch_even_when_other_flags_pass(self):
        report, pins = fixture()
        report["assets"]["SOL"]["overlap_ohlc_mismatch_fields"] = 1
        with self.assertRaises(ValueError):
            _validate_bridge_manifest(report, pins)

    def test_rejects_non_contiguous_asset_bridge(self):
        report, pins = fixture()
        report["assets"]["ETH"]["bridge_contiguous"] = False
        with self.assertRaises(ValueError):
            _validate_bridge_manifest(report, pins)


if __name__ == "__main__":
    unittest.main()
