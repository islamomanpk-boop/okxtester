"""Replay-safe commit coordinator for deterministic paper-evidence batches.

This module is offline-only. It does not connect to OKX or create orders.
A durable pre-batch checkpoint remains the recovery source until every
expected event is present in a verified append-only ledger and the post-batch
checkpoint has been durably replaced.
"""
from __future__ import annotations

from contextlib import contextmanager
import fcntl
from pathlib import Path
from typing import Any, Callable

from okx_paper_event_compactor_v1 import MarketEventCompactor
from paper_compactor_checkpoint_v1 import (
    restore_compactor_checkpoint,
    save_compactor_checkpoint,
)
from paper_evidence_ledger_v1 import PaperEvidenceLedger, verify_ledger, _normalise_utc


FaultHook = Callable[[str], None]

@contextmanager
def _exclusive_evidence_writer_lock(ledger_path: str | Path):
    """Share the collector's directory lock; never run two writers together."""
    directory = Path(ledger_path).parent
    directory.mkdir(parents=True, exist_ok=True)
    lock_path = directory / ".paper-evidence.lock"
    handle = lock_path.open("a+")
    try:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError(
                "evidence directory already has an active writer"
            ) from exc
        yield
    finally:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        finally:
            handle.close()




def _hit(hook: FaultHook | None, stage: str) -> None:
    if hook is not None:
        hook(stage)


def _append_and_verify(
    compactor: MarketEventCompactor,
    ledger_path: str | Path,
    checkpoint_path: str | Path,
    *,
    fault_hook: FaultHook | None = None,
    checkpoint_phase: str = "post",
    max_file_bytes: int | None = None,
) -> dict[str, Any]:
    batch = compactor.prepare_batch()
    _hit(fault_hook, "after_prepare")
    ledger = PaperEvidenceLedger(ledger_path)
    # Existing bytes may have survived a prior failed fsync without being
    # durable. Re-fsync the verified ledger before idempotent replay can
    # advance the post-batch checkpoint.
    ledger.sync_existing()
    for index, event in enumerate(batch["events"], start=1):
        ledger.append_idempotent(
            event["event_type"],
            event["payload"],
            event_time_utc=event["event_time_utc"],
            received_at_utc=event["received_at_utc"],
            instrument=event["instrument"],
            event_id=event["event_id"],
            max_file_bytes=max_file_bytes,
        )
        _hit(fault_hook, f"after_append_{index}")

    # Confirm both ledger data and its directory entry are durable before
    # verification can lead to a post-batch checkpoint advance.
    ledger.sync_existing()
    _hit(fault_hook, "after_all_appends")

    summary = verify_ledger(ledger_path)
    if not summary["valid"]:
        raise ValueError("ledger verification did not pass")
    verified_ledger = PaperEvidenceLedger(ledger_path)
    for event in batch["events"]:
        record = verified_ledger._records_by_id.get(event["event_id"])
        expected = {
            "event_type": event["event_type"],
            "event_time_utc": _normalise_utc(event["event_time_utc"], "event_time_utc"),
            "received_at_utc": _normalise_utc(event["received_at_utc"], "received_at_utc"),
            "instrument": event["instrument"],
            "payload": event["payload"],
        }
        if record is None:
            raise ValueError(f"batch event missing from verified ledger: {event['event_id']}")
        actual = {key: record[key] for key in expected}
        # Compare canonical JSON semantics, not Python object identity.
        import json
        if json.dumps(actual, sort_keys=True, separators=(",", ":"), ensure_ascii=False) != json.dumps(
            expected, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ):
            raise ValueError(f"verified ledger event differs: {event['event_id']}")
    _hit(fault_hook, "after_ledger_verify")

    committed = compactor.commit_batch(batch["batch_id"])
    _hit(fault_hook, "after_compactor_commit")

    def phase_hook(stage: str) -> None:
        _hit(fault_hook, f"{checkpoint_phase}_{stage}")

    save_compactor_checkpoint(checkpoint_path, compactor, fault_hook=phase_hook)
    _hit(fault_hook, "after_post_checkpoint")
    return {
        "batch_id": batch["batch_id"],
        "events_expected": len(batch["events"]),
        "ledger_rows": summary["rows"],
        "ledger_head_hash": summary["head_hash"],
        "committed_counts": committed,
        "checkpoint_sha256": compactor.export_checkpoint()["checkpoint_sha256"],
    }


