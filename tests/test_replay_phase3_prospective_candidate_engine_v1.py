import json
import tempfile
import unittest
from pathlib import Path

from scripts.replay_phase3_prospective_candidate_engine_v1 import (
    append_candidate_events,
    atomic_write_json,
    ledger_prefix_head,
    load_verified_records,
)
from src.phase3_candidate_event_adapter_v1 import (
    attach_first_minute_source_provenance,
    resolve_first_minute_candidate,
)
from src.phase3_prospective_candidate_engine_v1 import Phase3ProspectiveCandidateEngine
from tests.test_phase3_candidate_event_recorder_v1 import build as build_candidate_event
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

    def test_candidate_event_ledger_replay_is_idempotent_and_time_aligned(self):
        from datetime import datetime, timezone
        import hashlib

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidate.jsonl"
            ledger = PaperEvidenceLedger(path)
            pending = build_candidate_event("PENDING")
            signal_close = pending["signal_available_at_ts_ms"]
            observed_at = signal_close + 65_000
            eligible = resolve_first_minute_candidate(
                pending, status="PRESENT", observed_at_ts_ms=observed_at
            )
            eligible = attach_first_minute_source_provenance(
                eligible,
                {
                    "event_id": "okx-candle1m-" + hashlib.sha256(b"first-minute").hexdigest(),
                    "event_hash": hashlib.sha256(b"first-minute-hash").hexdigest(),
                },
                status="PRESENT",
            )
            received_at = datetime.fromtimestamp(
                observed_at / 1000, tz=timezone.utc
            ).isoformat(timespec="milliseconds").replace("+00:00", "Z")
            # _ledger_event is intentionally an instance method; its current
            # implementation is pure with respect to instance state.
            engine = object.__new__(Phase3ProspectiveCandidateEngine)
            source_record = engine._ledger_event(
                pending, "candidate_source_observed", received_at
            )
            available_record = engine._ledger_event(
                eligible, "candidate_available", received_at
            )
            events = [source_record, available_record]

            append_candidate_events(ledger, events)
            first = verify_ledger(path)
            self.assertEqual(first["rows"], 2)
            self.assertEqual(
                available_record["event_time_utc"],
                received_at,
                "candidate_available time must be the exact first-minute observation time",
            )

            append_candidate_events(ledger, events)
            replay = verify_ledger(path)
            self.assertEqual(replay["rows"], 2)
            self.assertEqual(replay["head_hash"], first["head_hash"])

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
