import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.phase3_range_context_v1 import ASSETS
from src.unified_five_phase_read_only_replay_v1 import (
    FivePhaseReplayError, _verify_asset_cursors, replay_from_checkpoint,
)


class FakeSupervisor:
    seen = []

    @classmethod
    def restore(cls, checkpoint):
        cls.seen = []
        return cls()

    def process_record(self, record, *, source_ledger_path=None):
        self.seen.append(record["sequence"])
        return [{
            "event_id": f"event-{record['sequence']}",
            "event_kind": "PHASE_STATE_SNAPSHOT",
        }]


class ReadOnlyReplayTests(unittest.TestCase):
    def setUp(self):
        self.checkpoint = {
            "generation": 1,
            "checkpoint_sha256": "c" * 64,
            "ledger_cursor": {
                "sequence": 1, "event_id": "id-1",
                "event_hash": "a" * 64, "received_at_utc": "2026-01-01T00:00:00.000Z",
            },
        }
        self.rows = [
            {"sequence": 1, "event_id": "id-1", "event_hash": "a" * 64,
             "received_at_utc": "2026-01-01T00:00:00.000Z", "event_type": "connection"},
            {"sequence": 2, "event_id": "id-2", "event_hash": "b" * 64,
             "received_at_utc": "2026-01-01T00:01:00.000Z", "event_type": "market_candle"},
            {"sequence": 3, "event_id": "id-3", "event_hash": "d" * 64,
             "received_at_utc": "2026-01-01T00:02:00.000Z", "event_type": "collector_health"},
        ]

    def test_asset_cursors_bind_exact_rows_for_all_assets(self):
        adapters = {}
        rows_by_sequence = {}
        for sequence, asset in enumerate(ASSETS, start=1):
            row = {
                "sequence": sequence, "event_type": "market_candle",
                "instrument": f"{asset}-USDT-SWAP",
                "event_id": f"event-{asset}", "event_hash": str(sequence) * 64,
                "received_at_utc": f"2026-01-01T00:0{sequence}:00.000Z",
            }
            rows_by_sequence[sequence] = row
            adapters[asset] = {
                "last_ledger_sequence": sequence,
                "last_ledger_event_id": row["event_id"],
                "last_ledger_event_hash": row["event_hash"],
                "last_received_at_utc": row["received_at_utc"],
            }
        checkpoint = {"phase3_portfolio_checkpoint": {"adapters": adapters}}
        _verify_asset_cursors(checkpoint, rows_by_sequence)

        altered = {key: dict(value) for key, value in rows_by_sequence.items()}
        altered[3]["event_hash"] = "f" * 64
        with self.assertRaises(FivePhaseReplayError):
            _verify_asset_cursors(checkpoint, altered)

    def test_replays_only_market_rows_after_exact_cursor_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.jsonl"
            path.write_text("".join(json.dumps(row) + "\n" for row in self.rows))
            original = path.read_bytes()
            with patch(
                "src.unified_five_phase_read_only_replay_v1.validate_checkpoint",
                return_value=self.checkpoint,
            ), patch(
                "src.unified_five_phase_read_only_replay_v1.verify_ledger",
                return_value={"valid": True, "rows": 3, "head_hash": "d" * 64},
            ), patch(
                "src.unified_five_phase_read_only_replay_v1._verify_asset_cursors",
            ), patch(
                "src.unified_five_phase_read_only_replay_v1.UnifiedFivePhaseObservationSupervisor",
                FakeSupervisor,
            ):
                report = replay_from_checkpoint(path, self.checkpoint)
            self.assertEqual(FakeSupervisor.seen, [2])
            self.assertEqual(report["replayed_market_candle_rows"], 1)
            self.assertEqual(report["skipped_non_market_rows"], 1)
            self.assertEqual(report["generated_observation_event_ids"], ["event-2"])
            self.assertFalse(report["source_ledger_modified"])
            self.assertEqual(path.read_bytes(), original)

    def test_rejects_cursor_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.jsonl"
            path.write_text("".join(json.dumps(row) + "\n" for row in self.rows))
            bad = dict(self.checkpoint)
            bad["ledger_cursor"] = dict(
                self.checkpoint["ledger_cursor"], event_hash="f" * 64
            )
            with patch(
                "src.unified_five_phase_read_only_replay_v1.validate_checkpoint",
                return_value=bad,
            ), patch(
                "src.unified_five_phase_read_only_replay_v1.verify_ledger",
                return_value={"valid": True, "rows": 3, "head_hash": "d" * 64},
            ):
                with self.assertRaises(FivePhaseReplayError):
                    replay_from_checkpoint(path, bad)


if __name__ == "__main__":
    unittest.main()
