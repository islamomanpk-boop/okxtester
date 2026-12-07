"""Bounded opt-in supervisor for the public observation collector."""
import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

def append_event(path, event, **fields):
    row = {"at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"), "event": event, **fields}
    with Path(path).open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def run_collector_with_graceful_timeout(command, timeout_seconds, popen_factory=subprocess.Popen,
                                        terminate_grace_seconds=10):
    """Run collector; request SIGTERM on timeout before bounded SIGKILL escalation.

    The collector can then execute its signal handler and close/fsync its raw segment.
    """
    process = popen_factory(command)
    try:
        return subprocess.CompletedProcess(command, process.wait(timeout=timeout_seconds))
    except subprocess.TimeoutExpired:
        try:
            process.terminate()
        except ProcessLookupError:
            pass
        try:
            process.wait(timeout=terminate_grace_seconds)
        except subprocess.TimeoutExpired:
            try:
                process.kill()
            except ProcessLookupError:
                pass
            process.wait()
        raise

def run_supervised(duration_seconds, output_dir, max_bytes=100_000_000, max_restarts=1,
                   min_free_bytes=None, hard_free_bytes=None, runner=None, sleep=time.sleep,
                   popen_factory=subprocess.Popen):
    if not isinstance(duration_seconds, int) or isinstance(duration_seconds, bool) or not 30 <= duration_seconds <= 600:
        raise ValueError("duration_seconds must be an integer from 30 to 600")
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or max_bytes <= 0:
        raise ValueError("max_bytes must be a positive integer")
    if not isinstance(max_restarts, int) or isinstance(max_restarts, bool) or not 0 <= max_restarts <= 3:
        raise ValueError("max_restarts must be an integer from 0 to 3")
    if (min_free_bytes is None) != (hard_free_bytes is None):
        raise ValueError("both disk-space thresholds must be supplied together")
    if min_free_bytes is not None and (
        not isinstance(min_free_bytes, int) or isinstance(min_free_bytes, bool)
        or not isinstance(hard_free_bytes, int) or isinstance(hard_free_bytes, bool)
        or hard_free_bytes < 0 or min_free_bytes < hard_free_bytes
    ):
        raise ValueError("invalid disk-space thresholds")
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    events = root / "supervisor_events.jsonl"
    collector = Path(__file__).with_name("okx_public_market_observation_collector.py")
    last_code = 1
    for attempt in range(1, max_restarts + 2):
        attempt_dir = root / ("attempt_%02d" % attempt)
        attempt_dir.mkdir(exist_ok=False)
        command = [sys.executable, str(collector), "--duration-seconds", str(duration_seconds),
                   "--output-dir", str(attempt_dir), "--max-bytes", str(max_bytes)]
        if min_free_bytes is not None:
            command.extend(["--min-free-bytes", str(min_free_bytes), "--hard-free-bytes", str(hard_free_bytes)])
        append_event(events, "attempt_started", attempt=attempt, attempt_dir=attempt_dir.name,
                     max_restarts=max_restarts)
        try:
            result = (
                runner(command, check=False, timeout=duration_seconds + 90)
                if runner is not None else
                run_collector_with_graceful_timeout(
                    command, duration_seconds + 90, popen_factory=popen_factory
                )
            )
            last_code = int(result.returncode)
        except subprocess.TimeoutExpired as exc:
            last_code = 124
            append_event(events, "attempt_timeout", attempt=attempt,
                         timeout_seconds=duration_seconds + 90,
                         error=str(exc)[:300])
        except OSError as exc:
            last_code = 127
            append_event(events, "attempt_launch_error", attempt=attempt,
                         error_type=type(exc).__name__, error=str(exc)[:300])
        append_event(events, "attempt_finished", attempt=attempt, exit_code=last_code)
        if last_code == 0:
            append_event(events, "supervisor_finished", status="SUCCESS", attempts=attempt, exit_code=0)
            return 0
        if attempt <= max_restarts:
            delay = min(2 ** (attempt - 1), 8)
            append_event(events, "bounded_restart_scheduled", attempt=attempt,
                         next_attempt=attempt + 1, delay_seconds=delay)
            sleep(delay)
    append_event(events, "supervisor_finished", status="FAILED",
                 attempts=max_restarts + 1, exit_code=last_code)
    return last_code

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration-seconds", type=int, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--max-bytes", type=int, default=100_000_000)
    parser.add_argument("--max-restarts", type=int, default=1)
    parser.add_argument("--min-free-bytes", type=int)
    parser.add_argument("--hard-free-bytes", type=int)
    args = parser.parse_args(argv)
    return run_supervised(args.duration_seconds, args.output_dir, args.max_bytes,
                          args.max_restarts, args.min_free_bytes, args.hard_free_bytes)

if __name__ == "__main__":
    raise SystemExit(main())
