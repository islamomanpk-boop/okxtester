#!/usr/bin/env python3
"""Independent Phase 2 bearish detector reconstruction.

Uses only Python's standard library. It deliberately avoids the production
pandas resampling and pivot-label implementation: epoch buckets are built
with integer timestamp grouping, and pivots are checked by explicit loops.
"""
import argparse
import csv
import hashlib
import json
from bisect import bisect_left, bisect_right
from datetime import datetime, timezone
from pathlib import Path

ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
MINUTE = 60_000
H4 = 240 * MINUTE
DAY = 1440 * MINUTE
COMPARE = (
    "asset", "episode_id", "start_utc_date", "start_utc_month",
    "start_utc_quarter", "start_utc_week", "start_4h_bar_ts_ms",
    "start_available_ts_ms", "end_available_ts_ms", "episode_end_censored",
    "duration_4h_bars", "reference_1m_ts_ms", "reference_open",
    "reference_missing", "high_pivot_1_ts_ms", "high_pivot_2_ts_ms",
    "high_pivot_1_confirmed_ts_ms", "high_pivot_2_confirmed_ts_ms",
    "low_pivot_1_ts_ms", "low_pivot_2_ts_ms",
    "low_pivot_1_confirmed_ts_ms", "low_pivot_2_confirmed_ts_ms",
    "daily_context", "daily_context_available_ts_ms",
)

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def load_minutes(path, expected):
    if sha256(path) != expected["sha256"]:
        raise RuntimeError(f"{path.name}: SHA-256 mismatch")
    rows = []
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            rows.append({
                "ts": int(r["ts"]), "open": float(r["open"]),
                "high": float(r["high"]), "low": float(r["low"]),
                "close": float(r["close"]), "vol": float(r["vol"]),
            })
    if len(rows) != int(expected["rows"]):
        raise RuntimeError(f"{path.name}: row-count mismatch")
    if any(rows[i]["ts"] - rows[i-1]["ts"] != MINUTE for i in range(1, len(rows))):
        raise RuntimeError(f"{path.name}: unexpected 1m gap")
    return rows

