"""Read-only five-asset historical detector warm-start replay and batch parity audit.

The replay uses only complete bars emitted by the hash-pinned unified aggregator.
It creates no trading signals, orders, fills, PnL, or runtime.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.unified_historical_replay_v1 import run as run_historical_replay
from src.incremental_phase_context_v1 import IncrementalPhaseContext
from research.phase1_uptrend_causal_structure_v1 import build_structure_labels as phase1_structure
from research.phase2_downtrend_causal_structure_v1 import build_structure_labels as phase2_structure
from research.phase4_choppy_high_vol_causal_structure_v1 import (
    BAR_MS, structure_labels as phase4_structure, label_regimes,
)
from research.phase5_transition_expansion_causal_structure_v1 import label_expansions

DAY_MS = 86_400_000
ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
PIVOT_FIELDS = (
    "high_pivot_1_ts_ms", "high_pivot_2_ts_ms",
    "high_pivot_1_confirmed_ts_ms", "high_pivot_2_confirmed_ts_ms",
    "low_pivot_1_ts_ms", "low_pivot_2_ts_ms",
    "low_pivot_1_confirmed_ts_ms", "low_pivot_2_confirmed_ts_ms",
)
METRIC_FIELDS = ("er", "rv", "rv_threshold", "rv_percentile_rank", "displacement_24bar_pct")


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _as_bar(bar, timeframe):
    return {
        "bar_ts_ms": int(bar["bar_open_ts_ms"]),
        "available_ts_ms": int(bar["available_ts_ms"]),
        "high": float(bar["high"]), "low": float(bar["low"]),
        "close": float(bar["close"]),
        "source_manifest_hash": str(bar["source_manifest_sha256"]),
        "timeframe": timeframe,
    }


class DetectorReplayCollector:
    """Consumes only completed aggregator bars and retains derived state/output."""

    def __init__(self):
        self.engines = {asset: IncrementalPhaseContext(asset) for asset in ASSETS}
        self.bars_4h = {asset: [] for asset in ASSETS}
        self.bars_1d = {asset: [] for asset in ASSETS}
        self.observations = {asset: [] for asset in ASSETS}

    def __call__(self, asset, completed_bars):
        four_raw = completed_bars.get("4h")
        daily_raw = completed_bars.get("1d")
        four = _as_bar(four_raw, "4H") if four_raw is not None else None
        daily = _as_bar(daily_raw, "1D") if daily_raw is not None else None
        if daily is not None and four is None:
            raise ValueError(f"{asset}: complete 1D bar without simultaneous complete 4H bar")
        if four is not None:
            result = self.engines[asset].observe_bundle(four, daily)
            self.bars_4h[asset].append(four)
            if daily is not None:
                self.bars_1d[asset].append(daily)
            self.observations[asset].append(result["four_hour"])


def _segments(bars, interval_ms):
    start = 0
    for i in range(1, len(bars) + 1):
        if i == len(bars) or bars[i]["bar_ts_ms"] != bars[i-1]["bar_ts_ms"] + interval_ms:
            if i > start:
                yield start, i
            start = i


def _value(value):
    if value is None:
        return None
    if isinstance(value, np.generic):
        value = value.item()
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    return value


def _compare_field(actual, expected, field):
    actual, expected = _value(actual), _value(expected)
    if field in METRIC_FIELDS:
        if actual is None or expected is None:
            return actual is None and expected is None
        return bool(np.isclose(float(actual), float(expected), rtol=1e-12, atol=1e-15))
    if field.endswith("_ts_ms") or field == "prior_rv_count":
        if actual is None or expected is None:
            return actual is None and expected is None
        return int(actual) == int(expected)
    return actual == expected


def _reference_for_asset(bars_4h, bars_1d):
    """Recompute frozen batch definitions independently on each contiguous source segment."""
    refs_4h = [None] * len(bars_4h)
    refs_1d = [None] * len(bars_1d)
    for start, end in _segments(bars_4h, BAR_MS):
        segment = bars_4h[start:end]
        ts = np.asarray([x["bar_ts_ms"] for x in segment], dtype=np.int64)
        high = np.asarray([x["high"] for x in segment], dtype=float)
        low = np.asarray([x["low"] for x in segment], dtype=float)
        close = np.asarray([x["close"] for x in segment], dtype=float)
        frame = pd.DataFrame({"ts": ts, "high": high, "low": low, "close": close})
        s4 = phase4_structure(high, low, ts, BAR_MS)
        p1 = phase1_structure(high, low, ts, BAR_MS)
        p2 = phase2_structure(high, low, ts, BAR_MS)
        p4 = label_regimes(frame, s4)
        p5 = label_expansions(frame, s4)
        for local, absolute in enumerate(range(start, end)):
            refs_4h[absolute] = {
                "structure_state": s4.iloc[local]["structure_state"],
                "phase1_label": p1.iloc[local]["state"],
                "phase2_label": p2.iloc[local]["state"],
                "phase4_label": p4.iloc[local]["regime_label"],
                "phase5_label": p5.iloc[local]["regime_label"],
                **{field: s4.iloc[local][field] for field in PIVOT_FIELDS},
                **{field: p4.iloc[local][field] for field in ("er", "rv", "rv_threshold", "rv_percentile_rank")},
                "displacement_24bar_pct": p5.iloc[local]["displacement_24bar_pct"],
                "prior_rv_count": min(540, max(0, local - 24)),
                "observation_status": "GAP_RESET" if local == 0 and start > 0 else "OK",
            }
    for start, end in _segments(bars_1d, DAY_MS):
        segment = bars_1d[start:end]
        ts = np.asarray([x["bar_ts_ms"] for x in segment], dtype=np.int64)
        high = np.asarray([x["high"] for x in segment], dtype=float)
        low = np.asarray([x["low"] for x in segment], dtype=float)
        labels = phase4_structure(high, low, ts, DAY_MS)
        for local, absolute in enumerate(range(start, end)):
            refs_1d[absolute] = {
                "structure_state": labels.iloc[local]["structure_state"],
                "available_ts_ms": int(segment[local]["available_ts_ms"]),
                "source_manifest_hash": segment[local]["source_manifest_hash"],
            }
    return refs_4h, refs_1d


def audit_asset(asset, bars_4h, bars_1d, observations):
    refs_4h, refs_1d = _reference_for_asset(bars_4h, bars_1d)
    daily_available = [x["available_ts_ms"] for x in refs_1d]
    fields = [
        "structure_state", "phase1_label", "phase2_label", "phase4_label", "phase5_label",
        *PIVOT_FIELDS, *METRIC_FIELDS, "prior_rv_count", "observation_status",
        "daily_context", "daily_context_available_ts_ms", "daily_source_manifest_hash",
        "source_manifest_hash",
    ]
    mismatches = Counter()
    examples = []
    for i, (actual, expected) in enumerate(zip(observations, refs_4h)):
        if expected is None:
            raise ValueError(f"{asset}: missing independent 4H reference at row {i}")
        for field in fields:
            if field == "daily_context":
                pos = int(np.searchsorted(daily_available, actual["available_ts_ms"], side="right") - 1)
                target = refs_1d[pos]["structure_state"] if pos >= 0 else "INSUFFICIENT_STRUCTURE"
            elif field == "daily_context_available_ts_ms":
                pos = int(np.searchsorted(daily_available, actual["available_ts_ms"], side="right") - 1)
                target = refs_1d[pos]["available_ts_ms"] if pos >= 0 else None
            elif field == "daily_source_manifest_hash":
                pos = int(np.searchsorted(daily_available, actual["available_ts_ms"], side="right") - 1)
                target = refs_1d[pos]["source_manifest_hash"] if pos >= 0 else None
            elif field == "source_manifest_hash":
                target = bars_4h[i]["source_manifest_hash"]
            else:
                target = expected.get(field)
            if not _compare_field(actual.get(field), target, field):
                mismatches[field] += 1
                if len(examples) < 10:
                    examples.append({
                        "bar_ts_ms": actual["bar_ts_ms"], "field": field,
                        "incremental": _value(actual.get(field)),
                        "batch_reference": _value(target),
                    })
    stream_hash = hashlib.sha256()
    for row in observations:
        stream_hash.update(_canonical(row) + b"\n")
    snapshot = None
    return {
        "asset": asset,
        "complete_4h_bars": len(bars_4h),
        "complete_1d_bars": len(bars_1d),
        "observation_count": len(observations),
        "four_hour_gap_reset_count": sum(x["observation_status"] == "GAP_RESET" for x in observations),
        "phase1_label_counts": dict(Counter(x["phase1_label"] for x in observations)),
        "phase2_label_counts": dict(Counter(x["phase2_label"] for x in observations)),
        "phase4_label_counts": dict(Counter(x["phase4_label"] for x in observations)),
        "phase5_label_counts": dict(Counter(x["phase5_label"] for x in observations)),
        "daily_context_counts": dict(Counter(x["daily_context"] for x in observations)),
        "ordered_observation_stream_sha256": stream_hash.hexdigest(),
        "mismatch_count": int(sum(mismatches.values())),
        "mismatch_counts_by_field": dict(mismatches),
        "first_mismatch_examples": examples,
        "historical_parity_pass": not mismatches and len(observations) == len(bars_4h),
    }


def run(vps_dir: Path, bridge_artifact_zip: Path, pins_path: Path,
        replay_output: Path, report_output: Path, snapshots_output: Path):
    collector = DetectorReplayCollector()
    base_report = run_historical_replay(
        vps_dir, bridge_artifact_zip, pins_path, replay_output,
        on_completed_bars=collector,
    )
    per_asset = []
    snapshots = {}
    for asset in ASSETS:
        result = audit_asset(
            asset, collector.bars_4h[asset], collector.bars_1d[asset],
            collector.observations[asset],
        )
        checkpoint = collector.engines[asset].checkpoint()
        result["first_4h_open_ts_ms"] = collector.bars_4h[asset][0]["bar_ts_ms"] if collector.bars_4h[asset] else None
        result["last_4h_open_ts_ms"] = collector.bars_4h[asset][-1]["bar_ts_ms"] if collector.bars_4h[asset] else None
        result["checkpoint_sha256"] = checkpoint["sha256"]
        result["checkpoint_schema"] = checkpoint["schema_version"]
        snapshots[asset] = checkpoint
        per_asset.append(result)
    report = {
        "schema": "UNIFIED_FIVE_ASSET_DETECTOR_WARMSTART_REPLAY_V1",
        "source_pins_sha256": base_report["source_pins_sha256"],
        "bridge_artifact_sha256": base_report["bridge_artifact_sha256"],
        "bridge_manifest_sha256": base_report["bridge_manifest_sha256"],
        "common_endpoint_ts_ms": base_report["common_endpoint_ts_ms"],
        "common_endpoint_utc": base_report["common_endpoint_utc"],
        "assets": per_asset,
        "all_five_assets_present": len(per_asset) == 5 and all(x["observation_count"] > 0 for x in per_asset),
        "all_five_detector_parity_passed": len(per_asset) == 5 and all(x["historical_parity_pass"] for x in per_asset),
        "source_semantics_note": (
            "Confirmed-only VPS/REST history is used. The known SOL 2026-08-28 08:30 UTC "
            "unconfirmed minute remains excluded. The independent frozen-batch reference is "
            "restarted at every missing 4H/1D interval; no pivots or RV history cross a gap. "
            "Therefore SOL post-gap state is compared to the same frozen definitions on the "
            "confirmed-only segmented source, not asserted equal to legacy outputs that may "
            "have included the unconfirmed minute."
        ),
        "source_data_modified": False,
        "raw_market_data_uploaded": False,
        "live_runtime_started": False,
        "orders_or_fills_created": False,
        "pnl_created": False,
        "paper_observation_authorized": False,
    }
    report_output.parent.mkdir(parents=True, exist_ok=True)
    snapshots_output.parent.mkdir(parents=True, exist_ok=True)
    report_output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    snapshots_output.write_text(json.dumps(snapshots, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vps-dir", type=Path, required=True)
    parser.add_argument("--bridge-artifact-zip", type=Path, required=True)
    parser.add_argument("--pins", type=Path, required=True)
    parser.add_argument("--replay-output", type=Path, required=True)
    parser.add_argument("--report-output", type=Path, required=True)
    parser.add_argument("--snapshots-output", type=Path, required=True)
    args = parser.parse_args()
    report = run(
        args.vps_dir, args.bridge_artifact_zip, args.pins,
        args.replay_output, args.report_output, args.snapshots_output,
    )
    print(json.dumps({
        "all_five_assets_present": report["all_five_assets_present"],
        "all_five_detector_parity_passed": report["all_five_detector_parity_passed"],
        "asset_mismatches": {x["asset"]: x["mismatch_count"] for x in report["assets"]},
        "report": str(args.report_output),
    }, indent=2))
    if not report["all_five_detector_parity_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
