#!/usr/bin/env python3
"""Descriptive, OHLC-only Phase 3 entry opportunity audit. No trade/PnL simulation."""
from __future__ import annotations

import argparse
import array
import bisect
import csv
import hashlib
import json
import math
import os
import subprocess
import statistics
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
ELIGIBLE = "ELIGIBLE_FOR_FURTHER_VALIDATION"
MINUTE = 60_000
FIFTEEN = 15 * MINUTE
WAIT = 60 * MINUTE
HORIZONS = (15 * MINUTE, 60 * MINUTE, 4 * 60 * MINUTE)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def percentile(values, p):
    values = sorted(float(v) for v in values if v is not None and math.isfinite(float(v)))
    if not values:
        return None
    position = (len(values) - 1) * p / 100.0
    lower, upper = math.floor(position), math.ceil(position)
    if lower == upper:
        return values[lower]
    weight = position - lower
    return values[lower] * (1.0 - weight) + values[upper] * weight


def side_adjusted_distance_bps(price, reference, side):
    if side not in ("LONG", "SHORT") or reference <= 0 or price <= 0:
        raise ValueError("positive prices and LONG/SHORT side are required")
    sign = 1.0 if side == "LONG" else -1.0
    return sign * (price / reference - 1.0) * 10_000.0


class MinuteBars:
    def __init__(self, path: Path):
        self.path = path
        self.sha256 = sha256_file(path)
        self.ts = array.array("q")
        self.open = array.array("d")
        self.high = array.array("d")
        self.low = array.array("d")
        self.close = array.array("d")
        with path.open("r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            required = {"ts", "open", "high", "low", "close"}
            if not reader.fieldnames or not required.issubset(reader.fieldnames):
                raise ValueError(f"{path}: missing required OHLCV columns {sorted(required)}")
            previous = None
            for line, row in enumerate(reader, 2):
                try:
                    ts = int(row["ts"])
                    o, h, l, c = (float(row[k]) for k in ("open", "high", "low", "close"))
                except (TypeError, ValueError, KeyError) as exc:
                    raise ValueError(f"{path}:{line}: invalid timestamp/OHLC") from exc
                if ts <= 0 or not all(math.isfinite(x) and x > 0 for x in (o, h, l, c)):
                    raise ValueError(f"{path}:{line}: non-positive/non-finite timestamp or OHLC")
                if h < max(o, l, c) or l > min(o, h, c):
                    raise ValueError(f"{path}:{line}: inconsistent OHLC")
                if previous is not None and ts <= previous:
                    raise ValueError(f"{path}:{line}: timestamps are not strictly increasing")
                self.ts.append(ts)
                self.open.append(o)
                self.high.append(h)
                self.low.append(l)
                self.close.append(c)
                previous = ts
        if not self.ts:
            raise ValueError(f"{path}: empty source")

    def index(self, timestamp: int) -> int:
        return bisect.bisect_left(self.ts, timestamp)

    def bar(self, i: int) -> dict:
        return {"ts": self.ts[i], "open": self.open[i], "high": self.high[i],
                "low": self.low[i], "close": self.close[i]}


def as_int(row, field):
    value = row.get(field, "")
    if value in ("", "NOT_APPLICABLE", None):
        return None
    return int(value)


def family_invalidated(row, close):
    family = row["family"]
    boundary_side = row["boundary_side"]
    if family == "BREAKOUT_CONTINUATION":
        boundary = float(row["frozen_upper_boundary"] if boundary_side == "UPPER"
                         else row["frozen_lower_boundary"])
        return close <= boundary if boundary_side == "UPPER" else close >= boundary
    if family == "SUPPORT_REJECTION" or (family == "FAILED_BREAKOUT_REVERSAL" and boundary_side == "LOWER"):
        return close < float(row["frozen_lower_boundary"])
    if family == "RESISTANCE_REJECTION" or (family == "FAILED_BREAKOUT_REVERSAL" and boundary_side == "UPPER"):
        return close > float(row["frozen_upper_boundary"])
    raise ValueError(f"unknown candidate family: {family}")


def signal_ohlc(bars: MinuteBars, row):
    start = as_int(row, "signal_candle_open_ts_ms")
    available = as_int(row, "signal_available_at_ts_ms")
    close_ts = as_int(row, "signal_candle_close_ts_ms")
    if start is None or available is None or close_ts != start + FIFTEEN or available != close_ts:
        raise ValueError(f"{row.get('candidate_id')}: invalid 15m signal timestamps")
    i = bars.index(start)
    if i + 15 > len(bars.ts):
        raise ValueError(f"{row.get('candidate_id')}: incomplete signal candle")
    expected = [start + k * MINUTE for k in range(15)]
    actual = list(bars.ts[i:i + 15])
    if actual != expected:
        raise ValueError(f"{row.get('candidate_id')}: signal candle has missing component minutes")
    return {
        "open": bars.open[i], "high": max(bars.high[i:i + 15]),
        "low": min(bars.low[i:i + 15]), "close": bars.close[i + 14],
    }


def waiting_excursion(bars, start_i, stop_ts, signal_close, side):
    highs, lows = [], []
    i = start_i
    while i < len(bars.ts) and bars.ts[i] < stop_ts:
        if i > start_i and bars.ts[i] != bars.ts[i - 1] + MINUTE:
            break
        highs.append(bars.high[i])
        lows.append(bars.low[i])
        i += 1
    if not highs or bars.ts[i - 1] != stop_ts - MINUTE:
        return None, None
    if side == "LONG":
        favourable = max(0.0, (max(highs) / signal_close - 1.0) * 10_000)
        adverse = max(0.0, (1.0 - min(lows) / signal_close) * 10_000)
    else:
        favourable = max(0.0, (1.0 - min(lows) / signal_close) * 10_000)
        adverse = max(0.0, (max(highs) / signal_close - 1.0) * 10_000)
    return favourable, adverse


def limit_opportunity(bars, row, level, start_i, deadline):
    side = row["side"]
    first_i = start_i
    i = start_i
    while i < len(bars.ts) and bars.ts[i] < deadline:
        if i > first_i and bars.ts[i] != bars.ts[i - 1] + MINUTE:
            return {"status": "CENSORED_DATA_GAP", "touch_ts_ms": None,
                    "touch_open": None, "touch_high": None, "touch_low": None,
                    "gap_crossed": None, "ambiguity": "GAP_BEFORE_TOUCH",
                    "end_ts_ms": bars.ts[i - 1] + MINUTE}
        b = bars.bar(i)
        invalid = family_invalidated(row, b["close"])
        touched = (b["low"] <= level) if side == "LONG" else (b["high"] >= level)
        if touched:
            gap_crossed = (b["open"] <= level) if side == "LONG" else (b["open"] >= level)
            return {"status": "TOUCH_OPPORTUNITY", "touch_ts_ms": b["ts"],
                    "touch_open": b["open"], "touch_high": b["high"],
                    "touch_low": b["low"], "gap_crossed": bool(gap_crossed),
                    "ambiguity": "TOUCH_AND_INVALIDATION_SAME_BAR" if invalid else
                                 ("OPEN_THROUGH_LIMIT" if gap_crossed else "NONE"),
                    "end_ts_ms": b["ts"]}
        if invalid:
            return {"status": "INVALIDATED_NO_TOUCH", "touch_ts_ms": None,
                    "touch_open": None, "touch_high": None, "touch_low": None,
                    "gap_crossed": None, "ambiguity": "NONE",
                    "end_ts_ms": b["ts"] + MINUTE}
        i += 1
    last_scanned = i - 1
    if last_scanned < first_i or bars.ts[last_scanned] < deadline - MINUTE:
        status = "CENSORED_DATA_END" if i >= len(bars.ts) else "CENSORED_DATA_GAP"
        return {"status": status, "touch_ts_ms": None,
                "touch_open": None, "touch_high": None, "touch_low": None,
                "gap_crossed": None, "ambiguity": "NONE",
                "end_ts_ms": bars.ts[last_scanned] + MINUTE}
    return {"status": "EXPIRED_NO_TOUCH", "touch_ts_ms": None,
            "touch_open": None, "touch_high": None, "touch_low": None,
            "gap_crossed": None, "ambiguity": "NONE", "end_ts_ms": deadline}


def confirmation_entry(bars, row, signal_close, start_i, minutes):
    available = as_int(row, "signal_available_at_ts_ms")
    deadline = available + WAIT
    width = minutes * MINUTE
    i = start_i
    while i < len(bars.ts) and bars.ts[i] < deadline:
        bar_open = bars.ts[i]
        if bar_open % width:
            i += 1
            continue
        if bar_open + width > deadline:
            break
        n = minutes
        if i + n > len(bars.ts):
            return {"status": "CENSORED_DATA_END", "entry_ts_ms": None,
                    "entry_price": None, "confirmation_ts_ms": None}
        expected = [bar_open + k * MINUTE for k in range(n)]
        if list(bars.ts[i:i + n]) != expected:
            return {"status": "CENSORED_DATA_GAP", "entry_ts_ms": None,
                    "entry_price": None, "confirmation_ts_ms": None}
        close = bars.close[i + n - 1]
        confirmed = close > signal_close if row["side"] == "LONG" else close < signal_close
        if confirmed:
            confirmation_ts = bar_open + width
            entry_i = bars.index(confirmation_ts)
            if entry_i >= len(bars.ts) or bars.ts[entry_i] != confirmation_ts:
                return {"status": "CENSORED_NO_NEXT_OPEN", "entry_ts_ms": None,
                        "entry_price": None, "confirmation_ts_ms": confirmation_ts}
            return {"status": "CONFIRMED_REFERENCE_ENTRY", "entry_ts_ms": confirmation_ts,
                    "entry_price": bars.open[entry_i], "confirmation_ts_ms": confirmation_ts}
        i += n
    if i >= len(bars.ts) or bars.ts[i] < deadline:
        return {"status": "CENSORED_DATA_END", "entry_ts_ms": None,
                "entry_price": None, "confirmation_ts_ms": None}
    if i > start_i and bars.ts[i - 1] < deadline - MINUTE:
        return {"status": "CENSORED_DATA_GAP", "entry_ts_ms": None,
                "entry_price": None, "confirmation_ts_ms": None}
    return {"status": "NO_CONFIRMATION_WITHIN_60M", "entry_ts_ms": None,
            "entry_price": None, "confirmation_ts_ms": None}


def post_entry_adverse(bars, entry_ts, entry_price, side):
    out = {}
    i = bars.index(entry_ts)
    for horizon in HORIZONS:
        end = entry_ts + horizon
        adverse = None
        j = i
        if i >= len(bars.ts) or bars.ts[i] != entry_ts:
            out[str(horizon // MINUTE)] = None
            continue
        worst = entry_price
        complete = True
        while j < len(bars.ts) and bars.ts[j] < end:
            if j > i and bars.ts[j] != bars.ts[j - 1] + MINUTE:
                complete = False
                break
            if side == "LONG":
                worst = min(worst, bars.low[j])
            else:
                worst = max(worst, bars.high[j])
            j += 1
        if j == i or bars.ts[j - 1] != end - MINUTE:
            complete = False
        if complete:
            adverse = ((entry_price - worst) / entry_price * 10_000 if side == "LONG"
                       else (worst - entry_price) / entry_price * 10_000)
        out[str(horizon // MINUTE)] = max(0.0, adverse) if adverse is not None else None
    return out


def run(ledger_path: Path, data_dir: Path, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    bars_by_asset = {}
    source_manifest = {}
    for asset in ASSETS:
        path = data_dir / f"{asset}_USDT_USDT_1m.csv"
        bars_by_asset[asset] = MinuteBars(path)
        relative_path = path.resolve().relative_to(Path.cwd().resolve()).as_posix()
        blob_id = subprocess.check_output(
            ["git", "rev-parse", f"HEAD:{relative_path}"], text=True
        ).strip()
        source_manifest[asset] = {"path": relative_path, "git_blob_id": blob_id,
                                  "sha256": bars_by_asset[asset].sha256,
                                  "rows": len(bars_by_asset[asset].ts),
                                  "first_ts_ms": bars_by_asset[asset].ts[0],
                                  "last_ts_ms": bars_by_asset[asset].ts[-1]}

    with ledger_path.open("r", newline="", encoding="utf-8") as handle:
        ledger = list(csv.DictReader(handle))
    if not ledger:
        raise ValueError("canonical candidate ledger is empty")
    disposition_counts = defaultdict(int)
    for item in ledger:
        disposition_counts[item.get("candidate_status", "MISSING")] += 1
    expected_dispositions = {
        "ELIGIBLE_FOR_FURTHER_VALIDATION": 2856, "REJECTED": 1884, "EXPIRED": 207
    }
    if dict(disposition_counts) != expected_dispositions:
        raise ValueError(f"canonical disposition counts changed: {dict(disposition_counts)}")
    eligible = [r for r in ledger if r.get("candidate_status") == ELIGIBLE]
    if len(ledger) != 4947:
        raise ValueError(f"canonical ledger row count mismatch: expected 4947, got {len(ledger)}")
    if len(eligible) != 2856:
        raise ValueError(f"eligible ledger count mismatch: expected 2856, got {len(eligible)}")
    if len({r["candidate_id"] for r in eligible}) != len(eligible):
        raise ValueError("duplicate eligible candidate_id")
    methods = ("E0_IMMEDIATE_1M", "E1_SIGNAL_MIDPOINT", "E2_RANGE_BOUNDARY",
               "E3_3M_CONFIRM", "E3_5M_CONFIRM")
    rows_out = []

    for row in eligible:
        asset = row["asset"]
        if asset not in bars_by_asset:
            raise ValueError(f"unexpected asset {asset}")
        bars = bars_by_asset[asset]
        available = as_int(row, "signal_available_at_ts_ms")
        first_eligible = as_int(row, "first_eligible_execution_bar_open_ts_ms")
        if available is None or first_eligible != available:
            raise ValueError(f"{row['candidate_id']}: availability/first eligible mismatch")
        if row.get("confirmation_status") != "CONFIRMED":
            raise ValueError(f"{row['candidate_id']}: eligible row is not CONFIRMED")
        sig = signal_ohlc(bars, row)
        start_i = bars.index(available)
        if start_i >= len(bars.ts) or bars.ts[start_i] != available:
            raise ValueError(f"{row['candidate_id']}: no 1m bar at signal availability")
        if bars.ts[start_i] % MINUTE:
            raise ValueError("non-minute-aligned signal availability")
        side = row["side"]
        if side not in ("LONG", "SHORT"):
            raise ValueError(f"invalid side {side}")
        boundary = float(row["frozen_upper_boundary"] if row["boundary_side"] == "UPPER"
                         else row["frozen_lower_boundary"])
        source_expiry = as_int(row, "expiry_ts_ms")
        deadline = min(available + WAIT, source_expiry) if source_expiry else available + WAIT

        def base(method, status):
            return {
                "candidate_id": row["candidate_id"], "source_event_id": row["source_event_id"],
                "asset": asset, "family": row["family"], "side": side,
                "boundary_side": row["boundary_side"], "method": method, "status": status,
                "signal_available_at_ts_ms": available, "entry_ts_ms": None,
                "entry_time_kind": "NONE", "entry_price_reference": None,
                "reference_level": None, "signal_close_reference": sig["close"],
                "frozen_boundary_reference": boundary,
                "side_adjusted_entry_vs_signal_close_bps": None,
                "side_adjusted_entry_vs_boundary_bps": None,
                "delay_minutes": None, "delay_precision": "NONE",
                "touch_ts_ms": None, "waiting_end_ts_ms": deadline,
                "adverse_measurement_basis": "NONE",
                "wait_favourable_bps": None, "wait_adverse_bps": None,
                "touch_open": None, "touch_high": None, "touch_low": None,
                "gap_crossed": None, "ambiguity": "NONE",
                "adverse_15m_bps": None, "adverse_60m_bps": None, "adverse_240m_bps": None,
                "overlap_cluster_id": row["overlap_cluster_id"],
                "repeated_signal_group_id": row["repeated_signal_group_id"],
            }

        # E0: immediate next eligible 1m open.
        e0 = base("E0_IMMEDIATE_1M", "REFERENCE_OPEN")
        e0["entry_ts_ms"] = available
        e0["entry_time_kind"] = "BAR_OPEN"
        e0["entry_price_reference"] = bars.open[start_i]
        e0["delay_minutes"] = 0.0
        e0["delay_precision"] = "EXACT_BAR_OPEN"
        e0["adverse_measurement_basis"] = "FROM_REFERENCE_ENTRY_OPEN"
        e0["wait_favourable_bps"] = 0.0
        e0["wait_adverse_bps"] = 0.0
        rows_out.append(e0)

        # E1: signal-candle midpoint.
        midpoint = (sig["high"] + sig["low"]) / 2.0
        e1raw = limit_opportunity(bars, row, midpoint, start_i, deadline)
        e1 = base("E1_SIGNAL_MIDPOINT", e1raw["status"])
        e1["reference_level"] = midpoint
        e1["waiting_end_ts_ms"] = e1raw["end_ts_ms"]
        for k in ("touch_open", "touch_high", "touch_low", "gap_crossed", "ambiguity"):
            e1[k] = e1raw[k]
        if e1raw["touch_ts_ms"] is not None:
            e1["touch_ts_ms"] = e1raw["touch_ts_ms"]
            e1["entry_ts_ms"] = e1raw["touch_ts_ms"]
            e1["entry_time_kind"] = "TOUCH_BAR_OPEN_PROXY_ONLY"
            e1["entry_price_reference"] = midpoint
            e1["delay_minutes"] = (e1raw["touch_ts_ms"] - available) / MINUTE
            e1["delay_precision"] = "MINUTE_BUCKET_LOWER_BOUND"
            e1["adverse_measurement_basis"] = "FOLLOWING_MINUTES_AFTER_TOUCH_BAR_NOT_FILL"
        rows_out.append(e1)

        # E2: immutable upper/lower range boundary.
        e2raw = limit_opportunity(bars, row, boundary, start_i, deadline)
        e2 = base("E2_RANGE_BOUNDARY", e2raw["status"])
        e2["reference_level"] = boundary
        e2["waiting_end_ts_ms"] = e2raw["end_ts_ms"]
        for k in ("touch_open", "touch_high", "touch_low", "gap_crossed", "ambiguity"):
            e2[k] = e2raw[k]
        if e2raw["touch_ts_ms"] is not None:
            e2["touch_ts_ms"] = e2raw["touch_ts_ms"]
            e2["entry_ts_ms"] = e2raw["touch_ts_ms"]
            e2["entry_time_kind"] = "TOUCH_BAR_OPEN_PROXY_ONLY"
            e2["entry_price_reference"] = boundary
            e2["delay_minutes"] = (e2raw["touch_ts_ms"] - available) / MINUTE
            e2["delay_precision"] = "MINUTE_BUCKET_LOWER_BOUND"
            e2["adverse_measurement_basis"] = "FOLLOWING_MINUTES_AFTER_TOUCH_BAR_NOT_FILL"
        rows_out.append(e2)

        # E3: completed 3m and 5m confirmation bars.
        for minutes in (3, 5):
            raw = confirmation_entry(bars, row, sig["close"], start_i, minutes)
            method = f"E3_{minutes}M_CONFIRM"
            entry = base(method, raw["status"])
            entry["entry_ts_ms"] = raw["entry_ts_ms"]
            entry["entry_price_reference"] = raw["entry_price"]
            entry["waiting_end_ts_ms"] = raw["entry_ts_ms"] or deadline
            if raw["entry_ts_ms"] is not None:
                entry["entry_time_kind"] = "BAR_OPEN_AFTER_COMPLETED_CONFIRMATION"
                entry["delay_minutes"] = (raw["entry_ts_ms"] - available) / MINUTE
                entry["delay_precision"] = "EXACT_BAR_OPEN"
                entry["adverse_measurement_basis"] = "FROM_REFERENCE_ENTRY_OPEN"
            rows_out.append(entry)

        # Waiting-path movement and reference-price distances; limit prices remain touch-only references.
        for result in rows_out[-5:]:
            if result["entry_price_reference"] is not None:
                result["side_adjusted_entry_vs_signal_close_bps"] = side_adjusted_distance_bps(
                    result["entry_price_reference"], sig["close"], side
                )
                result["side_adjusted_entry_vs_boundary_bps"] = side_adjusted_distance_bps(
                    result["entry_price_reference"], boundary, side
                )
            stop_ts = (result["entry_ts_ms"] if result["entry_ts_ms"] is not None
                       else deadline)
            if result["method"] != "E0_IMMEDIATE_1M":
                wait_end = result.get("waiting_end_ts_ms") or stop_ts
                fav, adv = waiting_excursion(bars, start_i, wait_end, sig["close"], side)
                result["wait_favourable_bps"] = fav
                result["wait_adverse_bps"] = adv
            if result["entry_ts_ms"] is not None:
                post_start = (result["entry_ts_ms"] + MINUTE
                              if result["method"] in ("E1_SIGNAL_MIDPOINT", "E2_RANGE_BOUNDARY")
                              else result["entry_ts_ms"])
                post = post_entry_adverse(bars, post_start,
                                          result["entry_price_reference"], side)
                result["adverse_15m_bps"] = post["15"]
                result["adverse_60m_bps"] = post["60"]
                result["adverse_240m_bps"] = post["240"]

    if len(rows_out) != len(eligible) * len(methods):
        raise AssertionError("candidate-method output cardinality mismatch")
    output_csv = out_dir / "phase3_entry_opportunity_by_candidate_method.csv"
    fields = list(rows_out[0].keys())
    with output_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows_out)

    grouped = defaultdict(list)
    cluster_values = defaultdict(lambda: defaultdict(list))
    for item in rows_out:
        key = (item["method"], item["family"], item["asset"])
        grouped[key].append(item)
        if item["entry_ts_ms"] is not None:
            cluster_values[key][item["overlap_cluster_id"]].append(item["delay_minutes"])
    summary = []
    for key, items in sorted(grouped.items()):
        counts = defaultdict(int)
        for item in items:
            counts[item["status"]] += 1
        delays = [x["delay_minutes"] for x in items if x["delay_minutes"] is not None]
        cluster_means = [sum(v) / len(v) for v in cluster_values[key].values() if v]
        summary.append({
            "method": key[0], "family": key[1], "asset": key[2],
            "candidate_count": len(items), "status_counts": dict(sorted(counts.items())),
            "reference_or_touch_count": len(delays),
            "mean_delay_minutes": sum(delays) / len(delays) if delays else None,
            "median_delay_minutes": statistics.median(delays) if delays else None,
            "clusters_with_entry_reference": len(cluster_means),
            "mean_of_cluster_mean_delay_minutes": sum(cluster_means) / len(cluster_means) if cluster_means else None,
            "touch_open_through_count": sum(1 for x in items if x["gap_crossed"] is True),
            "ambiguous_count": sum(1 for x in items if x["ambiguity"] not in ("NONE", None)),
        })
    family_counts = defaultdict(int)
    asset_counts = defaultdict(int)
    source_event_ids = set()
    overlap_clusters = set()
    repeated_groups = set()
    for item in eligible:
        family_counts[item["family"]] += 1
        asset_counts[item["asset"]] += 1
        source_event_ids.add(item["source_event_id"])
        overlap_clusters.add(item["overlap_cluster_id"])
        repeated_groups.add(item["repeated_signal_group_id"])
    script_blob_id = subprocess.check_output(
        ["git", "rev-parse", "HEAD:research/phase3_entry_rule_opportunity_audit_v1.py"],
        text=True
    ).strip()
    metric_fields = (
        "side_adjusted_entry_vs_signal_close_bps",
        "side_adjusted_entry_vs_boundary_bps",
        "wait_favourable_bps", "wait_adverse_bps",
        "adverse_15m_bps", "adverse_60m_bps", "adverse_240m_bps",
    )
    metric_groups = defaultdict(list)
    for item in rows_out:
        metric_groups[(item["method"], item["family"], item["asset"], item["side"],
                        item["boundary_side"], item["status"])].append(item)
    price_path_summary = []
    for key, items in sorted(metric_groups.items()):
        metric_stats = {}
        for field in metric_fields:
            values = [item[field] for item in items if item[field] is not None]
            metric_stats[field] = {
                "n": len(values), "p50": percentile(values, 50),
                "p75": percentile(values, 75), "p90": percentile(values, 90),
            }
        price_path_summary.append({
            "method": key[0], "family": key[1], "asset": key[2],
            "side": key[3], "boundary_side": key[4], "status": key[5],
            "candidate_count": len(items),
            "clusters": len({item["overlap_cluster_id"] for item in items}),
            "metrics": metric_stats,
        })
    cluster_groups = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for item in rows_out:
        key = (item["method"], item["family"], item["asset"], item["side"],
               item["boundary_side"], item["status"])
        for field in ("adverse_15m_bps", "adverse_60m_bps", "adverse_240m_bps"):
            if item[field] is not None:
                cluster_groups[key][item["overlap_cluster_id"]][field].append(item[field])
    cluster_path_summary = []
    for key, clusters in sorted(cluster_groups.items()):
        metric_stats = {}
        for field in ("adverse_15m_bps", "adverse_60m_bps", "adverse_240m_bps"):
            cluster_medians = [
                statistics.median(values[field]) for values in clusters.values() if values.get(field)
            ]
            metric_stats[field] = {
                "clusters_n": len(cluster_medians),
                "cluster_median_p50": percentile(cluster_medians, 50),
                "cluster_median_p75": percentile(cluster_medians, 75),
                "cluster_median_p90": percentile(cluster_medians, 90),
            }
        cluster_path_summary.append({
            "method": key[0], "family": key[1], "asset": key[2],
            "side": key[3], "boundary_side": key[4], "status": key[5],
            "clusters_n": len(clusters), "metrics": metric_stats,
        })
    report = {
        "audit_id": "PHASE3_ENTRY_RULE_OPPORTUNITY_AUDIT_V1",
        "candidate_artifact_id": int(os.environ.get("CANDIDATE_ARTIFACT_ID", "15265023491")),
        "candidate_artifact_zip_sha256": os.environ.get(
            "CANDIDATE_ARTIFACT_ZIP_SHA256",
            "0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935"
        ),
        "script_git_blob_id": script_blob_id,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "DESCRIPTIVE_ONLY_NO_FILLS_NO_PNL",
        "ledger_path": str(ledger_path),
        "ledger_sha256": sha256_file(ledger_path),
        "ledger_rows": len(ledger),
        "disposition_counts": dict(sorted(disposition_counts.items())),
        "eligible_candidates": len(eligible),
        "eligible_by_family": dict(sorted(family_counts.items())),
        "eligible_by_asset": dict(sorted(asset_counts.items())),
        "unique_source_event_ids": len(source_event_ids),
        "overlap_cluster_count": len(overlap_clusters),
        "repeated_signal_group_count": len(repeated_groups),
        "candidate_method_rows": len(rows_out),
        "methods": list(methods),
        "assets": source_manifest,
        "summary": summary,
        "price_path_summary": price_path_summary,
        "cluster_path_summary": cluster_path_summary,
        "limitations": [
            "OHLC limit touches are opportunities, not verified fills; touch time is only a minute-bar lower-bound proxy.",
            "For limit opportunities, adverse windows start after the touch candle and are not post-fill outcomes.",
            "No queue, depth, partial-fill, spread, market-impact or exchange order validation.",
            "No stops, targets, position sizing, fees/funding, trade PnL or profitability.",
            "Overlapping events are dependent; cluster summaries are descriptive, not inferential.",
        ],
    }
    report_path = out_dir / "phase3_entry_opportunity_summary_v1.json"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"], "eligible_candidates": len(eligible),
        "candidate_method_rows": len(rows_out), "ledger_sha256": report["ledger_sha256"],
        "report": str(report_path), "candidate_csv": str(output_csv),
    }, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--data-dir", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()
    run(args.ledger, args.data_dir, args.out_dir)


if __name__ == "__main__":
    main()
