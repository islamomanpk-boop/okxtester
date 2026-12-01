#!/usr/bin/env python3
"""Dependence-aware Phase 3 family/asset/side path review for OUTER_OF_BOTH."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

PATH_ROWS_E03 = 46698
PATH_ROWS_E12 = 102816


def classify(status):
    if status.startswith("STOP_"):
        return "STOP_FIRST"
    if status.startswith("TARGET_"):
        return "TARGET_FIRST"
    if status in ("NO_TOUCH_BY_WINDOW_END", "EXPIRED_NO_TOUCH",
                  "NO_BARRIER_BY_240M", "EXPIRED_NO_BARRIER"):
        return "NO_BARRIER"
    if status == "SAME_BAR_STOP_TARGET_AMBIGUOUS":
        return "AMBIGUOUS"
    if status.startswith("CENSORED_"):
        return "CENSORED"
    if status in ("NOT_EVALUATED_GEOMETRY_INVALID", "NOT_EVALUATED_NO_ENTRY_REFERENCE",
                  "GEOMETRY_INVALID_NOT_EVALUATED", "ENTRY_NOT_FILLED_OR_UNRESOLVED"):
        return "NOT_EVALUATED"
    raise ValueError("unmapped path status: " + status)


def cluster_class(states):
    unique = set(states)
    return next(iter(unique)) if len(unique) == 1 else "MIXED_WITHIN_CLUSTER"


def read_rows(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run(e03_csv, e12_csv, out_dir):
    e03 = read_rows(e03_csv)
    e12 = read_rows(e12_csv)
    if len(e03) != PATH_ROWS_E03:
        raise ValueError("E0/E3 frozen path row count mismatch")
    if len(e12) != PATH_ROWS_E12:
        raise ValueError("E1/E2 conditional path row count mismatch")

    # One fixed stop geometry for dependence review; not a strategy selection.
    grouped = defaultdict(list)
    row_counts = defaultdict(Counter)
    candidate_sets = defaultdict(set)
    cluster_sets = defaultdict(set)

    for r in e03:
        if r["stop_model"] != "OUTER_OF_BOTH" or r["geometry_status"] != "VALID_GEOMETRY_ONLY":
            continue
        method = r["entry_method"]
        scenario = ("MARKET_REFERENCE_PROXY" if method == "E0_IMMEDIATE_1M"
                    else "CONFIRMATION_REFERENCE_PROXY")
        state = classify(r["status"])
        key = (method, scenario, r["family"], r["asset"], r["side"],
               r["target_model"], r["overlap_cluster_id"])
        grouped[key].append(state)
        cell = key[:5]
        row_counts[cell][state] += 1
        candidate_sets[cell].add(r["candidate_id"])
        cluster_sets[cell].add(r["overlap_cluster_id"])

    for r in e12:
        if r["stop_model"] != "OUTER_OF_BOTH":
            continue
        if r["fill_scenario"] == "UNFILLED_LOWER_BOUND":
            continue
        if r["geometry_status"] != "VALID_GEOMETRY_ONLY":
            continue
        method, scenario = r["entry_method"], r["fill_scenario"]
        state = classify(r["path_status"])
        key = (method, scenario, r["family"], r["asset"], r["side"],
               r["target_model"], r["overlap_cluster_id"])
        grouped[key].append(state)
        cell = key[:5]
        row_counts[cell][state] += 1
        candidate_sets[cell].add(r["candidate_id"])
        cluster_sets[cell].add(r["overlap_cluster_id"])

    cluster_counts = defaultdict(Counter)
    cluster_n = defaultdict(set)
    for key, states in grouped.items():
        method, scenario, family, asset, side, target_model, cluster_id = key
        cell = (method, scenario, family, asset, side)
        cluster_counts[cell][cluster_class(states)] += 1
        cluster_n[cell].add(cluster_id)

    output = []
    cells = sorted(set(row_counts) | set(cluster_counts))
    for cell in cells:
        method, scenario, family, asset, side = cell
        counts = row_counts[cell]
        cc = cluster_counts[cell]
        output.append({
            "entry_method": method, "fill_scenario": scenario,
            "family": family, "asset": asset, "side": side,
            "candidate_count_with_valid_geometry": len(candidate_sets[cell]),
            "valid_geometry_rows": sum(counts.values()),
            "overlap_clusters": len(cluster_n[cell]),
            "cluster_stop_first": cc["STOP_FIRST"],
            "cluster_target_first": cc["TARGET_FIRST"],
            "cluster_no_barrier": cc["NO_BARRIER"],
            "cluster_mixed": cc["MIXED_WITHIN_CLUSTER"],
            "cluster_ambiguous": cc["AMBIGUOUS"],
            "cluster_censored": cc["CENSORED"],
            "row_stop_first": counts["STOP_FIRST"],
            "row_target_first": counts["TARGET_FIRST"],
            "row_no_barrier": counts["NO_BARRIER"],
            "row_ambiguous": counts["AMBIGUOUS"],
            "row_censored": counts["CENSORED"],
        })

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    fields = list(output[0]) if output else []
    with (out_dir / "phase3_family_asset_side_cluster_path_review_v1.csv").open(
            "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(output)

    overall = defaultdict(Counter)
    for row in output:
        overall[(row["entry_method"], row["fill_scenario"])].update({
            "family_asset_side_cells": 1,
            "valid_geometry_rows": row["valid_geometry_rows"],
            "sum_cell_overlap_cluster_memberships": row["overlap_clusters"],
            "cluster_stop_first": row["cluster_stop_first"],
            "cluster_target_first": row["cluster_target_first"],
            "cluster_no_barrier": row["cluster_no_barrier"],
            "cluster_mixed": row["cluster_mixed"],
        })
    report = {
        "audit_id": "PHASE3_FAMILY_ASSET_SIDE_CLUSTER_PATH_REVIEW_V1",
        "status": "DESCRIPTIVE_DEPENDENCE_AWARE_REVIEW",
        "stop_model_filter": "OUTER_OF_BOTH (fixed for comparability; not selected as a strategy stop)",
        "e03_source_rows": len(e03),
        "e12_source_rows": len(e12),
        "output_cells": len(output),
        "cells": output,
        "overall_by_method_scenario": {
            method + "|" + scenario: dict(counts)
            for (method, scenario), counts in sorted(overall.items())
        },
        "limitations": [
            "cluster units include target-model combinations and are not unique independent market events",
            "E0/E3 and E1/E2 have different path start rules and fill assumptions",
            "E1/E2 touch/penetration assumptions are not verified fills",
            "OUTER_OF_BOTH is held fixed for dependence review, not selected as a strategy stop",
            "no PnL, win rate, expectancy, drawdown, profitability or strategy selection",
            "Gate 0 remains CONDITIONAL HOLD; Gate 2/3 not formally closed",
        ],
    }
    (out_dir / "phase3_family_asset_side_cluster_path_review_summary_v1.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"output_cells": len(output),
        "overall_by_method_scenario": report["overall_by_method_scenario"]}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--e03-csv", type=Path, required=True)
    p.add_argument("--e12-csv", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    a = p.parse_args()
    run(a.e03_csv, a.e12_csv, a.out_dir)
