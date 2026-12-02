"""Versioned, read-only envelope for five-phase market observations.

Phase 1/2/4/5 share a 4H state snapshot. Phase 3 retains its distinct
candidate-lifecycle event semantics. This module only wraps existing outputs.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import re

SCHEMA_VERSION = "UNIFIED_FIVE_PHASE_OBSERVATION_EVENT_V1"
ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
PHASE_LABEL_FIELDS = {
    "PHASE1": "phase1_label",
    "PHASE2": "phase2_label",
    "PHASE4": "phase4_label",
    "PHASE5": "phase5_label",
}
CANDIDATE_EVENT_TYPES = {
    "candidate_source_observed", "candidate_available", "candidate_disposition"
}


class ObservationEnvelopeError(ValueError):
    """Invalid or incomplete unified observation event."""


def _canonical(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _timestamp_ms(value: str) -> int:
    if not isinstance(value, str):
        raise ObservationEnvelopeError("event_time_utc must be an ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ObservationEnvelopeError("event_time_utc is invalid") from exc
    if parsed.tzinfo is None:
        raise ObservationEnvelopeError("event_time_utc must include timezone")
    return int(parsed.timestamp() * 1000)


def _identity_event(event: dict, identity: dict) -> dict:
    event = dict(event)
    event["event_id"] = _sha256(_canonical(identity))
    event["event_sha256"] = _sha256(_canonical(event))
    return event


def adapt_phase_state_observation(observation: dict) -> dict:
    """Wrap one causal 4H observation for the Phase 1/2/4/5 state routes."""
    if not isinstance(observation, dict):
        raise ObservationEnvelopeError("phase state observation must be an object")
    asset = observation.get("asset")
    if asset not in ASSETS:
        raise ObservationEnvelopeError("phase state asset is outside frozen universe")
    opened, available = observation.get("bar_ts_ms"), observation.get("available_ts_ms")
    manifest = observation.get("source_manifest_hash")
    source_id = observation.get("observation_id")
    if isinstance(opened, bool) or not isinstance(opened, int) or opened <= 0:
        raise ObservationEnvelopeError("4H bar open timestamp is invalid")
    if isinstance(available, bool) or not isinstance(available, int) or available <= opened:
        raise ObservationEnvelopeError("4H availability timestamp is invalid")
    if not isinstance(manifest, str) or not SHA256_RE.fullmatch(manifest):
        raise ObservationEnvelopeError("4H source manifest must be lowercase SHA-256")
    if not isinstance(source_id, str) or not SHA256_RE.fullmatch(source_id):
        raise ObservationEnvelopeError("source observation ID must be lowercase SHA-256")
    labels = {}
    for phase, field in PHASE_LABEL_FIELDS.items():
        value = observation.get(field)
        if not isinstance(value, str) or not value:
            raise ObservationEnvelopeError(f"{field} is required")
        labels[phase] = value
    payload = {
        "timeframe": "4H",
        "bar_open_ts_ms": opened,
        "available_ts_ms": available,
        "source_manifest_hash": manifest,
        "source_observation_id": source_id,
        "phase_labels": labels,
        "structure_state": observation.get("structure_state"),
        "daily_context": observation.get("daily_context"),
        "daily_context_available_ts_ms": observation.get("daily_context_available_ts_ms"),
        "daily_source_manifest_hash": observation.get("daily_source_manifest_hash"),
        "metrics": {
            key: observation.get(key) for key in (
                "er", "rv", "rv_threshold", "rv_percentile_rank",
                "displacement_24bar_pct", "prior_rv_count",
            )
        },
        "observation_status": observation.get("observation_status", "OK"),
        "execution_mode": "NONE",
        "candidate_created": False,
        "orders_created": False,
        "fills_created": False,
        "pnl_created": False,
    }
    identity = {
        "schema_version": SCHEMA_VERSION,
        "event_kind": "PHASE_STATE_SNAPSHOT",
        "asset": asset,
        "available_ts_ms": available,
        "source_observation_id": source_id,
        "source_manifest_hash": manifest,
    }
    event = {
        "schema_version": SCHEMA_VERSION,
        "event_kind": "PHASE_STATE_SNAPSHOT",
        "event_time_utc": datetime.fromtimestamp(
            available / 1000, tz=timezone.utc
        ).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "received_at_utc": None,
        "asset": asset,
        "instrument": f"{asset}-USDT-SWAP",
        "phase_routes": ["PHASE1", "PHASE2", "PHASE4", "PHASE5"],
        "source_event_id": source_id,
        "source_manifest_hash": manifest,
        "payload": payload,
    }
    return _identity_event(event, identity)


def adapt_phase3_candidate_event(event: dict) -> dict:
    """Wrap one existing Phase 3 candidate ledger event without rewriting it."""
    if not isinstance(event, dict) or event.get("event_type") not in CANDIDATE_EVENT_TYPES:
        raise ObservationEnvelopeError("unsupported Phase 3 candidate ledger event")
    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise ObservationEnvelopeError("Phase 3 candidate payload is required")
    asset = payload.get("asset")
    if asset not in ASSETS:
        raise ObservationEnvelopeError("Phase 3 candidate asset is outside frozen universe")
    instrument = event.get("instrument")
    if instrument != f"{asset}-USDT-SWAP" or payload.get("instrument_id") != instrument:
        raise ObservationEnvelopeError("Phase 3 candidate instrument identity mismatch")
    source_event_id = payload.get("source_event_id")
    candidate_id = payload.get("candidate_id")
    family = payload.get("family")
    if not all(isinstance(x, str) and x for x in (source_event_id, candidate_id, family)):
        raise ObservationEnvelopeError("Phase 3 source event, candidate ID and family are required")
    if family not in {
        "SUPPORT_REJECTION", "RESISTANCE_REJECTION",
        "BREAKOUT_CONTINUATION", "FAILED_BREAKOUT_REVERSAL",
    }:
        raise ObservationEnvelopeError("unsupported Phase 3 candidate family")
    event_time = _timestamp_ms(event.get("event_time_utc"))
    ledger_event_id = event.get("event_id")
    if not isinstance(ledger_event_id, str) or not SHA256_RE.fullmatch(ledger_event_id):
        raise ObservationEnvelopeError("Phase 3 source ledger event ID must be lowercase SHA-256")
    if payload.get("execution_mode") not in (None, "NONE"):
        raise ObservationEnvelopeError("Phase 3 candidate execution mode must remain NONE")
    manifest = payload.get("observation_15m_source_minute_event_manifest_sha256")
    if not isinstance(manifest, str) or not SHA256_RE.fullmatch(manifest):
        raise ObservationEnvelopeError("Phase 3 exact observation-minute source manifest is required")
    if event.get("received_at_utc") is not None:
        _timestamp_ms(event["received_at_utc"])
    identity = {
        "schema_version": SCHEMA_VERSION,
        "event_kind": "PHASE3_CANDIDATE_LIFECYCLE",
        "asset": asset,
        "source_event_id": source_event_id,
        "candidate_id": candidate_id,
        "source_ledger_event_id": ledger_event_id,
        "source_ledger_event_type": event["event_type"],
        "event_time_utc": event["event_time_utc"],
    }
    wrapped_payload = {
        "source_ledger_event_type": event["event_type"],
        "source_ledger_event_id": ledger_event_id,
        "source_candidate_id": candidate_id,
        "family": family,
        "candidate_state": payload.get("candidate_state"),
        "source_event_id": source_event_id,
        "observation_15m_source_minute_event_manifest_sha256": manifest,
        "original_candidate_payload": payload,
        "execution_mode": "NONE",
        "orders_created": False,
        "fills_created": False,
        "pnl_created": False,
    }
    wrapped = {
        "schema_version": SCHEMA_VERSION,
        "event_kind": "PHASE3_CANDIDATE_LIFECYCLE",
        "event_time_utc": event["event_time_utc"],
        "received_at_utc": event.get("received_at_utc"),
        "asset": asset,
        "instrument": instrument,
        "phase_routes": ["PHASE3"],
        "source_event_id": source_event_id,
        "source_manifest_hash": manifest,
        "payload": wrapped_payload,
    }
    return _identity_event(wrapped, identity)


def adapt_five_phase_events(*, phase_state_observations=(), phase3_candidate_events=()):
    """Build deterministic ordered envelopes; original source records are untouched."""
    rows = [
        adapt_phase_state_observation(item) for item in phase_state_observations
    ]
    rows.extend(
        adapt_phase3_candidate_event(item) for item in phase3_candidate_events
    )
    rows.sort(key=lambda item: (
        item["event_time_utc"], item["asset"], item["event_kind"], item["event_id"]
    ))
    ids = [item["event_id"] for item in rows]
    if len(ids) != len(set(ids)):
        raise ObservationEnvelopeError("duplicate unified five-phase event identity")
    return rows
