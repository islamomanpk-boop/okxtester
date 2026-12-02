"""Read-only hash-chain-verified replay from a committed five-phase checkpoint.

This coordinator verifies the entire source ledger, binds the checkpoint cursor to
an exact ledger row, then replays only subsequent market_candle records. It does
not append ledger events or claim persisted-envelope reconciliation.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from src.paper_evidence_ledger_v1 import canonical_bytes, verify_ledger
from src.unified_five_phase_atomic_checkpoint_v1 import validate_checkpoint
from src.unified_five_phase_observation_supervisor_v1 import (
    UnifiedFivePhaseObservationSupervisor,
)

SCHEMA_VERSION = "UNIFIED_FIVE_PHASE_READ_ONLY_REPLAY_REPORT_V1"


def _verify_asset_cursors(checkpoint: dict, records_by_sequence: dict[int, dict]) -> None:
    """Bind every saved Phase 3 route cursor to its exact verified ledger row."""
    from src.phase3_range_context_v1 import ASSETS

    portfolio = checkpoint.get("phase3_portfolio_checkpoint")
    adapters = portfolio.get("adapters") if isinstance(portfolio, dict) else None
    if not isinstance(adapters, dict) or set(adapters) != set(ASSETS):
        raise FivePhaseReplayError("checkpoint does not contain all five asset route cursors")
    for asset in ASSETS:
        route = adapters[asset]
        sequence = route.get("last_ledger_sequence")
        event_id = route.get("last_ledger_event_id")
        event_hash = route.get("last_ledger_event_hash")
        received_at = route.get("last_received_at_utc")
        if sequence is None or event_id is None or event_hash is None or received_at is None:
            raise FivePhaseReplayError(f"{asset}: checkpoint route cursor is incomplete")
        row = records_by_sequence.get(sequence)
        if row is None:
            raise FivePhaseReplayError(f"{asset}: checkpoint route sequence is absent from verified ledger")
        if (row.get("event_type") != "market_candle"
                or row.get("instrument") != f"{asset}-USDT-SWAP"
                or row.get("event_id") != event_id
                or row.get("event_hash") != event_hash
                or row.get("received_at_utc") != received_at):
            raise FivePhaseReplayError(f"{asset}: checkpoint route cursor does not match its exact ledger row")


class FivePhaseReplayError(ValueError):
    """Ledger, checkpoint cursor, or replay integrity failure."""


def replay_from_checkpoint(
    ledger_path: str | Path, checkpoint: dict
) -> dict[str, Any]:
    """Verify and replay a JSONL ledger without modifying either input."""
    validated = validate_checkpoint(checkpoint)
    summary = verify_ledger(ledger_path)
    target = validated["ledger_cursor"]
    cursor_record = None
    records_after = []
    records_by_sequence = {}
    with Path(ledger_path).open("rb") as handle:
        for raw in handle:
            record = json.loads(raw)
            records_by_sequence[record["sequence"]] = record
            if record["sequence"] == target["sequence"]:
                cursor_record = record
            elif record["sequence"] > target["sequence"]:
                records_after.append(record)

    if cursor_record is None:
        raise FivePhaseReplayError("checkpoint ledger cursor sequence is absent")
    if (
        cursor_record["event_id"] != target["event_id"]
        or cursor_record["event_hash"] != target["event_hash"]
        or cursor_record["received_at_utc"] != target["received_at_utc"]
    ):
        raise FivePhaseReplayError("checkpoint cursor does not match exact verified ledger row")

    _verify_asset_cursors(validated, records_by_sequence)
    supervisor = UnifiedFivePhaseObservationSupervisor.restore(validated)
    emitted = []
    replayed_market_rows = 0
    skipped_non_market_rows = 0
    for record in records_after:
        if record["event_type"] != "market_candle":
            skipped_non_market_rows += 1
            continue
        emitted.extend(supervisor.process_record(
            record, source_ledger_path=str(Path(ledger_path))
        ))
        replayed_market_rows += 1

    event_ids = [event["event_id"] for event in emitted]
    if len(event_ids) != len(set(event_ids)):
        raise FivePhaseReplayError("replay emitted duplicate unified observation identities")
    report_payload = {
        "schema_version": SCHEMA_VERSION,
        "ledger_verified": True,
        "ledger_rows": summary["rows"],
        "ledger_head_hash": summary["head_hash"],
        "checkpoint_generation": validated["generation"],
        "checkpoint_sha256": validated["checkpoint_sha256"],
        "checkpoint_cursor_sequence": target["sequence"],
        "replayed_market_candle_rows": replayed_market_rows,
        "skipped_non_market_rows": skipped_non_market_rows,
        "generated_observation_count": len(emitted),
        "generated_observation_event_ids": event_ids,
        "source_ledger_modified": False,
        "checkpoint_modified": False,
        "persisted_observation_reconciliation": "NOT_PERFORMED",
        "paper_observation_authorized": False,
    }
    report_payload["report_sha256"] = hashlib.sha256(
        canonical_bytes(report_payload)
    ).hexdigest()
    return report_payload
