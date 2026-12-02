#!/usr/bin/env python3
"""Bounded read-only reconciliation of causal rejection population vs historical ledger.

Rebuilds 15m OHLCV from pinned 1m candles, applies the exact G0-05-selected
expanding-prior/unique-4h threshold, and reconstructs physical boundary-test
identities. It emits a reconciliation report only; no candidate rows or orders.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from bisect import bisect_left
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from research.sideways_boundary_events_historical_v1 import process_snapshot
from research.phase3_g0_04_causal_breakout_reconstruction_v1 import (
    bars as aggregate_g004_bars,
    historical_breakout_context,
)
from src.expanding_prior_threshold_v1 import ExpandingPriorThresholdState

ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
MINUTE_MS = 60_000
FIFTEEN_MS = 900_000
FOUR_HOUR_MS = 14_400_000
EXPECTED_COMMON_ROWS = 569_125
EXPECTED_1M = {
    "BTC": ("3afab3d60387c87fc4b96f54911538fea6bbb7682b2e18001537bc4359da6633", 569125),
    "ETH": ("8a2924bcb23bd5963cd1c46b8871475ff7ff4a3c8d8bed6325dbd406ec0552d2", 569125),
    "SOL": ("8ed0a2efade22a11aa50f4511cdab3d32f438759f7acd7819ccbe41ab92ac0b3", 569126),
    "DOGE": ("eabf087b1a782d316fa1560b10fc4ee7adfc0adb426ef3d1158dc18c248c40f4", 569126),
    "AVAX": ("44ac7db951247a374aecba845336517b82b2655489920d62ec70f9b02fccdfd5", 569127),
}
FEATURE_BLOBS = {
    "BTC": "e422073b993cf5d9d11050216509165277339710",
    "ETH": "c38641d3846931afd6e44a7f39318251fe3c5653",
    "SOL": "5ba90a99a33924f3de6bcbe9cd1d76aa0a9dd207",
    "DOGE": "5fb8cb621628e069b1e2500f8047eb908b031909",
    "AVAX": "06b6f7ee947ef5e62b8cf2b9cc64fb7caaa523e5",
}
BOUNDARY_LEDGER_BLOB = "2af6f85cd60194019f903a17f16216841ae61f8c"
ANATOMY_BLOB = "c58de65ec1936607790c2ee40b828897e6f726dc"
G004_THRESHOLD_SHA256 = "39bc0a66112bdce96282a46ef9caac82765131d0ff36ee9e722497bd5c908b0d"
G004_ZIP_SHA256 = "ef6204b546b49880675514ff76b4f6cb86e2821ba2b0d1d5412549927388f0a1"
G004_THRESHOLD_ROWS = 65_310
POLICY = "EXPANDING_PRIOR"
POPULATION = "UNIQUE_4H_FEATURE_ROWS"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_blob_sha1(path: Path) -> str:
    size = path.stat().st_size
    h = hashlib.sha1(f"blob {size}\0".encode("ascii"))
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fail(message: str) -> None:
    raise RuntimeError("REJECTION POPULATION RECONCILIATION BLOCKED: " + message)


def load_thresholds(artifact_dir: Path) -> dict:
    path = artifact_dir / "causal_thresholds_by_context.csv"
    if not path.is_file():
        fail("pinned G0-04 threshold table is missing")
    actual = sha256_file(path)
    if actual != G004_THRESHOLD_SHA256:
        fail(f"G0-04 threshold table SHA-256 mismatch: {actual}")
    df = pd.read_csv(path)
    if len(df) != G004_THRESHOLD_ROWS:
        fail(f"G0-04 threshold row count {len(df)} != {G004_THRESHOLD_ROWS}")
    selected = df[(df["policy"] == POLICY) & (df["population"] == POPULATION)]
    thresholds = {}
    for row in selected.itertuples(index=False):
        key = (str(row.asset), int(row.snapshot_ms))
        if key in thresholds:
            fail(f"duplicate selected threshold key {key}")
        if int(row.prior_context_count) < 180:
            fail(f"selected threshold has fewer than 180 prior contexts: {key}")
        if int(row.prior_15m_row_count) != int(row.prior_context_count) * 16:
            fail(f"selected threshold prior row count mismatch: {key}")
        if int(row.last_prior_context_ms) >= key[1]:
            fail(f"selected threshold includes current/future context: {key}")
        thresholds[key] = {
            "p25": float(row.p25),
            "p40": float(row.p40),
            "prior_context_count": int(row.prior_context_count),
            "first_prior_context_ms": int(row.first_prior_context_ms),
            "last_prior_context_ms": int(row.last_prior_context_ms),
        }
    return thresholds


def load_features(root: Path, asset: str) -> pd.DataFrame:
    path = root / "reports" / "sideways_detector_original_v1" / f"{asset}_features_original_v1.csv"
    if git_blob_sha1(path) != FEATURE_BLOBS[asset]:
        fail(f"{asset} detector feature Git blob mismatch")
    df = pd.read_csv(path)
    required = [
        "available_at_ts_ms", "channel_end_candle_ts_ms", "upper", "lower",
        "channel_width_pct", "directional_efficiency", "mean_overlap", "width_p40_pct",
    ]
    if any(column not in df.columns for column in required) or len(df) != 2358:
        fail(f"{asset} detector feature schema/row count mismatch")
    for column in required:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    values = df[required].to_numpy(dtype=float)
    if not np.isfinite(values).all():
        fail(f"{asset} detector feature contains non-finite values")
    for column in ("available_at_ts_ms", "channel_end_candle_ts_ms"):
        if (df[column] % 1 != 0).any():
            fail(f"{asset} feature timestamp is not integer milliseconds")
        df[column] = df[column].astype("int64")
    if (df.available_at_ts_ms - df.channel_end_candle_ts_ms != FOUR_HOUR_MS).any():
        fail(f"{asset} detector feature availability offset mismatch")
    if (df.available_at_ts_ms.diff().dropna() != FOUR_HOUR_MS).any():
        fail(f"{asset} detector feature snapshots are not exactly 4h-spaced")
    if (df.upper <= df.lower).any():
        fail(f"{asset} detector feature bounds are invalid")
    return df.reset_index(drop=True)


def load_1m_and_build_15m(root: Path, asset: str) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    path = root / "data" / "market_1m" / f"{asset}_USDT_USDT_1m.csv"
    if not path.is_file():
        fail(f"missing pinned 1m source {path}")
    actual_sha = sha256_file(path)
    expected_sha, expected_rows = EXPECTED_1M[asset]
    if actual_sha != expected_sha:
        fail(f"{asset} 1m source SHA-256 mismatch: {actual_sha}")
    df = pd.read_csv(path)
    if list(df.columns) != ["ts", "open", "high", "low", "close", "vol"]:
        fail(f"{asset} 1m source schema mismatch")
    if len(df) != expected_rows:
        fail(f"{asset} 1m source row count {len(df)} != {expected_rows}")
    ts = pd.to_numeric(df.ts, errors="coerce")
    if ts.isna().any() or (ts % MINUTE_MS != 0).any():
        fail(f"{asset} 1m source timestamps are invalid or off-grid")
    df["ts"] = ts.astype("int64")
    if df.ts.duplicated().any() or not df.ts.is_monotonic_increasing:
        fail(f"{asset} 1m source timestamps are duplicated or unordered")
    numeric = df[["open", "high", "low", "close", "vol"]].apply(pd.to_numeric, errors="coerce")
    values = numeric.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        fail(f"{asset} 1m source contains non-finite OHLCV")
    o, high, low, close, volume = values.T
    if (o <= 0).any() or (high <= 0).any() or (low <= 0).any() or (close <= 0).any() or (volume < 0).any():
        fail(f"{asset} 1m source contains invalid prices/volume")
    if (high < np.maximum.reduce([o, low, close])).any() or (low > np.minimum.reduce([o, high, close])).any():
        fail(f"{asset} 1m source contains invalid OHLC")
    minute_index = pd.to_datetime(df.ts, unit="ms", utc=True)
    minute = numeric.copy()
    minute.index = minute_index
    grouped = minute.resample("15min", label="left", closed="left")
    bars = grouped.agg({
        "open": "first", "high": "max", "low": "min",
        "close": "last", "vol": "sum",
    })
    counts = grouped["open"].count()
    bars = bars.loc[counts == 15].dropna().copy()
    bars.insert(0, "ts", bars.index.astype("int64") // 1_000_000)
    bars["ts"] = bars["ts"].astype("int64")
    bars = bars.reset_index(drop=True)[["ts", "open", "high", "low", "close", "vol"]]
    if bars.ts.duplicated().any() or not bars.ts.is_monotonic_increasing:
        fail(f"{asset} derived 15m bars are duplicated or unordered")
    # Hash the exact deterministic open-labelled 15m table used in this audit.
    csv_bytes = bars.to_csv(index=False, lineterminator="\n", float_format="%.17g").encode("utf-8")
    derived_sha = hashlib.sha256(csv_bytes).hexdigest()
    meta = {
        "source_path": str(path.relative_to(root)),
        "source_rows": len(df),
        "source_sha256": actual_sha,
        "derived_15m_rows": len(bars),
        "derived_15m_sha256": derived_sha,
        "aggregation": "15 consecutive 1m open timestamps; left-closed 15m bins; output ts is 15m candle open; incomplete bins excluded; no forward-fill",
    }
    return bars, meta, minute


def audit_prequential_threshold_parity(asset: str, minute: pd.DataFrame, bars15_open: pd.DataFrame, thresholds: dict) -> dict:
    """Recompute selected thresholds from lagged G0-04 contexts and matured 15m coverage."""
    bars4 = aggregate_g004_bars(minute, "4h", 240)
    legacy = historical_breakout_context(bars4)
    legacy = legacy.dropna(subset=["upper", "lower", "channel_width", "efficiency", "overlap"]).sort_index()
    if legacy.empty:
        fail(f"{asset} has no finite lagged G0-04 contexts")

    snapshot_times = legacy.index.astype("int64").to_numpy() // 1_000_000
    close_labels = bars15_open.ts.to_numpy(dtype=np.int64) + FIFTEEN_MS
    state = ExpandingPriorThresholdState(asset, minimum_prior_contexts=180)
    committed = 0
    mismatches = []
    computed_rows = 0
    for index, (snapshot_ms, row) in enumerate(zip(snapshot_times, legacy.itertuples())):
        while committed < index:
            prior_ms = int(snapshot_times[committed])
            if prior_ms + FOUR_HOUR_MS > int(snapshot_ms):
                break
            left = bisect_left(close_labels, prior_ms)
            right = bisect_left(close_labels, prior_ms + FOUR_HOUR_MS)
            completed_rows = right - left
            state.observe_context(
                prior_ms,
                float(legacy.iloc[committed]["channel_width"]),
                completed_rows,
            )
            committed += 1

        actual = state.threshold_for(int(snapshot_ms))
        expected = thresholds.get((asset, int(snapshot_ms)))
        if actual is None and expected is None:
            continue
        if actual is None or expected is None:
            mismatches.append({
                "snapshot_ms": int(snapshot_ms),
                "reason": "THRESHOLD_PRESENT_ON_ONLY_ONE_SIDE",
                "helper_has_threshold": actual is not None,
                "artifact_has_threshold": expected is not None,
            })
            continue
        computed_rows += 1
        checks = {
            "p25": math.isclose(actual["p25"], expected["p25"], rel_tol=0.0, abs_tol=1e-12),
            "p40": math.isclose(actual["p40"], expected["p40"], rel_tol=0.0, abs_tol=1e-12),
            "prior_context_count": actual["prior_context_count"] == expected["prior_context_count"],
            "first_prior_context_ms": actual["first_prior_context_ms"] == expected["first_prior_context_ms"],
            "last_prior_context_ms": actual["last_prior_context_ms"] == expected["last_prior_context_ms"],
        }
        if not all(checks.values()):
            mismatches.append({
                "snapshot_ms": int(snapshot_ms),
                "failed_fields": [name for name, passed in checks.items() if not passed],
                "helper": actual,
                "artifact": expected,
            })

    selected_expected = sum(1 for key in thresholds if key[0] == asset)
    return {
        "asset": asset,
        "finite_lagged_contexts": len(legacy),
        "selected_artifact_threshold_rows": selected_expected,
        "helper_threshold_rows_recomputed": computed_rows,
        "mismatch_count": len(mismatches),
        "mismatch_examples": mismatches[:10],
        "calibration_series": "G0-04 historical_breakout_context channel_width; one 4H bar lagged",
        "coverage_rule": "16 right-labelled 15m closes in [snapshot_ms, snapshot_ms + 4h); prior context committed before current threshold lookup only after its coverage window has ended",
    }


def physical_key(row: dict) -> tuple:
    return (
        str(row["asset"]), str(row["direction"]),
        int(row["snapshot_index"]), int(row["segment_id"]),
        int(row["test_rank"]), int(row["test_start_ts_ms"]),
    )


def load_historical_broad_ledger(root: Path) -> tuple[dict, set]:
    path = root / "reports" / "sideways_boundary_events_historical_v1" / "boundary_tests_historical_v1.csv"
    if git_blob_sha1(path) != BOUNDARY_LEDGER_BLOB:
        fail("historical boundary-test ledger Git blob mismatch")
    df = pd.read_csv(path)
    required = [
        "asset", "definition", "direction", "snapshot_index", "segment_id",
        "test_rank", "test_start_ts_ms", "first_strong_rejection_ts_ms",
        "snapshot_available_at_ts_ms", "snapshot_next_available_at_ts_ms",
    ]
    if any(column not in df.columns for column in required) or len(df) != 2452:
        fail("historical boundary ledger schema/row count mismatch")

    anatomy_path = root / "reports" / "sideways_phase3_research_archive_v1" / "episode_retest_anatomy_v1" / "event_anatomy_v1.csv"
    if git_blob_sha1(anatomy_path) != ANATOMY_BLOB:
        fail("historical rejection anatomy Git blob mismatch")
    anatomy = pd.read_csv(anatomy_path)
    anatomy_required = [
        "asset", "definition", "direction", "snapshot_index", "segment_id",
        "test_rank", "test_start_ts_ms", "upper", "lower",
    ]
    if any(column not in anatomy.columns for column in anatomy_required) or len(anatomy) != 1992:
        fail("historical rejection anatomy schema/row count mismatch")
    anatomy_by_key = {}
    for row in anatomy.to_dict("records"):
        key = physical_key(row)
        if key in anatomy_by_key and str(row["definition"]).lower() == "broad":
            fail(f"duplicate broad anatomy identity {key}")
        if str(row["definition"]).lower() == "broad":
            anatomy_by_key[key] = {"upper": float(row["upper"]), "lower": float(row["lower"])}

    broad = {}
    strict = set()
    for row in df.to_dict("records"):
        rejection = row.get("first_strong_rejection_ts_ms")
        if pd.isna(rejection):
            continue
        key = physical_key(row)
        if str(row["definition"]).lower() == "broad":
            if key in broad:
                fail(f"duplicate historical broad physical identity {key}")
            anatomy_row = anatomy_by_key.get(key)
            if anatomy_row is None:
                fail(f"historical broad rejection missing anatomy identity {key}")
            broad[key] = {
                "first_rejection_ts_ms": int(rejection),
                "snapshot_available_at_ts_ms": int(row["snapshot_available_at_ts_ms"]),
                "snapshot_next_available_ts_ms": int(row["snapshot_next_available_at_ts_ms"]),
                "upper": anatomy_row["upper"],
                "lower": anatomy_row["lower"],
            }
        elif str(row["definition"]).lower() == "strict":
            strict.add(key)
    if len(broad) != 1154 or len(strict) != 838 or not strict.issubset(set(broad)):
        fail(f"historical rejection population mismatch: broad={len(broad)}, strict={len(strict)}")
    if set(broad) != set(anatomy_by_key):
        fail("historical broad ledger/anatomy physical identity sets differ")
    return broad, strict


def reconstruct_causal_population(
    asset: str, bars: pd.DataFrame, features: pd.DataFrame, thresholds: dict
) -> tuple[dict, set, dict]:
    bar_ts = bars.ts.to_numpy(dtype=np.int64)
    prospective = {}
    prospective_strict = set()
    snapshot_counts = {
        "finite_feature_snapshots": len(features),
        "threshold_warmup_snapshots": 0,
        "causal_broad_snapshots": 0,
        "causal_strict_snapshots": 0,
        "snapshots_with_first_bar_suppressed": 0,
        "eligible_15m_bars_processed": 0,
        "within_snapshot_15m_gaps": 0,
    }

    for index, feature in features.iterrows():
        snapshot = int(feature.available_at_ts_ms)
        next_snapshot = (
            int(features.iloc[index + 1].available_at_ts_ms)
            if index + 1 < len(features) else snapshot + FOUR_HOUR_MS
        )
        threshold = thresholds.get((asset, snapshot))
        if threshold is None:
            snapshot_counts["threshold_warmup_snapshots"] += 1
            continue

        width = float(feature.channel_width_pct)
        efficiency = float(feature.directional_efficiency)
        overlap_value = float(feature.mean_overlap)
        strict_ok = (
            width <= threshold["p25"] and efficiency <= 0.30 and overlap_value >= 0.70
        )
        broad_ok = (
            width <= threshold["p40"] and efficiency <= 0.30 and overlap_value >= 0.70
        )
        if strict_ok and not broad_ok:
            fail(f"{asset} strict causal cohort is not nested in broad at {snapshot}")
        if not broad_ok:
            continue

        snapshot_counts["causal_broad_snapshots"] += 1
        if strict_ok:
            snapshot_counts["causal_strict_snapshots"] += 1

        left = bisect_left(bar_ts, snapshot)
        right = bisect_left(bar_ts, next_snapshot)
        snapshot_bars = bars.iloc[left:right]
        has_first = len(snapshot_bars) > 0
        if has_first:
            snapshot_counts["snapshots_with_first_bar_suppressed"] += 1
            eligible = snapshot_bars.iloc[1:]
        else:
            eligible = snapshot_bars

        tests, audit = process_snapshot(
            eligible, feature, asset, "broad", int(index), next_snapshot, has_first
        )
        snapshot_counts["eligible_15m_bars_processed"] += audit["processed_eligible_bars"]
        snapshot_counts["within_snapshot_15m_gaps"] += audit["15m_gaps_within_snapshot"]

        for event in tests:
            rejection_ts = event["first_strong_rejection_ts_ms"]
            if pd.isna(rejection_ts):
                continue
            key = physical_key(event)
            if key in prospective:
                fail(f"{asset} duplicate prospective physical identity {key}")
            prospective[key] = {
                "first_rejection_ts_ms": int(rejection_ts),
                "snapshot_available_at_ts_ms": int(event["snapshot_available_at_ts_ms"]),
                "snapshot_next_available_ts_ms": int(event["snapshot_next_available_at_ts_ms"]),
                "upper": float(feature["upper"]),
                "lower": float(feature["lower"]),
            }
            if strict_ok:
                prospective_strict.add(key)

    return prospective, prospective_strict, snapshot_counts


def compare_populations(
    historical: dict, historical_strict: set,
    prospective: dict, prospective_strict: set,
    features_by_asset: dict, thresholds: dict,
) -> dict:
    hkeys, pkeys = set(historical), set(prospective)
    common = hkeys & pkeys
    historical_only = hkeys - pkeys
    prospective_only = pkeys - hkeys
    payload_mismatches = []
    for key in sorted(common):
        h, p = historical[key], prospective[key]
        exact = (
            h["first_rejection_ts_ms"] == p["first_rejection_ts_ms"]
            and h["snapshot_available_at_ts_ms"] == p["snapshot_available_at_ts_ms"]
            and h["snapshot_next_available_ts_ms"] == p["snapshot_next_available_ts_ms"]
            and math.isclose(h["upper"], p["upper"], rel_tol=0.0, abs_tol=1e-9)
            and math.isclose(h["lower"], p["lower"], rel_tol=0.0, abs_tol=1e-9)
        )
        if not exact:
            payload_mismatches.append({
                "identity": list(key),
                "historical": h,
                "derived_from_pinned_1m": p,
            })

    historical_only_reasons = {}
    prospective_only_reasons = {}
    unexplained_historical_only = []
    for key in sorted(historical_only):
        asset, _, snapshot_index, *_ = key
        feature = features_by_asset[asset].iloc[snapshot_index]
        snapshot = int(feature.available_at_ts_ms)
        threshold = thresholds.get((asset, snapshot))
        confirmation_ts = historical[key]["first_rejection_ts_ms"] + FIFTEEN_MS
        snapshot_next = historical[key]["snapshot_next_available_ts_ms"]
        if confirmation_ts >= snapshot_next:
            reason = "SNAPSHOT_EXPIRED_BEFORE_CONFIRMATION"
        elif threshold is None:
            reason = "CAUSAL_THRESHOLD_WARMUP"
        else:
            broad_ok = (
                float(feature.channel_width_pct) <= threshold["p40"]
                and float(feature.directional_efficiency) <= 0.30
                and float(feature.mean_overlap) >= 0.70
            )
            reason = "RETROSPECTIVE_ONLY_CONTEXT_NOT_CAUSALLY_BROAD" if not broad_ok else "UNEXPLAINED_MISSING_IDENTITY"
        historical_only_reasons[reason] = historical_only_reasons.get(reason, 0) + 1
        if reason == "UNEXPLAINED_MISSING_IDENTITY":
            unexplained_historical_only.append(list(key))

    for key in sorted(prospective_only):
        asset, _, snapshot_index, *_ = key
        feature = features_by_asset[asset].iloc[snapshot_index]
        retrospective_broad = (
            float(feature.channel_width_pct) <= float(feature.width_p40_pct)
            and float(feature.directional_efficiency) <= 0.30
            and float(feature.mean_overlap) >= 0.70
        )
        reason = (
            "CAUSAL_BROAD_ADDITION_OUTSIDE_RETROSPECTIVE_BROAD_SCREEN"
            if not retrospective_broad
            else "POSSIBLE_15M_SOURCE_OR_STATE_MACHINE_MISMATCH"
        )
        prospective_only_reasons[reason] = prospective_only_reasons.get(reason, 0) + 1

    historical_causal_dispositions = {}
    for key, event in historical.items():
        asset, _, snapshot_index, *_ = key
        feature = features_by_asset[asset].iloc[snapshot_index]
        snapshot = int(feature.available_at_ts_ms)
        confirmation_ts = event["first_rejection_ts_ms"] + FIFTEEN_MS
        if confirmation_ts >= event["snapshot_next_available_ts_ms"]:
            disposition = "SNAPSHOT_EXPIRED_BEFORE_CONFIRMATION"
        else:
            threshold = thresholds.get((asset, snapshot))
            if threshold is None:
                disposition = "CAUSAL_THRESHOLD_WARMUP"
            else:
                width = float(feature.channel_width_pct)
                efficiency = float(feature.directional_efficiency)
                overlap_value = float(feature.mean_overlap)
                strict_ok = width <= threshold["p25"] and efficiency <= 0.30 and overlap_value >= 0.70
                broad_ok = width <= threshold["p40"] and efficiency <= 0.30 and overlap_value >= 0.70
                if strict_ok and not broad_ok:
                    fail(f"{asset} historical strict causal disposition is not nested in broad")
                if not broad_ok:
                    disposition = "CAUSAL_REGIME_NOT_ELIGIBLE"
                elif strict_ok:
                    disposition = "CAUSAL_STRICT_ELIGIBLE"
                else:
                    disposition = "CAUSAL_BROAD_ONLY_ELIGIBLE"
        historical_causal_dispositions[disposition] = historical_causal_dispositions.get(disposition, 0) + 1

    expected_g005_dispositions = {
        "CAUSAL_STRICT_ELIGIBLE": 942,
        "CAUSAL_BROAD_ONLY_ELIGIBLE": 141,
        "CAUSAL_REGIME_NOT_ELIGIBLE": 2,
        "CAUSAL_THRESHOLD_WARMUP": 29,
        "SNAPSHOT_EXPIRED_BEFORE_CONFIRMATION": 40,
    }
    historical_dispositions_match_g005 = historical_causal_dispositions == expected_g005_dispositions

    strict_common = common & historical_strict & prospective_strict
    strict_membership_disagreement = {
        "historical_strict_but_not_prospective_strict": len((common & historical_strict) - prospective_strict),
        "prospective_strict_but_not_historical_strict": len((common & prospective_strict) - historical_strict),
    }

    by_asset = {}
    for asset in ASSETS:
        ha = {key for key in hkeys if key[0] == asset}
        pa = {key for key in pkeys if key[0] == asset}
        by_asset[asset] = {
            "historical_broad_physical_events": len(ha),
            "prospective_causal_broad_physical_events": len(pa),
            "common_identities": len(ha & pa),
            "historical_only": len(ha - pa),
            "prospective_only": len(pa - ha),
            "strict_membership_disagreement": {
                "historical_strict_but_not_prospective": len(((ha & pa) & historical_strict) - prospective_strict),
                "prospective_strict_but_not_historical": len(((ha & pa) & prospective_strict) - historical_strict),
            },
        }

    return {
        "historical_broad_physical_events": len(hkeys),
        "historical_strict_physical_events": len(historical_strict),
        "prospective_causal_broad_physical_events": len(pkeys),
        "prospective_causal_strict_physical_events": len(prospective_strict),
        "common_physical_identities": len(common),
        "prospective_only_physical_identities": len(prospective_only),
        "historical_only_physical_identities": len(historical_only),
        "historical_only_reason_counts": historical_only_reasons,
        "historical_g005_causal_disposition_counts_recomputed": historical_causal_dispositions,
        "historical_g005_causal_dispositions_match_accepted_source_audit": historical_dispositions_match_g005,
        "prospective_only_reason_counts": prospective_only_reasons,
        "unexplained_prospective_only_total": prospective_only_reasons.get("POSSIBLE_15M_SOURCE_OR_STATE_MACHINE_MISMATCH", 0),
        "unexplained_historical_only_identities": unexplained_historical_only[:100],
        "unexplained_historical_only_total": len(unexplained_historical_only),
        "common_identity_payload_mismatches": len(payload_mismatches),
        "common_identity_payload_mismatch_examples": payload_mismatches[:20],
        "strict_membership_disagreement_on_common_identities": strict_membership_disagreement,
        "common_strict_identities": len(strict_common),
        "by_asset": by_asset,
        "scope_note": "Historical 15m input files were not hash-pinned; prospective comparison derives open-labelled 15m bars from the pinned 1m source. Prospective-only events are not assumed to be strategy candidates.",
    }


def run(root: Path, artifact_dir: Path, output_dir: Path) -> dict:
    if output_dir.exists() and any(output_dir.iterdir()):
        fail(f"refusing to write into non-empty output directory: {output_dir}")
    thresholds = load_thresholds(artifact_dir)

    ledger_path = root / "reports" / "sideways_boundary_events_historical_v1" / "boundary_tests_historical_v1.csv"
    historical, historical_strict = load_historical_broad_ledger(root)
    features_by_asset = {}
    all_prospective = {}
    all_prospective_strict = set()
    market_meta = {}
    snapshot_meta = {}
    threshold_parity = {}

    for asset in ASSETS:
        features = load_features(root, asset)
        bars, market, minute = load_1m_and_build_15m(root, asset)
        threshold_parity[asset] = audit_prequential_threshold_parity(asset, minute, bars, thresholds)
        prospective, prospective_strict, counts = reconstruct_causal_population(
            asset, bars, features, thresholds
        )
        features_by_asset[asset] = features
        all_prospective.update(prospective)
        all_prospective_strict.update(prospective_strict)
        market_meta[asset] = market
        snapshot_meta[asset] = counts

    result = compare_populations(
        historical, historical_strict, all_prospective, all_prospective_strict,
        features_by_asset, thresholds,
    )
    threshold_parity_mismatches_total = sum(v["mismatch_count"] for v in threshold_parity.values())
    result.update({
        "audit_id": "PHASE3_REJECTION_POPULATION_SELECTION_RECONCILIATION_V1",
        "status": (
            "RECONCILIATION_HAS_UNEXPLAINED_IDENTITY_OR_PAYLOAD_DIFFERENCES"
            if result["unexplained_historical_only_total"] or result["unexplained_prospective_only_total"] or result["common_identity_payload_mismatches"] or not result["historical_g005_causal_dispositions_match_accepted_source_audit"] or threshold_parity_mismatches_total
            else "RECONCILIATION_COMPLETED_POPULATION_DELTA_REQUIRES_REVIEW"
        ),
        "historical_boundary_ledger_git_blob_sha1": git_blob_sha1(ledger_path),
        "g004_threshold_artifact": {
            "sha256": G004_THRESHOLD_SHA256,
            "rows_total": G004_THRESHOLD_ROWS,
            "selected_policy": POLICY,
            "selected_population": POPULATION,
            "selected_threshold_rows": len(thresholds),
        },
        "pinned_1m_sources_and_derived_15m": market_meta,
        "prequential_threshold_parity": threshold_parity,
        "prequential_threshold_parity_mismatches_total": threshold_parity_mismatches_total,
        "snapshot_reconstruction_audit": snapshot_meta,
        "scope": "read-only historical population-selection reconciliation; no candidates, orders, fills, PnL or strategy evaluation",
    })
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "reconciliation_report.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(result["status"])
    print(json.dumps({
        "historical_broad": result["historical_broad_physical_events"],
        "prospective_causal_broad": result["prospective_causal_broad_physical_events"],
        "common": result["common_physical_identities"],
        "historical_only": result["historical_only_physical_identities"],
        "prospective_only": result["prospective_only_physical_identities"],
        "unexplained_prospective_only": result["unexplained_prospective_only_total"],
        "threshold_parity_mismatches": result["prequential_threshold_parity_mismatches_total"],
        "unexplained_historical_only": result["unexplained_historical_only_total"],
        "payload_mismatches": result["common_identity_payload_mismatches"],
    }, sort_keys=True))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--g004-artifact-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("rejection_population_reconciliation_output"))
    args = parser.parse_args()
    run(args.repo_root, args.g004_artifact_dir, args.output_dir)


if __name__ == "__main__":
    main()
