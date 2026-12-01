import json
import tempfile
import unittest
from pathlib import Path

from scripts.replay_phase3_prospective_candidate_engine_v1 import (
    atomic_write_json,
    ledger_prefix_head,
    load_verified_records,
)
from src.paper_evidence_ledger_v1 import PaperEvidenceLedger, verify_ledger


class ProspectiveReplayRunnerTests(unittest.TestCase):
    def test_atomic_checkpoint_write_is_valid_and_leaves_no_temp_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "checkpoint.json"
            atomic_write_json(path, {"schema_version": "TEST", "position": 7})
            self.assertEqual(
                json.loads(path.read_text(encoding="utf-8")),
                {"schema_version": "TEST", "position": 7},
            )
            self.assertFalse(path.with_suffix(".json.tmp").exists())

    def test_ledger_prefix_hash_is_deterministic_and_checks_length(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidate.jsonl"
            ledger = PaperEvidenceLedger(path)
            first = ledger.append(
                "market_candle", {"test": 1},
                event_time_utc="2026-12-01T10:00:00.000Z",
                received_at_utc="2026-12-01T10:01:00.000Z",
                instrument="BTC-USDT-SWAP",
                event_id="test-event-1",
            )
            ledger.append(
                "market_candle", {"test": 2},
                event_time_utc="2026-12-01T10:02:00.000Z",
                received_at_utc="2026-12-01T10:03:00.000Z",
                instrument="BTC-USDT-SWAP",
                event_id="test-event-2",
            )
            self.assertEqual(ledger_prefix_head(path, 0), "0" * 64)
            self.assertEqual(ledger_prefix_head(path, 1), first["event_hash"])
            self.assertEqual(ledger_prefix_head(path, 2), verify_ledger(path)["head_hash"])
            with self.assertRaises(ValueError):
                ledger_prefix_head(path, 3)

    def test_verified_record_loader_preserves_order(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            ledger.append(
                "market_candle", {"n": 1},
                event_time_utc="2026-12-01T10:00:00.000Z",
                received_at_utc="2026-12-01T10:01:00.000Z",
                instrument="BTC-USDT-SWAP", event_id="one",
            )
            ledger.append(
                "market_candle", {"n": 2},
                event_time_utc="2026-12-01T10:02:00.000Z",
                received_at_utc="2026-12-01T10:03:00.000Z",
                instrument="BTC-USDT-SWAP", event_id="two",
            )
            records = list(load_verified_records(path))
        self.assertEqual([record["payload"]["n"] for record in records], [1, 2])


if __name__ == "__main__":
    unittest.main()
