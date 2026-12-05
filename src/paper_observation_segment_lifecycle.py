"""Conservative lifecycle markers for public observation raw segments.

A marker exists while a segment is being written. It is removed only after
both raw data and its finalized manifest exist. A leftover marker means the
segment must be treated as incomplete, even if the process disappeared.
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path


def marker_path_for(raw_path):
    raw_path = Path(raw_path)
    return raw_path.with_name(raw_path.name + ".inprogress")


def create_incomplete_marker(raw_path, started_at_utc=None):
    raw_path = Path(raw_path)
    marker = marker_path_for(raw_path)
    payload = {
        "status": "incomplete",
        "raw_segment": raw_path.name,
        "started_at_utc": started_at_utc or datetime.now(timezone.utc).isoformat(),
    }
    # Exclusive creation prevents silently reusing a stale marker.
    with marker.open("x", encoding="utf-8") as handle:
        json.dump(payload, handle, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    directory_fd = os.open(str(marker.parent), os.O_RDONLY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)
    return marker


def finalize_segment_marker(raw_path, manifest_path):
    raw_path = Path(raw_path)
    manifest_path = Path(manifest_path)
    marker = marker_path_for(raw_path)
    if not raw_path.is_file():
        raise FileNotFoundError("raw segment is missing")
    if not manifest_path.is_file():
        raise FileNotFoundError("finalized manifest is missing")
    # Do not remove a marker belonging to another segment.
    payload = json.loads(marker.read_text(encoding="utf-8"))
    if payload.get("raw_segment") != raw_path.name:
        raise ValueError("marker raw segment does not match")
    marker.unlink()
    # Persist the directory-entry removal where the platform supports it.
    directory_fd = None
    try:
        directory_fd = os.open(str(marker.parent), os.O_RDONLY)
        os.fsync(directory_fd)
    except OSError:
        # If durability cannot be confirmed, restore the conservative
        # incomplete state rather than claiming finalization.
        with marker.open("x", encoding="utf-8") as handle:
            json.dump(payload, handle, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        raise
    finally:
        if directory_fd is not None:
            os.close(directory_fd)
    return marker


def is_segment_incomplete(raw_path):
    return marker_path_for(raw_path).exists()
