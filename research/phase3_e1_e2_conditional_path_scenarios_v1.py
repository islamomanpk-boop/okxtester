#!/usr/bin/env python3
"""Conditional E1/E2 stop-target path scenarios after the touch candle.

Every passive-limit entry is a labelled proxy scenario, never a verified fill.
The touch candle is excluded from the exit scan to avoid intrabar-order inference.
"""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phase3_entry_rule_opportunity_audit_v1 as entry
import phase3_stop_target_geometry_audit_v1 as geom
import phase3_limit_entry_fill_scenario_accounting_v1 as limits

ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
METHODS = ("E1_SIGNAL_MIDPOINT", "E2_RANGE_BOUNDARY")
SCENARIOS = ("UNFILLED_LOWER_BOUND", "TOUCH_UPPER_BOUND", "PENETRATION_PROXY")
EXPECTED_CANDIDATES = 2856
MAX_HORIZON_MS = 240 * 60_000
STOP_GAP_STATUSES = {"STOP_GAP_OPEN"}
TARGET_FIRST = {"TARGET_TOUCHED_FILL_UNRESOLVED", "TARGET_OPEN_TOUCH_FILL_UNRESOLVED",
                "TARGET_GAP_OPEN_FILL_UNRESOLVED"}


def expiry_value(row):
    value = row.get("expiry_ts_ms", "")
    return None if value in ("", None, "NOT_APPLICABLE") else int(value)


def scan_after_touch_candle(bars, touch_ts_ms, side, stop, target, end_ts_ms):
    start_ts = touch_ts_ms + 60_000
    if start_ts >= end_ts_ms:
        return {"path_status": "NO_FOLLOWUP_WINDOW_AFTER_ENTRY_TOUCH",
                "event_ts_ms": None, "bars_scanned": 0, "delay_minutes": None}
    i = bars.index(start_ts)
    if i >= len(bars.ts) or bars.ts[i] != start_ts:
        return {"path_status": "CENSORED_NO_NEXT_MINUTE",
                "event_ts_ms": None, "bars_scanned": 0, "delay_minutes": None}
    first_i = i
    scanned = 0
    previous_ts = None
    while i < len(bars.ts) and bars.ts[i] < end_ts_ms:
        ts = bars.ts[i]
        if previous_ts is not None and ts != previous_ts + 60_000:
            return {"path_status": "CENSORED_DATA_GAP", "event_ts_ms": None,
                    "bars_scanned": scanned, "delay_minutes": None}
        o, h, l = bars.open[i], bars.high[i], bars.low[i]
        scanned += 1
        stop_gap = (o < stop) if side == "LONG" else (o > stop)
        if stop_gap:
            return {"path_status": "STOP_GAP_OPEN", "event_ts_ms": ts,
                    "bars_scanned": scanned, "delay_minutes": (ts-touch_ts_ms)/60_000}
        target_gap = (o > target) if side == "LONG" else (o < target)
        if target_gap:
            return {"path_status": "TARGET_GAP_OPEN_FILL_UNRESOLVED", "event_ts_ms": ts,
                    "bars_scanned": scanned, "delay_minutes": (ts-touch_ts_ms)/60_000}
        stop_touch = (l <= stop) if side == "LONG" else (h >= stop)
        target_touch = (h >= target) if side == "LONG" else (l <= target)
        if stop_touch and target_touch:
            return {"path_status": "SAME_BAR_STOP_TARGET_AMBIGUOUS", "event_ts_ms": ts,
                    "bars_scanned": scanned, "delay_minutes": (ts-touch_ts_ms)/60_000}
        if stop_touch:
            status = "STOP_OPEN_TOUCH_EXECUTION_UNRESOLVED" if o == stop else "STOP_TOUCHED_EXECUTION_UNRESOLVED"
            return {"path_status": status, "event_ts_ms": ts, "bars_scanned": scanned,
                    "delay_minutes": (ts-touch_ts_ms)/60_000}
        if target_touch:
            status = "TARGET_OPEN_TOUCH_FILL_UNRESOLVED" if o == target else "TARGET_TOUCHED_FILL_UNRESOLVED"
            return {"path_status": status, "event_ts_ms": ts, "bars_scanned": scanned,
                    "delay_minutes": (ts-touch_ts_ms)/60_000}
        previous_ts = ts
        i += 1
    if previous_ts is None:
        return {"path_status": "CENSORED_DATA_END", "event_ts_ms": None,
                "bars_scanned": 0, "delay_minutes": None}
    if previous_ts < end_ts_ms - 60_000:
        return {"path_status": "CENSORED_DATA_END", "event_ts_ms": None,
                "bars_scanned": scanned, "delay_minutes": None}
    status = "EXPIRED_NO_BARRIER" if end_ts_ms < touch_ts_ms + MAX_HORIZON_MS else "NO_BARRIER_BY_240M"
    return {"path_status": status, "event_ts_ms": None, "bars_scanned": scanned,
            "delay_minutes": None}


