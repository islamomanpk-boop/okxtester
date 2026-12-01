#!/usr/bin/env python3
"""Post-target-touch stop continuation if the target limit was NOT filled.

This is a conservative OHLC path-state audit, not a fill or trade simulation.
The target-touch candle is excluded from the follow-up scan because its intrabar
ordering and target fill status are unknown.
"""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phase3_entry_rule_opportunity_audit_v1 as entry

ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
EXPECTED_PATH_ROWS = 46698
EXPECTED_LEDGER_ROWS = 4947
EXPECTED_ELIGIBLE = 2856
MAX_HORIZON_MS = 240 * 60_000
TARGET_FIRST = {
    "TARGET_TOUCHED_FILL_UNRESOLVED",
    "TARGET_OPEN_TOUCH_FILL_UNRESOLVED",
    "TARGET_GAP_OPEN_FILL_UNRESOLVED",
}


def scan_later_stop(bars, target_event_ts, end_ts, side, stop):
    """Scan strictly AFTER target-touch candle; never infer same-candle order."""
    start_ts = target_event_ts + 60_000
    if start_ts >= end_ts:
        return {"status": "NO_FOLLOWUP_WINDOW_AFTER_TARGET_TOUCH",
                "stop_event_ts_ms": None, "bars_scanned": 0, "delay_minutes": None}
    i = bars.index(start_ts)
    if i >= len(bars.ts) or bars.ts[i] != start_ts:
        return {"status": "CENSORED_NO_NEXT_MINUTE",
                "stop_event_ts_ms": None, "bars_scanned": 0, "delay_minutes": None}
    first_i = i
    scanned = 0
    previous_ts = None
    while i < len(bars.ts) and bars.ts[i] < end_ts:
        ts = bars.ts[i]
        if previous_ts is not None and ts != previous_ts + 60_000:
            return {"status": "CENSORED_DATA_GAP", "stop_event_ts_ms": None,
                    "bars_scanned": scanned, "delay_minutes": None}
        o, h, l = bars.open[i], bars.high[i], bars.low[i]
        scanned += 1
        gap = (o < stop) if side == "LONG" else (o > stop)
        if gap:
            return {"status": "STOP_GAP_AFTER_TARGET_UNFILLED",
                    "stop_event_ts_ms": ts, "bars_scanned": scanned,
                    "delay_minutes": (ts - target_event_ts) / 60_000}
        touched = (l <= stop) if side == "LONG" else (h >= stop)
        if touched:
            status = ("STOP_OPEN_TOUCH_AFTER_TARGET_UNFILLED" if o == stop
                      else "STOP_TOUCHED_AFTER_TARGET_UNFILLED")
            return {"status": status, "stop_event_ts_ms": ts,
                    "bars_scanned": scanned,
                    "delay_minutes": (ts - target_event_ts) / 60_000}
        previous_ts = ts
        i += 1
    if previous_ts is None:
        return {"status": "CENSORED_NO_FOLLOWUP_BAR", "stop_event_ts_ms": None,
                "bars_scanned": 0, "delay_minutes": None}
    if previous_ts < end_ts - 60_000:
        return {"status": "CENSORED_DATA_END", "stop_event_ts_ms": None,
                "bars_scanned": scanned, "delay_minutes": None}
    return {"status": "NO_LATER_STOP_BY_WINDOW_END", "stop_event_ts_ms": None,
            "bars_scanned": scanned, "delay_minutes": None}


