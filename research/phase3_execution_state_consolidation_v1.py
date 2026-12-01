#!/usr/bin/env python3
"""Consolidate frozen Phase 3 entry, barrier-path and target-unfilled observations.

This is accounting only. It never promotes OHLC touches to fills or merges
conditional denominators into a trade/win-rate estimate.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED_CANDIDATES = 2856
EXPECTED_ENTRY_ROWS = 14280
EXPECTED_PATH_ROWS = 46698
EXPECTED_FOLLOW_ROWS = 1089
EXPECTED_METHODS = {
    "E0_IMMEDIATE_1M", "E1_SIGNAL_MIDPOINT", "E2_RANGE_BOUNDARY",
    "E3_3M_CONFIRM", "E3_5M_CONFIRM",
}
TARGET_FIRST = {"TARGET_TOUCHED_FILL_UNRESOLVED"}
ENTRY_STATES = {
    "REFERENCE_OPEN": "REFERENCE_ENTRY_ONLY",
    "TOUCH_OPPORTUNITY": "LIMIT_TOUCH_OPPORTUNITY_FILL_UNVERIFIED",
    "CONFIRMED_REFERENCE_ENTRY": "CONFIRMATION_REFERENCE_ENTRY",
    "EXPIRED_NO_TOUCH": "EXPIRED_WITHOUT_TOUCH",
    "INVALIDATED_NO_TOUCH": "INVALIDATED_WITHOUT_TOUCH",
    "NO_CONFIRMATION_WITHIN_60M": "NO_CONFIRMATION_WITHIN_60M",
}
PATH_STATES = {
    "STOP_TOUCHED_EXECUTION_UNRESOLVED": "STOP_TOUCH_EXECUTION_UNVERIFIED",
    "STOP_OPEN_TOUCH_EXECUTION_UNRESOLVED": "STOP_OPEN_TOUCH_EXECUTION_UNVERIFIED",
    "TARGET_TOUCHED_FILL_UNRESOLVED": "TARGET_TOUCH_FILL_UNVERIFIED",
    "NO_TOUCH_BY_WINDOW_END": "NO_BARRIER_TOUCH_BY_WINDOW_END",
    "EXPIRED_NO_TOUCH": "EXPIRED_WITHOUT_BARRIER_TOUCH",
    "NOT_EVALUATED_GEOMETRY_INVALID": "GEOMETRY_INVALID_NOT_EVALUATED",
}


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def cluster_class(rows):
    states = {r["state"] for r in rows}
    return next(iter(states)) if len(states) == 1 else "MIXED_WITHIN_CLUSTER"


def run(entry_path, path_path, follow_path, out_dir):
    entry = read_csv(entry_path)
    paths = read_csv(path_path)
    follow = read_csv(follow_path)
    if len(entry) != EXPECTED_ENTRY_ROWS:
        raise ValueError(f"entry rows mismatch: {len(entry)}")
    if len(paths) != EXPECTED_PATH_ROWS:
        raise ValueError(f"path rows mismatch: {len(paths)}")
    if len(follow) != EXPECTED_FOLLOW_ROWS:
        raise ValueError(f"follow-up rows mismatch: {len(follow)}")

    candidate_ids = {r["candidate_id"] for r in entry}
    if len(candidate_ids) != EXPECTED_CANDIDATES:
        raise ValueError("entry candidate cohort mismatch")
    if {r["candidate_id"] for r in paths} != candidate_ids:
        raise ValueError("path candidate IDs differ from frozen entry cohort")
    if not {r["candidate_id"] for r in follow}.issubset(candidate_ids):
        raise ValueError("follow-up contains candidate outside frozen cohort")
    if {r["method"] for r in entry} != EXPECTED_METHODS:
        raise ValueError("entry method set mismatch")

    entry_keys = {(r["candidate_id"], r["method"]) for r in entry}
    if len(entry_keys) != EXPECTED_ENTRY_ROWS:
        raise ValueError("duplicate candidate/method entry rows")
    path_keys = {(r["candidate_id"], r["entry_method"]) for r in paths}
    if not path_keys.issubset(entry_keys):
        raise ValueError("path row has no matching candidate/method entry observation")

    path_lookup = {}
    for r in paths:
        if r["stop_model"] != "OUTER_OF_BOTH" or r["geometry_status"] != "VALID_GEOMETRY_ONLY":
            continue
        if r["status"] not in TARGET_FIRST:
            continue
        key = (r["candidate_id"], r["entry_method"], r["target_model"], r["event_ts_ms"])
        path_lookup[key] = r
    for r in follow:
        key = (r["candidate_id"], r["entry_method"], r["target_model"], r["event_ts_ms"])
        source = path_lookup.get(key)
        if source is None:
            raise ValueError("follow-up row does not map to frozen target-first path row")
        if source["stop_model"] != r["stop_model"] or source["event_ts_ms"] != r["event_ts_ms"]:
            raise ValueError("follow-up/path source mismatch")

    out_dir.mkdir(parents=True, exist_ok=True)
    ledger = []
    entry_counts = defaultdict(Counter)
    for r in entry:
        state = ENTRY_STATES.get(r["status"])
        if state is None:
            raise ValueError("unmapped entry state: " + r["status"])
        entry_counts[r["method"]][state] += 1
        ledger.append({
            "record_type": "ENTRY_METHOD",
            "candidate_id": r["candidate_id"],
            "source_event_id": r["source_event_id"],
            "overlap_cluster_id": r["overlap_cluster_id"],
            "asset": r["asset"], "family": r["family"], "side": r["side"],
            "method": r["method"], "state": state,
            "source_status": r["status"], "fill_status": "NOT_ESTABLISHED",
            "stop_model": "", "target_model": "", "event_ts_ms": "",
            "delay_minutes": r["delay_minutes"],
            "source_artifact": "15408643862",
        })

    path_counts = defaultdict(Counter)
    cluster_rows = defaultdict(list)
    for r in paths:
        state = PATH_STATES.get(r["status"])
        if state is None:
            raise ValueError("unmapped path state: " + r["status"])
        path_counts[r["entry_method"]][state] += 1
        ledger.append({
            "record_type": "BARRIER_PATH",
            "candidate_id": r["candidate_id"],
            "source_event_id": r["source_event_id"],
            "overlap_cluster_id": r["overlap_cluster_id"],
            "asset": r["asset"], "family": r["family"], "side": r["side"],
            "method": r["entry_method"], "state": state,
            "source_status": r["status"], "fill_status": "NOT_ESTABLISHED",
            "stop_model": r["stop_model"], "target_model": r["target_model"],
            "event_ts_ms": r["event_ts_ms"], "delay_minutes": "",
            "source_artifact": "15412151006",
        })
        if r["stop_model"] == "OUTER_OF_BOTH" and r["geometry_status"] == "VALID_GEOMETRY_ONLY":
            ckey = (r["entry_method"], r["family"], r["asset"], r["side"],
                    r["target_model"], r["overlap_cluster_id"])
            cluster_rows[ckey].append({"state": state})

    follow_counts = defaultdict(Counter)
    follow_cluster_rows = defaultdict(list)
    for r in follow:
        if r["status"] == "STOP_TOUCHED_AFTER_TARGET_UNFILLED":
            state = "LATER_STOP_TOUCH_IF_TARGET_UNFILLED"
        elif r["status"] == "NO_LATER_STOP_BY_WINDOW_END":
            state = "NO_LATER_STOP_BY_WINDOW_END_IF_TARGET_UNFILLED"
        elif r["status"] == "NO_FOLLOWUP_WINDOW_AFTER_TARGET_TOUCH":
            state = "NO_FOLLOWUP_WINDOW"
        else:
            raise ValueError("unmapped follow-up state: " + r["status"])
        follow_counts[r["entry_method"]][state] += 1
        ledger.append({
            "record_type": "TARGET_UNFILLED_FOLLOWUP",
            "candidate_id": r["candidate_id"],
            "source_event_id": r["source_event_id"],
            "overlap_cluster_id": r["overlap_cluster_id"],
            "asset": r["asset"], "family": r["family"], "side": r["side"],
            "method": r["entry_method"], "state": state,
            "source_status": r["status"],
            "fill_status": "TARGET_FILL_UNVERIFIED_COUNTERFACTUAL",
            "stop_model": r["stop_model"], "target_model": r["target_model"],
            "event_ts_ms": r["stop_event_ts_ms"], "delay_minutes": r["delay_minutes"],
            "source_artifact": "15447814118",
        })
        ckey = (r["entry_method"], r["family"], r["asset"], r["side"],
                r["target_model"], r["overlap_cluster_id"])
        follow_cluster_rows[ckey].append({"state": state})

    cluster_counts = defaultdict(Counter)
    for key, rows in cluster_rows.items():
        cluster_counts[key[0]][cluster_class(rows)] += 1
    follow_cluster_counts = defaultdict(Counter)
    for key, rows in follow_cluster_rows.items():
        follow_cluster_counts[key[0]][cluster_class(rows)] += 1

    fields = ["record_type", "candidate_id", "source_event_id", "overlap_cluster_id",
              "asset", "family", "side", "method", "state", "source_status",
              "fill_status", "stop_model", "target_model", "event_ts_ms",
              "delay_minutes", "source_artifact"]
    with (out_dir / "phase3_execution_state_ledger_v1.csv").open(
            "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(ledger)

    def counter_dict(d):
        return {k: dict(sorted(v.items())) for k, v in sorted(d.items())}

    report = {
        "audit_id": "PHASE3_EXECUTION_STATE_CONSOLIDATION_V1",
        "status": "FROZEN_DESCRIPTIVE_ACCOUNTING_ONLY",
        "candidate_cohort": EXPECTED_CANDIDATES,
        "assets": ["BTC", "ETH", "SOL", "DOGE", "AVAX"],
        "input_artifacts": {
            "entry_opportunity": {"artifact_id": 15408643862, "sha256": sha256(entry_path), "rows": len(entry)},
            "stop_target_path": {"artifact_id": 15412151006, "sha256": sha256(path_path), "rows": len(paths)},
            "target_unfilled_followup": {"artifact_id": 15447814118, "sha256": sha256(follow_path), "rows": len(follow)},
        },
        "output_rows": len(ledger),
        "record_type_counts": dict(Counter(r["record_type"] for r in ledger)),
        "entry_state_counts_by_method": counter_dict(entry_counts),
        "barrier_path_state_counts_by_method": counter_dict(path_counts),
        "outer_of_both_cluster_state_counts_by_method": counter_dict(cluster_counts),
        "target_unfilled_followup_state_counts_by_method": counter_dict(follow_counts),
        "target_unfilled_followup_cluster_counts_by_method": counter_dict(follow_cluster_counts),
        "important_denominator_rules": [
            "entry-method rows, barrier geometry rows and target-unfilled follow-up rows are separate observation layers",
            "barrier rows contain multiple stop/target variants per candidate; they are not independent trades",
            "E1/E2 touch opportunities are not treated as filled entries and have no barrier path evaluation in this artifact",
            "only valid OUTER_OF_BOTH target-first rows enter the later-stop follow-up layer",
            "target-touch candle is excluded from later-stop scan",
            "overlap-cluster summaries are descriptive dependence units, not independent observations or confidence intervals",
        ],
        "execution_unknowns": [
            "limit queue position, liquidity and target fill",
            "stop trigger source and actual stop execution price",
            "intrabar ordering within a 1m candle",
            "historical order-book completeness and replay semantics",
        ],
        "prohibited_inferences": [
            "no PnL, win rate, expectancy, drawdown, profitability or strategy selection",
            "no OHLC touch is promoted to a confirmed order fill",
            "no Gate 0, Gate 2 or Gate 3 closeout is implied",
        ],
        "formal_status": "Gate 0 CONDITIONAL HOLD; Gate 2/3 not formally closed",
    }
    (out_dir / "phase3_execution_state_consolidation_summary_v1.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "output_rows": len(ledger),
        "record_type_counts": report["record_type_counts"],
        "entry_states": counter_dict(entry_counts),
        "path_states": counter_dict(path_counts),
        "follow_states": counter_dict(follow_counts),
    }, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--entry-csv", type=Path, required=True)
    p.add_argument("--path-csv", type=Path, required=True)
    p.add_argument("--follow-csv", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    a = p.parse_args()
    run(a.entry_csv, a.path_csv, a.follow_csv, a.out_dir)
