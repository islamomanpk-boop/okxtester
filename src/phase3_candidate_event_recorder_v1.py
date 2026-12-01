"""Append-only recorder for prospective Phase 3 candidate lifecycle events.

The recorder stores candidate evidence only. It never creates orders, fills,
execution simulations, or PnL. Replays are idempotent by deterministic IDs.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from src.paper_evidence_ledger_v1 import PaperEvidenceLedger
from src.phase3_candidate_event_adapter_v1 import (
    CANDIDATE_RULE_VERSION,
    CandidateEventError,
    validate_candidate_event,
)

TERMINAL_STATES = {"REJECTED", "EXPIRED", "CENSORED"}


class CandidateEventRecorderError(ValueError):
    """Invalid candidate lifecycle event or recorder precondition."""


def timestamp_ms_to_utc(value: Any, field: str) -> str:
    if isinstance(value, bool):
        raise CandidateEventRecorderError(f"{field} must be an exact millisecond timestamp")
    try:
        stamp = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise CandidateEventRecorderError(f"{field} must be an exact millisecond timestamp") from exc
    if stamp != value or stamp <= 0:
        raise CandidateEventRecorderError(f"{field} must be a positive exact millisecond timestamp")
    try:
        return datetime.fromtimestamp(stamp / 1000, tz=timezone.utc).isoformat(
            timespec="milliseconds"
        ).replace("+00:00", "Z")
    except (OverflowError, OSError, ValueError) as exc:
        raise CandidateEventRecorderError(f"{field} is outside supported UTC range") from exc


def record_candidate_state(
    ledger: PaperEvidenceLedger,
    candidate_event: dict,
    *,
    received_at_utc: str,
) -> list[dict]:
    """Append the source-observed fact and its current availability/disposition.

    Calling this again with the same event is a no-op replay. A later candidate
    state update has its own deterministic event timestamp/ID and is retained
    as a separate append-only state observation.
    """
    if not isinstance(ledger, PaperEvidenceLedger):
        raise CandidateEventRecorderError("ledger must be a PaperEvidenceLedger")
    if not isinstance(candidate_event, dict):
        raise CandidateEventRecorderError("candidate_event must be an object")
    try:
        validate_candidate_event(candidate_event)
    except (CandidateEventError, ValueError, TypeError, KeyError) as exc:
        raise CandidateEventRecorderError(f"candidate event failed validation: {exc}") from exc

    if candidate_event.get("candidate_rule_version") != CANDIDATE_RULE_VERSION:
        raise CandidateEventRecorderError("candidate rule version mismatch")
    event_time = timestamp_ms_to_utc(
        candidate_event.get("event_observed_at_ts_ms"), "event_observed_at_ts_ms"
    )
    instrument = candidate_event.get("instrument_id")
    records = []

    source_id = candidate_event.get("candidate_source_observed_event_id")
    if not isinstance(source_id, str) or len(source_id) != 64:
        raise CandidateEventRecorderError("candidate source-observed deterministic event ID is missing")
    records.append(ledger.append_idempotent(
        "candidate_source_observed", candidate_event,
        event_id=source_id, event_time_utc=event_time,
        received_at_utc=received_at_utc, instrument=instrument,
    ))

    state = candidate_event.get("candidate_state")
    if state == "ELIGIBLE":
        available_id = candidate_event.get("candidate_available_event_id")
        if not isinstance(available_id, str) or len(available_id) != 64:
            raise CandidateEventRecorderError("eligible candidate lacks deterministic availability event ID")
        records.append(ledger.append_idempotent(
            "candidate_available", candidate_event,
            event_id=available_id, event_time_utc=event_time,
            received_at_utc=received_at_utc, instrument=instrument,
        ))
    elif state in TERMINAL_STATES:
        disposition_id = candidate_event.get("candidate_disposition_event_id")
        if not isinstance(disposition_id, str) or len(disposition_id) != 64:
            raise CandidateEventRecorderError("terminal candidate lacks deterministic disposition event ID")
        records.append(ledger.append_idempotent(
            "candidate_disposition", candidate_event,
            event_id=disposition_id, event_time_utc=event_time,
            received_at_utc=received_at_utc, instrument=instrument,
        ))

    if candidate_event.get("overlap_cluster_status") == "FINALIZED":
        cluster_id = candidate_event.get("candidate_cluster_finalized_event_id")
        cluster_time = timestamp_ms_to_utc(
            candidate_event.get("cluster_finalized_at_ts_ms"),
            "cluster_finalized_at_ts_ms",
        )
        if not isinstance(cluster_id, str) or len(cluster_id) != 64:
            raise CandidateEventRecorderError("finalized cluster lacks deterministic event ID")
        records.append(ledger.append_idempotent(
            "candidate_cluster_finalized", candidate_event,
            event_id=cluster_id, event_time_utc=cluster_time,
            received_at_utc=received_at_utc, instrument=instrument,
        ))
    return records
