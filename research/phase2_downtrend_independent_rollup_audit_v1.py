#!/usr/bin/env python3
"""Independently recompute Phase 2 168h roll-ups from the archived event paths."""
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

FAVOURABLE = (1, 2, 5, 7, 10)
ADVERSE = (1, 2, 5, 10)
METRICS = ("close_return_pct", "mfe_pct", "mae_pct", "minutes_to_mfe", "minutes_to_mae")

def number(value):
    return None if value in (None, "") else float(value)

def percentile(values, q):
    values = sorted(values)
    if not values:
        return None
    pos = (len(values) - 1) * q
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return values[lo]
    return values[lo] + (values[hi] - values[lo]) * (pos - lo)

def median(values):
    return percentile(values, 0.5)

def read_csv(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))

def build_group(rows, with_context):
    groups = defaultdict(list)
    for row in rows:
        if int(row["horizon_hours"]) != 168:
            continue
        key = (row["asset"], row["daily_context"]) if with_context else (row["asset"],)
        groups[key].append(row)
        pooled_key = ("ALL_ASSETS_POOLED", row["daily_context"]) if with_context else ("ALL_ASSETS_POOLED",)
        groups[pooled_key].append(row)
    return groups

def expected_values(rows):
    complete = [r for r in rows if r["horizon_complete"].lower() == "true"]
    partial = [r for r in rows if r["horizon_complete"].lower() != "true"]
    out = {
        "episodes": len({r["episode_id"] for r in rows}),
        "complete_horizons": len(complete),
        "incomplete_horizons": len(partial),
    }
    for metric in METRICS:
        c = [number(r.get(metric)) for r in complete]
        c = [x for x in c if x is not None]
        p = [number(r.get(metric)) for r in partial]
        p = [x for x in p if x is not None]
        out[f"{metric}_median"] = median(c)
        out[f"{metric}_p75"] = percentile(c, 0.75)
        out[f"{metric}_partial_observed_median"] = median(p)
    for direction, levels in (("down", FAVOURABLE), ("up", ADVERSE)):
        for pct in levels:
            col = f"first_{direction}_{pct}pct_minutes"
            complete_hits = sum(number(r.get(col)) is not None for r in complete)
            partial_hits = sum(number(r.get(col)) is not None for r in partial)
            denom = len(complete)
            out[f"{col}_complete_hit_count"] = complete_hits
            out[f"{col}_complete_denominator"] = denom
            out[f"{col}_hit_rate_pct_of_complete_horizons"] = (
                complete_hits / denom * 100 if denom else None
            )
            out[f"{col}_partial_observed_hit_count"] = partial_hits
    return out

def compare_rows(path_rows, summary_rows, with_context):
    groups = build_group(path_rows, with_context)
    summaries = {}
    for r in summary_rows:
        if int(r["horizon_hours"]) != 168:
            continue
        key = (r["asset"], r["daily_context"]) if with_context else (r["asset"],)
        summaries[key] = r
    mismatches = []
    missing = []
    unexpected = []
    checked_fields = 0
    for key, rows in groups.items():
        if key not in summaries:
            unexpected.append(key)
            continue
        expected = expected_values(rows)
        actual = summaries[key]
        for field, value in expected.items():
            checked_fields += 1
            raw = actual.get(field, "")
            observed = number(raw) if field not in ("episodes","complete_horizons","incomplete_horizons") and not field.endswith("_hit_count") and not field.endswith("_denominator") else (int(float(raw)) if raw not in ("", None) else None)
            if value is None and observed is None:
                continue
            if value is None or observed is None or abs(float(value) - float(observed)) > 1e-8:
                mismatches.append({"key": key, "field": field, "recomputed": value, "archived": observed})
    for key in summaries:
        if key not in groups:
            missing.append(key)
    return {
        "groups_recomputed": len(groups),
        "summary_groups_found": len(summaries),
        "missing_summary_groups": missing,
        "unexpected_summary_groups": unexpected,
        "fields_compared": checked_fields,
        "field_mismatch_count": len(mismatches),
        "field_mismatches": mismatches[:100],
    }

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--paths", required=True)
    p.add_argument("--summary", required=True)
    p.add_argument("--daily-summary", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    paths = read_csv(Path(a.paths))
    summary = read_csv(Path(a.summary))
    daily = read_csv(Path(a.daily_summary))
    base = compare_rows(paths, summary, False)
    context = compare_rows(paths, daily, True)
    passed = all(x["field_mismatch_count"] == 0 and not x["missing_summary_groups"] and not x["unexpected_summary_groups"] for x in (base, context))
    result = {
        "audit": "PHASE2_DOWNTREND_INDEPENDENT_168H_ROLLUP_AUDIT_V1",
        "method": "Python standard-library CSV aggregation, median and linearly interpolated 75th percentile; no production summarizer imported",
        "scope": "168h complete/incomplete denominators, medians, p75 values, partial medians, first-passage hit counts/rates and daily-context strata",
        "base_asset_rollups": base,
        "daily_context_rollups": context,
        "status": "PASS_EXACT_168H_ROLLUP_MATCH" if passed else "FAIL_168H_ROLLUP_MISMATCH",
    }
    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
