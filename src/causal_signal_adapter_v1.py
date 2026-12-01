#!/usr/bin/env python3
"""Reconstruct causal Price Action signal events from the frozen 1m snapshot.

Offline only: no network access, account endpoints, orders, or trade simulation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from paper_evidence_ledger_v1 import PaperEvidenceLedger, utc_now, verify_ledger
from price_action_signals import SIGNAL_COLUMNS, detect_signals
from price_action_structure import detect_structure

ADAPTER_VERSION = "causal-signal-adapter-v1"
ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
EXPECTED_ROWS = {
    "BTC": 569125,
    "ETH": 569125,
    "SOL": 569126,
    "DOGE": 569126,
    "AVAX": 569127,
}
EXPECTED_SOURCE_SHA256 = {
    "BTC": "3afab3d60387c87fc4b96f54911538fea6bbb7682b2e18001537bc4359da6633",
    "ETH": "8a2924bcb23bd5963cd1c46b8871475ff7ff4a3c8d8bed6325dbd406ec0552d2",
    "SOL": "8ed0a2efade22a11aa50f4511cdab3d32f438759f7acd7819ccbe41ab92ac0b3",
    "DOGE": "eabf087b1a782d316fa1560b10fc4ee7adfc0adb426ef3d1158dc18c248c40f4",
    "AVAX": "44ac7db951247a374aecba845336517b82b2655489920d62ec70f9b02fccdfd5",
}
EXPECTED_FIRST_TS_MS = 1760950200000
EXPECTED_LAST_TS_MS = {
    "BTC": 1795097640000,
    "ETH": 1795097640000,
    "SOL": 1795097700000,
    "DOGE": 1795097700000,
    "AVAX": 1795097760000,
}
COMMON_FIRST_TS_MS = 1760950200000
COMMON_LAST_TS_MS = 1795097640000
COMMON_ROWS = 569125
MINUTE_MS = 60_000
TIMEFRAMES_MS = {
    "15m": 15 * 60_000,
    "4h": 4 * 60 * 60_000,
    "1d": 24 * 60 * 60_000,
}
REQUIRED_SOURCE_COLUMNS = ("ts", "open", "high", "low", "close", "vol")
OHLC = ("open", "high", "low", "close")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_json_bytes(value: dict[str, Any]) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def timestamp_iso(timestamp_ms: int) -> str:
    return datetime.fromtimestamp(
        int(timestamp_ms) / 1000, tz=timezone.utc
    ).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _validate_source_frame(frame: pd.DataFrame, asset: str) -> pd.DataFrame:
    missing = [column for column in REQUIRED_SOURCE_COLUMNS if column not in frame]
    if missing:
        raise ValueError(f"{asset}: missing source columns {missing}")
    if frame.empty:
        raise ValueError(f"{asset}: source frame is empty")

    result = frame.loc[:, REQUIRED_SOURCE_COLUMNS].copy()
    ts_numeric = pd.to_numeric(result["ts"], errors="coerce")
    if ts_numeric.isna().any() or not np.isfinite(ts_numeric.to_numpy(float)).all():
        raise ValueError(f"{asset}: invalid timestamps")
    if not np.equal(ts_numeric.to_numpy(float), np.floor(ts_numeric.to_numpy(float))).all():
        raise ValueError(f"{asset}: timestamps must be integer milliseconds")
    result["ts"] = ts_numeric.astype("int64")

    timestamps = result["ts"].to_numpy(dtype=np.int64)
    if np.any(timestamps % MINUTE_MS != 0):
        raise ValueError(f"{asset}: timestamps are not aligned to the UTC minute grid")
    if pd.Series(timestamps).duplicated().any():
        raise ValueError(f"{asset}: duplicate minute timestamps")
    if len(timestamps) > 1 and not np.all(np.diff(timestamps) == MINUTE_MS):
        raise ValueError(f"{asset}: missing, irregular or out-of-order minute rows")

    for column in ("open", "high", "low", "close", "vol"):
        result[column] = pd.to_numeric(result[column], errors="coerce")
    values = result.loc[:, REQUIRED_SOURCE_COLUMNS[1:]].to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError(f"{asset}: non-finite OHLCV values")
    if (result.loc[:, OHLC] <= 0).any().any() or (result["vol"] < 0).any():
        raise ValueError(f"{asset}: non-positive price or negative volume")
    invalid = (
        (result["high"] < result.loc[:, ["open", "low", "close"]].max(axis=1))
        | (result["low"] > result.loc[:, ["open", "high", "close"]].min(axis=1))
    )
    if invalid.any():
        raise ValueError(f"{asset}: invalid OHLC geometry")
    return result.reset_index(drop=True)


def inspect_source(data_dir: Path) -> tuple[dict[str, Any], dict[str, Path]]:
    """Verify pinned source bytes and create a deterministic source manifest."""
    sources: list[dict[str, Any]] = []
    paths: dict[str, Path] = {}
    for asset in ASSETS:
        relative = Path("data") / "market_1m" / f"{asset}_USDT_USDT_1m.csv"
        path = data_dir / f"{asset}_USDT_USDT_1m.csv"
        if not path.is_file():
            raise FileNotFoundError(path)
        actual_hash = sha256_file(path)
        if actual_hash != EXPECTED_SOURCE_SHA256[asset]:
            raise ValueError(
                f"{asset}: source SHA-256 mismatch; expected approved snapshot"
            )

        timestamps = pd.read_csv(path, usecols=["ts"])["ts"]
        numeric = pd.to_numeric(timestamps, errors="coerce")
        if numeric.isna().any() or not np.equal(
            numeric.to_numpy(dtype=float), np.floor(numeric.to_numpy(dtype=float))
        ).all():
            raise ValueError(f"{asset}: invalid timestamp column")
        if len(numeric) != EXPECTED_ROWS[asset]:
            raise ValueError(
                f"{asset}: expected {EXPECTED_ROWS[asset]} rows, got {len(numeric)}"
            )
        first_ts = int(numeric.iloc[0])
        last_ts = int(numeric.iloc[-1])
        if first_ts != EXPECTED_FIRST_TS_MS or last_ts != EXPECTED_LAST_TS_MS[asset]:
            raise ValueError(f"{asset}: source coverage differs from approved snapshot")

        sources.append({
            "asset": asset,
            "relative_path": relative.as_posix(),
            "bytes": path.stat().st_size,
            "sha256": actual_hash,
            "rows": len(numeric),
            "first_ts_ms": first_ts,
            "last_ts_ms": last_ts,
        })
        paths[asset] = path

    manifest: dict[str, Any] = {
        "manifest_version": "paper-signal-source-manifest-v1",
        "adapter_version": ADAPTER_VERSION,
        "timeframe": "1m",
        "assets": list(ASSETS),
        "sources": sources,
        "common_coverage": {
            "first_ts_ms": COMMON_FIRST_TS_MS,
            "last_ts_ms": COMMON_LAST_TS_MS,
            "rows": COMMON_ROWS,
            "first_utc": timestamp_iso(COMMON_FIRST_TS_MS),
            "last_utc": timestamp_iso(COMMON_LAST_TS_MS),
        },
    }
    manifest_hash = hashlib.sha256(canonical_json_bytes(manifest)).hexdigest()
    manifest["manifest_sha256"] = manifest_hash
    return manifest, paths


def aggregate_complete_bars(
    minute_frame: pd.DataFrame, timeframe_ms: int
) -> pd.DataFrame:
    """Aggregate only complete UTC epoch-aligned bars; never fill gaps."""
    if timeframe_ms <= 0 or timeframe_ms % MINUTE_MS:
        raise ValueError("timeframe_ms must be a positive whole number of minutes")
    expected_minutes = timeframe_ms // MINUTE_MS
    frame = minute_frame.loc[:, REQUIRED_SOURCE_COLUMNS].copy()
    frame = frame.sort_values("ts").reset_index(drop=True)
    if frame["ts"].duplicated().any():
        raise ValueError("Duplicate 1m timestamps before aggregation")
    ts = frame["ts"].to_numpy(dtype=np.int64)
    if len(ts) > 1 and not np.all(np.diff(ts) == MINUTE_MS):
        raise ValueError("1m input contains a gap or irregular interval")

    frame["_bucket"] = (frame["ts"] // timeframe_ms) * timeframe_ms
    grouped = frame.groupby("_bucket", sort=True).agg(
        first_ts=("ts", "first"),
        last_ts=("ts", "last"),
        count=("ts", "size"),
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        vol=("vol", "sum"),
    )
    complete = grouped.loc[
        (grouped["count"] == expected_minutes)
        & (grouped["first_ts"] == grouped.index)
        & (grouped["last_ts"] == grouped.index + timeframe_ms - MINUTE_MS)
    ].copy()
    if complete.empty:
        return pd.DataFrame(columns=["ts", *OHLC, "vol"])
    complete.insert(0, "ts", complete.index.astype("int64"))
    return complete.loc[:, ["ts", *OHLC, "vol"]].reset_index(drop=True)


def calculate_atr14(frame: pd.DataFrame, period: int = 14) -> pd.Series:
    """Match the existing signal_dataset_builder Wilder-style ATR calculation."""
    previous_close = frame["close"].shift(1)
    true_range = pd.concat(
        [
            frame["high"] - frame["low"],
            (frame["high"] - previous_close).abs(),
            (frame["low"] - previous_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return true_range.ewm(
        alpha=1 / period, adjust=False, min_periods=period
    ).mean()


def _align_structure(
    signals: pd.DataFrame, structure: pd.DataFrame, prefix: str, timeframe_ms: int
) -> pd.DataFrame:
    available_col = f"{prefix}_structure_available_at"
    structure_col = f"{prefix}_structure"
    fields = [
        "structure_available_at", "structure", "pivot_high_confirmed",
        "pivot_low_confirmed", "confirmed_pivot_high", "confirmed_pivot_low",
        "bos_bullish", "bos_bearish", "bos_level",
    ]
    right = structure.loc[:, fields].copy().rename(columns={
        field: f"{prefix}_{field}" for field in fields
    })
    left = signals.copy()
    left["_row_order"] = np.arange(len(left))
    left = left.sort_values("signal_available_at")
    right = right.sort_values(available_col)
    merged = pd.merge_asof(
        left,
        right,
        left_on="signal_available_at",
        right_on=available_col,
        direction="backward",
        allow_exact_matches=True,
    )
    matched = merged[available_col].notna()
    if (
        merged.loc[matched, available_col]
        > merged.loc[matched, "signal_available_at"]
    ).any():
        raise AssertionError(f"Future {prefix} structure attached")
    if (
        merged.loc[matched, available_col]
        % timeframe_ms
    ).any():
        raise AssertionError(f"{prefix} structure availability is off its UTC grid")
    merged[structure_col] = merged[structure_col].fillna(
        "NO_STRUCTURE_AVAILABLE"
    )
    for column in (
        f"{prefix}_pivot_high_confirmed",
        f"{prefix}_pivot_low_confirmed",
        f"{prefix}_bos_bullish",
        f"{prefix}_bos_bearish",
    ):
        merged[column] = merged[column].fillna(False).astype(bool)
    return (
        merged.sort_values("_row_order")
        .drop(columns="_row_order")
        .reset_index(drop=True)
    )


def build_asset_signal_frame(minute_frame: pd.DataFrame) -> pd.DataFrame:
    """Build raw 15m signal flags with causal 4h and 1d context."""
    minutes = _validate_source_frame(minute_frame, "input")
    fifteen = aggregate_complete_bars(minutes, TIMEFRAMES_MS["15m"])
    four_hour = aggregate_complete_bars(minutes, TIMEFRAMES_MS["4h"])
    daily = aggregate_complete_bars(minutes, TIMEFRAMES_MS["1d"])
    if fifteen.empty or four_hour.empty or daily.empty:
        raise ValueError("Insufficient complete 15m/4h/1d bars")

    fifteen["atr14"] = calculate_atr14(fifteen)
    detected = detect_signals(fifteen.loc[:, [*OHLC, "atr14"]])
    detected.insert(0, "ts", fifteen["ts"].to_numpy(dtype=np.int64))
    detected["signal_available_at"] = (
        detected["ts"] + TIMEFRAMES_MS["15m"]
    )

    four_hour_structure = detect_structure(
        four_hour.loc[:, ["ts", *OHLC]],
        timeframe_ms=TIMEFRAMES_MS["4h"],
        left=3,
        right=3,
    )
    daily_structure = detect_structure(
        daily.loc[:, ["ts", *OHLC]],
        timeframe_ms=TIMEFRAMES_MS["1d"],
        left=3,
        right=3,
    )
    detected = _align_structure(
        detected, four_hour_structure, "four_hour", TIMEFRAMES_MS["4h"]
    )
    detected = _align_structure(
        detected, daily_structure, "daily", TIMEFRAMES_MS["1d"]
    )

    if not np.array_equal(
        detected["signal_available_at"].to_numpy(dtype=np.int64),
        detected["ts"].to_numpy(dtype=np.int64) + TIMEFRAMES_MS["15m"],
    ):
        raise AssertionError("15m signal availability does not equal candle close")
    for prefix in ("four_hour", "daily"):
        available = detected[f"{prefix}_structure_available_at"]
        matched = available.notna()
        if (
            available.loc[matched]
            > detected.loc[matched, "signal_available_at"]
        ).any():
            raise AssertionError(f"Future {prefix} structure attached")
    return detected


def _json_number(value: Any) -> float | None:
    if pd.isna(value):
        return None
    number = float(value)
    if not np.isfinite(number):
        return None
    return number


def _structure_payload(row: pd.Series, prefix: str) -> dict[str, Any]:
    available = row[f"{prefix}_structure_available_at"]
    return {
        "available_at_ms": int(available) if pd.notna(available) else None,
        "structure": str(row[f"{prefix}_structure"]),
        "pivot_high_confirmed": bool(row[f"{prefix}_pivot_high_confirmed"]),
        "pivot_low_confirmed": bool(row[f"{prefix}_pivot_low_confirmed"]),
        "confirmed_pivot_high": _json_number(row[f"{prefix}_confirmed_pivot_high"]),
        "confirmed_pivot_low": _json_number(row[f"{prefix}_confirmed_pivot_low"]),
        "bos_bullish": bool(row[f"{prefix}_bos_bullish"]),
        "bos_bearish": bool(row[f"{prefix}_bos_bearish"]),
        "bos_level": _json_number(row[f"{prefix}_bos_level"]),
    }


def deterministic_event_id(
    manifest_sha256: str, asset: str, signal_type: str, candle_ts_ms: int
) -> str:
    identity = {
        "adapter_version": ADAPTER_VERSION,
        "source_manifest_sha256": manifest_sha256,
        "asset": asset,
        "signal_type": signal_type,
        "signal_candle_open_ts_ms": int(candle_ts_ms),
    }
    return hashlib.sha256(canonical_json_bytes(identity)).hexdigest()


def append_asset_signals(
    ledger: PaperEvidenceLedger,
    frame: pd.DataFrame,
    asset: str,
    manifest_sha256: str,
    received_at_utc: str,
) -> Counter:
    """Append one signal event per true detector flag; no candidate/order logic."""
    counts: Counter = Counter()
    for _, row in frame.iterrows():
        candle_ts = int(row["ts"])
        available_ts = int(row["signal_available_at"])
        for signal_type in SIGNAL_COLUMNS:
            if not bool(row[signal_type]):
                continue
            payload = {
                "event_origin": "HISTORICAL_BOOTSTRAP",
                "execution_mode": "NONE",
                "adapter_version": ADAPTER_VERSION,
                "source_manifest_sha256": manifest_sha256,
                "signal_type": signal_type,
                "signal_candle_open_ts_ms": candle_ts,
                "signal_candle_open_utc": timestamp_iso(candle_ts),
                "signal_available_at_ms": available_ts,
                "signal_available_at_utc": timestamp_iso(available_ts),
                "signal_candle": {
                    "open": _json_number(row["open"]),
                    "high": _json_number(row["high"]),
                    "low": _json_number(row["low"]),
                    "close": _json_number(row["close"]),
                    "volume": _json_number(row["vol"]),
                    "atr14": _json_number(row["atr14"]),
                },
                "higher_timeframe_context": {
                    "4h": _structure_payload(row, "four_hour"),
                    "1d": _structure_payload(row, "daily"),
                },
            }
            event_id = deterministic_event_id(
                manifest_sha256, asset, signal_type, candle_ts
            )
            ledger.append(
                "signal",
                payload,
                event_time_utc=timestamp_iso(available_ts),
                received_at_utc=received_at_utc,
                instrument=f"{asset}-USDT-SWAP",
                event_id=event_id,
            )
            counts[signal_type] += 1
    return counts


def run(data_dir: Path, output_dir: Path) -> dict[str, Any]:
    manifest, source_paths = inspect_source(data_dir)
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(
            f"Output directory must be empty; refusing to overwrite: {output_dir}"
        )
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "source_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    ledger = PaperEvidenceLedger(output_dir / "signals_bootstrap.jsonl")
    receipt_time = utc_now()
    total_counts: Counter = Counter()
    per_asset: dict[str, Any] = {}

    for asset in ASSETS:
        raw = pd.read_csv(source_paths[asset])
        validated = _validate_source_frame(raw, asset)
        if len(validated) != EXPECTED_ROWS[asset]:
            raise ValueError(f"{asset}: row count changed after source inspection")
        common = validated.loc[
            (validated["ts"] >= COMMON_FIRST_TS_MS)
            & (validated["ts"] <= COMMON_LAST_TS_MS)
        ].reset_index(drop=True)
        if len(common) != COMMON_ROWS:
            raise ValueError(f"{asset}: common-overlap row count mismatch")
        if (
            int(common["ts"].iloc[0]) != COMMON_FIRST_TS_MS
            or int(common["ts"].iloc[-1]) != COMMON_LAST_TS_MS
        ):
            raise ValueError(f"{asset}: common-overlap endpoints mismatch")

        signal_frame = build_asset_signal_frame(common)
        counts = append_asset_signals(
            ledger,
            signal_frame,
            asset,
            manifest["manifest_sha256"],
            receipt_time,
        )
        total_counts.update(counts)
        per_asset[asset] = {
            "source_rows": len(validated),
            "common_1m_rows": len(common),
            "complete_15m_bars": int(
                len(aggregate_complete_bars(common, TIMEFRAMES_MS["15m"]))
            ),
            "complete_4h_bars": int(
                len(aggregate_complete_bars(common, TIMEFRAMES_MS["4h"]))
            ),
            "complete_1d_bars": int(
                len(aggregate_complete_bars(common, TIMEFRAMES_MS["1d"]))
            ),
            "signal_events": int(sum(counts.values())),
            "signal_counts": dict(sorted(counts.items())),
        }

    integrity = verify_ledger(output_dir / "signals_bootstrap.jsonl")
    summary = {
        "status": "CAUSAL_SIGNAL_BOOTSTRAP_COMPLETED",
        "adapter_version": ADAPTER_VERSION,
        "source_manifest_sha256": manifest["manifest_sha256"],
        "receipt_time_utc": receipt_time,
        "per_asset": per_asset,
        "total_signal_events": int(sum(total_counts.values())),
        "total_signal_counts": dict(sorted(total_counts.items())),
        "ledger_integrity": integrity,
        "paper_orders_created": 0,
        "paper_fills_created": 0,
        "strategy_performance_evaluated": False,
    }
    (output_dir / "adapter_summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data/market_1m"))
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    summary = run(args.data_dir, args.output_dir)
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