def _commit_current_batch_unlocked(
    compactor: MarketEventCompactor,
    ledger_path: str | Path,
    checkpoint_path: str | Path,
    *,
    fault_hook: FaultHook | None = None,
    max_file_bytes: int | None = None,
) -> dict[str, Any]:
    """Persist current pending state, append idempotently, verify, then advance.

    Call only for a new batch after the previous transaction has completed.
    If this function is interrupted, recover with recover_pending_batch() rather
    than starting a new transaction from an in-memory state.
    """
    checkpoint_file = Path(checkpoint_path)
    if checkpoint_file.exists():
        prior = MarketEventCompactor(
            max_pending_buckets=compactor.max_pending_buckets,
            max_tracked_trade_ids=compactor.max_tracked_trade_ids,
        )
        restore_compactor_checkpoint(checkpoint_file, prior)
        prior_state = prior.export_checkpoint()
        if prior_state["tickers"] or prior_state["trades"]:
            raise RuntimeError(
                "an unresolved pending checkpoint exists; recover it before starting a new batch"
            )
    save_compactor_checkpoint(
        checkpoint_path,
        compactor,
        fault_hook=lambda stage: _hit(fault_hook, f"pre_{stage}"),
    )
    _hit(fault_hook, "after_pre_checkpoint")
    return _append_and_verify(
        compactor, ledger_path, checkpoint_path, fault_hook=fault_hook,
        max_file_bytes=max_file_bytes,
    )


def commit_current_batch(
    compactor: MarketEventCompactor,
    ledger_path: str | Path,
    checkpoint_path: str | Path,
    *,
    fault_hook: FaultHook | None = None,
    max_file_bytes: int | None = None,
) -> dict[str, Any]:
    """Commit a batch while holding the same exclusive lock as the collector."""
    with _exclusive_evidence_writer_lock(ledger_path):
        return _commit_current_batch_unlocked(
            compactor, ledger_path, checkpoint_path,
            fault_hook=fault_hook, max_file_bytes=max_file_bytes,
        )


def _recover_pending_batch_unlocked(
    ledger_path: str | Path,
    checkpoint_path: str | Path,
    *,
    max_pending_buckets: int = 50_000,
    max_tracked_trade_ids: int = 250_000,
    fault_hook: FaultHook | None = None,
    max_file_bytes: int | None = None,
) -> dict[str, Any]:
    """Restore the durable pre-batch checkpoint and safely replay its batch."""
    restored = MarketEventCompactor(
        max_pending_buckets=max_pending_buckets,
        max_tracked_trade_ids=max_tracked_trade_ids,
    )
    restore_compactor_checkpoint(checkpoint_path, restored)
    _hit(fault_hook, "after_restore")
    return _append_and_verify(
        restored, ledger_path, checkpoint_path, fault_hook=fault_hook,
        max_file_bytes=max_file_bytes,
    )


def recover_pending_batch(
    ledger_path: str | Path,
    checkpoint_path: str | Path,
    *,
    max_pending_buckets: int = 50_000,
    max_tracked_trade_ids: int = 250_000,
    fault_hook: FaultHook | None = None,
    max_file_bytes: int | None = None,
) -> dict[str, Any]:
    """Recover a batch while holding the same exclusive lock as the collector."""
    with _exclusive_evidence_writer_lock(ledger_path):
        return _recover_pending_batch_unlocked(
            ledger_path, checkpoint_path,
            max_pending_buckets=max_pending_buckets,
            max_tracked_trade_ids=max_tracked_trade_ids,
            fault_hook=fault_hook, max_file_bytes=max_file_bytes,
        )
