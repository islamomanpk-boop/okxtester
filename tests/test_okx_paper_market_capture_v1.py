import json
import tempfile
import unittest
from pathlib import Path

from okx_instrument_ws_monitor import INST_IDS
from okx_paper_market_capture_v1 import (
    BUSINESS_MARKET_CHANNELS,
    BUSINESS_WS_URL,
    DailyLedgerRouter,
    PUBLIC_MARKET_CHANNELS,
    PUBLIC_WS_URL,
    build_subscription_args,
    decode_json_object,
    iter_market_events,
    sha256_hex,
    subscription_key,
    subscriptions_by_endpoint,
)
from paper_evidence_ledger_v1 import verify_ledger


class PublicMarketCaptureTests(unittest.TestCase):
    def test_subscription_scope_is_split_between_public_and_business(self):
        endpoints = subscriptions_by_endpoint()
        public = endpoints[PUBLIC_WS_URL]
        business = endpoints[BUSINESS_WS_URL]
        self.assertEqual(len(public), 11)
        self.assertEqual(len(business), 5)
        self.assertEqual(
            {x["channel"] for x in public},
            {"tickers", "trades", "instruments"},
        )
        self.assertEqual(
            {x["channel"] for x in business},
            {"candle1m"},
        )
        self.assertEqual(len(build_subscription_args()), 16)
        self.assertEqual(
            {x.get("instId") for x in business},
            set(INST_IDS),
        )
        self.assertEqual(PUBLIC_MARKET_CHANNELS, ("tickers", "trades"))
        self.assertEqual(BUSINESS_MARKET_CHANNELS, ("candle1m",))

    def test_subscription_ack_key(self):
        self.assertEqual(
            subscription_key({
                "arg": {"channel": "candle1m", "instId": "BTC-USDT-SWAP"}
            }),
            ("candle1m", "BTC-USDT-SWAP"),
        )
        self.assertEqual(
            subscription_key({
                "arg": {"channel": "instruments", "instType": "SWAP"}
            }),
            ("instruments", "SWAP"),
        )
        self.assertIsNone(subscription_key({"event": "subscribe"}))

    def test_decode_requires_json_object(self):
        with self.assertRaises(ValueError):
            decode_json_object("[]")
        with self.assertRaises(ValueError):
            decode_json_object("{bad")

    def test_completed_and_incomplete_candles_are_explicit(self):
        raw = json.dumps({
            "arg": {"channel": "candle1m", "instId": "BTC-USDT-SWAP"},
            "data": [
                ["1796112000000", "100", "102", "99", "101",
                 "50", "50", "5050", "1"],
                ["1796112060000", "101", "103", "100", "102",
                 "40", "40", "4080", "0"],
            ],
        })
        events = iter_market_events(
            json.loads(raw), raw, "2026-12-01T08:00:01Z"
        )
        self.assertEqual(len(events), 2)
        self.assertTrue(events[0]["payload"]["confirmed"])
        self.assertFalse(events[1]["payload"]["confirmed"])
        self.assertEqual(events[0]["event_type"], "market_candle")
        self.assertEqual(events[0]["instrument"], "BTC-USDT-SWAP")
        self.assertEqual(events[0]["payload"]["raw_sha256"], sha256_hex(raw))

    def test_ticker_and_trade_rows_are_filtered_to_project_assets(self):
        raw = json.dumps({
            "arg": {"channel": "tickers"},
            "data": [
                {"instId": "ETH-USDT-SWAP", "ts": "1796112000000",
                 "bidPx": "100", "askPx": "101"},
                {"instId": "XRP-USDT-SWAP", "ts": "1796112000000"},
            ],
        })
        events = iter_market_events(
            json.loads(raw), raw, "2026-12-01T08:00:01Z"
        )
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["event_type"], "market_snapshot")
        self.assertEqual(events[0]["instrument"], "ETH-USDT-SWAP")

    def test_instrument_channel_is_filtered_and_labelled_metadata(self):
        raw = json.dumps({
            "arg": {"channel": "instruments", "instType": "SWAP"},
            "data": [
                {"instId": "SOL-USDT-SWAP", "ts": "1796112000000",
                 "tickSz": "0.01"},
                {"instId": "XRP-USDT-SWAP", "ts": "1796112000000"},
            ],
        })
        events = iter_market_events(
            json.loads(raw), raw, "2026-12-01T08:00:01Z"
        )
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["event_type"], "instrument_metadata")
        self.assertEqual(events[0]["instrument"], "SOL-USDT-SWAP")

    def test_daily_router_writes_verifiable_hash_chained_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            router = DailyLedgerRouter(Path(temp), max_bytes=5_000_000)
            try:
                router.append({
                    "event_type": "market_snapshot",
                    "event_time_utc": "2026-12-01T08:00:00Z",
                    "received_at_utc": "2026-12-01T08:00:01Z",
                    "instrument": "BTC-USDT-SWAP",
                    "payload": {"channel": "tickers", "bidPx": "100"},
                })
                summary = verify_ledger(Path(temp) / "events_20261201.jsonl")
            finally:
                router.close()
        self.assertTrue(summary["valid"])
        self.assertEqual(summary["rows"], 1)
        self.assertEqual(len(summary["head_hash"]), 64)
        self.assertNotEqual(summary["head_hash"], "0" * 64)

    def test_second_router_for_same_directory_is_rejected_until_first_closes(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            first = DailyLedgerRouter(output, max_bytes=5_000_000)
            try:
                with self.assertRaisesRegex(RuntimeError, "already held"):
                    DailyLedgerRouter(output, max_bytes=5_000_000)
            finally:
                first.close()

            second = DailyLedgerRouter(output, max_bytes=5_000_000)
            second.close()

    def test_unknown_channel_is_ignored_not_misclassified(self):
        raw = json.dumps({
            "arg": {"channel": "books5", "instId": "BTC-USDT-SWAP"},
            "data": [{"instId": "BTC-USDT-SWAP", "ts": "1796112000000"}],
        })
        self.assertEqual(
            iter_market_events(
                json.loads(raw), raw, "2026-12-01T08:00:01Z"
            ),
            [],
        )


if __name__ == "__main__":
    unittest.main()
