#!/usr/bin/env python3
"""Independent row-level audit of the frozen Phase 3 scenario reconciliation."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

N_E03 = 46698
N_E12 = 102816
N_OUT = N_E03 + N_E12
N_CANDIDATES = 2856
ID_FIELDS = ("candidate_id", "source_event_id", "overlap_cluster_id",
             "repeated_signal_group_id", "asset", "family", "side")


def rows(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def expected_state(raw):
    if raw.startswith("STOP_"):
        return "STOP_EVENT_UNVERIFIED"
    if raw.startswith("TARGET_"):
        return "TARGET_EVENT_UNVERIFIED"
    if raw in {"SAME_BAR_STOP_TARGET_AMBIGUOUS", "SAME_BAR_BARRIER_AMBIGUITY"}:
        return "SAME_BAR_AMBIGUOUS"
    if raw.startswith("CENSORED_") or raw == "NO_FOLLOWUP_WINDOW_AFTER_ENTRY_TOUCH":
        return "CENSORED"
    if raw in {"NO_TOUCH_BY_WINDOW_END", "EXPIRED_NO_TOUCH", "NO_BARRIER_BY_240M",
               "EXPIRED_NO_BARRIER", "NO_BARRIER_BY_HORIZON"}:
        return "NO_BARRIER_OR_EXPIRED"
    if raw in {"NOT_EVALUATED_GEOMETRY_INVALID", "NOT_EVALUATED_NO_ENTRY_REFERENCE",
               "GEOMETRY_INVALID_NOT_EVALUATED", "ENTRY_NOT_FILLED_OR_UNRESOLVED",
               "ENTRY_AT_OR_AFTER_SOURCE_EXPIRY"}:
        return "NOT_EVALUATED"
    raise AssertionError("unknown raw path state: " + raw)


def audit(e03_path, e12_path, output_path, report_path):
    e03, e12, out = rows(e03_path), rows(e12_path), rows(output_path)
    assert len(e03) == N_E03, f"E0/E3 source row count {len(e03)}"
    assert len(e12) == N_E12, f"E1/E2 source row count {len(e12)}"
    assert len(out) == N_OUT, f"reconciled row count {len(out)}"

    source = {}
    for r in e03:
        method = r["entry_method"]
        scenario = "MARKET_REFERENCE_PROXY" if method == "E0_IMMEDIATE_1M" else "CONFIRMATION_REFERENCE_PROXY"
        key = ("E0_E3", r["candidate_id"], method, scenario, r["stop_model"], r["target_model"])
        assert key not in source, f"duplicate E0/E3 source key {key}"
        source[key] = r
    for r in e12:
        key = ("E1_E2", r["candidate_id"], r["entry_method"], r["fill_scenario"],
               r["stop_model"], r["target_model"])
        assert key not in source, f"duplicate E1/E2 source key {key}"
        source[key] = r

    observed = {}
    state_counts = Counter()
    method_scenario_counts = Counter()
    for r in out:
        key = (r["source_layer"], r["candidate_id"], r["entry_method"],
               r["fill_scenario"], r["stop_model"], r["target_model"])
        assert key not in observed, f"duplicate output key {key}"
        observed[key] = r
        assert key in source, f"output row absent from source {key}"
        src = source[key]
        for field in ID_FIELDS:
            assert r[field] == src[field], f"identity mismatch {field} for {key}"
        raw = src["status"] if r["source_layer"] == "E0_E3" else src["path_status"]
        assert r["source_path_state"] == raw, f"raw state changed for {key}"
        assert r["common_path_state"] == expected_state(raw), f"normalized state mismatch {key}"
        assert r["execution_fill_verified"] == "false", f"fill promoted for {key}"
        if r["source_layer"] == "E1_E2" and r["fill_scenario"] == "UNFILLED_LOWER_BOUND":
            assert r["entry_state"] not in {"LIMIT_TOUCH_UPPER_BOUND", "LIMIT_PENETRATION_PROXY"}, f"unfilled scenario promoted {key}"
            assert r["common_path_state"] == "NOT_EVALUATED", f"unfilled path evaluated {key}"
        state_counts[(r["source_layer"], r["common_path_state"])] += 1
        method_scenario_counts[(r["source_layer"], r["entry_method"], r["fill_scenario"])] += 1

    assert set(observed) == set(source), (
        f"row coverage differs: missing={len(set(source)-set(observed))}, "
        f"extra={len(set(observed)-set(source))}")

    cohorts = {}
    for layer in ("E0_E3", "E1_E2"):
        ids = {r["candidate_id"] for r in out if r["source_layer"] == layer}
        assert len(ids) == N_CANDIDATES, f"{layer} candidate cohort {len(ids)}"
        cohorts[layer] = len(ids)

    report = {
        "audit_id": "PHASE3_EXECUTION_SCENARIO_INDEPENDENT_RECONCILIATION_AUDIT_V1",
        "status": "PASS",
        "source_rows": {"E0_E3": len(e03), "E1_E2": len(e12)},
        "output_rows": len(out),
        "exact_source_output_key_coverage": True,
        "unique_output_keys": len(observed),
        "candidate_cohorts": cohorts,
        "state_counts": {layer + "|" + state: n for (layer, state), n in sorted(state_counts.items())},
        "method_scenario_row_counts": {
            "|".join(k): n for k, n in sorted(method_scenario_counts.items())
        },
        "claims": [
            "deterministic row and state reconciliation of frozen artifacts passed",
            "this is implementation reproducibility, not independent exchange data validation",
            "OHLC scenario paths do not establish historical fills or profitability",
        ],
    }
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)
    Path(report_path).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "source_rows": report["source_rows"],
                      "output_rows": len(out), "candidate_cohorts": cohorts}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--e03-csv", type=Path, required=True)
    p.add_argument("--e12-csv", type=Path, required=True)
    p.add_argument("--output-csv", type=Path, required=True)
    p.add_argument("--report-json", type=Path, required=True)
    a = p.parse_args()
    audit(a.e03_csv, a.e12_csv, a.output_csv, a.report_json)
