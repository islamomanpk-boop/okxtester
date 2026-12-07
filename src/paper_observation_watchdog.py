"""Read-only, one-shot health snapshot for an explicitly identified observation collector.

This tool never starts, stops, signals, restarts, or contacts the collector.
It does not send notifications or create a persistent watchdog service.
"""
import argparse
import json
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from paper_observation_storage_guard import (
    assess_process_health,
    assess_storage,
    build_alert_payload,
)

COLLECTOR_NAME = "okx_public_market_observation_collector.py"
TIMESTAMP_FIELDS = ("received_at_utc", "at_utc", "captured_at_utc")


def utc_now():
    return datetime.now(timezone.utc)


def parse_utc(value):
    if not isinstance(value, str) or not value:
        raise ValueError("timestamp is missing or not a string")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone")
    return parsed.astimezone(timezone.utc)


def _read_process_args(pid, proc_root="/proc"):
    """Read a process argv vector from procfs; return None if it vanished."""
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        return None
    try:
        raw = (Path(proc_root) / str(pid) / "cmdline").read_bytes()
    except (OSError, ValueError):
        return None
    return [part.decode("utf-8", errors="replace") for part in raw.split(b"\0") if part]


def _collector_output_dir(args):
    for index, arg in enumerate(args):
        if arg == "--output-dir" and index + 1 < len(args):
            return args[index + 1]
        if arg.startswith("--output-dir="):
            return arg.split("=", 1)[1]
    return None


def collector_process_matches(pid, proc_root="/proc", expected_output_dir=None):
    """Match the expected collector and optionally its exact output directory."""
    args = _read_process_args(pid, proc_root=proc_root)
    if not args or not any(Path(arg).name == COLLECTOR_NAME for arg in args):
        return False
    if expected_output_dir is None:
        return True
    actual = _collector_output_dir(args)
    return bool(actual) and Path(actual).resolve() == Path(expected_output_dir).resolve()


def discover_collector_pid(raw_file, proc_root="/proc"):
    """Discover exactly one collector whose --output-dir owns raw_file."""
    expected_dir = Path(raw_file).resolve().parent
    try:
        entries = list(Path(proc_root).iterdir())
    except OSError as exc:
        raise ValueError("cannot enumerate procfs") from exc
    matches = [
        int(entry.name) for entry in entries if entry.name.isdigit()
        and collector_process_matches(
            int(entry.name), proc_root=proc_root,
            expected_output_dir=expected_dir,
        )
    ]
    if not matches:
        raise ValueError("no collector process matches raw-file output directory")
    if len(matches) != 1:
        raise ValueError("multiple collector processes match raw-file output directory")
    return matches[0]


def latest_record_age_seconds(path, now=None, tail_bytes=65536):
    """Read a bounded tail and fail closed if its final nonblank JSONL row is invalid."""
    path = Path(path)
    with path.open("rb") as handle:
        handle.seek(0, os.SEEK_END)
        size = handle.tell()
        handle.seek(max(0, size - tail_bytes), os.SEEK_SET)
        tail = handle.read()
    lines = tail.splitlines()
    if size > tail_bytes and lines:
        lines = lines[1:]
    last_line = next((line for line in reversed(lines) if line.strip()), None)
    if last_line is None:
        raise ValueError("no complete JSONL record in bounded tail")
    try:
        final_record = json.loads(last_line)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError("latest JSONL record is incomplete or invalid") from exc
    if not isinstance(final_record, dict):
        raise ValueError("latest JSONL record is not an object")

    # Feed freshness must be based on market data, not a later control,
    # lifecycle, baseline, or integrity row that could mask a stalled feed.
    market_record = None
    for line in reversed(lines):
        if not line.strip():
            continue
        try:
            candidate = json.loads(line)
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        if isinstance(candidate, dict) and candidate.get("record_type") == "market_data":
            market_record = candidate
            break
    if market_record is None:
        raise ValueError("no market_data record in bounded tail")
    timestamp = next((market_record[field] for field in TIMESTAMP_FIELDS if field in market_record), None)
    if timestamp is None:
        raise ValueError("latest market_data record has no supported UTC timestamp")
    stamp = parse_utc(timestamp)
    current = now or utc_now()
    age = (current - stamp).total_seconds()
    if age < 0:
        raise ValueError("latest record timestamp is in the future")
    return age


