import copy
import hashlib
import json
import unittest
from datetime import datetime, timezone

from src.okx_confirmed_candle_collector_v1 import (
    BUSINESS_WS_URL, CHANNEL, event_identity, INST_IDS,
)
from src.paper_evidence_ledger_v1 import canonical_bytes
from src.phase3_candle_aggregator_v1 import (
    CandleAggregationError,
    Phase3CandleAggregator,
    FOUR_HOUR_MS,
    FIFTEEN_MIN_MS,
    MINUTE_MS,
    timestamp_ms_to_utc,
)

BASE_TS = 1_796_112_000_000


def make_record(ts, asset="BTC", *, event_type="market_candle"):
    inst = f"{asset}-USDT-SWAP"
    row = [str(ts), "100", "102", "99", "101", "1", "1", "101", "1"]
    raw = json.dumps({
        "arg": {"channel": CHANNEL, "instId": inst},
        "data": [row],
    }, separators=(",", ":"))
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
        "event_type": event_type,
        "event_id": event_identity(inst, str(ts)),
        "instrument": inst,
        "event_time_utc": timestamp_ms_to_utc(ts),
        "received_at_utc": timestamp_ms_to_utc(ts + 61_000),
        "payload": payload,
        "event_hash": hashlib.sha256(canonical_bytes({
            "event_id": event_identity(inst, str(ts)),
            "payload": payload,
        })).hexdigest(),
    }


class Phase3CandleAggregatorTests(unittest.TestCase):
    def test_exact_15_minutes_create_one_completed_15m_bar(self):
        agg = Phase3CandleAggregator("BTC")
        results = [
            agg.observe_record(make_record(BASE_TS + i * MINUTE_MS))
            for i in range(15)
        ]
        self.assertTrue(all(x["completed_15m_bar"] is None for x in results[:-1]))
        bar = results[-1]["completed_15m_bar"]
        self.assertEqual(bar["ts"], BASE_TS)
        self.assertEqual(bar["available_at_ts_ms"], BASE_TS + FIFTEEN_MIN_MS)
        self.assertEqual(bar["component_minute_count"], 15)
        self.assertEqual(bar["open"], 100.0)
        self.assertEqual(bar["high"], 102.0)
        self.assertEqual(bar["low"], 99.0)
        self.assertEqual(bar["close"], 101.0)
        self.assertEqual(bar["vol"], 15.0)
        self.assertEqual(len(bar["source_minute_event_ids"]), 15)
        self.assertEqual(len(bar["source_minute_event_hashes"]), 15)
        self.assertEqual(bar["source_minute_event_count"], 15)
        self.assertEqual(len(bar["source_minute_event_manifest_sha256"]), 64)

    def test_exact_16_consecutive_15m_bars_create_one_4h_bar(self):
        agg = Phase3CandleAggregator("BTC")
        outputs = [
            agg.observe_record(make_record(BASE_TS + i * MINUTE_MS))
            for i in range(240)
        ]
        completed = [x["completed_4h_bar"] for x in outputs if x["completed_4h_bar"]]
        self.assertEqual(len(completed), 1)
        bar = completed[0]
        self.assertEqual(bar["ts"], BASE_TS + FOUR_HOUR_MS)
        self.assertEqual(bar["component_15m_count"], 16)
        self.assertEqual(bar["open"], 100.0)
        self.assertEqual(bar["high"], 102.0)
        self.assertEqual(bar["low"], 99.0)
        self.assertEqual(bar["close"], 101.0)
        self.assertEqual(bar["vol"], 240.0)
        self.assertEqual(bar["source_minute_event_count"], 240)
        self.assertEqual(bar["source_15m_bar_count"], 16)
        self.assertEqual(len(bar["source_15m_bar_manifest_ids"]), 16)
        self.assertEqual(len(bar["source_minute_event_manifest_sha256"]), 64)
        self.assertEqual(agg.completed_15m_count, 16)
        self.assertEqual(agg.completed_4h_count, 1)

    def test_missing_minute_discards_partial_15m_and_waits_for_next_boundary(self):
        agg = Phase3CandleAggregator("BTC")
        results = []
        for i in list(range(5)) + list(range(6, 30)):
            results.append(agg.observe_record(make_record(BASE_TS + i * MINUTE_MS)))
        completed = [x["completed_15m_bar"] for x in results if x["completed_15m_bar"]]
        self.assertEqual(agg.gap_count, 1)
        self.assertEqual(len(completed), 1)
        self.assertEqual(completed[0]["ts"], BASE_TS + FIFTEEN_MIN_MS)
        self.assertEqual(completed[0]["component_minute_count"], 15)

    def test_duplicate_and_out_of_order_minutes_fail_closed(self):
        agg = Phase3CandleAggregator("BTC")
        first = make_record(BASE_TS)
        agg.observe_record(first)
        with self.assertRaises(CandleAggregationError):
            agg.observe_record(first)
        with self.assertRaises(CandleAggregationError):
            agg.observe_record(make_record(BASE_TS - MINUTE_MS))

    def test_raw_message_and_candle_hashes_are_checked(self):
        agg = Phase3CandleAggregator("BTC")
        record = make_record(BASE_TS)
        record["payload"]["raw_message"] = record["payload"]["raw_message"].replace('"100"', '"999"', 1)
        with self.assertRaises(CandleAggregationError):
            agg.observe_record(record)

    def test_unapproved_instrument_and_non_candle_events_are_rejected(self):
        agg = Phase3CandleAggregator("BTC")
        with self.assertRaises(CandleAggregationError):
            agg.observe_record(make_record(BASE_TS, asset="ETH"))
        with self.assertRaises(CandleAggregationError):
            agg.observe_record(make_record(BASE_TS, event_type="market_snapshot"))

    def test_checkpoint_restart_preserves_partial_15m_bar(self):
        left = Phase3CandleAggregator("BTC")
        right = Phase3CandleAggregator("BTC")
        for i in range(7):
            record = make_record(BASE_TS + i * MINUTE_MS)
            left.observe_record(record)
            right.observe_record(record)
        right = Phase3CandleAggregator.restore(right.checkpoint())
        left_result = None
        right_result = None
        for i in range(7, 15):
            record = make_record(BASE_TS + i * MINUTE_MS)
            left_result = left.observe_record(record)
            right_result = right.observe_record(record)
        self.assertEqual(left_result, right_result)
        self.assertEqual(left.checkpoint(), right.checkpoint())
        self.assertIsNotNone(left_result["completed_15m_bar"])

    def test_checkpoint_restart_preserves_partial_4h_bar(self):
        left = Phase3CandleAggregator("BTC")
        right = Phase3CandleAggregator("BTC")
        for i in range(17 * 15 + 7):
            record = make_record(BASE_TS + i * MINUTE_MS)
            left.observe_record(record)
            right.observe_record(record)
        right = Phase3CandleAggregator.restore(right.checkpoint())
        left_result = None
        right_result = None
        for i in range(17 * 15 + 7, 18 * 15):
            record = make_record(BASE_TS + i * MINUTE_MS)
            left_result = left.observe_record(record)
            right_result = right.observe_record(record)
        self.assertEqual(left_result, right_result)
        self.assertEqual(left.checkpoint(), right.checkpoint())


if __name__ == "__main__":
    unittest.main()
