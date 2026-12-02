"""Atomic, ledger-bound checkpoint bundle for five-phase observation state.

The coordinator is offline state persistence only. It creates no collector,
exchange request, order, fill, PnL, or paper observation.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import tempfile

from src.incremental_phase_context_v1 import IncrementalPhaseContext
from src.paper_evidence_ledger_v1 import canonical_bytes, normalise_utc
from src.phase3_range_context_v1 import ASSETS
from src.phase3_unified_shared_stream_portfolio_adapter_v1 import (
    Phase3UnifiedSharedStreamPortfolioAdapter,
)

SCHEMA_VERSION = "UNIFIED_FIVE_PHASE_ATOMIC_CHECKPOINT_V1"
SHA256_RE = set("0123456789abcdef")


class AtomicCheckpointError(ValueError):
    """Invalid checkpoint, ledger cursor, or commit transition."""


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _is_sha256(value):
    return (
        isinstance(value, str) and len(value) == 64
        and all(ch in SHA256_RE for ch in value)
    )


def _cursor(cursor):
    if not isinstance(cursor, dict):
        raise AtomicCheckpointError("global ledger cursor must be an object")
    sequence = cursor.get("sequence")
    if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 1:
        raise AtomicCheckpointError("global ledger cursor sequence is invalid")
    if not isinstance(cursor.get("event_id"), str) or not cursor["event_id"]:
        raise AtomicCheckpointError("global ledger cursor event ID is required")
    if not _is_sha256(cursor.get("event_hash")):
        raise AtomicCheckpointError("global ledger cursor event hash is invalid")
    try:
        received = normalise_utc(cursor.get("received_at_utc"), "received_at_utc")
    except ValueError as exc:
        raise AtomicCheckpointError(str(exc)) from exc
    return {
        "sequence": sequence,
        "event_id": cursor["event_id"],
        "event_hash": cursor["event_hash"],
        "received_at_utc": received,
    }


def _validate_payload(payload):
    if payload.get("schema_version") != SCHEMA_VERSION:
        raise AtomicCheckpointError("unsupported atomic five-phase checkpoint schema")
    generation = payload.get("generation")
    if isinstance(generation, bool) or not isinstance(generation, int) or generation < 1:
        raise AtomicCheckpointError("checkpoint generation is invalid")
    parent = payload.get("parent_checkpoint_sha256")
    if generation == 1:
        if parent is not None:
            raise AtomicCheckpointError("genesis checkpoint cannot have a parent")
    elif not _is_sha256(parent):
        raise AtomicCheckpointError("non-genesis checkpoint requires a parent hash")
    manifest = payload.get("source_manifest_id")
    if not isinstance(manifest, str) or not manifest:
        raise AtomicCheckpointError("shared source manifest identity is required")
    cursor = _cursor(payload.get("ledger_cursor"))
    if cursor != payload.get("ledger_cursor"):
        raise AtomicCheckpointError("ledger cursor timestamp is not canonical UTC")

    phase3 = payload.get("phase3_portfolio_checkpoint")
    try:
        portfolio = Phase3UnifiedSharedStreamPortfolioAdapter.restore(phase3)
    except Exception as exc:
        raise AtomicCheckpointError(f"Phase 3 portfolio checkpoint is invalid: {exc}") from exc
    if portfolio.source_manifest_id != manifest:
        raise AtomicCheckpointError("Phase 3 portfolio source manifest mismatch")

    contexts = payload.get("phase_context_checkpoints")
    if not isinstance(contexts, dict) or set(contexts) != set(ASSETS):
        raise AtomicCheckpointError("all five Phase 1/2/4/5 context checkpoints are required")
    cursor_ms = int(__import__("datetime").datetime.fromisoformat(
        cursor["received_at_utc"].replace("Z", "+00:00")
    ).timestamp() * 1000)
    for asset in ASSETS:
        adapter = portfolio.adapters[asset]
        if adapter.last_ledger_sequence is None:
            raise AtomicCheckpointError(f"{asset}: Phase 3 stream is not bound to a sequenced ledger cursor")
        if adapter.last_ledger_sequence > cursor["sequence"]:
            raise AtomicCheckpointError(f"{asset}: route ledger cursor is ahead of global ledger")
        if adapter.last_received_at_utc is None or normalise_utc(
            adapter.last_received_at_utc, f"{asset}.last_received_at_utc"
        ) > cursor["received_at_utc"]:
            raise AtomicCheckpointError(f"{asset}: Phase 3 route receipt is ahead of global cursor")
        if adapter.last_ledger_event_id is None or adapter.last_ledger_event_hash is None:
            raise AtomicCheckpointError(f"{asset}: Phase 3 route ledger identity is incomplete")
        try:
            context = IncrementalPhaseContext.restore(
                contexts[asset], expected_asset=asset
            )
        except Exception as exc:
            raise AtomicCheckpointError(f"{asset}: phase context checkpoint is invalid: {exc}") from exc
        for name in ("last_4h_input", "last_daily_input"):
            bar = getattr(context, name)
            if bar is not None and bar["available_ts_ms"] > cursor_ms:
                raise AtomicCheckpointError(f"{asset}: {name} is ahead of global ledger receipt time")
    return portfolio, cursor


def create_checkpoint(
    *,
    generation: int,
    source_manifest_id: str,
    ledger_cursor: dict,
    phase3_portfolio_checkpoint: dict,
    phase_context_checkpoints: dict,
    previous_checkpoint: dict | None = None,
) -> dict:
    """Build and validate a full five-asset state bundle with a parent link."""
    if previous_checkpoint is None:
        if generation != 1:
            raise AtomicCheckpointError("first checkpoint generation must be 1")
        parent_hash = None
    else:
        previous = validate_checkpoint(previous_checkpoint)
        if generation != previous["generation"] + 1:
            raise AtomicCheckpointError("checkpoint generation must advance exactly once")
        parent_hash = previous["checkpoint_sha256"]
        previous_cursor = previous["ledger_cursor"]
        next_cursor = _cursor(ledger_cursor)
        if next_cursor["sequence"] < previous_cursor["sequence"]:
            raise AtomicCheckpointError("global ledger cursor moved backwards")
        if next_cursor["sequence"] == previous_cursor["sequence"] and (
            next_cursor["event_id"] != previous_cursor["event_id"]
            or next_cursor["event_hash"] != previous_cursor["event_hash"]
        ):
            raise AtomicCheckpointError("same ledger sequence has conflicting event identity")
    payload = {
        "schema_version": SCHEMA_VERSION,
        "generation": generation,
        "parent_checkpoint_sha256": parent_hash,
        "source_manifest_id": source_manifest_id,
        "ledger_cursor": _cursor(ledger_cursor),
        "phase3_portfolio_checkpoint": phase3_portfolio_checkpoint,
        "phase_context_checkpoints": phase_context_checkpoints,
    }
    _validate_payload(payload)
    return {**payload, "checkpoint_sha256": _sha256(canonical_bytes(payload))}


def validate_checkpoint(checkpoint: dict) -> dict:
    if not isinstance(checkpoint, dict):
        raise AtomicCheckpointError("checkpoint must be an object")
    payload = {key: value for key, value in checkpoint.items() if key != "checkpoint_sha256"}
    supplied = checkpoint.get("checkpoint_sha256")
    actual = _sha256(canonical_bytes(payload))
    if not _is_sha256(supplied) or supplied != actual:
        raise AtomicCheckpointError("atomic checkpoint integrity hash mismatch")
    _validate_payload(payload)
    return checkpoint


def read_atomic_checkpoint(path: str | Path) -> dict:
    target = Path(path)
    try:
        with target.open("rb") as handle:
            raw = handle.read()
        checkpoint = json.loads(raw)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AtomicCheckpointError(f"cannot read committed checkpoint: {exc}") from exc
    return validate_checkpoint(checkpoint)


def write_atomic_checkpoint(
    path: str | Path, checkpoint: dict, *, failpoint: str | None = None
) -> dict:
    """Commit one complete bundle by same-directory fsync + atomic replace.

    failpoint='before_replace' and 'after_replace' exist only for deterministic
    crash-recovery tests. Production callers must leave failpoint unset.
    """
    validate_checkpoint(checkpoint)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        current = read_atomic_checkpoint(target)
        if checkpoint["generation"] != current["generation"] + 1:
            raise AtomicCheckpointError("commit generation does not follow current checkpoint")
        if checkpoint["parent_checkpoint_sha256"] != current["checkpoint_sha256"]:
            raise AtomicCheckpointError("commit parent does not match current checkpoint")
        old_cursor = current["ledger_cursor"]
        new_cursor = checkpoint["ledger_cursor"]
        if new_cursor["sequence"] < old_cursor["sequence"]:
            raise AtomicCheckpointError("committed ledger cursor cannot move backwards")
        if new_cursor["sequence"] == old_cursor["sequence"] and (
            new_cursor["event_id"] != old_cursor["event_id"]
            or new_cursor["event_hash"] != old_cursor["event_hash"]
        ):
            raise AtomicCheckpointError("same committed ledger sequence has conflicting identity")
    else:
        if checkpoint["generation"] != 1 or checkpoint["parent_checkpoint_sha256"] is not None:
            raise AtomicCheckpointError("first committed checkpoint must be generation 1")

    raw = canonical_bytes(checkpoint) + b"\n"
    fd, temp_name = tempfile.mkstemp(
        prefix=f".{target.name}.", suffix=".tmp", dir=str(target.parent)
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        if failpoint == "before_replace":
            raise RuntimeError("simulated crash before atomic replace")
        os.replace(temp_name, target)
        directory_fd = os.open(str(target.parent), os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
        if failpoint == "after_replace":
            raise RuntimeError("simulated crash after atomic replace")
    except Exception:
        try:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
        except OSError:
            pass
        raise
    return read_atomic_checkpoint(target)
