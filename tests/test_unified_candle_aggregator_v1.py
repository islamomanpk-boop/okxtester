import copy
import hashlib
import json
import unittest

from src.okx_confirmed_candle_collector_v1 import (
    BUSINESS_WS_URL, CHANNEL, event_identity,
)
from src.paper_evidence_ledger_v1 import canonical_bytes
from src.phase3_candle_aggregator_v1 import (
    CandleAggregationError, MINUTE_MS, timestamp_ms_to_utc,
)
from src.unified_candle_aggregator_v1 import UnifiedCandleAggregator

BASE_TS = 1_767_225_600_000  # 2026-01-01 00:00:00 UTC; 15M/4H/1D aligned


def make_record(ts, asset="BTC"):
    inst = f"{asset}-USDT-SWAP"
    n = (ts - BASE_TS) // MINUTE_MS
    op = 100.0 + n / 1000.0
    hi = op + 2.0
    lo = op - 1.0
    cl = op + 0.5
    vol = 1.0
    row = [str(ts), str(op), str(hi), str(lo), str(cl), str(vol), "2", "3", "1"]
    raw = json.dumps({
        "arg": {"channel": CHANNEL, "instId": inst},
        "data": [row],
    }, separators=(",", ":"))
    event_id = event_identity(inst, str(ts))
    payload = {
        "source": "OKX business WebSocket",
        "source_url": BUSINESS_WS_URL,
        "channel": CHANNEL,
        "bar_open_ts_ms": str(ts),
        "confirmed": True,
        "confirmation_flag": "1",
        "candle_row": row,
        "candle_sha256": hashlib.sha256(canonical_bytes({"row": row})).hexdigest(),
        "raw_message_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        "raw_message": raw,
    }
    return {
        "event_type": "market_candle",
        "event_id": event_id,
        "instrument": inst,
        "event_time_utc": timestamp_ms_to_utc(ts),
        "received_at_utc": timestamp_ms_to_utc(ts + 61_000),
        "payload": payload,
        "event_hash": hashlib.sha256(canonical_bytes({
            "event_id": event_id, "payload": payload,
        })).hexdigest(),
    }


