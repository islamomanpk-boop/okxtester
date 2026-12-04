"""Append-only, hash-chained event ledger for prospective paper evidence.

This module stores evidence only. It never connects to OKX, creates exchange
orders, or claims that a modelled paper fill is an exchange fill.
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

ALLOWED_EVENT_TYPES = {
    "market_snapshot",
    "market_candle",
    "signal",
    "order_intent",
    "order_state",
    "paper_fill",
    "funding",
    "fee",
    "instrument_metadata",
    "connection",
    "collector_health",
    "heartbeat",
}
PAPER_FILL_BASES = {"MODELLED", "VENUE_PAPER", "SYNTHETIC_TEST"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace(
        "+00:00", "Z"
    )


def _normalise_utc(value: str, field: str) -> str:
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


def _canonical_bytes(value: dict[str, Any]) -> bytes:
    try:
        encoded = json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Event must be finite JSON data: {exc}") from exc
    return encoded.encode("utf-8")


def _event_hash(value: dict[str, Any]) -> str:
    return hashlib.sha256(_canonical_bytes(value)).hexdigest()


def verify_ledger(path: str | Path) -> dict[str, Any]:
    """Verify the complete JSONL chain and return a compact integrity summary."""
    ledger_path = Path(path)
    if not ledger_path.exists():
        return {
            "valid": True,
            "rows": 0,
            "head_hash": GENESIS_HASH,
            "event_types": {},
        }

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
            if not isinstance(record, dict):
                raise ValueError(f"Ledger line {line_number} is not an object")

            required = {
                "schema_version", "sequence", "event_id", "event_type",
                "event_time_utc", "received_at_utc", "instrument", "payload",
                "previous_hash", "event_hash",
            }
            if set(record) != required:
                raise ValueError(f"Ledger line {line_number} has an invalid schema")
            if record["schema_version"] != SCHEMA_VERSION:
                raise ValueError(f"Ledger line {line_number} has an unknown schema")
            if type(record["sequence"]) is not int or record["sequence"] != expected_sequence:
                raise ValueError(f"Invalid sequence at line {line_number}")
            if not isinstance(record["event_id"], str) or not record["event_id"].strip():
                raise ValueError(f"Invalid event_id at line {line_number}")
            if not isinstance(record["event_type"], str) or not record["event_type"].strip():
                raise ValueError(f"Invalid event_type at line {line_number}")
            if record["event_type"] not in ALLOWED_EVENT_TYPES:
                raise ValueError(f"Unknown event type at line {line_number}")
            instrument = record["instrument"]
            if instrument is not None and (
                not isinstance(instrument, str) or not instrument.strip()
            ):
                raise ValueError(f"Invalid instrument at line {line_number}")
            if record["previous_hash"] != previous_hash:
                raise ValueError(f"Ledger hash-chain break at line {line_number}")
            if record["event_id"] in event_ids:
                raise ValueError(f"Duplicate event_id at line {line_number}")
            if not isinstance(record["payload"], dict):
                raise ValueError(f"Invalid payload at line {line_number}")

            unhashed = {k: v for k, v in record.items() if k != "event_hash"}
            actual_hash = _event_hash(unhashed)
            if record["event_hash"] != actual_hash:
                raise ValueError(f"Event hash mismatch at line {line_number}")

            _normalise_utc(record["event_time_utc"], "event_time_utc")
            _normalise_utc(record["received_at_utc"], "received_at_utc")
            event_ids.add(record["event_id"])
            event_types[record["event_type"]] = (
                event_types.get(record["event_type"], 0) + 1
            )
            previous_hash = actual_hash
            expected_sequence += 1

    return {
        "valid": True,
        "rows": expected_sequence - 1,
        "head_hash": previous_hash,
        "event_types": event_types,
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
        self._records_by_id: dict[str, dict[str, Any]] = {}
        self._append_failed = False
        if self.path.exists():
            with self.path.open("r", encoding="utf-8") as handle:
                for line in handle:
                    record = json.loads(line)
                    self._event_ids.add(record["event_id"])
                    self._records_by_id[record["event_id"]] = record

    def sync_existing(self) -> None:
        """Re-fsync an existing ledger before recovery trusts prior records.

        A previous process may have written a complete record but failed its
        fsync. Reopening and verifying its bytes is not a durability guarantee.
        """
        if not self.path.exists():
            return
        fd = os.open(self.path, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

        # Persist the directory entry as well as the file contents. This is
        # required before a checkpoint can durably acknowledge a new ledger.
        directory_flags = os.O_RDONLY
        if hasattr(os, "O_DIRECTORY"):
            directory_flags |= os.O_DIRECTORY
        directory_fd = os.open(self.path.parent, directory_flags)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)

    def append(
        self,
        event_type: str,
        payload: dict[str, Any],
        *,
        event_time_utc: str | None = None,
        received_at_utc: str | None = None,
        instrument: str | None = None,
        event_id: str | None = None,
        max_file_bytes: int | None = None,
    ) -> dict[str, Any]:
        if self._append_failed:
            raise RuntimeError(
                "Ledger writer is disabled after an append/fsync failure; reopen only after integrity review"
            )
        if event_type not in ALLOWED_EVENT_TYPES:
            raise ValueError(f"Unsupported event_type: {event_type}")
        if not isinstance(payload, dict):
            raise ValueError("payload must be a JSON object")
        if instrument is not None and (
            not isinstance(instrument, str) or not instrument.strip()
        ):
            raise ValueError("instrument must be a non-empty string or None")

        if event_type in {"order_intent", "order_state", "paper_fill"}:
            if payload.get("execution_mode") != "PAPER":
                raise ValueError("Order lifecycle records must declare execution_mode=PAPER")
        if event_type == "paper_fill":
            if payload.get("fill_basis") not in PAPER_FILL_BASES:
                raise ValueError(
                    "paper_fill requires fill_basis MODELLED, VENUE_PAPER, "
                    "or SYNTHETIC_TEST"
                )
            if payload.get("live_order_id") or payload.get("exchange_order_id"):
                raise ValueError("Live/exchange order identifiers are forbidden")

        identifier = str(uuid.uuid4()) if event_id is None else event_id
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError("event_id must be a non-empty string")
        if identifier in self._event_ids:
            raise ValueError(f"Duplicate event_id: {identifier}")

        record = {
            "schema_version": SCHEMA_VERSION,
            "sequence": self.sequence,
            "event_id": identifier,
            "event_type": event_type,
            "event_time_utc": _normalise_utc(
                event_time_utc or utc_now(), "event_time_utc"
            ),
            "received_at_utc": _normalise_utc(
                received_at_utc or utc_now(), "received_at_utc"
            ),
            "instrument": instrument,
            "payload": payload,
            "previous_hash": self.previous_hash,
        }
        record["event_hash"] = _event_hash(record)

        line = _canonical_bytes(record) + b"\n"
        if max_file_bytes is not None:
            if isinstance(max_file_bytes, bool) or not isinstance(max_file_bytes, int) or max_file_bytes < 0:
                raise ValueError("max_file_bytes must be a non-negative integer")
            current_bytes = self.path.stat().st_size if self.path.exists() else 0
            if current_bytes + len(line) > max_file_bytes:
                raise ValueError(
                    "Append would exceed the configured ledger file byte limit"
                )
        flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        fd = os.open(self.path, flags, 0o600)
        try:
            remaining = memoryview(line)
            try:
                while remaining:
                    try:
                        written = os.write(fd, remaining)
                    except InterruptedError:
                        continue
                    if written <= 0:
                        raise OSError("Zero-byte write while appending evidence event")
                    remaining = remaining[written:]
                os.fsync(fd)
            except Exception:
                self._append_failed = True
                raise
        finally:
            try:
                os.close(fd)
            except Exception:
                # A close failure leaves append durability uncertain. Fail closed
                # rather than allowing this writer instance to append again.
                self._append_failed = True
                raise

        self._event_ids.add(identifier)
        self._records_by_id[identifier] = record
        self.sequence += 1
        self.previous_hash = record["event_hash"]
        return record

    def append_idempotent(
        self,
        event_type: str,
        payload: dict[str, Any],
        *,
        event_time_utc: str,
        received_at_utc: str,
        instrument: str | None,
        event_id: str,
        max_file_bytes: int | None = None,
    ) -> dict[str, Any]:
        """Append once by stable ID; exact semantic replay returns the original row.

        A reused ID with different event content is a hard conflict. This method
        assumes the ledger's existing single-writer lock is held by its caller.
        """
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("event_id must be a non-empty string")
        normalised_event_time = _normalise_utc(event_time_utc, "event_time_utc")
        normalised_received = _normalise_utc(received_at_utc, "received_at_utc")
        existing = self._records_by_id.get(event_id)
        if existing is not None:
            expected = {
                "event_type": event_type,
                "event_time_utc": normalised_event_time,
                "received_at_utc": normalised_received,
                "instrument": instrument,
                "payload": payload,
            }
            actual = {key: existing[key] for key in expected}
            if _canonical_bytes(actual) != _canonical_bytes(expected):
                raise ValueError(
                    f"Idempotency key conflict for existing event_id: {event_id}"
                )
            return existing
        return self.append(
            event_type,
            payload,
            event_time_utc=normalised_event_time,
            received_at_utc=normalised_received,
            instrument=instrument,
            event_id=event_id,
            max_file_bytes=max_file_bytes,
        )
