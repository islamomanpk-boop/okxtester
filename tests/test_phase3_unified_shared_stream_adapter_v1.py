import hashlib
import unittest

from src.phase3_range_context_v1 import Phase3RangeContextBuilder
from src.phase3_unified_shared_stream_adapter_v1 import (
    _phase3_15m_manifest, _phase3_4h_bar,
)


class Phase3SharedStreamAdapterContractTests(unittest.TestCase):
    def test_15m_manifest_requires_exact_source_rows(self):
        ids = [f"okx-candle1m-{'%064x' % i}" for i in range(15)]
        hashes = [hashlib.sha256(str(i).encode()).hexdigest() for i in range(15)]
        manifest = _phase3_15m_manifest(1_767_225_600_000, ids, hashes)
        self.assertEqual(len(manifest), 64)
        with self.assertRaises(ValueError):
            _phase3_15m_manifest(1_767_225_600_000, ids[:-1], hashes)

    def test_unified_4h_bar_translates_to_unchanged_phase3_validator(self):
        open_ts = 1_767_225_600_000
        ids = [f"okx-candle1m-{'%064x' % (i + 1)}" for i in range(240)]
        hashes = [hashlib.sha256(f"minute-{i}".encode()).hexdigest() for i in range(240)]
        bar = {
            "timeframe": "4h",
            "complete": True,
            "bar_open_ts_ms": open_ts,
            "available_ts_ms": open_ts + 4 * 60 * 60_000,
            "open": 100.0, "high": 102.0, "low": 99.0, "close": 101.0,
            "vol": 240.0,
            "source_minute_event_ids": ids,
            "source_minute_event_hashes": hashes,
        }
        translated = _phase3_4h_bar(bar)
        validated = Phase3RangeContextBuilder._validate_4h_bar(translated)
        self.assertEqual(validated["ts"], open_ts + 4 * 60 * 60_000)
        self.assertEqual(validated["source_minute_event_count"], 240)
        self.assertEqual(validated["source_15m_bar_count"], 16)
        self.assertEqual(len(validated["source_15m_bar_manifest_ids"]), 16)

    def test_incomplete_or_provenance_truncated_4h_bar_rejected(self):
        base = {
            "timeframe": "4h", "complete": True,
            "bar_open_ts_ms": 1_767_225_600_000,
            "available_ts_ms": 1_767_225_600_000 + 4 * 60 * 60_000,
            "open": 100.0, "high": 102.0, "low": 99.0, "close": 101.0,
            "vol": 240.0,
            "source_minute_event_ids": ["x"] * 239,
            "source_minute_event_hashes": ["0" * 64] * 239,
        }
        with self.assertRaises(ValueError):
            _phase3_4h_bar(base)
        base["complete"] = False
        with self.assertRaises(ValueError):
            _phase3_4h_bar(base)


if __name__ == "__main__":
    unittest.main()
