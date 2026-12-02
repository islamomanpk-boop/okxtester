"""Offline shared-stream handoff parity across all five assets.

The common aggregator and accepted Phase 3 aggregator consume the same verified
minute ledger records. Checkpoint/restore is exercised mid-bucket. This is a
read-only parity test: it does not start a collector or candidate runtime.
"""
import hashlib
import json
import unittest

from src.okx_confirmed_candle_collector_v1 import (
    BUSINESS_WS_URL, CHANNEL, event_identity,
)
from src.paper_evidence_ledger_v1 import canonical_bytes
from src.phase3_candle_aggregator_v1 import (
    Phase3CandleAggregator, MINUTE_MS, timestamp_ms_to_utc,
)
from src.unified_candle_aggregator_v1 import UnifiedCandleAggregator

BASE_TS = 1_767_225_600_000  # 2026-01-01 00:00 UTC
ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
TOTAL_MINUTES = 2 * 1440 + 22
GAP_INDEX = 7 * 60 + 7
CHECKPOINT_INDEX = 3 * 60 + 23


def make_record(ts, asset):
    instrument = f"{asset}-USDT-SWAP"
    row_index = (ts - BASE_TS) // MINUTE_MS
    open_price = 100.0 + row_index / 100_000
    high = open_price + 0.25
    low = open_price - 0.20
    close = open_price + 0.05
    row = [
        str(ts), str(open_price), str(high), str(low), str(close),
        "1.25", "2.5", "125.0", "1",
    ]
    raw = json.dumps({
        "arg": {"channel": CHANNEL, "instId": instrument},
        "data": [row],
    }, separators=(",", ":"))
    event_id = event_identity(instrument, str(ts))
    payload = {
        "source": "OKX business WebSocket",
        "source_url": BUSINESS_WS_URL,
        "channel": CHANNEL,
        "bar_open_ts_ms": str(ts),
        "confirmed": True,
        "confirmation_flag": "1",
        "candle_row": row,
        "candle_sha256": hashlib.sha256(
            canonical_bytes({"row": row})
        ).hexdigest(),
        "raw_message_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        "raw_message": raw,
    }
    return {
        "event_type": "market_candle",
        "event_id": event_id,
        "instrument": instrument,
        "event_time_utc": timestamp_ms_to_utc(ts),
        "received_at_utc": timestamp_ms_to_utc(ts + 61_000),
        "payload": payload,
        "event_hash": hashlib.sha256(canonical_bytes({
            "event_id": event_id, "payload": payload,
        })).hexdigest(),
    }


def assert_bar_parity(test, unified, phase3):
    common_15m = unified["completed_bars"]["15m"]
    legacy_15m = phase3["completed_15m_bar"]
    test.assertEqual(common_15m is None, legacy_15m is None)
    if common_15m is not None:
        test.assertEqual(common_15m["bar_open_ts_ms"], legacy_15m["ts"])
        test.assertEqual(
            common_15m["available_ts_ms"], legacy_15m["available_at_ts_ms"]
        )
        for field in ("open", "high", "low", "close", "vol"):
            test.assertEqual(common_15m[field], legacy_15m[field])
        test.assertEqual(
            common_15m["source_minute_event_ids"],
            legacy_15m["source_minute_event_ids"],
        )
        test.assertEqual(
            common_15m["source_minute_event_hashes"],
            legacy_15m["source_minute_event_hashes"],
        )

    common_4h = unified["completed_bars"]["4h"]
    legacy_4h = phase3["completed_4h_bar"]
    test.assertEqual(common_4h is None, legacy_4h is None)
    if common_4h is not None:
        test.assertEqual(
            common_4h["bar_open_ts_ms"] + 4 * 60 * MINUTE_MS,
            legacy_4h["ts"],
        )
        test.assertEqual(
            common_4h["available_ts_ms"], legacy_4h["ts"]
        )
        for field in ("open", "high", "low", "close", "vol"):
            test.assertEqual(common_4h[field], legacy_4h[field])
        test.assertEqual(legacy_4h["component_15m_count"], 16)
        test.assertEqual(legacy_4h["source_minute_event_count"], 240)

    common_1d = unified["completed_bars"]["1d"]
    if common_1d is not None:
        test.assertEqual(common_1d["component_minute_count"], 1440)
        test.assertTrue(common_1d["complete"])
        test.assertEqual(len(common_1d["source_minute_event_ids"]), 1440)


class UnifiedPhase3HandoffParityTests(unittest.TestCase):
    def test_five_asset_shared_stream_gap_and_mid_bucket_restart(self):
        for asset in ASSETS:
            with self.subTest(asset=asset):
                unified = UnifiedCandleAggregator(asset)
                phase3 = Phase3CandleAggregator(asset)
                restarted_unified = None
                restarted_phase3 = None
                completed = {"15m": 0, "4h": 0, "1d": 0}

                for index in range(TOTAL_MINUTES):
                    if index == GAP_INDEX:
                        # One confirmed minute is deliberately absent. Both
                        # aggregators must discard the affected partial buckets.
                        continue
                    record = make_record(
                        BASE_TS + index * MINUTE_MS, asset
                    )
                    common_result = unified.observe_record(record)
                    phase3_result = phase3.observe_record(record)
                    assert_bar_parity(
                        self, common_result, phase3_result
                    )

                    for timeframe, bar in common_result["completed_bars"].items():
                        if bar is not None:
                            completed[timeframe] += 1

                    if index == CHECKPOINT_INDEX:
                        common_checkpoint = unified.checkpoint()
                        phase3_checkpoint = phase3.checkpoint()
                        self.assertTrue(
                            common_checkpoint["buckets"]["15m"]["rows"]
                        )
                        self.assertTrue(
                            common_checkpoint["buckets"]["4h"]["rows"]
                        )
                        self.assertTrue(
                            common_checkpoint["buckets"]["1d"]["rows"]
                        )
                        restarted_unified = UnifiedCandleAggregator.restore(
                            common_checkpoint
                        )
                        restarted_phase3 = Phase3CandleAggregator.restore(
                            phase3_checkpoint
                        )

                    elif index > CHECKPOINT_INDEX:
                        resumed_common = restarted_unified.observe_record(record)
                        resumed_phase3 = restarted_phase3.observe_record(record)
                        self.assertEqual(resumed_common, common_result)
                        self.assertEqual(resumed_phase3, phase3_result)
                        self.assertEqual(
                            restarted_unified.checkpoint(),
                            unified.checkpoint(),
                        )
                        self.assertEqual(
                            restarted_phase3.checkpoint(),
                            phase3.checkpoint(),
                        )

                self.assertEqual(unified.gap_count, 1)
                self.assertEqual(phase3.gap_count, 1)
                self.assertGreater(completed["15m"], 0)
                self.assertGreater(completed["4h"], 0)
                self.assertEqual(completed["1d"], 1)
                self.assertEqual(
                    unified.last_minute_open_ms,
                    BASE_TS + (TOTAL_MINUTES - 1) * MINUTE_MS,
                )
                # The endpoint intentionally leaves valid partial buckets;
                # they must survive in both checkpoint formats.
                final_common = unified.checkpoint()["buckets"]
                final_phase3 = phase3.checkpoint()
                self.assertIsNotNone(final_common["15m"])
                self.assertIsNotNone(final_common["4h"])
                self.assertIsNotNone(final_common["1d"])
                self.assertTrue(final_phase3["minute_rows"])
                self.assertTrue(final_phase3["bars_15m"])


if __name__ == "__main__":
    unittest.main()
