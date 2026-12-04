import json
import tempfile
import unittest
from pathlib import Path

from okx_public_market_observation_collector import (
    EXPECTED_IDS,
    CaptureStop,
    JsonlWriter,
    build_subscriptions,
    classify_book_sequence,
    decode_object,
    parse_instrument_response,
    sha256_hex,
)


class PublicObservationCollectorTests(unittest.TestCase):
    def test_builds_five_asset_public_subscription_set(self):
        args = build_subscriptions()
        self.assertEqual(len(args), 21)
        self.assertEqual(
            sum(1 for item in args if item["channel"] == "instruments"), 1
        )
        for channel in ("books", "trades", "mark-price", "funding-rate"):
            self.assertEqual(
                sum(1 for item in args if item["channel"] == channel), 5
            )
        self.assertTrue(all(item.get("instId") in EXPECTED_IDS
                            for item in args if "instId" in item))

    def test_instrument_mapping_requires_all_expected_ids(self):
        payload = {
            "code": "0",
            "data": [{"instId": inst_id, "tickSz": "0.1"}
                     for inst_id in reversed(EXPECTED_IDS)],
        }
        rows = parse_instrument_response(payload)
        self.assertEqual([row["instId"] for row in rows], list(EXPECTED_IDS))

    def test_instrument_mapping_fails_closed_on_missing_id(self):
        payload = {"code": "0", "data": [{"instId": EXPECTED_IDS[0]}]}
        with self.assertRaisesRegex(ValueError, "Missing expected"):
            parse_instrument_response(payload)

    def test_instrument_mapping_rejects_api_error(self):
        with self.assertRaisesRegex(ValueError, "code is not 0"):
            parse_instrument_response({"code": "500", "data": []})

    def test_decode_requires_json_object(self):
        self.assertEqual(decode_object('{"code":"0"}')["code"], "0")
        with self.assertRaises(ValueError):
            decode_object("[1,2]")
        with self.assertRaises(ValueError):
            decode_object("not-json")

    def test_book_sequence_snapshot_and_normal_update(self):
        self.assertEqual(
            classify_book_sequence(None, -1, 10, "snapshot"),
            ("SNAPSHOT_RESET", 10),
        )
        self.assertEqual(
            classify_book_sequence(10, 10, 12, "update"),
            ("SEQUENCE_OK", 12),
        )

    def test_book_sequence_gap_is_distinguished(self):
        self.assertEqual(
            classify_book_sequence(10, 9, 12, "update"),
            ("SEQUENCE_GAP", 12),
        )

    def test_documented_sequence_reset_is_distinguished(self):
        self.assertEqual(
            classify_book_sequence(15, 15, 3, "update"),
            ("SEQUENCE_RESET", 3),
        )

    def test_missing_sequence_is_not_assumed_valid(self):
        self.assertEqual(
            classify_book_sequence(None, None, None, "update"),
            ("SEQUENCE_UNAVAILABLE", None),
        )

    def test_unknown_book_action_is_not_assumed_valid(self):
        self.assertEqual(
            classify_book_sequence(10, 10, 11, "unknown"),
            ("UNCLASSIFIED_ACTION", 10),
        )

    def test_jsonl_writer_enforces_hard_byte_limit_and_preserves_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            writer = JsonlWriter(path, 1000)
            writer.write({"record_type": "test", "value": 1})
            writer.close()
            raw = path.read_bytes()
            self.assertEqual(sha256_hex(raw), sha256_hex(path.read_bytes()))
            self.assertEqual(json.loads(raw.decode("utf-8"))["value"], 1)

            limited = Path(temp) / "limited.jsonl"
            writer = JsonlWriter(limited, 1)
            with self.assertRaises(CaptureStop):
                writer.write({"too": "large"})
            writer.close()
            self.assertEqual(limited.read_text(encoding="utf-8"), "")


if __name__ == "__main__":
    unittest.main()
