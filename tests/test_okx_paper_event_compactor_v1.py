import json
import unittest

from okx_paper_event_compactor_v1 import CompactionLimitReached, MarketEventCompactor
from okx_paper_market_capture_v1 import DailyLedgerRouter, _record_market_message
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

    def test_opt_in_capture_router_writes_compacted_market_and_keeps_metadata(self):
        compactor = MarketEventCompactor()
        counts = {
            "market_candle": 0, "market_snapshot": 0,
            "instrument_metadata": 0,
        }
        with tempfile.TemporaryDirectory() as temp:
            router = DailyLedgerRouter(Path(temp), max_bytes=5_000_000)
            ticker, ticker_raw = message("tickers", [{
                "instId": "BTC-USDT-SWAP", "ts": "1796112000100",
                "bidPx": "99", "askPx": "101",
            }])
            _record_market_message(
                router, ticker, ticker_raw, "2026-12-01T08:00:01Z",
                counts, compactor,
            )
            trades, trades_raw = message("trades", [{
                "instId": "BTC-USDT-SWAP", "tradeId": "cap-1",
                "ts": "1796112000200", "px": "100", "sz": "1",
                "side": "buy",
            }])
            _record_market_message(
                router, trades, trades_raw, "2026-12-01T08:00:02Z",
                counts, compactor,
            )
            metadata, metadata_raw = message("instruments", [{
                "instId": "BTC-USDT-SWAP", "ts": "1796112000000",
                "tickSz": "0.1",
            }])
            _record_market_message(
                router, metadata, metadata_raw, "2026-12-01T08:00:03Z",
                counts, compactor,
            )
            for event in compactor.flush():
                router.append(event)
                counts[event["event_type"]] += 1
            path = Path(temp) / "events_20261201.jsonl"
            verified = verify_ledger(path)
            records = [json.loads(line) for line in path.read_text().splitlines()]
            router.close()
        self.assertTrue(verified["valid"])
        self.assertEqual(counts["market_snapshot"], 2)
        self.assertEqual(counts["instrument_metadata"], 1)
        self.assertEqual(len(records), 3)
        trade_record = next(x for x in records if x["payload"].get("channel") == "trades")
        self.assertEqual(
            trade_record["payload"]["evidence_representation"],
            "deterministic_one_second_trade_aggregate",
        )


    def test_checkpoint_round_trip_preserves_pending_buckets_and_deduplication(self):
        original = MarketEventCompactor()
        ticker, ticker_raw = message("tickers", [{
            "instId": "BTC-USDT-SWAP", "ts": "1796112000900", "bidPx": "99",
        }])
        trade_rows = [{
            "instId": "ETH-USDT-SWAP", "tradeId": "persist-1",
            "ts": "1796112000200", "px": "10.25", "sz": "2.5",
            "side": "buy",
        }]
        trades, trades_raw = message("trades", trade_rows)
        original.ingest(ticker, ticker_raw, "2026-12-01T08:00:01Z")
        original.ingest(trades, trades_raw, "2026-12-01T08:00:02Z")

        restored = MarketEventCompactor()
        restored.restore_checkpoint(original.export_checkpoint())
        duplicate, duplicate_raw = message("trades", trade_rows)
        restored.ingest(duplicate, duplicate_raw, "2026-12-01T08:00:03Z")

        expected = original.flush()
        actual = restored.flush()
        self.assertEqual(actual, expected)
        self.assertEqual(restored.counts["duplicate_trade_rows"], 1)

    def test_checkpoint_hash_tampering_is_rejected_without_state_mutation(self):
        c = MarketEventCompactor()
        msg, raw = message("trades", [{
            "instId": "BTC-USDT-SWAP", "tradeId": "hash-1",
            "ts": "1796112000100", "px": "10", "sz": "1", "side": "buy",
        }])
        c.ingest(msg, raw, "2026-12-01T08:00:01Z")
        checkpoint = c.export_checkpoint()
        checkpoint["trades"][0]["rows"][0]["size"] = "99"
        restored = MarketEventCompactor()
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            restored.restore_checkpoint(checkpoint)
        self.assertEqual(restored.flush(), [])

    def test_checkpoint_rejects_mismatched_limits_and_nonempty_target(self):
        c = MarketEventCompactor(max_pending_buckets=10)
        checkpoint = c.export_checkpoint()
        with self.assertRaisesRegex(ValueError, "limits do not match"):
            MarketEventCompactor(max_pending_buckets=11).restore_checkpoint(checkpoint)
        target = MarketEventCompactor()
        msg, raw = message("tickers", [{
            "instId": "BTC-USDT-SWAP", "ts": "1796112000100", "bidPx": "1",
        }])
        target.ingest(msg, raw, "2026-12-01T08:00:01Z")
        with self.assertRaisesRegex(ValueError, "empty compactor"):
            target.restore_checkpoint(checkpoint)

    def test_latest_ticker_wins_even_when_messages_arrive_out_of_order(self):
        c = MarketEventCompactor()
        for ts, bid in [("1796112000900", "90"), ("1796112000100", "10")]:
            msg, raw = message("tickers", [{
                "instId": "BTC-USDT-SWAP", "ts": ts, "bidPx": bid,
            }])
            c.ingest(msg, raw, "2026-12-01T08:00:01Z")
        rows = c.flush()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["payload"]["data"]["bidPx"], "90")

    def test_pending_bucket_limit_fails_closed(self):
        c = MarketEventCompactor(max_pending_buckets=1)
        ticker, raw = message("tickers", [{
            "instId": "BTC-USDT-SWAP", "ts": "1796112000100",
            "bidPx": "10",
        }])
        c.ingest(ticker, raw, "2026-12-01T08:00:01Z")
        trade, raw2 = message("trades", [{
            "instId": "BTC-USDT-SWAP", "tradeId": "cap",
            "ts": "1796112000100", "px": "10", "sz": "1",
            "side": "buy",
        }])
        with self.assertRaises(CompactionLimitReached):
            c.ingest(trade, raw2, "2026-12-01T08:00:02Z")

    def test_trade_id_tracking_limit_fails_closed(self):
        c = MarketEventCompactor(max_tracked_trade_ids=1)
        for trade_id in ("one", "two"):
            msg, raw = message("trades", [{
                "instId": "ETH-USDT-SWAP", "tradeId": trade_id,
                "ts": "1796112000100", "px": "10", "sz": "1",
                "side": "buy",
            }])
            if trade_id == "one":
                c.ingest(msg, raw, "2026-12-01T08:00:01Z")
            else:
                with self.assertRaises(CompactionLimitReached):
                    c.ingest(msg, raw, "2026-12-01T08:00:02Z")


    def test_pending_bucket_limit_failure_is_atomic_and_retry_retains_trade(self):
        c = MarketEventCompactor(max_pending_buckets=1)
        ticker, ticker_raw = message("tickers", [{
            "instId": "BTC-USDT-SWAP", "ts": "1796112000100",
            "bidPx": "10",
        }])
        c.ingest(ticker, ticker_raw, "2026-12-01T08:00:01Z")
        before = c.export_checkpoint()

        trade, trade_raw = message("trades", [{
            "instId": "BTC-USDT-SWAP", "tradeId": "retry-check-1",
            "ts": "1796112000100", "px": "10", "sz": "1",
            "side": "buy",
        }])
        with self.assertRaises(CompactionLimitReached):
            c.ingest(trade, trade_raw, "2026-12-01T08:00:02Z")

        self.assertEqual(c.export_checkpoint(), before)
        c.flush()  # Release the ticker bucket.
        c.ingest(trade, trade_raw, "2026-12-01T08:00:03Z")
        events = c.flush()
        trade_events = [
            e for e in events if e["payload"]["channel"] == "trades"
        ]
        self.assertEqual(len(trade_events), 1)
        self.assertEqual(trade_events[0]["payload"]["trade_count"], 1)
        self.assertEqual(c.counts["trade_rows_compacted"], 1)

    def test_multi_row_capacity_failure_rolls_back_entire_message(self):
        c = MarketEventCompactor(max_pending_buckets=2)
        ticker, ticker_raw = message("tickers", [{
            "instId": "BTC-USDT-SWAP", "ts": "1796112000100",
            "bidPx": "10",
        }])
        c.ingest(ticker, ticker_raw, "2026-12-01T08:00:01Z")
        before = c.export_checkpoint()

        trade, trade_raw = message("trades", [
            {
                "instId": "BTC-USDT-SWAP", "tradeId": "multi-1",
                "ts": "1796112000100", "px": "10", "sz": "1",
                "side": "buy",
            },
            {
                "instId": "BTC-USDT-SWAP", "tradeId": "multi-2",
                "ts": "1796112001100", "px": "11", "sz": "2",
                "side": "sell",
            },
        ])
        with self.assertRaises(CompactionLimitReached):
            c.ingest(trade, trade_raw, "2026-12-01T08:00:02Z")

        self.assertEqual(c.export_checkpoint(), before)
        c.flush()  # Release the ticker bucket.
        c.ingest(trade, trade_raw, "2026-12-01T08:00:03Z")
        events = c.flush()
        trade_events = [
            e for e in events if e["payload"]["channel"] == "trades"
        ]
        self.assertEqual(len(trade_events), 2)
        self.assertEqual(
            sum(e["payload"]["trade_count"] for e in trade_events), 2
        )
        self.assertEqual(c.counts["trade_rows_compacted"], 2)

    def test_prepare_batch_is_deterministic_and_non_destructive(self):
        def build():
            c = MarketEventCompactor()
            ticker, ticker_raw = message("tickers", [{
                "instId": "BTC-USDT-SWAP", "ts": "1796112000900", "bidPx": "99",
            }])
            trade, trade_raw = message("trades", [{
                "instId": "ETH-USDT-SWAP", "tradeId": "stable-1",
                "ts": "1796112000200", "px": "10.25", "sz": "2",
                "side": "buy",
            }])
            c.ingest(ticker, ticker_raw, "2026-12-01T08:00:01Z")
            c.ingest(trade, trade_raw, "2026-12-01T08:00:02Z")
            before = c.export_checkpoint()
            first = c.prepare_batch()
            after = c.export_checkpoint()
            second = c.prepare_batch()
            self.assertEqual(before, after)
            self.assertEqual(first, second)
            self.assertEqual(len({e["event_id"] for e in first["events"]}), len(first["events"]))
            self.assertTrue(all(e["event_id"].startswith("market-evidence-v1:") for e in first["events"]))
            return c, first

        c1, batch1 = build()
        c2, batch2 = build()
        self.assertEqual(batch1, batch2)
        self.assertEqual(c1.counts["ticker_rows_compacted"], 0)
        self.assertEqual(c1.counts["trade_rows_compacted"], 0)

    def test_prepared_batch_freezes_ingestion_and_legacy_flush(self):
        c = MarketEventCompactor()
        ticker, raw = message("tickers", [{
            "instId": "BTC-USDT-SWAP", "ts": "1796112000100", "bidPx": "10",
        }])
        c.ingest(ticker, raw, "2026-12-01T08:00:01Z")
        batch = c.prepare_batch()
        before = c.export_checkpoint()
        with self.assertRaisesRegex(RuntimeError, "cannot ingest"):
            c.ingest(ticker, raw, "2026-12-01T08:00:02Z")
        with self.assertRaisesRegex(RuntimeError, "must be committed"):
            c.flush()
        self.assertEqual(c.export_checkpoint(), before)
        self.assertEqual(c.prepare_batch(), batch)

    def test_commit_batch_clears_exact_prepared_state_once(self):
        c = MarketEventCompactor()
        ticker, raw = message("tickers", [{
            "instId": "BTC-USDT-SWAP", "ts": "1796112000100", "bidPx": "10",
        }])
        trade, raw2 = message("trades", [{
            "instId": "BTC-USDT-SWAP", "tradeId": "commit-1",
            "ts": "1796112000200", "px": "10", "sz": "2", "side": "buy",
        }])
        c.ingest(ticker, raw, "2026-12-01T08:00:01Z")
        c.ingest(trade, raw2, "2026-12-01T08:00:02Z")
        batch = c.prepare_batch()
        with self.assertRaisesRegex(ValueError, "ID mismatch"):
            c.commit_batch("wrong")
        self.assertEqual(c.commit_batch(batch["batch_id"]), {
            "ticker_rows_compacted": 1, "trade_rows_compacted": 1,
        })
        self.assertEqual(c.export_checkpoint()["tickers"], [])
        self.assertEqual(c.export_checkpoint()["trades"], [])
        self.assertEqual(c.counts["ticker_rows_compacted"], 1)
        self.assertEqual(c.counts["trade_rows_compacted"], 1)
        with self.assertRaisesRegex(ValueError, "no compaction batch"):
            c.commit_batch(batch["batch_id"])
        self.assertEqual(c.counts["ticker_rows_compacted"], 1)
        self.assertEqual(c.counts["trade_rows_compacted"], 1)

    def test_event_identity_changes_when_semantic_provenance_changes(self):
        def batch_for(price):
            c = MarketEventCompactor()
            trade, raw = message("trades", [{
                "instId": "SOL-USDT-SWAP", "tradeId": "identity-1",
                "ts": "1796112000100", "px": price, "sz": "1", "side": "buy",
            }])
            c.ingest(trade, raw, "2026-12-01T08:00:01Z")
            return c.prepare_batch()["events"][0]["event_id"]
        self.assertNotEqual(batch_for("10"), batch_for("11"))

    def test_legacy_flush_output_remains_without_stable_ids(self):
        c = MarketEventCompactor()
        ticker, raw = message("tickers", [{
            "instId": "BTC-USDT-SWAP", "ts": "1796112000100", "bidPx": "10",
        }])
        c.ingest(ticker, raw, "2026-12-01T08:00:01Z")
        rows = c.flush()
        self.assertEqual(len(rows), 1)
        self.assertNotIn("event_id", rows[0])
        self.assertEqual(rows[0]["payload"]["evidence_representation"],
                         "latest_ticker_per_instrument_second")


if __name__ == "__main__":
    unittest.main()