def run(entry_csv, ledger_csv, data_dir, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    with entry_csv.open(newline="", encoding="utf-8") as f:
        entry_rows = [r for r in csv.DictReader(f) if r["method"] in METHODS]
    with ledger_csv.open(newline="", encoding="utf-8") as f:
        ledger_rows = list(csv.DictReader(f))
    if len(ledger_rows) != 4947:
        raise ValueError("canonical ledger row count mismatch")
    eligible = {r["candidate_id"]: r for r in ledger_rows
                if r.get("candidate_status") == "ELIGIBLE_FOR_FURTHER_VALIDATION"}
    if len(eligible) != EXPECTED_CANDIDATES:
        raise ValueError("eligible canonical cohort mismatch")
    if len(entry_rows) != EXPECTED_CANDIDATES * 2:
        raise ValueError("expected two E1/E2 entry rows per candidate")
    if {r["candidate_id"] for r in entry_rows} != set(eligible):
        raise ValueError("entry opportunity IDs differ from canonical eligible cohort")
    if len({(r["candidate_id"], r["method"]) for r in entry_rows}) != len(entry_rows):
        raise ValueError("duplicate E1/E2 candidate-method row")

    bars = {a: entry.MinuteBars(data_dir / (a + "_USDT_USDT_1m.csv")) for a in ASSETS}
    out = []
    entry_counts = defaultdict(Counter)
    path_counts = defaultdict(Counter)
    cluster_states = defaultdict(list)

    for er in entry_rows:
        cid, method = er["candidate_id"], er["method"]
        candidate = eligible[cid]
        asset, side = er["asset"], er["side"]
        if asset not in bars or side not in ("LONG", "SHORT"):
            raise ValueError("unexpected asset or side")
        b = bars[asset]
        source_expiry = expiry_value(candidate)
        touch_ts = int(float(er["touch_ts_ms"])) if er.get("touch_ts_ms") not in ("", "nan", "None") else None
        for scenario in SCENARIOS:
            entry_state = limits.source_state(er, scenario)
            entry_counts[(method, scenario)][entry_state] += 1
            filled = entry_state in ("LIMIT_TOUCH_UPPER_BOUND", "LIMIT_PENETRATION_PROXY")
            geometry_rows = []
            if filled:
                signal = entry.signal_ohlc(b, candidate)
                stops = geom.stop_levels(candidate, signal)
                targets = geom.target_levels(candidate)
                entry_price = float(er["entry_price_reference"])
                if touch_ts is None or touch_ts % 60_000:
                    raise ValueError("proxy-filled E1/E2 row has invalid touch timestamp")
                end_ts = touch_ts + MAX_HORIZON_MS
                if source_expiry is not None:
                    end_ts = min(end_ts, source_expiry)
                for stop_model, stop_price in stops.items():
                    for target_model, target_price in targets.items():
                        g = geom.geometry(entry_price, side, stop_price, target_price)
                        geometry_rows.append((stop_model, target_model, stop_price, target_price, g))
            else:
                geometry_rows = [(sm, tm, None, None, {"status": "NOT_EVALUATED_NO_PROXY_ENTRY",
                                 "risk_bps": None, "reward_bps": None, "reward_risk": None})
                                 for sm in ("SIGNAL_EXTREME", "FAMILY_INVALIDATION_BOUNDARY", "OUTER_OF_BOTH")
                                 for tm in (("RANGE_MIDPOINT", "ONE_RANGE_WIDTH_MEASURED_MOVE")
                                            if er["family"] == "BREAKOUT_CONTINUATION"
                                            else ("RANGE_MIDPOINT", "OPPOSITE_RANGE_BOUNDARY"))]

            for stop_model, target_model, stop_price, target_price, g in geometry_rows:
                if not filled:
                    path_status = "ENTRY_NOT_FILLED_OR_UNRESOLVED"
                    path_result = {"event_ts_ms": None, "bars_scanned": 0, "delay_minutes": None}
                elif g["status"] != "VALID_GEOMETRY_ONLY":
                    path_status = "GEOMETRY_INVALID_NOT_EVALUATED"
                    path_result = {"event_ts_ms": None, "bars_scanned": 0, "delay_minutes": None}
                else:
                    path_result = scan_after_touch_candle(
                        b, touch_ts, side, stop_price, target_price, end_ts)
                    path_status = path_result["path_status"]
                path_counts[(method, scenario)][path_status] += 1
                record = {
                    "candidate_id": cid, "source_event_id": er["source_event_id"],
                    "overlap_cluster_id": er["overlap_cluster_id"],
                    "repeated_signal_group_id": er["repeated_signal_group_id"],
                    "asset": asset, "family": er["family"], "side": side,
                    "entry_method": method, "fill_scenario": scenario,
                    "entry_state": entry_state, "entry_price_reference": er["entry_price_reference"],
                    "touch_candle_open_ts_ms": touch_ts,
                    "path_scan_start_ts_ms": touch_ts + 60_000 if touch_ts is not None else None,
                    "stop_model": stop_model, "target_model": target_model,
                    "stop_price": stop_price, "target_price": target_price,
                    "geometry_status": g["status"], "path_status": path_status,
                    "event_ts_ms": path_result["event_ts_ms"],
                    "bars_scanned": path_result["bars_scanned"],
                    "delay_minutes": path_result["delay_minutes"],
                    "fill_is_verified": False,
                    "path_starts_after_touch_candle": True,
                }
                out.append(record)
                if filled and g["status"] == "VALID_GEOMETRY_ONLY":
                    ckey = (method, scenario, er["family"], asset, side,
                            stop_model, target_model, er["overlap_cluster_id"])
                    cluster_states[ckey].append(path_status)

    fields = list(out[0])
    with (out_dir / "phase3_e1_e2_conditional_path_scenarios_v1.csv").open(
            "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out)

    cluster_summary = defaultdict(Counter)
    for key, states in cluster_states.items():
        state = states[0] if len(set(states)) == 1 else "MIXED_WITHIN_CLUSTER"
        cluster_summary[(key[0], key[1])][state] += 1

    def as_counts(d):
        return {method + "|" + scenario: dict(sorted(c.items()))
                for (method, scenario), c in sorted(d.items())}
    report = {
        "audit_id": "PHASE3_E1_E2_CONDITIONAL_EXIT_PATH_SCENARIOS_V1",
        "status": "CONDITIONAL_OHLC_PATH_SCENARIOS_NOT_EXECUTION_VALIDATION",
        "candidate_cohort": EXPECTED_CANDIDATES,
        "entry_source_artifact_id": 15408643862,
        "canonical_candidate_artifact_id": 15265023491,
        "entry_source_rows": len(entry_rows),
        "output_geometry_path_rows": len(out),
        "entry_state_counts": as_counts(entry_counts),
        "path_state_counts_by_scenario": as_counts(path_counts),
        "valid_geometry_overlap_cluster_states": as_counts(cluster_summary),
        "path_start_rule": "strictly after the touch candle; touch candle excluded",
        "max_horizon_minutes_from_touch_candle_open": 240,
        "limitations": [
            "TOUCH_UPPER_BOUND and PENETRATION_PROXY are conditional fill assumptions, not verified fills",
            "UNFILLED_LOWER_BOUND has no position and therefore no exit path",
            "open-through and same-candle touch/invalidation remain unresolved and receive no path",
            "touch candle excluded because intrabar fill time and stop/target order are unknown",
            "stop/target OHLC touches do not establish execution price or fill",
            "candidate geometry variants and overlap clusters are dependent",
            "no PnL, win rate, expectancy, drawdown, profitability or strategy selection",
            "Gate 0 remains CONDITIONAL HOLD; Gate 2/3 not formally closed",
        ],
    }
    (out_dir / "phase3_e1_e2_conditional_path_summary_v1.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"entry_rows": len(entry_rows), "output_rows": len(out),
                      "entry_state_counts": report["entry_state_counts"],
                      "path_state_counts": report["path_state_counts_by_scenario"]}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--entry-csv", type=Path, required=True)
    p.add_argument("--ledger", type=Path, required=True)
    p.add_argument("--data-dir", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    a = p.parse_args()
    run(a.entry_csv, a.ledger, a.data_dir, a.out_dir)
