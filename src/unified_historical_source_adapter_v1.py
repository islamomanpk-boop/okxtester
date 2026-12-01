"""Read-only adapter for hash-pinned confirmed OKX 1M CSV snapshots.

This module never downloads, edits, or writes market data. It verifies a whole
CSV object's SHA-256 before yielding source-neutral normalized minutes.
"""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path
from typing import Iterator

from src.phase3_candle_aggregator_v1 import CandleAggregationError, MINUTE_MS

CSV_HEADER = (
    "ts", "open", "high", "low", "close",
    "vol", "volCcy", "volCcyQuote", "confirm",
)
SOURCE_TYPES = {
    "OKX_VPS_CONFIRMED_CSV",
    "OKX_REST_HISTORY_CANDLES",
}
ASSET_SET = {"BTC", "ETH", "SOL", "DOGE", "AVAX"}
KNOWN_SOL_VPS_GAP_PAIR = (1787905740000, 1787905860000)


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def iter_verified_confirmed_csv(
    path: str | Path,
    *,
    asset: str,
    expected_file_sha256: str,
    source_type: str,
    source_identity_sha256: str | None = None,
    allowed_gap_pairs: set[tuple[int, int]] | None = None,
) -> Iterator[dict]:
    """Yield normalized rows only after exact file hash/header validation.

    source_identity_sha256 should be the VPS file SHA for VPS CSV input, or
    the verified immutable bridge-manifest SHA for REST bridge input.
    The CSV itself is always checked independently against expected_file_sha256.
    """
    path = Path(path)
    if asset not in ASSET_SET:
        raise CandleAggregationError("historical CSV asset is outside the frozen universe")
    if source_type not in SOURCE_TYPES:
        raise CandleAggregationError("historical CSV source type is not allowed")
    for name, value in (
        ("expected_file_sha256", expected_file_sha256),
        ("source_identity_sha256", source_identity_sha256 or expected_file_sha256),
    ):
        if (not isinstance(value, str) or len(value) != 64
                or any(ch not in "0123456789abcdef" for ch in value)):
            raise CandleAggregationError(f"{name} must be a lowercase SHA-256")
    actual_sha = sha256_file(path)
    if actual_sha != expected_file_sha256:
        raise CandleAggregationError("historical CSV file SHA-256 mismatch")
    source_identity = source_identity_sha256 or actual_sha
    instrument = f"{asset}-USDT-SWAP"
    previous_ts = None
    if allowed_gap_pairs is None:
        allowed_gap_pairs = (
            {KNOWN_SOL_VPS_GAP_PAIR}
            if asset == "SOL" and source_type == "OKX_VPS_CONFIRMED_CSV"
            else set()
        )

    with path.open("rb") as stream:
        header_line = stream.readline()
        try:
            header = next(csv.reader([header_line.decode("utf-8-sig").rstrip("\r\n")]))
        except (UnicodeDecodeError, csv.Error, StopIteration) as exc:
            raise CandleAggregationError("historical CSV header is invalid") from exc
        if tuple(header) != CSV_HEADER:
            raise CandleAggregationError("historical CSV header does not match exact OKX 1M schema")
        line_number = 1
        for raw_line in stream:
            line_number += 1
            if not raw_line.strip():
                raise CandleAggregationError(f"blank historical CSV row at line {line_number}")
            try:
                decoded = raw_line.decode("utf-8").rstrip("\r\n")
                fields = next(csv.reader([decoded]))
            except (UnicodeDecodeError, csv.Error, StopIteration) as exc:
                raise CandleAggregationError(f"invalid historical CSV row at line {line_number}") from exc
            if len(fields) != 9:
                raise CandleAggregationError(f"historical CSV row {line_number} must have 9 fields")
            if fields[8] != "1":
                raise CandleAggregationError(f"non-confirmed historical row at line {line_number}")
            try:
                ts = int(fields[0])
            except (TypeError, ValueError) as exc:
                raise CandleAggregationError(f"invalid timestamp at line {line_number}") from exc
            if ts <= 0 or ts % MINUTE_MS:
                raise CandleAggregationError(f"unaligned timestamp at line {line_number}")
            if previous_ts is not None and ts - previous_ts != MINUTE_MS:
                if (ts - previous_ts != 2 * MINUTE_MS
                        or (previous_ts, ts) not in allowed_gap_pairs):
                    raise CandleAggregationError(
                        f"historical CSV continuity break at line {line_number}; unregistered gaps fail closed"
                    )
            previous_ts = ts
            row_hash = hashlib.sha256(raw_line).hexdigest()
            event_id_digest = hashlib.sha256(
                f"{source_type}|{asset}|{ts}|{row_hash}".encode("utf-8")
            ).hexdigest()
            try:
                numbers = [float(value) for value in fields[1:8]]
            except (TypeError, ValueError, OverflowError) as exc:
                raise CandleAggregationError(f"invalid OHLCV value at line {line_number}") from exc
            yield {
                "asset": asset,
                "instrument": instrument,
                "ts": ts,
                "open": numbers[0],
                "high": numbers[1],
                "low": numbers[2],
                "close": numbers[3],
                "vol": numbers[4],
                "vol_ccy": numbers[5],
                "vol_ccy_quote": numbers[6],
                "confirmed": True,
                "source_type": source_type,
                "source_event_id": f"okx-historical-1m-{event_id_digest}",
                "source_event_hash": row_hash,
                "source_identity": source_identity,
            }
