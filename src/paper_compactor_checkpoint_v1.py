"""Atomic persistence helpers for validated compactor checkpoints.

These helpers are intentionally not wired into the live capture loop yet.
The caller must choose and test a checkpoint cadence and crash-gap policy
before enabling automatic persistence in a collector.
"""
from __future__ import annotations

import json
import os
import uuid
from pathlib import Path
from typing import Any, Callable

from okx_paper_event_compactor_v1 import MarketEventCompactor


def save_compactor_checkpoint(
    path: str | Path,
    compactor: MarketEventCompactor,
    *,
    fault_hook: Callable[[str], None] | None = None,
) -> None:
    """Atomically replace a checkpoint; optional hook supports fault injection."""
    def hit(stage: str) -> None:
        if fault_hook is not None:
            fault_hook(stage)

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(
        compactor.export_checkpoint(),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8") + b"\\n"
    temporary = target.with_name(f".{target.name}.{uuid.uuid4().hex}.tmp")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            hit("after_temp_write")
            handle.flush()
            os.fsync(handle.fileno())
            hit("after_file_fsync")
        os.replace(temporary, target)
        hit("after_replace")
        directory_fd = os.open(target.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
            hit("after_directory_fsync")
        finally:
            os.close(directory_fd)
    except Exception:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass
        raise


def restore_compactor_checkpoint(path: str | Path, compactor: MarketEventCompactor) -> None:
    """Read and validate a checkpoint; never modify the checkpoint file."""
    source = Path(path)
    try:
        raw = source.read_bytes()
        if not raw.endswith(b"\\n"):
            raise ValueError("checkpoint file has an incomplete trailing record")
        payload: Any = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("checkpoint file is invalid JSON") from exc
    compactor.restore_checkpoint(payload)
