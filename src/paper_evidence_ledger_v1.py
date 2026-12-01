"""Append-only SHA-256 chained evidence ledger.

This module records research evidence only. It does not connect to an exchange,
submit orders, or claim that a modelled paper fill is an exchange fill.
"""
from __future__ import annotations

import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "paper-evidence-ledger-v1"
GENESIS_HASH = "0" * 64
CANDIDATE_EVENT_TYPES = {
    "candidate_source_observed", "candidate_available",
    "candidate_disposition", "candidate_cluster_finalized",
}
ALLOWED_EVENT_TYPES = {
    "market_candle", "connection", "collector_health",
    "signal", "order_intent", "order_state", "paper_fill",
    *CANDIDATE_EVENT_TYPES,
}
PAPER_FILL_BASES = {"MODELLED", "VENUE_PAPER", "SYNTHETIC_TEST"}
# Stage 3/5 gates are not accepted yet; keep event names readable for audit,
# but prohibit writing order-lifecycle records until a separately approved gate exists.
ORDER_LIFECYCLE_RECORDING_ENABLED = False


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace(
        "+00:00", "Z"
    )


def normalise_utc(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat(
        timespec="milliseconds"
    ).replace("+00:00", "Z")


def canonical_bytes(value: dict[str, Any]) -> bytes:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Event must be finite JSON data: {exc}") from exc


def event_hash(value: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def verify_ledger(path: str | Path) -> dict[str, Any]:
    ledger_path = Path(path)
    if not ledger_path.exists():
        return {"valid": True, "rows": 0, "head_hash": GENESIS_HASH, "event_types": {}}
    previous_hash = GENESIS_HASH
    expected_sequence = 1
    event_ids: set[str] = set()
    event_types: dict[str, int] = {}
    with ledger_path.open("rb") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            if not raw_line.endswith(b"\n"):
                raise ValueError(f"Ledger line {line_number} is incomplete")
            try:
                record = json.loads(raw_line)
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ValueError(f"Ledger line {line_number} is invalid JSON") from exc
            required = {
                "schema_version", "sequence", "event_id", "event_type",
                "event_time_utc", "received_at_utc", "instrument", "payload",
                "previous_hash", "event_hash",
            }
            if not isinstance(record, dict) or set(record) != required:
                raise ValueError(f"Ledger line {line_number} has an invalid schema")
            if record["schema_version"] != SCHEMA_VERSION:
                raise ValueError(f"Ledger line {line_number} has an unknown schema")
            if record["sequence"] != expected_sequence:
                raise ValueError(f"Ledger sequence break at line {line_number}")
            if record["previous_hash"] != previous_hash:
                raise ValueError(f"Ledger hash-chain break at line {line_number}")
            if record["event_id"] in event_ids:
                raise ValueError(f"Duplicate event_id at line {line_number}")
            if record["event_type"] not in ALLOWED_EVENT_TYPES:
                raise ValueError(f"Unknown event type at line {line_number}")
            if not isinstance(record["payload"], dict):
                raise ValueError(f"Invalid payload at line {line_number}")
            unhashed = {key: value for key, value in record.items() if key != "event_hash"}
            actual_hash = event_hash(unhashed)
            if record["event_hash"] != actual_hash:
                raise ValueError(f"Event hash mismatch at line {line_number}")
            normalise_utc(record["event_time_utc"], "event_time_utc")
            normalise_utc(record["received_at_utc"], "received_at_utc")
            event_ids.add(record["event_id"])
            event_types[record["event_type"]] = event_types.get(record["event_type"], 0) + 1
            previous_hash = actual_hash
            expected_sequence += 1
    return {
        "valid": True, "rows": expected_sequence - 1,
        "head_hash": previous_hash, "event_types": event_types,
    }


class PaperEvidenceLedger:
    """Single-writer append-only JSONL ledger with a verifiable SHA-256 chain."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        summary = verify_ledger(self.path)
        self.sequence = int(summary["rows"]) + 1
        self.previous_hash = str(summary["head_hash"])
        self._event_ids: set[str] = set()
        if self.path.exists():
            with self.path.open("r", encoding="utf-8") as handle:
                for line in handle:
                    self._event_ids.add(json.loads(line)["event_id"])

    def append(
        self, event_type: str, payload: dict[str, Any], *,
        event_time_utc: str | None = None,
        received_at_utc: str | None = None,
        instrument: str | None = None,
        event_id: str | None = None,
    ) -> dict[str, Any]:
        if event_type not in ALLOWED_EVENT_TYPES:
            raise ValueError(f"Unsupported event_type: {event_type}")
        if event_type in {"order_intent", "order_state", "paper_fill"} and not ORDER_LIFECYCLE_RECORDING_ENABLED:
            raise ValueError("Order lifecycle recording is disabled pending separate Stage 3/5 approval")
        if not isinstance(payload, dict):
            raise ValueError("payload must be a JSON object")
        if instrument is not None and (not isinstance(instrument, str) or not instrument.strip()):
            raise ValueError("instrument must be a non-empty string or None")
        if event_type in {"order_intent", "order_state", "paper_fill"}:
            if payload.get("execution_mode") != "PAPER":
                raise ValueError("Order lifecycle records must declare execution_mode=PAPER")
        if event_type in CANDIDATE_EVENT_TYPES:
            if payload.get("candidate_event_schema_version") != "PAPER_PROSPECTIVE_CANDIDATE_EVENT_V1":
                raise ValueError("Candidate evidence requires the prospective candidate event schema")
            if payload.get("event_origin") != "PROSPECTIVE_MARKET_OBSERVATION":
                raise ValueError("Candidate evidence must be prospective market observation only")
            if payload.get("execution_mode") != "NONE":
                raise ValueError("Candidate observation events must declare execution_mode=NONE")
            candidate_id = payload.get("candidate_id")
            if (not isinstance(candidate_id, str) or len(candidate_id) != 64
                    or any(ch not in "0123456789abcdef" for ch in candidate_id)):
                raise ValueError("Candidate evidence requires a lowercase SHA-256 candidate_id")
            forbidden_order_fields = {
                "live_order_id", "exchange_order_id", "order_id",
                "order_link_id", "clOrdId", "ordId",
            }
            if forbidden_order_fields.intersection(payload):
                raise ValueError("Candidate observation events cannot contain order identifiers")
            expected_id_field = {
                "candidate_source_observed": "candidate_source_observed_event_id",
                "candidate_available": "candidate_available_event_id",
                "candidate_disposition": "candidate_disposition_event_id",
                "candidate_cluster_finalized": "candidate_cluster_finalized_event_id",
            }[event_type]
            if payload.get(expected_id_field) != event_id:
                raise ValueError(f"{event_type} event_id does not match its deterministic payload identity")
            observation_ids = payload.get("observation_15m_source_minute_event_ids")
            observation_hashes = payload.get("observation_15m_source_minute_event_hashes")
            observation_manifest = payload.get("observation_15m_source_minute_event_manifest_sha256")
            if (payload.get("observation_15m_source_minute_event_count") != 15
                    or not isinstance(observation_ids, list) or len(observation_ids) != 15
                    or not isinstance(observation_hashes, list) or len(observation_hashes) != 15
                    or any(not isinstance(x, str) or not x.startswith("okx-candle1m-")
                           or len(x.removeprefix("okx-candle1m-")) != 64
                           or any(ch not in "0123456789abcdef" for ch in x.removeprefix("okx-candle1m-"))
                           for x in observation_ids)
                    or any(not isinstance(x, str) or len(x) != 64
                           or any(ch not in "0123456789abcdef" for ch in x)
                           for x in observation_hashes)
                    or not isinstance(observation_manifest, str) or len(observation_manifest) != 64
                    or any(ch not in "0123456789abcdef" for ch in observation_manifest)):
                raise ValueError("Candidate evidence requires exact 15-minute source candle provenance")
            expected_observation_manifest = hashlib.sha256(canonical_bytes({
                "schema": "PHASE3_15M_SOURCE_MANIFEST_V1",
                "bar_open_ts_ms": payload.get("observation_15m_bar_open_ts_ms"),
                "source_event_ids": observation_ids,
                "source_event_hashes": observation_hashes,
            })).hexdigest()
            if expected_observation_manifest != observation_manifest:
                raise ValueError("Candidate observation source manifest does not match its 1m ledger rows")
            context_manifest = payload.get("context_source_manifest_sha256")
            context_times = payload.get("context_source_bar_timestamps_ms")
            if (not isinstance(context_manifest, str) or len(context_manifest) != 64
                    or any(ch not in "0123456789abcdef" for ch in context_manifest)
                    or not isinstance(context_times, list) or len(context_times) != 13):
                raise ValueError("Candidate evidence requires its 13-bar 4H context source manifest")
            if payload.get("signal_available_at_ts_ms") is not None:
                signal_ids = payload.get("signal_15m_source_minute_event_ids")
                signal_hashes = payload.get("signal_15m_source_minute_event_hashes")
                signal_manifest = payload.get("signal_15m_source_minute_event_manifest_sha256")
                if (payload.get("signal_15m_source_minute_event_count") != 15
                        or not isinstance(signal_ids, list) or len(signal_ids) != 15
                        or not isinstance(signal_hashes, list) or len(signal_hashes) != 15
                        or any(not isinstance(x, str) or not x.startswith("okx-candle1m-")
                               or len(x.removeprefix("okx-candle1m-")) != 64
                               or any(ch not in "0123456789abcdef" for ch in x.removeprefix("okx-candle1m-"))
                               for x in signal_ids)
                        or any(not isinstance(x, str) or len(x) != 64 for x in signal_hashes)
                        or not isinstance(signal_manifest, str) or len(signal_manifest) != 64
                        or any(ch not in "0123456789abcdef" for ch in signal_manifest)):
                    raise ValueError("Candidate signal requires exact 15-minute source candle provenance")
                if (signal_ids != observation_ids or signal_hashes != observation_hashes
                        or signal_manifest != observation_manifest
                        or payload.get("signal_15m_bar_open_ts_ms") != payload.get("observation_15m_bar_open_ts_ms")
                        or payload.get("signal_available_at_ts_ms") != payload.get("observation_15m_bar_available_at_ts_ms")):
                    raise ValueError("Candidate signal and observation 15m provenance do not match")
            if event_type == "candidate_available":
                first_id = payload.get("first_eligible_minute_source_event_id")
                first_hash = payload.get("first_eligible_minute_source_event_hash")
                if (payload.get("first_eligible_minute_status") != "PRESENT"
                        or not isinstance(first_id, str) or not first_id.startswith("okx-candle1m-")
                        or len(first_id.removeprefix("okx-candle1m-")) != 64
                        or any(ch not in "0123456789abcdef" for ch in first_id.removeprefix("okx-candle1m-"))
                        or not isinstance(first_hash, str) or len(first_hash) != 64
                        or any(ch not in "0123456789abcdef" for ch in first_hash)):
                    raise ValueError("candidate_available requires the exact first eligible minute ledger row")
            if (event_type == "candidate_disposition"
                    and payload.get("first_eligible_minute_status") == "MISSING"):
                later_id = payload.get("first_later_minute_after_gap_source_event_id")
                later_hash = payload.get("first_later_minute_after_gap_source_event_hash")
                if (not isinstance(later_id, str) or not later_id.startswith("okx-candle1m-")
                        or len(later_id.removeprefix("okx-candle1m-")) != 64
                        or any(ch not in "0123456789abcdef" for ch in later_id.removeprefix("okx-candle1m-"))
                        or not isinstance(later_hash, str) or len(later_hash) != 64
                        or any(ch not in "0123456789abcdef" for ch in later_hash)):
                    raise ValueError("missing first minute disposition requires the first later observed row")
            if event_type == "candidate_source_observed" and payload.get("candidate_state") not in {
                "PENDING_FIRST_MINUTE", "ELIGIBLE", "REJECTED", "EXPIRED", "CENSORED"
            }:
                raise ValueError("candidate_source_observed requires a known candidate state")
            if event_type == "candidate_available" and (
                payload.get("candidate_state") != "ELIGIBLE"
                or payload.get("candidate_status") != "ELIGIBLE_FOR_FURTHER_VALIDATION"
            ):
                raise ValueError("candidate_available requires an eligible candidate state")
            if event_type == "candidate_disposition" and (
                payload.get("candidate_state") not in {"REJECTED", "EXPIRED", "CENSORED"}
            ):
                raise ValueError("candidate_disposition requires a terminal reject/expire/censor state")
            if event_type == "candidate_cluster_finalized" and payload.get("overlap_cluster_status") != "FINALIZED":
                raise ValueError("candidate_cluster_finalized requires finalized overlap metadata")
        if event_type == "paper_fill":
            if payload.get("fill_basis") not in PAPER_FILL_BASES:
                raise ValueError("paper_fill requires an explicit supported fill_basis")
            if payload.get("live_order_id") or payload.get("exchange_order_id"):
                raise ValueError("Live/exchange order identifiers are forbidden")
        identifier = event_id or str(uuid.uuid4())
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError("event_id must be a non-empty string")
        if identifier in self._event_ids:
            raise ValueError(f"Duplicate event_id: {identifier}")
        record = {
            "schema_version": SCHEMA_VERSION,
            "sequence": self.sequence,
            "event_id": identifier,
            "event_type": event_type,
            "event_time_utc": normalise_utc(event_time_utc or utc_now(), "event_time_utc"),
            "received_at_utc": normalise_utc(received_at_utc or utc_now(), "received_at_utc"),
            "instrument": instrument,
            "payload": payload,
            "previous_hash": self.previous_hash,
        }
        record["event_hash"] = event_hash(record)
        line = canonical_bytes(record) + b"\n"
        flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        fd = os.open(self.path, flags, 0o600)
        try:
            written = os.write(fd, line)
            if written != len(line):
                raise OSError("Short write while appending evidence event")
            os.fsync(fd)
        finally:
            os.close(fd)
        self._event_ids.add(identifier)
        self.sequence += 1
        self.previous_hash = record["event_hash"]
        return record

    def append_idempotent(
        self,
        event_type: str,
        payload: dict[str, Any],
        *,
        event_id: str,
        event_time_utc: str,
        received_at_utc: str,
        instrument: str | None = None,
    ) -> dict[str, Any]:
        """Append once; on deterministic replay, return the matching prior record.

        The event identity, type, payload, event time and instrument must match.
        A different receipt timestamp is accepted as a replay of the same fact.
        """
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("append_idempotent requires a non-empty deterministic event_id")
        if event_type in {"order_intent", "order_state", "paper_fill"} and not ORDER_LIFECYCLE_RECORDING_ENABLED:
            raise ValueError("Order lifecycle recording is disabled pending separate Stage 3/5 approval")
        if event_id not in self._event_ids:
            return self.append(
                event_type, payload, event_time_utc=event_time_utc,
                received_at_utc=received_at_utc, instrument=instrument,
                event_id=event_id,
            )
        expected_time = normalise_utc(event_time_utc, "event_time_utc")
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                record = json.loads(line)
                if record.get("event_id") != event_id:
                    continue
                if (
                    record.get("event_type") == event_type
                    and record.get("payload") == payload
                    and record.get("event_time_utc") == expected_time
                    and record.get("instrument") == instrument
                ):
                    return record
                raise ValueError("deterministic event_id replay conflicts with existing ledger evidence")
        raise ValueError("event_id index and ledger contents disagree")