class UnifiedCandleAggregatorTests(unittest.TestCase):
    def test_complete_15m_4h_and_1d_bars_have_explicit_timestamps(self):
        agg = UnifiedCandleAggregator("BTC")
        completed = {"15m": [], "4h": [], "1d": []}
        for i in range(1440):
            result = agg.observe_record(make_record(BASE_TS + i * MINUTE_MS))
            for timeframe, bar in result["completed_bars"].items():
                if bar is not None:
                    completed[timeframe].append(bar)

        self.assertEqual(len(completed["15m"]), 96)
        self.assertEqual(len(completed["4h"]), 6)
        self.assertEqual(len(completed["1d"]), 1)
        daily = completed["1d"][0]
        self.assertEqual(daily["bar_open_ts_ms"], BASE_TS)
        self.assertEqual(daily["available_ts_ms"], BASE_TS + 1440 * MINUTE_MS)
        self.assertEqual(daily["component_minute_count"], 1440)
        self.assertEqual(daily["open"], 100.0)
        self.assertGreater(daily["high"], daily["open"])
        self.assertLess(daily["low"], daily["open"])
        self.assertGreater(daily["close"], daily["open"])
        self.assertEqual(daily["vol"], 1440.0)
        self.assertEqual(daily["vol_ccy"], 2880.0)
        self.assertEqual(daily["vol_ccy_quote"], 4320.0)
        self.assertEqual(daily["volume_semantics"]["vol"], "OKX contract volume")
        self.assertEqual(len(daily["source_minute_event_ids"]), 1440)
        self.assertEqual(len(daily["source_minute_event_hashes"]), 1440)
        self.assertEqual(len(daily["source_manifest_sha256"]), 64)
        self.assertTrue(daily["complete"])

    def test_gap_discards_partial_buckets_and_resumes_at_natural_boundaries(self):
        agg = UnifiedCandleAggregator("BTC")
        outputs = []
        for i in list(range(5)) + list(range(6, 31)):
            outputs.append(agg.observe_record(make_record(BASE_TS + i * MINUTE_MS)))
        self.assertEqual(agg.gap_count, 1)
        bars_15m = [
            item["completed_bars"]["15m"] for item in outputs
            if item["completed_bars"]["15m"] is not None
        ]
        self.assertEqual(len(bars_15m), 1)
        self.assertEqual(bars_15m[0]["bar_open_ts_ms"], BASE_TS + 15 * MINUTE_MS)
        self.assertEqual(bars_15m[0]["component_minute_count"], 15)
        self.assertTrue(any(item["gap_detected"] for item in outputs))

    def test_duplicate_and_out_of_order_minutes_fail_closed(self):
        agg = UnifiedCandleAggregator("BTC")
        first = make_record(BASE_TS)
        agg.observe_record(first)
        with self.assertRaises(CandleAggregationError):
            agg.observe_record(first)
        with self.assertRaises(CandleAggregationError):
            agg.observe_record(make_record(BASE_TS - MINUTE_MS))

    def test_checkpoint_restore_preserves_all_partial_timeframes(self):
        left = UnifiedCandleAggregator("BTC")
        right = UnifiedCandleAggregator("BTC")
        for i in range(101):
            record = make_record(BASE_TS + i * MINUTE_MS)
            left.observe_record(record)
            right.observe_record(record)
        right = UnifiedCandleAggregator.restore(right.checkpoint())
        for i in range(101, 1440):
            record = make_record(BASE_TS + i * MINUTE_MS)
            left_result = left.observe_record(record)
            right_result = right.observe_record(record)
            self.assertEqual(left_result, right_result)
        self.assertEqual(left.checkpoint(), right.checkpoint())
        self.assertEqual(left.completed_counts, {"15m": 96, "4h": 6, "1d": 1})

    def test_tampered_checkpoint_is_rejected(self):
        agg = UnifiedCandleAggregator("BTC")
        for i in range(5):
            agg.observe_record(make_record(BASE_TS + i * MINUTE_MS))
        payload = copy.deepcopy(agg.checkpoint())
        payload["buckets"]["15m"]["rows"].pop()
        with self.assertRaises(CandleAggregationError):
            UnifiedCandleAggregator.restore(payload)


    def test_15m_and_4h_ohlcv_match_existing_phase3_aggregator(self):
        from src.phase3_candle_aggregator_v1 import Phase3CandleAggregator

        unified = UnifiedCandleAggregator("BTC")
        phase3 = Phase3CandleAggregator("BTC")
        for i in range(240):
            record = make_record(BASE_TS + i * MINUTE_MS)
            common = unified.observe_record(record)["completed_bars"]
            legacy = phase3.observe_record(record)
            if common["15m"] is not None:
                old = legacy["completed_15m_bar"]
                new = common["15m"]
                self.assertEqual(new["bar_open_ts_ms"], old["ts"])
                self.assertEqual(new["available_ts_ms"], old["available_at_ts_ms"])
                for field in ("open", "high", "low", "close", "vol"):
                    self.assertEqual(new[field], old[field])
            if common["4h"] is not None:
                old = legacy["completed_4h_bar"]
                new = common["4h"]
                self.assertEqual(new["bar_open_ts_ms"], old["ts"] - 240 * MINUTE_MS)
                self.assertEqual(new["available_ts_ms"], old["ts"])
                for field in ("open", "high", "low", "close", "vol"):
                    self.assertEqual(new[field], old[field])


    def test_source_neutral_minutes_preserve_mixed_source_manifest(self):
        agg = UnifiedCandleAggregator("BTC")
        completed_4h = None
        for i in range(240):
            ts = BASE_TS + i * MINUTE_MS
            source = "OKX_VPS_CONFIRMED_CSV" if i < 120 else "OKX_REST_HISTORY_CANDLES"
            digest = hashlib.sha256(f"source-{i}".encode()).hexdigest()
            minute = {
                "asset": "BTC",
                "instrument": "BTC-USDT-SWAP",
                "ts": ts,
                "open": 100.0,
                "high": 102.0,
                "low": 99.0,
                "close": 100.5,
                "vol": 1.0,
                "vol_ccy": 2.0,
                "vol_ccy_quote": 3.0,
                "confirmed": True,
                "source_type": source,
                "source_event_id": f"historical:{i}",
                "source_event_hash": digest,
                "source_identity": hashlib.sha256(f"file-{i // 120}".encode()).hexdigest(),
            }
            result = agg.observe_minute(minute)
            if result["completed_bars"]["4h"] is not None:
                completed_4h = result["completed_bars"]["4h"]
        self.assertIsNotNone(completed_4h)
        self.assertEqual(completed_4h["component_minute_count"], 240)
        self.assertEqual(set(completed_4h["source_minute_source_types"]), {
            "OKX_VPS_CONFIRMED_CSV", "OKX_REST_HISTORY_CANDLES",
        })
        self.assertEqual(len(completed_4h["source_minute_source_identities"]), 240)
        self.assertEqual(len(completed_4h["source_manifest_sha256"]), 64)

    def test_source_neutral_input_rejects_unconfirmed_and_invalid_geometry(self):
        agg = UnifiedCandleAggregator("BTC")
        base = {
            "asset": "BTC", "instrument": "BTC-USDT-SWAP", "ts": BASE_TS,
            "open": 100.0, "high": 102.0, "low": 99.0, "close": 100.5,
            "vol": 1.0, "vol_ccy": 2.0, "vol_ccy_quote": 3.0,
            "confirmed": True, "source_type": "OKX_REST_HISTORY_CANDLES",
            "source_event_id": "rest:one",
            "source_event_hash": hashlib.sha256(b"row").hexdigest(),
            "source_identity": hashlib.sha256(b"artifact").hexdigest(),
        }
        unconfirmed = dict(base, confirmed=False)
        with self.assertRaises(CandleAggregationError):
            agg.observe_minute(unconfirmed)
        invalid = dict(base, high=98.0)
        with self.assertRaises(CandleAggregationError):
            agg.observe_minute(invalid)
        self.assertIsNone(agg.last_minute_open_ms)


if __name__ == "__main__":
    unittest.main()
