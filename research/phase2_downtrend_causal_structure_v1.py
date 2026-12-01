#!/usr/bin/env python3
"""Causal Phase 2 bearish price-structure labels and descriptive forward paths V1."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
REQUIRED = ("ts", "open", "high", "low", "close", "vol")
MINUTE_MS = 60_000
HORIZONS_HOURS = (4, 12, 24, 72, 168)
FAVOURABLE_PCT = (1, 2, 5, 7, 10)
ADVERSE_PCT = (1, 2, 5, 10)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_and_validate_source(path: Path, expected: dict) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(path)
    if sha256_file(path) != expected["sha256"]:
        raise ValueError(f"{path.name}: source SHA-256 differs from frozen Phase 2 preflight")
    df = pd.read_csv(path, usecols=list(REQUIRED))
    if len(df) != int(expected["rows"]):
        raise ValueError(f"{path.name}: row count differs from frozen preflight")
    ts = pd.to_numeric(df["ts"], errors="coerce")
    if ts.isna().any() or (ts % 1 != 0).any():
        raise ValueError(f"{path.name}: invalid timestamp")
    ts = ts.astype("int64").to_numpy()
    if len(ts) == 0 or np.any(np.diff(ts) != MINUTE_MS):
        raise ValueError(f"{path.name}: timestamps are not a continuous 1M sequence")
    if np.any(ts % MINUTE_MS):
        raise ValueError(f"{path.name}: timestamps are not minute aligned")
    for col in REQUIRED[1:]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    values = df[list(REQUIRED[1:])].to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError(f"{path.name}: non-finite OHLCV")
    if (df[["open", "high", "low", "close"]] <= 0).any().any() or (df["vol"] < 0).any():
        raise ValueError(f"{path.name}: invalid price or volume")
    if (df["high"] < df[["open", "low", "close"]].max(axis=1)).any():
        raise ValueError(f"{path.name}: inconsistent high")
    if (df["low"] > df[["open", "high", "close"]].min(axis=1)).any():
        raise ValueError(f"{path.name}: inconsistent low")
    return df


def aggregate_complete_bars(df: pd.DataFrame, minutes: int) -> pd.DataFrame:
    """Epoch-anchored, left-closed bars; discard every incomplete interval."""
    if minutes not in (240, 1440):
        raise ValueError("Only 4H (240m) and 1D (1440m) aggregation is supported")
    work = df[["ts", "open", "high", "low", "close", "vol"]].copy()
    work["dt"] = pd.to_datetime(work["ts"], unit="ms", utc=True)
    freq = "4h" if minutes == 240 else "1D"
    grouped = work.set_index("dt").resample(
        freq, origin="epoch", label="left", closed="left"
    ).agg(
        ts=("ts", "first"),
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        vol=("vol", "sum"),
        source_count=("ts", "count"),
    )
    out = grouped.loc[grouped["source_count"] == minutes].copy()
    out["ts"] = out["ts"].astype("int64")
    out = out.reset_index(drop=True)
    if not (np.diff(out["ts"].to_numpy(dtype="int64")) == minutes * MINUTE_MS).all():
        raise ValueError(f"Complete {freq} bars are not contiguous")
    return out


def build_structure_labels(high, low, ts, interval_ms: int) -> pd.DataFrame:
    """Label each bar using only pivots confirmed by that bar's close.

    A pivot at i is confirmed at the close of i+2. Strict ties are not pivots.
    """
    high = np.asarray(high, dtype=float)
    low = np.asarray(low, dtype=float)
    ts = np.asarray(ts, dtype=np.int64)
    if not (len(high) == len(low) == len(ts)):
        raise ValueError("high, low and ts lengths differ")
    rows = []
    high_pivots: list[int] = []
    low_pivots: list[int] = []
    for j in range(len(ts)):
        if j >= 4:
            i = j - 2
            if high[i] > np.max(high[i - 2:i]) and high[i] > np.max(high[i + 1:i + 3]):
                high_pivots.append(i)
            if low[i] < np.min(low[i - 2:i]) and low[i] < np.min(low[i + 1:i + 3]):
                low_pivots.append(i)

        enough = len(high_pivots) >= 2 and len(low_pivots) >= 2
        if not enough:
            state = "INSUFFICIENT_STRUCTURE"
        else:
            hh = high[high_pivots[-1]] < high[high_pivots[-2]]
            hl = low[low_pivots[-1]] < low[low_pivots[-2]]
            state = "BEARISH_STRUCTURE" if hh and hl else "NOT_BEARISH_STRUCTURE"

        def pivot_fields(indices):
            if len(indices) < 2:
                return (None, None, None, None)
            older, newer = indices[-2], indices[-1]
            return (
                int(ts[older]), int(ts[newer]),
                int(ts[older + 2] + interval_ms), int(ts[newer + 2] + interval_ms),
            )

        hp = pivot_fields(high_pivots)
        lp = pivot_fields(low_pivots)
        rows.append({
            "bar_ts_ms": int(ts[j]),
            "available_ts_ms": int(ts[j] + interval_ms),
            "state": state,
            "high_pivot_1_ts_ms": hp[0],
            "high_pivot_2_ts_ms": hp[1],
            "high_pivot_1_confirmed_ts_ms": hp[2],
            "high_pivot_2_confirmed_ts_ms": hp[3],
            "low_pivot_1_ts_ms": lp[0],
            "low_pivot_2_ts_ms": lp[1],
            "low_pivot_1_confirmed_ts_ms": lp[2],
            "low_pivot_2_confirmed_ts_ms": lp[3],
        })
    return pd.DataFrame(rows)


def first_passage(high, low, ts, reference_price: float, reference_ts: int,
                  stop_index: int) -> dict:
    """Return independent first-touch times; no intrabar ordering is inferred."""
    result = {}
    h = np.asarray(high, dtype=float)
    l = np.asarray(low, dtype=float)
    t = np.asarray(ts, dtype=np.int64)
    for pct in FAVOURABLE_PCT:
        hits = np.flatnonzero(l[:stop_index] <= reference_price * (1 - pct / 100.0))
        result[f"first_down_{pct}pct_minutes"] = (
            int((t[hits[0]] - reference_ts) // MINUTE_MS) if len(hits) else None
        )
    for pct in ADVERSE_PCT:
        hits = np.flatnonzero(h[:stop_index] >= reference_price * (1 + pct / 100.0))
        result[f"first_up_{pct}pct_minutes"] = (
            int((t[hits[0]] - reference_ts) // MINUTE_MS) if len(hits) else None
        )
    return result


def measure_horizon(asset: str, episode_id: str, reference_index: int,
                    minute: pd.DataFrame, hours: int) -> dict:
    ts = minute["ts"].to_numpy(dtype=np.int64)
    op = minute["open"].to_numpy(dtype=float)
    hi = minute["high"].to_numpy(dtype=float)
    lo = minute["low"].to_numpy(dtype=float)
    cl = minute["close"].to_numpy(dtype=float)
    ref_ts = int(ts[reference_index])
    ref_price = float(op[reference_index])
    target_ts = ref_ts + hours * 60 * MINUTE_MS
    stop = int(np.searchsorted(ts, target_ts, side="left"))
    complete = bool(target_ts <= int(ts[-1]) + MINUTE_MS and stop > reference_index)
    observed_stop = min(max(stop, reference_index + 1), len(ts))
    path_hi = hi[reference_index:observed_stop]
    path_lo = lo[reference_index:observed_stop]
    path_ts = ts[reference_index:observed_stop]
    row = {
        "asset": asset, "episode_id": episode_id, "horizon_hours": hours,
        "reference_ts_ms": ref_ts, "reference_open": ref_price,
        "horizon_complete": complete,
        "observed_minutes": int(len(path_ts)),
        "close_return_pct": None, "mfe_pct": None, "mae_pct": None,
        "minutes_to_mfe": None, "minutes_to_mae": None,
    }
    if len(path_ts):
        imax = int(np.argmax(path_hi))
        imin = int(np.argmin(path_lo))
        row["mfe_pct"] = float((1 - path_lo[imin] / ref_price) * 100)
        row["mae_pct"] = float((path_hi[imax] / ref_price - 1) * 100)
        row["minutes_to_mfe"] = int((path_ts[imin] - ref_ts) // MINUTE_MS)
        row["minutes_to_mae"] = int((path_ts[imax] - ref_ts) // MINUTE_MS)
    if complete:
        row["close_return_pct"] = float((1 - cl[stop - 1] / ref_price) * 100)
    if hours == 168:
        row.update(first_passage(
            hi[reference_index:observed_stop],
            lo[reference_index:observed_stop],
            ts[reference_index:observed_stop],
            ref_price, ref_ts, observed_stop - reference_index
        ))
    return row


def daily_context(daily_labels: pd.DataFrame, available_ts: int) -> dict:
    times = daily_labels["available_ts_ms"].to_numpy(dtype=np.int64)
    pos = int(np.searchsorted(times, available_ts, side="right") - 1)
    if pos < 0:
        return {"daily_context": "INSUFFICIENT_STRUCTURE", "daily_context_available_ts_ms": None}
    return {
        "daily_context": str(daily_labels.iloc[pos]["state"]),
        "daily_context_available_ts_ms": int(times[pos]),
    }


def process_asset(asset: str, minute: pd.DataFrame) -> tuple[list[dict], list[dict], dict]:
    bars4h = aggregate_complete_bars(minute, 240)
    bars1d = aggregate_complete_bars(minute, 1440)
    labels4h = build_structure_labels(
        bars4h["high"], bars4h["low"], bars4h["ts"], 240 * MINUTE_MS
    )
    labels1d = build_structure_labels(
        bars1d["high"], bars1d["low"], bars1d["ts"], 1440 * MINUTE_MS
    )

    states = labels4h["state"].tolist()
    starts = [i for i, state in enumerate(states)
              if state == "BEARISH_STRUCTURE" and (i == 0 or states[i - 1] != "BEARISH_STRUCTURE")]
    ts1m = minute["ts"].to_numpy(dtype=np.int64)
    episodes, paths = [], []
    for number, i in enumerate(starts, 1):
        start_available = int(labels4h.iloc[i]["available_ts_ms"])
        later_nonbearish = next((k for k in range(i + 1, len(states))
                              if states[k] != "BEARISH_STRUCTURE"), None)
        end_available = int(labels4h.iloc[later_nonbearish]["available_ts_ms"]) if later_nonbearish is not None else None
        end_i = later_nonbearish if later_nonbearish is not None else len(states)
        episode_id = f"{asset}-DN-{number:04d}"
        reference_index = int(np.searchsorted(ts1m, start_available, side="left"))
        start_dt = pd.to_datetime(start_available, unit="ms", utc=True)
        row = {
            "asset": asset, "episode_id": episode_id,
            "start_utc_date": start_dt.strftime("%Y-%m-%d"),
            "start_utc_month": start_dt.strftime("%Y-%m"),
            "start_utc_quarter": f"{start_dt.year}-Q{((start_dt.month - 1) // 3) + 1}",
            "start_utc_week": start_dt.strftime("%G-W%V"),
            "start_4h_bar_ts_ms": int(labels4h.iloc[i]["bar_ts_ms"]),
            "start_available_ts_ms": start_available,
            "end_available_ts_ms": end_available,
            "episode_end_censored": later_nonbearish is None,
            "duration_4h_bars": int(end_i - i),
            "reference_1m_ts_ms": int(ts1m[reference_index]) if reference_index < len(ts1m) else None,
            "reference_open": float(minute.iloc[reference_index]["open"]) if reference_index < len(ts1m) else None,
            "reference_missing": reference_index >= len(ts1m),
        }
        for col in (
            "high_pivot_1_ts_ms", "high_pivot_2_ts_ms",
            "high_pivot_1_confirmed_ts_ms", "high_pivot_2_confirmed_ts_ms",
            "low_pivot_1_ts_ms", "low_pivot_2_ts_ms",
            "low_pivot_1_confirmed_ts_ms", "low_pivot_2_confirmed_ts_ms",
        ):
            row[col] = labels4h.iloc[i][col]
        row.update(daily_context(labels1d, start_available))
        episodes.append(row)
        if reference_index < len(ts1m):
            for hours in HORIZONS_HOURS:
                path_row = measure_horizon(asset, episode_id, reference_index, minute, hours)
                path_row["daily_context"] = row["daily_context"]
                paths.append(path_row)
    metadata = {
        "asset": asset, "one_minute_rows": int(len(minute)),
        "complete_4h_bars": int(len(bars4h)), "complete_1d_bars": int(len(bars1d)),
        "4h_bearish_bars": int(sum(x == "BEARISH_STRUCTURE" for x in states)),
        "4h_insufficient_structure_bars": int(sum(x == "INSUFFICIENT_STRUCTURE" for x in states)),
        "4h_insufficient_structure_episodes": count_state_runs(states, "INSUFFICIENT_STRUCTURE"),
        "bearish_episodes": int(len(episodes)),
        "daily_bearish_bars": int((labels1d["state"] == "BEARISH_STRUCTURE").sum()),
        "daily_insufficient_structure_bars": int((labels1d["state"] == "INSUFFICIENT_STRUCTURE").sum()),
        "daily_insufficient_structure_episodes": count_state_runs(labels1d["state"].tolist(), "INSUFFICIENT_STRUCTURE"),
        "data_end_available_ts_ms": int(labels4h.iloc[-1]["available_ts_ms"]),
    }
    return episodes, paths, metadata


def count_state_runs(states, target: str) -> int:
    """Count contiguous episodes of a state without bridging other labels."""
    return int(sum(
        state == target and (i == 0 or states[i - 1] != target)
        for i, state in enumerate(states)
    ))


def summarize(paths: pd.DataFrame, by_daily_context: bool = False) -> pd.DataFrame:
    rows = []
    if paths.empty:
        return pd.DataFrame()
    numeric = ("close_return_pct", "mfe_pct", "mae_pct", "minutes_to_mfe", "minutes_to_mae")
    group_columns = ["asset", "horizon_hours"] + (["daily_context"] if by_daily_context else [])
    for key, group in paths.groupby(group_columns, sort=True):
        if by_daily_context:
            asset, hours, context = key
        else:
            asset, hours = key
            context = None
        complete_mask = group["horizon_complete"].astype(bool)
        complete_group = group.loc[complete_mask]
        partial_group = group.loc[~complete_mask]
        row = {
            "asset": asset, "horizon_hours": int(hours),
            "episodes": int(group["episode_id"].nunique()),
            "complete_horizons": int(complete_mask.sum()),
            "incomplete_horizons": int((~complete_mask).sum()),
        }
        if by_daily_context:
            row["daily_context"] = context
        for col in numeric:
            complete_values = pd.to_numeric(complete_group[col], errors="coerce").dropna()
            partial_values = pd.to_numeric(partial_group[col], errors="coerce").dropna()
            row[f"{col}_median"] = float(complete_values.median()) if len(complete_values) else None
            row[f"{col}_p75"] = float(complete_values.quantile(0.75)) if len(complete_values) else None
            row[f"{col}_partial_observed_median"] = float(partial_values.median()) if len(partial_values) else None
        if int(hours) == 168:
            for col in [c for c in group.columns if c.startswith("first_up_") or c.startswith("first_down_")]:
                complete_values = pd.to_numeric(complete_group[col], errors="coerce")
                partial_values = pd.to_numeric(partial_group[col], errors="coerce")
                denominator = int(len(complete_group))
                row[f"{col}_complete_hit_count"] = int(complete_values.notna().sum())
                row[f"{col}_complete_denominator"] = denominator
                row[f"{col}_hit_rate_pct_of_complete_horizons"] = (
                    float(complete_values.notna().mean() * 100) if denominator else None
                )
                row[f"{col}_partial_observed_hit_count"] = int(partial_values.notna().sum())
        rows.append(row)
    return pd.DataFrame(rows)


def build_calendar_coverage(episodes: pd.DataFrame) -> pd.DataFrame:
    """Count episode starts by asset and UTC month, quarter and ISO week."""
    rows = []
    if episodes.empty:
        return pd.DataFrame()
    for period_type, column in (
        ("month", "start_utc_month"),
        ("quarter", "start_utc_quarter"),
        ("iso_week", "start_utc_week"),
    ):
        totals = episodes.groupby(column).agg(
            period_episodes=("episode_id", "count"),
            assets_with_episodes=("asset", "nunique"),
        )
        for (asset, period), group in episodes.groupby(["asset", column], sort=True):
            total = totals.loc[period]
            rows.append({
                "period_type": period_type,
                "period": period,
                "asset": asset,
                "asset_episode_starts": int(len(group)),
                "all_asset_episode_starts_in_period": int(total["period_episodes"]),
                "assets_with_episode_starts_in_period": int(total["assets_with_episodes"]),
            })
    return pd.DataFrame(rows)



def summarize_daily_context(episodes: pd.DataFrame) -> pd.DataFrame:
    """Report aligned, non-aligned and insufficient 1D context per asset."""
    if episodes.empty:
        return pd.DataFrame()
    totals = episodes.groupby("asset")["episode_id"].nunique().to_dict()
    rows = []
    for (asset, context), group in episodes.groupby(["asset", "daily_context"], sort=True):
        denominator = int(totals[asset])
        count = int(group["episode_id"].nunique())
        rows.append({
            "asset": asset,
            "daily_context": context,
            "episode_count": count,
            "asset_episode_denominator": denominator,
            "pct_of_asset_episodes": float(count / denominator * 100) if denominator else None,
        })
    return pd.DataFrame(rows)



def overlap_diagnostics(episodes: pd.DataFrame, data_end_by_asset: dict) -> dict:
    """Count cross-asset episode interval overlaps and simultaneous calendar weeks."""
    intervals = []
    for row in episodes.to_dict("records"):
        start = int(row["start_available_ts_ms"])
        end_value = row.get("end_available_ts_ms")
        end = int(end_value) if pd.notna(end_value) else int(data_end_by_asset[row["asset"]])
        if end > start:
            intervals.append({
                "asset": row["asset"], "episode_id": row["episode_id"],
                "start": start, "end": end,
            })

    events = []
    for item in intervals:
        events.append((item["start"], 1))
        events.append((item["end"], -1))
    # Half-open intervals: process episode endings before starts at the same timestamp.
    events.sort(key=lambda item: (item[0], item[1]))
    concurrent = peak = 0
    for _, delta in events:
        concurrent += delta
        peak = max(peak, concurrent)

    overlapping_pairs = 0
    for i, left in enumerate(intervals):
        for right in intervals[i + 1:]:
            if left["asset"] == right["asset"]:
                continue
            if max(left["start"], right["start"]) < min(left["end"], right["end"]):
                overlapping_pairs += 1

    if episodes.empty:
        multi_asset_weeks = 0
        weeks_with_episodes = 0
    else:
        weekly_assets = episodes.groupby("start_utc_week")["asset"].nunique()
        multi_asset_weeks = int((weekly_assets >= 2).sum())
        weeks_with_episodes = int(len(weekly_assets))
    return {
        "episode_intervals_compared": int(len(intervals)),
        "cross_asset_overlapping_episode_pairs": int(overlapping_pairs),
        "peak_concurrent_bearish_episodes_across_assets": int(peak),
        "utc_iso_weeks_with_episode_starts": weeks_with_episodes,
        "utc_iso_weeks_with_multiple_assets_starting_episodes": multi_asset_weeks,
        "overlap_definition": "Half-open [episode_start_available, first_nonbearish_close); censored episodes end at final complete 4H close. Pairs counted only across different assets.",
        "dependence_warning": "Overlapping episodes and common-calendar weeks are dependent observations, not independent trades.",
    }

def run(data_dir: Path, output: Path, preflight_metadata: Path) -> dict:
    frozen = json.loads(preflight_metadata.read_text(encoding="utf-8"))
    expected_by_asset = {x["asset"]: x for x in frozen["source_files"]}
    all_episodes, all_paths, asset_metadata = [], [], []
    for asset in ASSETS:
        if asset not in expected_by_asset:
            raise ValueError(f"Missing frozen preflight metadata for {asset}")
        minute = load_and_validate_source(
            data_dir / f"{asset}_USDT_USDT_1m.csv", expected_by_asset[asset]
        )
        episodes, paths, meta = process_asset(asset, minute)
        meta["source_sha256"] = expected_by_asset[asset]["sha256"]
        meta["source_first_ts_ms"] = int(minute["ts"].iloc[0])
        meta["source_last_ts_ms"] = int(minute["ts"].iloc[-1])
        asset_metadata.append(meta)
        all_episodes.extend(episodes)
        all_paths.extend(paths)

    output.mkdir(parents=True, exist_ok=True)
    episodes_df = pd.DataFrame(all_episodes)
    paths_df = pd.DataFrame(all_paths)
    # Per-asset rows are primary. Pooled rows are explicitly secondary and dependent.
    summary_primary = summarize(paths_df)
    summary_pooled = summarize(paths_df.assign(asset="ALL_ASSETS_POOLED"))
    summary_df = pd.concat([summary_primary, summary_pooled], ignore_index=True)
    daily_context_primary = summarize(paths_df, by_daily_context=True)
    daily_context_pooled = summarize(
        paths_df.assign(asset="ALL_ASSETS_POOLED"), by_daily_context=True
    )
    daily_context_forward_df = pd.concat(
        [daily_context_primary, daily_context_pooled], ignore_index=True
    )
    calendar_df = build_calendar_coverage(episodes_df)
    daily_context_df = summarize_daily_context(episodes_df)
    data_end_by_asset = {x["asset"]: x["data_end_available_ts_ms"] for x in asset_metadata}
    overlap_meta = overlap_diagnostics(episodes_df, data_end_by_asset)
    episodes_df.to_csv(output / "phase2_downtrend_episode_ledger_v1.csv", index=False)
    paths_df.to_csv(output / "phase2_downtrend_forward_paths_v1.csv", index=False)
    summary_df.to_csv(output / "phase2_downtrend_forward_summary_v1.csv", index=False)
    daily_context_forward_df.to_csv(output / "phase2_downtrend_daily_context_forward_summary_v1.csv", index=False)
    calendar_df.to_csv(output / "phase2_downtrend_calendar_coverage_v1.csv", index=False)
    daily_context_df.to_csv(output / "phase2_downtrend_daily_context_summary_v1.csv", index=False)
    (output / "phase2_downtrend_overlap_diagnostics_v1.json").write_text(
        json.dumps(overlap_meta, indent=2) + "\n", encoding="utf-8"
    )
    metadata = {
        "study": "Phase 2 causal downtrend price-structure descriptive study V1",
        "protocol": "docs/research_checkpoints/2026-12-01_phase2_downtrend_causal_price_structure_protocol_v1.md",
        "protocol_commit_sha": "ef37500b51005c26b388b7d49dc2308ce80ba525",
        "code_commit_sha": os.environ.get("GITHUB_SHA"),
        "preflight_metadata_sha256": sha256_file(preflight_metadata),
        "workflow_run_id": os.environ.get("GITHUB_RUN_ID"),
        "workflow_run_url": (
            f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/"
            f"{os.environ.get('GITHUB_REPOSITORY', '')}/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}"
            if os.environ.get("GITHUB_RUN_ID") else None
        ),
        "assets": list(ASSETS),
        "primary_label": "4H confirmed lower-high AND lower-low; two completed bars on each side of pivot",
        "daily_context": "same confirmed-pivot rule on complete 1D bars; descriptive only",
        "outcome_horizons_hours": list(HORIZONS_HOURS),
        "favourable_downward_first_passage_pct": list(FAVOURABLE_PCT),
        "adverse_upward_first_passage_pct": list(ADVERSE_PCT),
        "directional_sign_convention": "positive close_return_pct and mfe_pct represent favourable downward movement; positive mae_pct represents adverse upward movement",
        "pooled_summary_scope": "ALL_ASSETS_POOLED rows are secondary descriptive aggregates; episodes overlap and are not independent observations",
        "fees_funding_execution_and_strategy_tests": "not included or authorized",
        "asset_results": asset_metadata,
        "episode_count": int(len(episodes_df)),
        "path_row_count": int(len(paths_df)),
        "summary_row_count": int(len(summary_df)),
        "daily_context_forward_summary_row_count": int(len(daily_context_forward_df)),
        "calendar_coverage_row_count": int(len(calendar_df)),
        "daily_context_summary_row_count": int(len(daily_context_df)),
        "overlap_diagnostics": overlap_meta,
    }
    (output / "run_metadata_v1.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--preflight-metadata", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = run(Path(args.data_dir), Path(args.output), Path(args.preflight_metadata))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
