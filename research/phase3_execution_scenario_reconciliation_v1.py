#!/usr/bin/env python3
"""Read-only, denominator-preserving integration of frozen Phase 3 OHLC path artifacts."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED_E03_ROWS = 46698
EXPECTED_E12_ROWS = 102816
EXPECTED_CANDIDATES = 2856
ASSETS = {"BTC", "ETH", "SOL", "DOGE", "AVAX"}
IDENTITY = ("candidate_id", "source_event_id", "overlap_cluster_id",
            "repeated_signal_group_id", "asset", "family", "side")


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def classify(status):
    if status.startswith("STOP_"):
        return "STOP_EVENT_UNVERIFIED"
    if status.startswith("TARGET_"):
        return "TARGET_EVENT_UNVERIFIED"
    if status in {"NO_TOUCH_BY_WINDOW_END", "EXPIRED_NO_TOUCH",
                  "NO_BARRIER_BY_240M", "EXPIRED_NO_BARRIER",
                  "NO_BARRIER_BY_HORIZON"}:
        return "NO_BARRIER_OR_EXPIRED"
    if status in {"SAME_BAR_STOP_TARGET_AMBIGUOUS",
                  "SAME_BAR_BARRIER_AMBIGUITY"}:
        return "SAME_BAR_AMBIGUOUS"
    if status.startswith("CENSORED_"):
        return "CENSORED"
    if status in {"NOT_EVALUATED_GEOMETRY_INVALID",
                  "NOT_EVALUATED_NO_ENTRY_REFERENCE",
                  "GEOMETRY_INVALID_NOT_EVALUATED",
                  "ENTRY_NOT_FILLED_OR_UNRESOLVED",
                  "ENTRY_AT_OR_AFTER_SOURCE_EXPIRY",
                  "GEOMETRY_INVALID_NOT_EVALUATED"}:
        return "NOT_EVALUATED"
    raise ValueError("unmapped path state: " + status)


def validate_identity(row, source):
    missing = [k for k in IDENTITY if k not in row]
    if missing:
        raise ValueError(f"{source}: missing identity fields {missing}")
    if row["asset"] not in ASSETS:
        raise ValueError(f"{source}: unexpected asset {row['asset']}")
    if row["side"] not in {"LONG", "SHORT"}:
        raise ValueError(f"{source}: unexpected side {row['side']}")


def run(e03_path, e12_path, out_dir):
    e03 = read_csv(e03_path)
    e12 = read_csv(e12_path)
    if len(e03) != EXPECTED_E03_ROWS:
        raise ValueError(f"E0/E3 rows mismatch: {len(e03)}")
    if len(e12) != EXPECTED_E12_ROWS:
        raise ValueError(f"E1/E2 rows mismatch: {len(e12)}")

    out = []
    cohort_by_source = {}
    unique_keys = set()
    counts = defaultdict(Counter)
    candidate_sets = defaultdict(set)

    def append(row, source, method, scenario, raw_state, stop_model, target_model,
               geometry_status, activation_ts, event_ts, entry_state):
        validate_identity(row, source)
        cid = row["candidate_id"]
        identity = tuple(row[k] for k in IDENTITY)
        old = cohort_by_source.setdefault((source, cid), identity)
        if old != identity:
            raise ValueError(f"{source}: candidate identity changed for {cid}")
        key = (source, cid, method, scenario, stop_model, target_model)
        if key in unique_keys:
            raise ValueError(f"duplicate scenario geometry key: {key}")
        unique_keys.add(key)
        common = classify(raw_state)
        rec = {
            "source_layer": source,
            "candidate_id": cid,
            "source_event_id": row["source_event_id"],
            "overlap_cluster_id": row["overlap_cluster_id"],
            "repeated_signal_group_id": row["repeated_signal_group_id"],
            "asset": row["asset"], "family": row["family"], "side": row["side"],
            "entry_method": method, "fill_scenario": scenario,
            "entry_state": entry_state,
            "stop_model": stop_model, "target_model": target_model,
            "geometry_status": geometry_status,
            "source_path_state": raw_state, "common_path_state": common,
            "activation_ts_ms": activation_ts, "event_ts_ms": event_ts,
            "execution_fill_verified": "false",
        }
        out.append(rec)
        group = (source, method, scenario, row["family"], row["asset"], row["side"])
        counts[group][common] += 1
        candidate_sets[group].add(cid)

    for r in e03:
        method = r["entry_method"]
        scenario = ("MARKET_REFERENCE_PROXY" if method == "E0_IMMEDIATE_1M"
                    else "CONFIRMATION_REFERENCE_PROXY")
        if method not in {"E0_IMMEDIATE_1M", "E3_3M_CONFIRM", "E3_5M_CONFIRM"}:
            raise ValueError("unexpected E0/E3 entry method: " + method)
        entry_state = "NO_CONFIRMATION" if r.get("geometry_status") == "NO_ENTRY_REFERENCE" else "REFERENCE_ONLY_NOT_VERIFIED"
        append(r, "E0_E3", method, scenario, r["status"],
               r["stop_model"], r["target_model"], r["geometry_status"],
               r.get("entry_ts_ms", ""), r.get("event_ts_ms", ""), entry_state)

    for r in e12:
        method = r["entry_method"]
        scenario = r["fill_scenario"]
        if method not in {"E1_SIGNAL_MIDPOINT", "E2_RANGE_BOUNDARY"}:
            raise ValueError("unexpected E1/E2 entry method: " + method)
        if scenario not in {"UNFILLED_LOWER_BOUND", "TOUCH_UPPER_BOUND", "PENETRATION_PROXY"}:
            raise ValueError("unexpected E1/E2 fill scenario: " + scenario)
        append(r, "E1_E2", method, scenario, r["path_status"],
               r["stop_model"], r["target_model"], r["geometry_status"],
               r.get("touch_candle_open_ts_ms", ""), r.get("event_ts_ms", ""),
               r["entry_state"])

    for source in ("E0_E3", "E1_E2"):
        ids = {cid for src, cid in cohort_by_source if src == source}
        if len(ids) != EXPECTED_CANDIDATES:
            raise ValueError(f"{source} candidate cohort mismatch: {len(ids)}")

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    fields = list(out[0])
    with (out_dir / "phase3_execution_scenario_reconciliation_v1.csv").open(
            "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out)

    summary_rows = []
    for group, states in sorted(counts.items()):
        source, method, scenario, family, asset, side = group
        summary_rows.append({
            "source_layer": source, "entry_method": method, "fill_scenario": scenario,
            "family": family, "asset": asset, "side": side,
            "candidate_count_in_cell": len(candidate_sets[group]),
            "geometry_path_rows": sum(states.values()),
            "common_state_counts": dict(sorted(states.items())),
        })
    summary = {
        "audit_id": "PHASE3_EXECUTION_SCENARIO_RECONCILIATION_V1",
        "status": "READ_ONLY_FROZEN_ARTIFACT_RECONCILIATION_NOT_EXECUTION_REPLAY",
        "source_rows": {"E0_E3": len(e03), "E1_E2": len(e12)},
        "output_rows": len(out),
        "candidate_cohort_by_source": {
            source: len({cid for src, cid in cohort_by_source if src == source})
            for source in ("E0_E3", "E1_E2")
        },
        "assets": sorted(ASSETS),
        "summary_cells": summary_rows,
        "input_sha256": {
            "e0_e3_csv": sha256(e03_path),
            "e1_e2_csv": sha256(e12_path),
        },
        "limitations": [
            "source artifacts are OHLC path scenarios, not verified exchange fills",
            "E0/E3 begin at reference-entry bars; E1/E2 begin strictly after the touch candle",
            "E1/E2 lower-bound no-fill scenarios remain separate from proxy-filled scenarios",
            "geometry variants are dependent rows, not independent trades",
            "stop and target events remain execution-unverified; ambiguous and censored states are retained",
            "no PnL, win rate, expectancy, drawdown, profitability or strategy selection",
            "Gate 0 remains CONDITIONAL HOLD; this reconciliation does not close a formal gate",
        ],
    }
    (out_dir / "phase3_execution_scenario_reconciliation_summary_v1.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": summary["status"], "output_rows": len(out),
        "candidate_cohort_by_source": summary["candidate_cohort_by_source"],
        "summary_cells": len(summary_rows),
    }, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--e03-csv", type=Path, required=True)
    p.add_argument("--e12-csv", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    a = p.parse_args()
    run(a.e03_csv, a.e12_csv, a.out_dir)
