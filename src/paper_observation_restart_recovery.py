"""Offline restart/recovery lifecycle records for paper observation.

This module does not open sockets or alter collector files. It defines a
validated record linking a preserved finalized segment to a fresh segment.
"""
import hashlib
import json
from pathlib import Path


def file_identity(path):
    """Return stable size and SHA-256 identity for an existing finalized file."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
            size += len(chunk)
    return {"path": path.name, "bytes": size, "sha256": digest.hexdigest()}


def build_restart_record(previous_segment, new_segment, reason):
    """Describe a restart without claiming that capture or recovery occurred."""
    previous = dict(previous_segment)
    new = dict(new_segment)
    for item in (previous, new):
        if not isinstance(item.get("path"), str) or not item["path"]:
            raise ValueError("segment path is required")
        if (not isinstance(item.get("bytes"), int) or isinstance(item.get("bytes"), bool)
                or item["bytes"] < 0):
            raise ValueError("segment bytes must be a non-negative integer")
        digest = item.get("sha256")
        if (not isinstance(digest, str) or len(digest) != 64
                or any(ch not in "0123456789abcdef" for ch in digest)):
            raise ValueError("segment sha256 must be lowercase SHA-256")
    if previous["path"] == new["path"]:
        raise ValueError("restart must use a distinct segment path")
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("restart reason is required")
    return {
        "record_type": "restart_recovery",
        "status": "NEW_SEGMENT_LINKED",
        "previous_finalized_segment": previous,
        "new_segment": new,
        "reason": reason.strip(),
        "previous_segment_preserved": True,
    }


def verify_restart_record(record):
    """Validate shape and ensure prior and new segment identities differ."""
    try:
        rebuilt = build_restart_record(
            record["previous_finalized_segment"],
            record["new_segment"],
            record["reason"],
        )
    except (KeyError, TypeError, ValueError):
        return False
    return record == rebuilt