def run(path_csv, ledger_path, data_dir, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    with ledger_path.open(newline="", encoding="utf-8") as f:
        ledger = list(csv.DictReader(f))
    if len(ledger) != EXPECTED_LEDGER_ROWS:
        raise ValueError("canonical ledger row count mismatch")
    eligible = {r["candidate_id"] for r in ledger
                if r.get("candidate_status") == "ELIGIBLE_FOR_FURTHER_VALIDATION"}
    if len(eligible) != EXPECTED_ELIGIBLE:
        raise ValueError("eligible candidate count mismatch")
    expiry = {r["candidate_id"]: int(r["expiry_ts_ms"])
              for r in ledger if r.get("expiry_ts_ms") not in ("", None, "NOT_APPLICABLE")}

    with path_csv.open(newline="", encoding="utf-8") as f:
        source = list(csv.DictReader(f))
    if len(source) != EXPECTED_PATH_ROWS:
        raise ValueError("frozen path artifact row count mismatch")
    if {r["candidate_id"] for r in source} - eligible:
        raise ValueError("path artifact contains candidate outside frozen eligible cohort")

    bars_by_asset = {a: entry.MinuteBars(data_dir / (a + "_USDT_USDT_1m.csv"))
                     for a in ASSETS}
    output = []
    for r in source:
        if (r["stop_model"] != "OUTER_OF_BOTH"
                or r["geometry_status"] != "VALID_GEOMETRY_ONLY"
                or r["status"] not in TARGET_FIRST):
            continue
        asset, side = r["asset"], r["side"]
        if asset not in bars_by_asset or side not in ("LONG", "SHORT"):
            raise ValueError("invalid asset or side in frozen path rows")
        entry_ts = int(r["entry_ts_ms"])
        target_ts = int(r["event_ts_ms"])
        if target_ts < entry_ts or target_ts % 60_000:
            raise ValueError("invalid target-first event timestamp")
        end_ts = entry_ts + MAX_HORIZON_MS
        source_expiry = expiry.get(r["candidate_id"])
        if source_expiry is not None:
            end_ts = min(end_ts, source_expiry)
        result = scan_later_stop(bars_by_asset[asset], target_ts, end_ts,
                                 side, float(r["stop_price"]))
        base = {k: r[k] for k in (
            "candidate_id", "source_event_id", "overlap_cluster_id",
            "repeated_signal_group_id", "asset", "family", "side",
            "entry_method", "stop_model", "target_model", "entry_ts_ms",
            "event_ts_ms", "entry_price", "stop_price", "target_price", "status")}
        output.append({**base, **result, "followup_end_ts_ms": end_ts,
                       "target_touch_fill_status": "UNVERIFIED_NOT_ASSUMED_FILLED",
                       "same_target_candle_excluded": True})

    if not output:
        raise ValueError("no target-first OUTER_OF_BOTH rows found")
    fields = list(output[0])
    with (out_dir / "phase3_target_touch_unfilled_later_stop_v1.csv").open(
            "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(output)

    grouped = defaultdict(Counter)
    clusters = defaultdict(list)
    for r in output:
        key = (r["entry_method"], r["family"], r["asset"], r["side"], r["target_model"])
        grouped[key][r["status"]] += 1
        ckey = key + (r["overlap_cluster_id"],)
        clusters[ckey].append(r["status"])
    cluster_counts = defaultdict(Counter)
    for key, states in clusters.items():
        labels = set(states)
        cls = next(iter(labels)) if len(labels) == 1 else "MIXED_WITHIN_CLUSTER"
        cluster_counts[key[:5]][cls] += 1
    summary = []
    for key, counts in sorted(grouped.items()):
        summary.append({
            "entry_method": key[0], "family": key[1], "asset": key[2],
            "side": key[3], "target_model": key[4],
            "target_first_rows": sum(counts.values()),
            "status_counts": dict(sorted(counts.items())),
            "overlap_cluster_count": sum(cluster_counts[key].values()),
            "cluster_class_counts": dict(sorted(cluster_counts[key].items())),
        })
    report = {
        "audit_id": "PHASE3_TARGET_TOUCH_UNFILLED_LATER_STOP_V1",
        "status": "CONDITIONAL_OHLC_PATH_STATE_ONLY",
        "source_path_rows": len(source),
        "target_first_outer_of_both_rows": len(output),
        "eligible_candidates_preserved": EXPECTED_ELIGIBLE,
        "assets": list(ASSETS),
        "max_horizon_minutes_from_entry": 240,
        "followup_scan_starts": "first 1m bar strictly after target-touch candle",
        "summary_groups": len(summary),
        "summary": summary,
        "limitations": [
            "target touch is not proof of a limit fill; unfilled-target is a conditional scenario only",
            "the entire target-touch candle is excluded because intrabar order and fill are unknown",
            "later stop touch is not proof of stop execution price or fill",
            "OHLC cannot establish queue position, liquidity, or intrabar execution",
            "cluster groups are dependence-aware descriptive units, not independent samples",
            "no PnL, win rate, expectancy, drawdown, profitability or strategy selection",
            "Gate 0 remains CONDITIONAL HOLD",
        ],
    }
    (out_dir / "phase3_target_touch_unfilled_later_stop_summary_v1.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"target_first_rows": len(output), "summary_groups": len(summary),
                      "cluster_groups": len(clusters)}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--path-csv", type=Path, required=True)
    p.add_argument("--ledger", type=Path, required=True)
    p.add_argument("--data-dir", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    a = p.parse_args()
    run(a.path_csv, a.ledger, a.data_dir, a.out_dir)