def independent_bars(minutes, width):
    # Group by integer UTC epoch bucket; keep only buckets with every minute.
    buckets = {}
    for r in minutes:
        key = (r["ts"] // width) * width
        b = buckets.setdefault(key, [0, None, float("-inf"), float("inf"), None, 0.0])
        b[0] += 1
        if b[1] is None:
            b[1] = r["open"]
        if r["high"] > b[2]:
            b[2] = r["high"]
        if r["low"] < b[3]:
            b[3] = r["low"]
        b[4] = r["close"]
        b[5] += r["vol"]
    out = []
    needed = width // MINUTE
    for start in sorted(buckets):
        count, op, hi, lo, cl, vol = buckets[start]
        if count == needed:
            out.append({"ts": start, "open": op, "high": hi, "low": lo, "close": cl, "vol": vol})
    return out

def independent_labels(bars, width):
    # Explicitly inspect each five-bar window; no production detector imports.
    highs = [b["high"] for b in bars]
    lows = [b["low"] for b in bars]
    ts = [b["ts"] for b in bars]
    hp, lp, labels = [], [], []
    for close_i in range(len(bars)):
        pivot_i = close_i - 2
        if pivot_i >= 2:
            is_high = all(highs[pivot_i] > highs[k]
                          for k in (pivot_i-2, pivot_i-1, pivot_i+1, pivot_i+2))
            is_low = all(lows[pivot_i] < lows[k]
                         for k in (pivot_i-2, pivot_i-1, pivot_i+1, pivot_i+2))
            if is_high:
                hp.append(pivot_i)
            if is_low:
                lp.append(pivot_i)
        if len(hp) < 2 or len(lp) < 2:
            state = "INSUFFICIENT_STRUCTURE"
        elif highs[hp[-1]] < highs[hp[-2]] and lows[lp[-1]] < lows[lp[-2]]:
            state = "BEARISH_STRUCTURE"
        else:
            state = "NOT_BEARISH_STRUCTURE"
        def pair(indices):
            if len(indices) < 2:
                return (None, None, None, None)
            a, b = indices[-2], indices[-1]
            return (ts[a], ts[b], ts[a+2] + width, ts[b+2] + width)
        labels.append({
            "bar_ts_ms": ts[close_i], "available_ts_ms": ts[close_i] + width,
            "state": state, "high": pair(hp), "low": pair(lp),
        })
    return labels

def utc_fields(ts):
    d = datetime.fromtimestamp(ts / 1000, tz=timezone.utc)
    iso_year, iso_week, _ = d.isocalendar()
    return (d.strftime("%Y-%m-%d"), d.strftime("%Y-%m"),
            f"{d.year}-Q{((d.month-1)//3)+1}", f"{iso_year}-W{iso_week:02d}")

def reconstruct(asset, minutes):
    b4 = independent_bars(minutes, H4)
    b1d = independent_bars(minutes, DAY)
    l4 = independent_labels(b4, H4)
    ld = independent_labels(b1d, DAY)
    starts = [i for i, x in enumerate(l4)
              if x["state"] == "BEARISH_STRUCTURE"
              and (i == 0 or l4[i-1]["state"] != "BEARISH_STRUCTURE")]
    minute_ts = [r["ts"] for r in minutes]
    episodes = []
    for n, i in enumerate(starts, 1):
        available = l4[i]["available_ts_ms"]
        next_nonbearish = next((k for k in range(i+1, len(l4))
                             if l4[k]["state"] != "BEARISH_STRUCTURE"), None)
        end_available = l4[next_nonbearish]["available_ts_ms"] if next_nonbearish is not None else None
        end_i = next_nonbearish if next_nonbearish is not None else len(l4)
        mi = bisect_left(minute_ts, available)
        d = utc_fields(available)
        di = bisect_right([x["available_ts_ms"] for x in ld], available) - 1
        if di < 0:
            daily_state, daily_available = "INSUFFICIENT_STRUCTURE", None
        else:
            daily_state, daily_available = ld[di]["state"], ld[di]["available_ts_ms"]
        h, low = l4[i]["high"], l4[i]["low"]
        row = {
            "asset": asset, "episode_id": f"{asset}-DN-{n:04d}",
            "start_utc_date": d[0], "start_utc_month": d[1],
            "start_utc_quarter": d[2], "start_utc_week": d[3],
            "start_4h_bar_ts_ms": l4[i]["bar_ts_ms"],
            "start_available_ts_ms": available, "end_available_ts_ms": end_available,
            "episode_end_censored": next_nonbearish is None,
            "duration_4h_bars": end_i-i,
            "reference_1m_ts_ms": minute_ts[mi] if mi < len(minute_ts) else None,
            "reference_open": minutes[mi]["open"] if mi < len(minutes) else None,
            "reference_missing": mi >= len(minutes),
            "high_pivot_1_ts_ms": h[0], "high_pivot_2_ts_ms": h[1],
            "high_pivot_1_confirmed_ts_ms": h[2], "high_pivot_2_confirmed_ts_ms": h[3],
            "low_pivot_1_ts_ms": low[0], "low_pivot_2_ts_ms": low[1],
            "low_pivot_1_confirmed_ts_ms": low[2], "low_pivot_2_confirmed_ts_ms": low[3],
            "daily_context": daily_state, "daily_context_available_ts_ms": daily_available,
        }
        episodes.append(row)
    return episodes, {"complete_4h_bars": len(b4), "complete_1d_bars": len(b1d),
                      "bearish_episodes": len(episodes)}

def norm(value, field):
    if value is None or value in ("", "None", "null"):
        return None
    if field in ("episode_end_censored", "reference_missing"):
        return str(value).lower() == "true"
    if field == "reference_open":
        return round(float(value), 10)
    if field.endswith("_ts_ms") or field == "duration_4h_bars":
        return int(float(value))
    return value

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", required=True)
    p.add_argument("--preflight", required=True)
    p.add_argument("--ledger", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    meta = json.loads(Path(a.preflight).read_text())
    expected = {x["asset"]: x for x in meta["source_files"]}
    with Path(a.ledger).open(newline="") as f:
        original = list(csv.DictReader(f))
    original_by_key = {(r["asset"], r["episode_id"]): r for r in original}
    rebuilt, asset_stats = [], {}
    for asset in ASSETS:
        minutes = load_minutes(Path(a.data_dir) / f"{asset}_USDT_USDT_1m.csv", expected[asset])
        rows, stats = reconstruct(asset, minutes)
        rebuilt.extend(rows)
        asset_stats[asset] = {"source_rows": len(minutes), **stats}
    rebuilt_by_key = {(r["asset"], r["episode_id"]): r for r in rebuilt}
    mismatches = []
    missing = sorted(set(original_by_key) - set(rebuilt_by_key))
    extra = sorted(set(rebuilt_by_key) - set(original_by_key))
    for key in sorted(set(original_by_key) & set(rebuilt_by_key)):
        left, right = original_by_key[key], rebuilt_by_key[key]
        for field in COMPARE:
            x, y = norm(left.get(field), field), norm(right.get(field), field)
            if x != y:
                mismatches.append({"key": key, "field": field, "archived": x, "independent": y})
    result = {
        "audit": "PHASE2_DOWNTREND_INDEPENDENT_DETECTOR_RECONSTRUCTION_V1",
        "method": "Python standard-library implementation; integer epoch bucket aggregation and explicit five-candle pivot comparisons; no import from production detector",
        "archived_episode_count": len(original), "independent_episode_count": len(rebuilt),
        "missing_from_independent": missing, "unexpected_in_independent": extra,
        "field_mismatch_count": len(mismatches), "field_mismatches": mismatches[:100],
        "asset_stats": asset_stats,
        "compared_fields": list(COMPARE),
        "status": "PASS_EXACT_EPISODE_LEDGER_MATCH" if not missing and not extra and not mismatches else "FAIL_RECONSTRUCTION_MISMATCH",
    }
    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["status"] != "PASS_EXACT_EPISODE_LEDGER_MATCH":
        raise SystemExit(1)

if __name__ == "__main__":
    main()
