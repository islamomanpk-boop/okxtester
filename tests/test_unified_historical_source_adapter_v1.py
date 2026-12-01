import hashlib
import tempfile
import unittest
from pathlib import Path

from src.phase3_candle_aggregator_v1 import CandleAggregationError, MINUTE_MS
from src.unified_historical_source_adapter_v1 import (
    CSV_HEADER, iter_verified_confirmed_csv,
)

BASE_TS = 1_767_225_600_000


def write_csv(rows):
    data = (",".join(CSV_HEADER) + "\n" + "\n".join(rows) + "\n").encode()
    handle = tempfile.NamedTemporaryFile(delete=False)
    handle.write(data)
    handle.close()
    return Path(handle.name), hashlib.sha256(data).hexdigest()


def row(ts, confirm="1"):
    return f"{ts},100,102,99,101,1,2,3,{confirm}"


class HistoricalSourceAdapterTests(unittest.TestCase):
    def test_hash_pinned_csv_yields_source_neutral_minutes(self):
        path, digest = write_csv([row(BASE_TS), row(BASE_TS + MINUTE_MS)])
        try:
            rows = list(iter_verified_confirmed_csv(
                path, asset="BTC", expected_file_sha256=digest,
                source_type="OKX_VPS_CONFIRMED_CSV",
            ))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["vol"], 1.0)
            self.assertEqual(rows[0]["vol_ccy"], 2.0)
            self.assertEqual(rows[0]["vol_ccy_quote"], 3.0)
            self.assertTrue(rows[0]["confirmed"])
            self.assertEqual(rows[0]["source_type"], "OKX_VPS_CONFIRMED_CSV")
            self.assertEqual(rows[0]["source_identity"], digest)
            self.assertEqual(len(rows[0]["source_event_hash"]), 64)
        finally:
            path.unlink()

    def test_wrong_file_hash_and_unconfirmed_row_fail_closed(self):
        path, digest = write_csv([row(BASE_TS, confirm="0")])
        try:
            with self.assertRaises(CandleAggregationError):
                list(iter_verified_confirmed_csv(
                    path, asset="BTC", expected_file_sha256="0" * 64,
                    source_type="OKX_VPS_CONFIRMED_CSV",
                ))
            with self.assertRaises(CandleAggregationError):
                list(iter_verified_confirmed_csv(
                    path, asset="BTC", expected_file_sha256=digest,
                    source_type="OKX_VPS_CONFIRMED_CSV",
                ))
        finally:
            path.unlink()

    def test_only_explicit_exact_one_minute_gap_exception_is_allowed(self):
        first = 1787905740000
        missing = 1787905800000
        last = 1787905860000
        path, digest = write_csv([row(first), row(last)])
        try:
            with self.assertRaises(CandleAggregationError):
                list(iter_verified_confirmed_csv(
                    path, asset="SOL", expected_file_sha256=digest,
                    source_type="OKX_REST_HISTORY_CANDLES",
                ))
            rows = list(iter_verified_confirmed_csv(
                path, asset="SOL", expected_file_sha256=digest,
                source_type="OKX_VPS_CONFIRMED_CSV",
                allowed_gap_pairs={(BASE_TS, BASE_TS + 2 * MINUTE_MS)},
            ))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[1]["ts"], last)
            self.assertNotIn(missing, [item["ts"] for item in rows])
        finally:
            path.unlink()


if __name__ == "__main__":
    unittest.main()
