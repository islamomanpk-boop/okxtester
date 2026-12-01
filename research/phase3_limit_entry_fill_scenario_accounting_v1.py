#!/usr/bin/env python3
"""Bounded E1/E2 passive-limit fill-scenario accounting; entry-only, no exits/PnL."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from phase3_execution_contract_primitives_v1 import classify_limit_entry

EXPECTED_CANDIDATES = 2856
METHODS = {"E1_SIGNAL_MIDPOINT", "E2_RANGE_BOUNDARY"}
SCENARIOS = ("UNFILLED_LOWER_BOUND", "TOUCH_UPPER_BOUND", "PENETRATION_PROXY")


def source_state(row, scenario):
    status = row["status"]
    if status == "EXPIRED_NO_TOUCH":
        return "EXPIRED_NO_TOUCH"
    if status == "INVALIDATED_NO_TOUCH":
        return "INVALIDATED_NO_TOUCH"
    if status != "TOUCH_OPPORTUNITY":
        raise ValueError("unexpected E1/E2 source status: " + status)
    ambiguity = row["ambiguity"]
    if ambiguity == "TOUCH_AND_INVALIDATION_SAME_BAR":
        return "AMBIGUOUS_ENTRY"
    if ambiguity == "OPEN_THROUGH_LIMIT":
        return "OPEN_THROUGH_LIMIT_UNVERIFIED"
    if ambiguity != "NONE":
        raise ValueError("unmapped touch ambiguity: " + ambiguity)
    return classify_limit_entry(
        row["side"], float(row["reference_level"]),
        float(row["touch_open"]), float(row["touch_high"]), float(row["touch_low"]),
        scenario, invalidated_same_bar=False)


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run(input_csv, out_dir):
    with Path(input_csv).open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows = [r for r in rows if r["method"] in METHODS]
    if len(rows) != EXPECTED_CANDIDATES * 2:
        raise ValueError("expected exactly two E1/E2 rows per frozen candidate")
    if {r["candidate_id"] for r in rows}.__len__() != EXPECTED_CANDIDATES:
        raise ValueError("frozen candidate cohort mismatch")
    if len({(r["candidate_id"], r["method"]) for r in rows}) != len(rows):
        raise ValueError("duplicate candidate/method source row")

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    output = []
    counts = defaultdict(Counter)
    cluster_counts = defaultdict(lambda: defaultdict(Counter))
    for r in rows:
        for scenario in SCENARIOS:
            state = source_state(r, scenario)
            record = {
                "candidate_id": r["candidate_id"],
                "source_event_id": r["source_event_id"],
                "overlap_cluster_id": r["overlap_cluster_id"],
                "repeated_signal_group_id": r["repeated_signal_group_id"],
                "asset": r["asset"], "family": r["family"], "side": r["side"],
                "method": r["method"], "fill_scenario": scenario,
                "state": state, "source_status": r["status"],
                "source_ambiguity": r["ambiguity"],
                "reference_level": r["reference_level"],
                "touch_ts_ms": r["touch_ts_ms"],
                "delay_minutes": r["delay_minutes"],
                "fill_price": (r["reference_level"] if state in
                    ("LIMIT_TOUCH_UPPER_BOUND", "LIMIT_PENETRATION_PROXY") else ""),
                "fill_is_verified": False,
            }
            output.append(record)
            counts[(r["method"], scenario)][state] += 1
            cluster_counts[(r["method"], scenario)][r["overlap_cluster_id"]][state] += 1

    fields = list(output[0])
    with (out_dir / "phase3_limit_entry_fill_scenarios_v1.csv").open(
            "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(output)

    summary = {
        "audit_id": "PHASE3_LIMIT_ENTRY_FILL_SCENARIO_ACCOUNTING_V1",
        "status": "ENTRY_ONLY_SCENARIO_ACCOUNTING_NOT_EXECUTION_VALIDATION",
        "candidate_cohort": EXPECTED_CANDIDATES,
        "source_artifact_id": 15408643862,
        "source_csv_sha256": sha256(input_csv),
        "source_rows": len(rows),
        "output_rows": len(output),
        "assets": ["BTC", "ETH", "SOL", "DOGE", "AVAX"],
        "methods": sorted(METHODS),
        "scenario_state_counts": {
            method + "|" + scenario: dict(sorted(c.items()))
            for (method, scenario), c in sorted(counts.items())
        },
        "cluster_counts": {
            method + "|" + scenario: {
                "overlap_clusters": len(clusters),
                "clusters_with_any_proxy_fill": sum(
                    1 for states in clusters.values()
                    if states.get("LIMIT_TOUCH_UPPER_BOUND", 0)
                    or states.get("LIMIT_PENETRATION_PROXY", 0)),
            }
            for (method, scenario), clusters in sorted(cluster_counts.items())
        },
        "limitations": [
            "OHLC touch and strict penetration are fill proxies, not exchange fills",
            "open-through and same-candle invalidation remain unresolved and are excluded from proxy fills",
            "no stop/target path was simulated for E1/E2 because no verified entry fill exists",
            "no PnL, win rate, expectancy, drawdown, profitability or strategy selection",
            "Gate 0 remains CONDITIONAL HOLD; Gate 2/3 not formally closed",
        ],
    }
    (out_dir / "phase3_limit_entry_fill_scenario_summary_v1.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"output_rows": len(output),
        "scenario_state_counts": summary["scenario_state_counts"]}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--entry-csv", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    a = p.parse_args()
    run(a.entry_csv, a.out_dir)