def clock_sync_snapshot():
    """Read host NTP state without changing time settings."""
    try:
        result = subprocess.run(
            ["timedatectl", "show", "-p", "NTPSynchronized", "--value"],
            check=False, capture_output=True, text=True, timeout=3,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status": "UNKNOWN", "detail": type(exc).__name__}
    value = result.stdout.strip().lower()
    if result.returncode == 0 and value == "yes":
        return {"status": "PASS", "ntp_synchronized": True}
    if result.returncode == 0 and value == "no":
        return {"status": "FAIL", "ntp_synchronized": False}
    return {"status": "UNKNOWN", "returncode": result.returncode,
            "detail": (result.stderr or result.stdout).strip()[:200]}


def build_snapshot(pid, raw_file, disk_path, min_free_bytes, hard_free_bytes,
                   max_event_age_seconds, now=None, proc_root="/proc"):
    """Build a passive health snapshot; no side effects beyond bounded reads."""
    process_error = None
    try:
        if pid is None:
            pid = discover_collector_pid(raw_file, proc_root=proc_root)
        process_alive = collector_process_matches(
            pid, proc_root=proc_root,
            expected_output_dir=Path(raw_file).resolve().parent,
        )
        if not process_alive and _read_process_args(pid, proc_root=proc_root):
            process_error = "collector PID does not match expected script and output directory"
    except ValueError as exc:
        process_alive = False
        process_error = str(exc)
    try:
        event_age = latest_record_age_seconds(raw_file, now=now)
        event_error = None
    except (OSError, ValueError) as exc:
        event_age = None
        event_error = str(exc)

    process = assess_process_health(
        process_alive,
        event_age if event_age is not None else 0,
        max_event_age_seconds,
    )
    if process_error:
        process = {"status": "PROCESS_DISCOVERY_FAILED", "safe_stop": True,
                   "reason": process_error}
    elif event_error and process_alive:
        process = {"status": "FEED_UNAVAILABLE", "safe_stop": True,
                   "reason": event_error}

    usage = shutil.disk_usage(disk_path)
    storage = assess_storage(
        usage.free, usage.total, min_free_bytes, hard_free_bytes
    )
    clock = clock_sync_snapshot()
    alert = build_alert_payload(storage, process)
    safe_stop = bool(alert["safe_stop"] or clock["status"] != "PASS")
    return {
        "schema": "PAPER_OBSERVATION_WATCHDOG_SNAPSHOT_V1",
        "mode": "READ_ONLY_ONE_SHOT",
        "safe_stop_recommended": safe_stop,
        "process": process,
        "process_pid": pid,
        "latest_event_age_seconds": event_age,
        "storage": storage,
        "clock": clock,
        "alert_payload_local_only": alert,
        "actions_taken": [],
        "notifications_sent": False,
        "persistent_watchdog": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pid", type=int, default=None, help="optional explicit PID; otherwise discover exactly one matching collector")
    parser.add_argument("--raw-file", type=Path, required=True)
    parser.add_argument("--disk-path", type=Path, default=Path.home())
    parser.add_argument("--min-free-bytes", type=int, required=True)
    parser.add_argument("--hard-free-bytes", type=int, required=True)
    parser.add_argument("--max-event-age-seconds", type=float, default=30.0)
    args = parser.parse_args(argv)
    report = build_snapshot(
        args.pid, args.raw_file, args.disk_path, args.min_free_bytes,
        args.hard_free_bytes, args.max_event_age_seconds,
    )
    print(json.dumps(report, indent=2, sort_keys=True))
    return 2 if report["safe_stop_recommended"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
