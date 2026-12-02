import copy
import tempfile
import unittest
from pathlib import Path

from src.incremental_phase_context_v1 import IncrementalPhaseContext
from src.paper_evidence_ledger_v1 import canonical_bytes
from src.phase3_range_context_v1 import ASSETS
from src.phase3_unified_shared_stream_portfolio_adapter_v1 import (
    Phase3UnifiedSharedStreamPortfolioAdapter,
)
from src.unified_five_phase_atomic_checkpoint_v1 import (
    AtomicCheckpointError,
    create_checkpoint,
    read_atomic_checkpoint,
    validate_checkpoint,
    write_atomic_checkpoint,
)
from test_phase3_unified_shared_stream_portfolio_adapter_v1 import (
    BASE_TS, MINUTE_MS, make_engine, make_record,
)


class UnifiedFivePhaseAtomicCheckpointTests(unittest.TestCase):
    def make_portfolio(self):
        return Phase3UnifiedSharedStreamPortfolioAdapter({
            asset: make_engine(asset) for asset in ASSETS
        })

    def make_contexts(self):
        return {
            asset: IncrementalPhaseContext(asset).checkpoint()
            for asset in ASSETS
        }

    def seed_portfolio(self):
        portfolio = self.make_portfolio()
        last = None
        for index, asset in enumerate(ASSETS, start=1):
            last = make_record(BASE_TS, asset)
            last["sequence"] = index
            portfolio.process_record(last)
        cursor = {
            "sequence": 5,
            "event_id": last["event_id"],
            "event_hash": last["event_hash"],
            "received_at_utc": last["received_at_utc"],
        }
        return portfolio, cursor

    def make_initial_checkpoint(self):
        portfolio, cursor = self.seed_portfolio()
        return create_checkpoint(
            generation=1,
            source_manifest_id=portfolio.source_manifest_id,
            ledger_cursor=cursor,
            phase3_portfolio_checkpoint=portfolio.checkpoint(),
            phase_context_checkpoints=self.make_contexts(),
        )

    def test_checkpoint_bundle_validates_all_five_routes_and_ledger_cursor(self):
        checkpoint = self.make_initial_checkpoint()
        validated = validate_checkpoint(checkpoint)
        self.assertEqual(validated, checkpoint)
        self.assertEqual(checkpoint["generation"], 1)
        self.assertEqual(set(checkpoint["phase_context_checkpoints"]), set(ASSETS))
        self.assertEqual(checkpoint["ledger_cursor"]["sequence"], 5)

    def test_global_cursor_cannot_trail_any_asset_route_cursor(self):
        portfolio, cursor = self.seed_portfolio()
        cursor["sequence"] = 4
        with self.assertRaises(AtomicCheckpointError):
            create_checkpoint(
                generation=1,
                source_manifest_id=portfolio.source_manifest_id,
                ledger_cursor=cursor,
                phase3_portfolio_checkpoint=portfolio.checkpoint(),
                phase_context_checkpoints=self.make_contexts(),
            )

    def test_checkpoint_chain_rejects_backward_or_conflicting_ledger_cursor(self):
        first = self.make_initial_checkpoint()
        portfolio = Phase3UnifiedSharedStreamPortfolioAdapter.restore(
            first["phase3_portfolio_checkpoint"]
        )
        record = make_record(BASE_TS + MINUTE_MS, "BTC")
        record["sequence"] = 6
        portfolio.process_record(record)
        next_cursor = {
            "sequence": 6,
            "event_id": record["event_id"],
            "event_hash": record["event_hash"],
            "received_at_utc": record["received_at_utc"],
        }
        second = create_checkpoint(
            generation=2,
            source_manifest_id=portfolio.source_manifest_id,
            ledger_cursor=next_cursor,
            phase3_portfolio_checkpoint=portfolio.checkpoint(),
            phase_context_checkpoints=self.make_contexts(),
            previous_checkpoint=first,
        )
        self.assertEqual(second["parent_checkpoint_sha256"], first["checkpoint_sha256"])
        stale_cursor = dict(next_cursor, sequence=4)
        with self.assertRaises(AtomicCheckpointError):
            create_checkpoint(
                generation=2,
                source_manifest_id=portfolio.source_manifest_id,
                ledger_cursor=stale_cursor,
                phase3_portfolio_checkpoint=portfolio.checkpoint(),
                phase_context_checkpoints=self.make_contexts(),
                previous_checkpoint=first,
            )

    def test_same_sequence_with_conflicting_global_event_identity_rejected(self):
        first = self.make_initial_checkpoint()
        portfolio = Phase3UnifiedSharedStreamPortfolioAdapter.restore(
            first["phase3_portfolio_checkpoint"]
        )
        cursor = dict(first["ledger_cursor"], event_hash="f" * 64)
        with self.assertRaises(AtomicCheckpointError):
            create_checkpoint(
                generation=2,
                source_manifest_id=portfolio.source_manifest_id,
                ledger_cursor=cursor,
                phase3_portfolio_checkpoint=portfolio.checkpoint(),
                phase_context_checkpoints=self.make_contexts(),
                previous_checkpoint=first,
            )

    def test_phase_context_cannot_be_ahead_of_global_ledger_receipt(self):
        portfolio, cursor = self.seed_portfolio()
        contexts = self.make_contexts()
        future = IncrementalPhaseContext("BTC")
        future.observe_bundle({
            "bar_ts_ms": BASE_TS,
            "available_ts_ms": BASE_TS + 14_400_000,
            "high": 101.0, "low": 99.0, "close": 100.0,
            "source_manifest_hash": "e" * 64,
        })
        contexts["BTC"] = future.checkpoint()
        with self.assertRaises(AtomicCheckpointError):
            create_checkpoint(
                generation=1,
                source_manifest_id=portfolio.source_manifest_id,
                ledger_cursor=cursor,
                phase3_portfolio_checkpoint=portfolio.checkpoint(),
                phase_context_checkpoints=contexts,
            )

    def test_crash_before_replace_preserves_previous_commit(self):
        first = self.make_initial_checkpoint()
        portfolio = Phase3UnifiedSharedStreamPortfolioAdapter.restore(
            first["phase3_portfolio_checkpoint"]
        )
        record = make_record(BASE_TS + MINUTE_MS, "BTC")
        record["sequence"] = 6
        portfolio.process_record(record)
        second = create_checkpoint(
            generation=2,
            source_manifest_id=portfolio.source_manifest_id,
            ledger_cursor={
                "sequence": 6, "event_id": record["event_id"],
                "event_hash": record["event_hash"],
                "received_at_utc": record["received_at_utc"],
            },
            phase3_portfolio_checkpoint=portfolio.checkpoint(),
            phase_context_checkpoints=self.make_contexts(),
            previous_checkpoint=first,
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "five-phase-checkpoint.json"
            write_atomic_checkpoint(path, first)
            with self.assertRaises(RuntimeError):
                write_atomic_checkpoint(path, second, failpoint="before_replace")
            self.assertEqual(read_atomic_checkpoint(path), first)

    def test_crash_after_replace_recovers_new_complete_commit(self):
        first = self.make_initial_checkpoint()
        portfolio = Phase3UnifiedSharedStreamPortfolioAdapter.restore(
            first["phase3_portfolio_checkpoint"]
        )
        record = make_record(BASE_TS + MINUTE_MS, "BTC")
        record["sequence"] = 6
        portfolio.process_record(record)
        second = create_checkpoint(
            generation=2,
            source_manifest_id=portfolio.source_manifest_id,
            ledger_cursor={
                "sequence": 6, "event_id": record["event_id"],
                "event_hash": record["event_hash"],
                "received_at_utc": record["received_at_utc"],
            },
            phase3_portfolio_checkpoint=portfolio.checkpoint(),
            phase_context_checkpoints=self.make_contexts(),
            previous_checkpoint=first,
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "five-phase-checkpoint.json"
            write_atomic_checkpoint(path, first)
            with self.assertRaises(RuntimeError):
                write_atomic_checkpoint(path, second, failpoint="after_replace")
            recovered = read_atomic_checkpoint(path)
            self.assertEqual(recovered, second)
            self.assertEqual(recovered["generation"], 2)

    def test_atomic_commit_rejects_same_sequence_conflicting_ledger_head(self):
        first = self.make_initial_checkpoint()
        forged = copy.deepcopy(first)
        forged["generation"] = 2
        forged["parent_checkpoint_sha256"] = first["checkpoint_sha256"]
        forged["ledger_cursor"]["event_hash"] = "f" * 64
        payload = {k: v for k, v in forged.items() if k != "checkpoint_sha256"}
        import hashlib
        forged["checkpoint_sha256"] = hashlib.sha256(canonical_bytes(payload)).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "five-phase-checkpoint.json"
            write_atomic_checkpoint(path, first)
            with self.assertRaises(AtomicCheckpointError):
                write_atomic_checkpoint(path, forged)
            self.assertEqual(read_atomic_checkpoint(path), first)

    def test_checkpoint_tampering_and_wrong_parent_rejected(self):
        checkpoint = self.make_initial_checkpoint()
        tampered = copy.deepcopy(checkpoint)
        tampered["ledger_cursor"]["sequence"] = 999
        with self.assertRaises(AtomicCheckpointError):
            validate_checkpoint(tampered)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "five-phase-checkpoint.json"
            write_atomic_checkpoint(path, checkpoint)
            wrong_parent = copy.deepcopy(checkpoint)
            wrong_parent["generation"] = 2
            wrong_parent["parent_checkpoint_sha256"] = "f" * 64
            payload = {k: v for k, v in wrong_parent.items() if k != "checkpoint_sha256"}
            import hashlib, json
            wrong_parent["checkpoint_sha256"] = hashlib.sha256(
                json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
            ).hexdigest()
            with self.assertRaises(AtomicCheckpointError):
                write_atomic_checkpoint(path, wrong_parent)


if __name__ == "__main__":
    unittest.main()
