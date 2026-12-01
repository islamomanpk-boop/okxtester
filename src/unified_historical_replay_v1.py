"""Deterministic read-only replay of hash-pinned VPS CSV + OKX REST bridge.

The runner reads existing VPS CSVs and a verified private Actions artifact ZIP.
It writes only a compact derived report; it never edits source market data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from src.paper_evidence_ledger_v1 import canonical_bytes
from src.unified_candle_aggregator_v1 import UnifiedCandleAggregator, TIMEFRAMES
from src.unified_historical_source_adapter_v1 import (
    iter_verified_confirmed_csv,
    sha256_file,
)

ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _safe_extract_bridge(zip_path: Path, destination: Path, expected_names: set[str]) -> None:
    with zipfile.ZipFile(zip_path) as archive:
        names = set(archive.namelist())
        expected = {"public_history_bridge_manifest.json"} | {
            f"bridge/{name}" for name in expected_names
        }
        if names != expected:
            raise ValueError("bridge artifact file set does not match the pinned contract")
        for name in sorted(expected):
            item = PurePosixPath(name)
            if item.is_absolute() or ".." in item.parts:
                raise ValueError("unsafe path inside bridge artifact")
            target = destination.joinpath(*item.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(name) as source, target.open("wb") as output:
                while True:
                    block = source.read(1024 * 1024)
                    if not block:
                        break
                    output.write(block)


def _validate_bridge_manifest(report: dict, pins: dict) -> None:
    bridge_pin = pins["bridge"]
    if report.get("all_five_assets_bridge_passed") is not True:
        raise ValueError("bridge manifest does not confirm all-five asset pass")
    if report.get("all_five_have_common_latest") is not True:
        raise ValueError("bridge manifest does not confirm a common five-asset endpoint")
    if report.get("common_latest_confirmed_ts_ms") != bridge_pin["common_latest_confirmed_ts_ms"]:
        raise ValueError("bridge manifest common endpoint differs from pinned value")
    if set(report.get("assets", {})) != set(ASSETS):
        raise ValueError("bridge manifest asset universe mismatch")
    for asset in ASSETS:
        actual = report["assets"][asset]
        expected = bridge_pin["assets"][asset]
        for field in (
            "bridge_csv", "bridge_confirmed_rows", "bridge_csv_sha256",
            "bridge_first_ts_ms", "bridge_last_confirmed_ts_ms",
            "vps_last_confirmed_ts_ms", "api_overlap_rows_compared",
        ):
            if actual.get(field) != expected.get({
                "bridge_csv": "file",
                "bridge_confirmed_rows": "rows",
                "bridge_csv_sha256": "sha256",
                "bridge_first_ts_ms": "first_ts_ms",
                "bridge_last_confirmed_ts_ms": "last_ts_ms",
                "vps_last_confirmed_ts_ms": "vps_last_ts_ms",
                "api_overlap_rows_compared": "overlap_rows",
            }[field]):
                raise ValueError(f"{asset} bridge manifest {field} differs from pinned evidence")
        if actual.get("bridge_contiguous") is not True:
            raise ValueError(f"{asset} bridge continuity was not accepted")
        if actual.get("overlap_ohlc_mismatch_fields") != 0:
            raise ValueError(f"{asset} has OHLC overlap mismatches")
        if actual.get("overlap_volCcy_mismatch_rows") != 0:
            raise ValueError(f"{asset} has base-volume overlap mismatches")


def replay_asset(asset: str, vps_dir: Path, bridge_dir: Path, pins: dict, common_end: int, on_completed_bars=None) -> dict:
    vps_pin = pins["vps_snapshot"]["assets"][asset]
    bridge_pin = pins["bridge"]["assets"][asset]
    vps_path = vps_dir / vps_pin["file"]
    bridge_path = bridge_dir / bridge_pin["file"]
    agg = UnifiedCandleAggregator(asset)
    source_rows = {"vps": 0, "rest": 0}
    source_first = {"vps": None, "rest": None}
    source_last = {"vps": None, "rest": None}
    included_rows = {"vps": 0, "rest": 0}
    timeframe_hashes = {
        name: hashlib.sha256() for name in TIMEFRAMES
    }
    timeframe_counts = {name: 0 for name in TIMEFRAMES}
    timeframe_first = {name: None for name in TIMEFRAMES}
    timeframe_last = {name: None for name in TIMEFRAMES}

    vps_iter = iter_verified_confirmed_csv(
        vps_path, asset=asset, expected_file_sha256=vps_pin["sha256"],
        source_type="OKX_VPS_CONFIRMED_CSV",
    )
    for minute in vps_iter:
        source_rows["vps"] += 1
        if source_first["vps"] is None:
            source_first["vps"] = minute["ts"]
        source_last["vps"] = minute["ts"]
        if minute["ts"] > common_end:
            continue
        result = agg.observe_minute(minute)
        if on_completed_bars is not None:
            on_completed_bars(asset, result["completed_bars"])
        included_rows["vps"] += 1
        for timeframe, bar in result["completed_bars"].items():
            if bar is not None:
                timeframe_hashes[timeframe].update(canonical_bytes(bar) + b"\n")
                timeframe_counts[timeframe] += 1
                if timeframe_first[timeframe] is None:
                    timeframe_first[timeframe] = bar["bar_open_ts_ms"]
                timeframe_last[timeframe] = bar["bar_open_ts_ms"]

    if source_rows["vps"] != vps_pin["rows"]:
        raise ValueError(f"{asset} VPS row count differs from frozen snapshot audit")
    if source_first["vps"] != pins["vps_snapshot"]["first_ts_ms"]:
        raise ValueError(f"{asset} VPS first timestamp differs from frozen snapshot audit")
    if source_last["vps"] != vps_pin["last_ts_ms"]:
        raise ValueError(f"{asset} VPS final confirmed timestamp differs from frozen audit")
    if bridge_pin["first_ts_ms"] != vps_pin["last_ts_ms"] + 60_000:
        raise ValueError(f"{asset} REST bridge does not begin exactly after VPS boundary")

    rest_iter = iter_verified_confirmed_csv(
        bridge_path, asset=asset, expected_file_sha256=bridge_pin["sha256"],
        source_type="OKX_REST_HISTORY_CANDLES",
    )
    for minute in rest_iter:
        source_rows["rest"] += 1
        if source_first["rest"] is None:
            source_first["rest"] = minute["ts"]
        source_last["rest"] = minute["ts"]
        if minute["ts"] <= vps_pin["last_ts_ms"]:
            raise ValueError(f"{asset} REST bridge overlaps the VPS tail")
        if minute["ts"] > common_end:
            continue
        result = agg.observe_minute(minute)
        if on_completed_bars is not None:
            on_completed_bars(asset, result["completed_bars"])
        included_rows["rest"] += 1
        for timeframe, bar in result["completed_bars"].items():
            if bar is not None:
                timeframe_hashes[timeframe].update(canonical_bytes(bar) + b"\n")
                timeframe_counts[timeframe] += 1
                if timeframe_first[timeframe] is None:
                    timeframe_first[timeframe] = bar["bar_open_ts_ms"]
                timeframe_last[timeframe] = bar["bar_open_ts_ms"]

    if source_rows["rest"] != bridge_pin["rows"]:
        raise ValueError(f"{asset} REST bridge row count differs from frozen manifest")
    if source_first["rest"] != bridge_pin["first_ts_ms"]:
        raise ValueError(f"{asset} REST first timestamp differs from bridge manifest")
    if source_last["rest"] != bridge_pin["last_ts_ms"]:
        raise ValueError(f"{asset} REST last timestamp differs from bridge manifest")
    if agg.last_minute_open_ms != common_end:
        raise ValueError(f"{asset} replay did not terminate at the common five-asset endpoint")
    checkpoint = agg.checkpoint()
    return {
        "asset": asset,
        "instrument": agg.instrument,
        "first_minute_ts_ms": pins["vps_snapshot"]["first_ts_ms"],
        "common_last_minute_ts_ms": agg.last_minute_open_ms,
        "source_rows_verified": source_rows,
        "source_first_ts_ms": source_first,
        "source_last_ts_ms": source_last,
        "source_rows_included": included_rows,
        "total_minutes_included": sum(included_rows.values()),
        "gap_count": agg.gap_count,
        "discarded_minutes_by_timeframe": dict(agg.discarded_minutes),
        "completed_bars": {
            timeframe: {
                "count": timeframe_counts[timeframe],
                "first_open_ts_ms": timeframe_first[timeframe],
                "last_open_ts_ms": timeframe_last[timeframe],
                "ordered_bar_stream_sha256": timeframe_hashes[timeframe].hexdigest(),
            }
            for timeframe in TIMEFRAMES
        },
        "aggregator_checkpoint_sha256": checkpoint["checkpoint_sha256"],
        "complete": True,
    }


def run(vps_dir: Path, artifact_zip: Path, pins_path: Path, output_path: Path, on_completed_bars=None) -> dict:
    pins_bytes = pins_path.read_bytes()
    pins = json.loads(pins_bytes)
    if pins.get("schema") != "UNIFIED_HISTORICAL_SOURCE_PINS_V1":
        raise ValueError("historical source pin schema mismatch")
    bridge_pin = pins["bridge"]
    if sha256_file(artifact_zip) != bridge_pin["artifact_zip_sha256"]:
        raise ValueError("bridge artifact ZIP SHA-256 mismatch")

    expected_bridge_names = {
        bridge_pin["assets"][asset]["file"] for asset in ASSETS
    }
    with tempfile.TemporaryDirectory(prefix="unified-historical-replay-") as temp:
        bridge_dir = Path(temp) / "bridge"
        _safe_extract_bridge(artifact_zip, Path(temp), expected_bridge_names)
        manifest_path = Path(temp) / "public_history_bridge_manifest.json"
        manifest_bytes = manifest_path.read_bytes()
        if _sha256_bytes(manifest_bytes) != bridge_pin["manifest_sha256"]:
            raise ValueError("bridge manifest SHA-256 mismatch")
        bridge_report = json.loads(manifest_bytes)
        _validate_bridge_manifest(bridge_report, pins)

        results = [
            replay_asset(asset, vps_dir, bridge_dir, pins, pins["replay_policy"]["common_end_ts_ms"], on_completed_bars=on_completed_bars)
            for asset in ASSETS
        ]

    report = {
        "schema": "UNIFIED_FIVE_ASSET_HISTORICAL_REPLAY_V1",
        "source_pins_sha256": _sha256_bytes(pins_bytes),
        "bridge_artifact_sha256": bridge_pin["artifact_zip_sha256"],
        "bridge_manifest_sha256": bridge_pin["manifest_sha256"],
        "common_endpoint_ts_ms": pins["replay_policy"]["common_end_ts_ms"],
        "common_endpoint_utc": pins["replay_policy"]["common_end_utc"],
        "assets": results,
        "all_five_assets_replayed": len(results) == 5 and all(item["complete"] for item in results),
        "source_data_modified": False,
        "live_runtime_started": False,
        "orders_or_fills_created": False,
        "note": "Aggregation replay only. It does not establish detector parity, strategy performance, paper trading, or runtime readiness.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vps-dir", type=Path, required=True)
    parser.add_argument("--bridge-artifact-zip", type=Path, required=True)
    parser.add_argument("--pins", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run(args.vps_dir, args.bridge_artifact_zip, args.pins, args.output)
    print(json.dumps({
        "all_five_assets_replayed": report["all_five_assets_replayed"],
        "common_endpoint_utc": report["common_endpoint_utc"],
        "asset_minutes": {
            item["asset"]: item["total_minutes_included"] for item in report["assets"]
        },
        "output": str(args.output),
    }, indent=2))
    if not report["all_five_assets_replayed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
