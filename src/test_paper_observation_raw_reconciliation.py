import hashlib
import json
import unittest

from paper_observation_raw_reconciliation import reconcile_records


class RawReconciliationTests(unittest.TestCase):
    def make_record(self, rows=None):
        raw = json.dumps({
            "arg": {"channel": "trades", "instId": "BTC-USDT-SWAP"},
            "data": rows or [{"instId": "BTC-USDT-SWAP", "ts": "123", "tradeId": "x", "px": "1", "sz": "2", "side": "buy"}],
        }, separators=(",", ":"))
        return {
            "record_type": "market_data", "raw_payload": raw,
            "raw_sha256": hashlib.sha256(raw.encode()).hexdigest(),
            "channel": "trades", "inst_id": "BTC-USDT-SWAP",
            "exchange_ts": "123", "action": None,
        }

    def test_matching_raw_and_normalized_fields_pass(self):
        self.assertEqual(reconcile_records([self.make_record()])["issue_count"], 0)

    def test_multi_row_raw_payload_matches_individual_normalized_record(self):
        rows = [{"instId": "ETH-USDT-SWAP", "ts": "122", "px": "1", "sz": "2", "side": "sell", "tradeId": "y"},
                {"instId": "BTC-USDT-SWAP", "ts": "123", "px": "1", "sz": "2", "side": "buy", "tradeId": "x"}]
        self.assertEqual(reconcile_records([self.make_record(rows)])["issue_count"], 0)

    def test_hash_mismatch_detected(self):
        record = self.make_record()
        record["raw_sha256"] = "0" * 64
        self.assertEqual(reconcile_records([record])["issues"][0]["issue"], "raw_sha256_mismatch")

    def test_normalized_field_mismatch_detected(self):
        record = self.make_record()
        record["inst_id"] = "ETH-USDT-SWAP"
        self.assertIn("normalized_row_not_found_in_raw",
                      [item["issue"] for item in reconcile_records([record])["issues"]])

    def test_channel_mismatch_is_detected(self):
        record = self.make_record()
        record["channel"] = "mark-price"
        self.assertIn("channel_mismatch",
                      [item["issue"] for item in reconcile_records([record])["issues"]])

    def test_action_mismatch_is_detected(self):
        record = self.make_record()
        record["action"] = "snapshot"
        self.assertIn("action_mismatch",
                      [item["issue"] for item in reconcile_records([record])["issues"]])

    def test_invalid_json_and_missing_raw_are_reported(self):
        result = reconcile_records([{"raw_payload": "{", "raw_sha256": "x"},
                                     {"record_type": "market_data"}])
        self.assertEqual(result["issue_count"], 2)

    def test_books_row_uses_subscription_inst_id_fallback(self):
        payload = {
            "arg": {"channel": "books", "instId": "SOL-USDT-SWAP"},
            "action": "snapshot",
            "data": [{"ts": "1796654269200", "asks": [], "bids": [], "seqId": 10, "prevSeqId": -1}],
        }
        raw = json.dumps(payload, separators=(",", ":"))
        record = {
            "record_type": "market_data", "inst_id": "SOL-USDT-SWAP",
            "exchange_ts": "1796654269200", "channel": "books",
            "action": "snapshot", "book_sequence_status": "SNAPSHOT_RESET",
            "raw_payload": raw,
            "raw_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        }
        self.assertEqual(reconcile_records([record])["issue_count"], 0)

    def test_row_inst_id_takes_precedence_over_envelope(self):
        payload = {
            "arg": {"channel": "trades", "instId": "SOL-USDT-SWAP"},
            "data": [{"instId": "BTC-USDT-SWAP", "ts": "123", "px": "1", "sz": "2", "side": "buy", "tradeId": "x"}],
        }
        raw = json.dumps(payload, separators=(",", ":"))
        record = {
            "record_type": "market_data", "inst_id": "BTC-USDT-SWAP",
            "exchange_ts": "123", "channel": "trades", "action": None,
            "raw_payload": raw, "raw_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        }
        self.assertEqual(reconcile_records([record])["issue_count"], 0)

    def test_connection_lifecycle_without_raw_payload_is_valid(self):
        record = {"record_type": "connection_lifecycle", "event": "connect_attempt"}
        self.assertEqual(reconcile_records([record])["issue_count"], 0)

    def test_integrity_event_without_raw_payload_is_valid(self):
        record = {"record_type": "integrity_event", "status": "SNAPSHOT_RESET",
                  "raw_sha256": "a" * 64}
        self.assertEqual(reconcile_records([record])["issue_count"], 0)

    def test_market_data_still_requires_raw_payload(self):
        record = {"record_type": "market_data", "inst_id": "SOL-USDT-SWAP"}
        result = reconcile_records([record])
        self.assertEqual(result["issues"][0]["issue"], "raw_payload_missing_or_not_text")


    def make_baseline(self, instrument=None):
        instrument = instrument or {"instId": "BTC-USDT-SWAP", "tickSz": "0.1"}
        payload = {"code": "0", "data": [instrument]}
        raw = json.dumps(payload, separators=(",", ":"))
        return {
            "record_type": "rest_instrument_baseline",
            "inst_id": "BTC-USDT-SWAP",
            "instrument": dict(instrument),
            "raw_payload": raw,
            "raw_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        }

    def test_rest_baseline_exact_raw_instrument_match_passes(self):
        self.assertEqual(reconcile_records([self.make_baseline()])["issue_count"], 0)

    def test_rest_baseline_detects_normalized_instrument_mutation(self):
        record = self.make_baseline()
        record["instrument"]["tickSz"] = "0.2"
        self.assertIn("baseline_instrument_raw_mismatch",
                      [x["issue"] for x in reconcile_records([record])["issues"]])

    def test_rest_baseline_detects_raw_instrument_id_mismatch(self):
        record = self.make_baseline({"instId": "ETH-USDT-SWAP", "tickSz": "0.1"})
        self.assertIn("baseline_raw_inst_id_mismatch",
                      [x["issue"] for x in reconcile_records([record])["issues"]])

    def test_market_data_channel_schema_detects_missing_trade_price(self):
        record = self.make_record()
        payload = json.loads(record["raw_payload"])
        del payload["data"][0]["tradeId"]
        record["raw_payload"] = json.dumps(payload, separators=(",", ":"))
        record["raw_sha256"] = hashlib.sha256(record["raw_payload"].encode()).hexdigest()
        self.assertIn("market_data_field_missing:tradeId",
                      [x["issue"] for x in reconcile_records([record])["issues"]])

    def test_book_sequence_status_is_recomputed(self):
        payload = {
            "arg": {"channel": "books", "instId": "BTC-USDT-SWAP"},
            "action": "snapshot",
            "data": [{"ts": "1", "asks": [], "bids": [], "seqId": 10,
                      "prevSeqId": -1}],
        }
        raw = json.dumps(payload, separators=(",", ":"))
        record = {
            "record_type": "market_data", "raw_payload": raw,
            "raw_sha256": hashlib.sha256(raw.encode()).hexdigest(),
            "channel": "books", "inst_id": "BTC-USDT-SWAP",
            "exchange_ts": "1", "action": "snapshot",
            "book_sequence_status": "SEQUENCE_OK",
        }
        self.assertIn("book_sequence_status_mismatch",
                      [x["issue"] for x in reconcile_records([record])["issues"]])

    def test_invalid_jsonl_record_is_reported(self):
        import tempfile
        from pathlib import Path
        from paper_observation_raw_reconciliation import reconcile_jsonl
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.jsonl"
            path.write_text('not-json\n[]\n', encoding="utf-8")
            result = reconcile_jsonl(path)
        self.assertEqual(
            [x["issue"] for x in result["issues"]],
            ["jsonl_invalid_json", "jsonl_record_not_object"],
        )


if __name__ == "__main__":
    unittest.main()
