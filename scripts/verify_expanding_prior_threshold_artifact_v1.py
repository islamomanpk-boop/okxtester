#!/usr/bin/env python3
"""Verify prequential expanding-prior thresholds against the pinned G0-04 artifact.

Read-only: uses the accepted detector feature ledgers and G0-04 threshold artifact.
No candidates, trades, orders, fills, or performance outputs are generated.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import zipfile
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from src.expanding_prior_threshold_v1 import (
    ExpandingPriorThresholdState,
    FOUR_HOURS_MS,
)

ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
EXPECTED_THRESHOLD_SHA256 = "39bc0a66112bdce96282a46ef9caac82765131d0ff36ee9e722497bd5c908b0d"
EXPECTED_THRESHOLD_ROWS = 65310
EXPECTED_SELECTED_ROWS_PER_ASSET = 2177
EXPECTED_ARTIFACT_ZIP_SHA256 = "ef6204b546b49880675514ff76b4f6cb86e2821ba2b0d1d5412549927388f0a1"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_csv_bytes(data: bytes) -> list[dict[str, str]]:
    return list(csv.DictReader(data.decode("utf-8").splitlines()))


def verify(canonical_root: Path, artifact_dir: Path) -> dict:
    zip_candidates = list(artifact_dir.glob("*.zip"))
    if len(zip_candidates) > 1:
        raise ValueError(f"expected at most one downloaded G0-04 artifact ZIP, got {len(zip_candidates)}")
    if zip_candidates:
        zip_path = zip_candidates[0]
        zip_bytes = zip_path.read_bytes()
        if sha256_bytes(zip_bytes) != EXPECTED_ARTIFACT_ZIP_SHA256:
            raise ValueError("G0-04 artifact ZIP SHA-256 mismatch")
        with zipfile.ZipFile(zip_path) as archive:
            threshold_bytes = archive.read("causal_thresholds_by_context.csv")
            coverage = json.loads(archive.read("context_coverage_and_cross_pipeline_audit.json"))
            metadata = json.loads(archive.read("run_metadata.json"))
    else:
        # actions/download-artifact extracts the archive into the target directory
        # and validates the GitHub artifact digest during download.
        threshold_files = list(artifact_dir.rglob("causal_thresholds_by_context.csv"))
        if len(threshold_files) != 1:
            raise ValueError(f"expected one extracted threshold CSV, got {len(threshold_files)}")
        output_dir = threshold_files[0].parent
        threshold_bytes = threshold_files[0].read_bytes()
        coverage = json.loads((output_dir / "context_coverage_and_cross_pipeline_audit.json").read_bytes())
        metadata = json.loads((output_dir / "run_metadata.json").read_bytes())

    threshold_sha = sha256_bytes(threshold_bytes)
    if threshold_sha != EXPECTED_THRESHOLD_SHA256:
        raise ValueError("threshold CSV SHA-256 mismatch")
    if metadata.get("output_sha256", {}).get("causal_thresholds_by_context.csv") != threshold_sha:
        raise ValueError("run metadata threshold hash mismatch")
    if metadata.get("status") != "DESCRIPTIVE_RECONSTRUCTION_COMPLETE_BASELINE_20_OF_20":
        raise ValueError("unexpected G0-04 artifact status")
    if metadata.get("common_1m_timestamps") != 569125:
        raise ValueError("unexpected common 1m timestamp count")

    threshold_rows = read_csv_bytes(threshold_bytes)
    if len(threshold_rows) != EXPECTED_THRESHOLD_ROWS:
        raise ValueError(f"expected {EXPECTED_THRESHOLD_ROWS} threshold rows, got {len(threshold_rows)}")

    coverage_by_asset = {row["asset"]: row for row in coverage}
    results = []
    total_compared = 0
    for asset in ASSETS:
        feature_path = canonical_root / "reports" / "sideways_detector_original_v1" / f"{asset}_features_original_v1.csv"
        if not feature_path.is_file():
            raise FileNotFoundError(feature_path)
        with feature_path.open(newline="", encoding="utf-8") as handle:
            features = list(csv.DictReader(handle))
        feature_by_available = {
            int(row["available_at_ts_ms"]): float(row["channel_width_pct"])
            for row in features
        }
        if len(feature_by_available) != len(features):
            raise ValueError(f"{asset}: duplicate detector feature availability timestamp")

        coverage_row = coverage_by_asset.get(asset)
        if coverage_row is None:
            raise ValueError(f"{asset}: missing coverage audit")
        if coverage_row.get("historical_finite_contexts") != 2357:
            raise ValueError(f"{asset}: unexpected historical finite context count")
        if coverage_row.get("coverage_exceptions") != [
            {"snapshot_ms": 1795089600000, "rows": 10}
        ]:
            raise ValueError(f"{asset}: unexpected 15m coverage exception inventory")

        selected = [
            row for row in threshold_rows
            if row["asset"] == asset
            and row["policy"] == "EXPANDING_PRIOR"
            and row["population"] == "UNIQUE_4H_FEATURE_ROWS"
        ]
        selected.sort(key=lambda row: int(row["snapshot_ms"]))
        if len(selected) != EXPECTED_SELECTED_ROWS_PER_ASSET:
            raise ValueError(f"{asset}: unexpected selected threshold row count {len(selected)}")
        expected_by_snapshot = {int(row["snapshot_ms"]): row for row in selected}
        if len(expected_by_snapshot) != len(selected):
            raise ValueError(f"{asset}: duplicate selected threshold snapshot")

        # The historical breakout calibration series is exactly one 4H bar
        # behind the detector feature series. Its next 4H window must contain
        # 16 joined 15m bars before it may enter the expanding prior sample.
        # G0-04's legacy context is indexed at the current detector
        # snapshot timestamp, while its calibration width comes from the
        # detector feature exactly one 4H bar earlier.
        context_times = sorted(
            available for available in feature_by_available
            if available - FOUR_HOURS_MS in feature_by_available
        )
        state = ExpandingPriorThresholdState(asset)
        compared = 0
        observed_contexts = 0
        for snapshot_ms in context_times:
            calibration_width = feature_by_available.get(snapshot_ms - FOUR_HOURS_MS)
            if calibration_width is None:
                raise ValueError(f"{asset}: missing one-bar-lagged calibration width at {snapshot_ms}")
            expected = expected_by_snapshot.get(snapshot_ms)
            actual = state.threshold_for(snapshot_ms)
            if expected is None:
                if actual is not None:
                    raise ValueError(f"{asset}: helper became threshold-ready before artifact at {snapshot_ms}")
            else:
                if actual is None:
                    raise ValueError(f"{asset}: helper remained in warm-up at artifact snapshot {snapshot_ms}")
                for field in ("prior_context_count", "prior_15m_row_count",
                              "first_prior_context_ms", "last_prior_context_ms"):
                    if int(actual[field]) != int(expected[field]):
                        raise ValueError(f"{asset} {snapshot_ms}: {field} mismatch: {actual[field]} != {expected[field]}")
                for field in ("p25", "p40"):
                    want = float(expected[field])
                    got = float(actual[field])
                    if not math.isclose(got, want, rel_tol=2e-12, abs_tol=2e-12):
                        raise ValueError(f"{asset} {snapshot_ms}: {field} mismatch: {got:.17g} != {want:.17g}")
                compared += 1

            completed_rows = 10 if snapshot_ms == 1795089600000 else 16
            state.observe_context(snapshot_ms, calibration_width, completed_rows)
            observed_contexts += 1

        if compared != EXPECTED_SELECTED_ROWS_PER_ASSET:
            raise ValueError(f"{asset}: compared {compared} selected rows, expected {EXPECTED_SELECTED_ROWS_PER_ASSET}")
        if observed_contexts != 2357:
            raise ValueError(f"{asset}: observed {observed_contexts} contexts, expected 2357")
        if state.prior_context_count != 2356:
            raise ValueError(f"{asset}: final matured prior count mismatch {state.prior_context_count}")
        total_compared += compared
        results.append({
            "asset": asset,
            "historical_contexts_replayed": observed_contexts,
            "selected_threshold_rows_compared": compared,
            "final_matured_prior_contexts": state.prior_context_count,
        })

    if total_compared != 10885:
        raise ValueError(f"unexpected total selected comparisons: {total_compared}")
    return {
        "status": "EXPANDING_PRIOR_THRESHOLD_ARTIFACT_ROW_BY_ROW_EQUIVALENCE_PASS",
        "artifact_zip_sha256": EXPECTED_ARTIFACT_ZIP_SHA256,
        "threshold_csv_sha256": threshold_sha,
        "threshold_csv_rows_all_policies_populations": len(threshold_rows),
        "selected_policy": "EXPANDING_PRIOR",
        "selected_population": "UNIQUE_4H_FEATURE_ROWS",
        "selected_threshold_rows_compared": total_compared,
        "assets": results,
        "scope": "threshold equivalence only; no candidate generation, orders, fills, trades, PnL, or gate status changes",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--canonical-root", type=Path, required=True)
    parser.add_argument("--artifact-dir", type=Path, required=True)
    args = parser.parse_args()
    report = verify(args.canonical_root, args.artifact_dir)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
