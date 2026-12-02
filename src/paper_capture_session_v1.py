"""Fail-closed recovery helpers for prospective capture-session markers.

A session without a terminal marker is not resumed. It is marked interrupted,
and a later capture must start a fresh session with an explicit coverage gap.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

from paper_evidence_ledger_v1 import verify_ledger

_STARTED = "capture_session_started"
_TERMINAL = {"capture_session_ended", "capture_session_interrupted"}


def find_open_capture_sessions(output_dir: str | Path) -> list[str]:
    """Return started sessions lacking a terminal marker, in ledger order.

    Every existing daily ledger is verified before it is read. Any damaged
    ledger aborts recovery; this function never truncates or repairs evidence.
    """
    root = Path(output_dir)
    states: dict[str, str] = {}
    for path in sorted(root.glob("events_*.jsonl")):
        verify_ledger(path)
        with path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                record = json.loads(line)
                if record.get("event_type") != "connection":
                    continue
                payload = record.get("payload")
                if not isinstance(payload, dict):
                    raise ValueError(f"Invalid connection payload: {path}:{line_number}")
                event = payload.get("event")
                if event not in {_STARTED, *_TERMINAL}:
                    continue
                session_id = payload.get("session_id")
                if not isinstance(session_id, str) or not session_id.strip():
                    raise ValueError(
                        f"Capture session marker lacks session_id: {path}:{line_number}"
                    )
                if event == _STARTED:
                    if session_id in states:
                        raise ValueError(f"Duplicate capture session start: {session_id}")
                    states[session_id] = "open"
                else:
                    if states.get(session_id) != "open":
                        raise ValueError(
                            f"Capture session terminal marker has no open start: {session_id}"
                        )
                    states[session_id] = "closed"
    return [session_id for session_id, state in states.items() if state == "open"]


def mark_interrupted_capture_sessions(
    output_dir: str | Path,
    append_event: Callable[[dict[str, Any]], Any],
    *,
    received_at_utc: str,
) -> list[str]:
    """Append explicit interruption markers for all unclosed prior sessions."""
    open_sessions = find_open_capture_sessions(output_dir)
    for session_id in open_sessions:
        append_event({
            "event_type": "connection",
            "event_time_utc": received_at_utc,
            "received_at_utc": received_at_utc,
            "instrument": None,
            "payload": {
                "event": "capture_session_interrupted",
                "session_id": session_id,
                "coverage_gap": True,
                "reason": "prior_session_has_no_terminal_marker",
                "recovery_policy": "start_fresh_session_without_buffer_restore",
            },
        })
    return open_sessions
