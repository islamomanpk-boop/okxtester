import json
import unittest

from okx_paper_event_compactor_v1 import MarketEventCompactor
from paper_evidence_ledger_v1 import PaperEvidenceLedger, verify_ledger
import tempfile
from pathlib import Path


def message(channel, rows, inst_id=None):
    arg = {"channel": channel}
    if inst_id:
        arg["instId"] = inst_id
    raw = json.dumps({"arg": arg, "data": rows}, sort_keys=True)
    return {"arg": arg, "data": rows}, raw


class MarketEventCompactorTests(unittest.TestCase):
    def test_keeps_only_confirmed_candles_with_source_hash(self):
        compactor = MarketEventCompactor()
        msg, raw = message("candle1m", [
            ["1796112000000", "1", "2", "1", "2", "3", "3", "6", "1"],
            ["1796112060000", "2", "3", "2", "3", "4", "4", "12", "0"],
        ], "BTC-USDT-SWAP")
        rows = compactor.ingest(msg, raw, "2026-12-01T08:00:01Z")
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]["payload"]["confirmed"])
        self.assertEqual(rows[0]["payload"]["source_message_sha256"], __import__(
            "hashlib"
        ).sha256(raw.encode()).hexdigest())
        self.assertEqual(compactor.counts["interim_candles_omitted"], 1)

    def test_ticker_keeps_latest_exchange_timestamp_per_second(self):
        c = MarketEventCompactor()
        for ts, bid in [("1796112000100", "10"), ("1796112000900", "11")]:
            msg, raw = message("tickers", [{
                "instId": "BTC-USDT-SWAP", "ts": ts, "bidPx": bid,
            }])
            self.assertEqual(c.ingest(msg, raw, "2026-12-01T08:00:01Z"), [])
        rows = c.flush()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["payload"]["data"]["bidPx"], "11")
        self.assertEqual(c.counts["ticker_rows_seen"], 2)
        self.assertEqual(c.counts["ticker_rows_compacted"], 1)

    def test_trades_aggregate_deterministically_and_dedupe_trade_ids(self):
        c = MarketEventCompactor()
        source = [
            {"instId": "ETH-USDT-SWAP", "tradeId": "2", "ts": "1796112000900",
             "px": "12", "sz": "3", "side": "sell"},
            {"instId": "ETH-USDT-SWAP", "tradeId": "1", "ts": "1796112000100",
             "px": "10", "sz": "2", "side": "buy"},
        ]
        msg, raw = message("trades", source)
        c.ingest(msg, raw, "2026-12-01T08:00:01Z")
        duplicate, raw2 = message("trades", [source[0]])
        c.ingest(duplicate, raw2, "2026-12-01T08:00:02Z")
        rows = c.flush()
        self.assertEqual(len(rows), 1)
        p = rows[0]["payload"]
        self.assertEqual(p["trade_count"], 2)
        self.assertEqual(p["buy_count"], 1)
        self.assertEqual(p["sell_count"], 1)
        self.assertEqual(p["total_size"], "5")
        self.assertEqual(p["vwap"], "11.2")
        self.assertEqual(p["high_price"], "12")
        self.assertEqual(p["low_price"], "10")
        self.assertEqual(p["first_trade_price"], "10")
        self.assertEqual(p["last_trade_price"], "12")
        self.assertEqual(p["raw_tick_level_data_retained"], False)
        self.assertEqual(c.counts["duplicate_trade_rows"], 1)

    def test_empty_intervals_emit_no_synthetic_rows(self):
        c = MarketEventCompactor()
        self.assertEqual(c.flush(), [])

    def test_bucket_boundary_is_exchange_second_based(self):
        c = MarketEventCompactor()
        for ts, trade_id in [("1796112000999", "a"), ("1796112001000", "b")]:
            msg, raw = message("trades", [{
                "instId": "SOL-USDT-SWAP", "tradeId": trade_id, "ts": ts,
                "px": "5", "sz": "1", "side": "buy",
            }])
            c.ingest(msg, raw, "2026-12-01T08:00:01Z")
        rows = c.flush()
        self.assertEqual(len(rows), 2)
        self.assertNotEqual(
            rows[0]["payload"]["bucket_start_ts_ms"],
            rows[1]["payload"]["bucket_start_ts_ms"],
        )

    def test_flush_order_is_stable(self):
        def build():
            c = MarketEventCompactor()
            rows = [
                {"instId": "BTC-USDT-SWAP", "tradeId": "b", "ts": "1796112000100",
                 "px": "2", "sz": "1", "side": "buy"},
                {"instId": "BTC-USDT-SWAP", "tradeId": "a", "ts": "1796112000100",
                 "px": "1", "sz": "1", "side": "sell"},
            ]
            msg, raw = message("trades", rows)
            c.ingest(msg, raw, "2026-12-01T08:00:01Z")
            return c.flush()
        self.assertEqual(build(), build())

    def test_compacted_events_append_to_hash_chained_ledger(self):
        c = MarketEventCompactor()
        msg, raw = message("trades", [{
            "instId": "BTC-USDT-SWAP", "tradeId": "ledger-1",
            "ts": "1796112000100", "px": "100", "sz": "0.5",
            "side": "buy",
        }])
        c.ingest(msg, raw, "2026-12-01T08:00:01Z")
        compacted = c.flush()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events_20261201.jsonl"
            ledger = PaperEvidenceLedger(path)
            for event in compacted:
                ledger.append(
                    event["event_type"], event["payload"],
                    event_time_utc=event["event_time_utc"],
                    received_at_utc=event["received_at_utc"],
                    instrument=event["instrument"],
                )
            verified = verify_ledger(path)
        self.assertTrue(verified["valid"])
        self.assertEqual(verified["rows"], 1)
        self.assertEqual(verified["event_types"]["market_snapshot"], 1)

    def test_invalid_trade_does_not_poison_valid_duplicate_id(self):
        c = MarketEventCompactor()
        invalid, raw1 = message("trades", [{
            "instId": "BTC-USDT-SWAP", "tradeId": "same",
            "ts": "1796112000100", "px": "not-a-price", "sz": "1",
            "side": "buy",
        }])
        valid, raw2 = message("trades", [{
            "instId": "BTC-USDT-SWAP", "tradeId": "same",
            "ts": "1796112000100", "px": "10", "sz": "1",
            "side": "buy",
        }])
        c.ingest(invalid, raw1, "2026-12-01T08:00:01Z")
        c.ingest(valid, raw2, "2026-12-01T08:00:02Z")
        rows = c.flush()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["payload"]["trade_count"], 1)
        self.assertEqual(c.counts["invalid_rows"], 1)


if __name__ == "__main__":
    unittest.main()
