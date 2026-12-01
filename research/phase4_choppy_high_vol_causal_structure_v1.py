#!/usr/bin/env python3
"""Causal Phase 4 choppy/high-volatility descriptive study V1."""
from __future__ import annotations
import argparse, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

from research.phase2_downtrend_causal_structure_v1 import (
    ASSETS, MINUTE_MS, sha256_file, load_and_validate_source,
    aggregate_complete_bars, daily_context, count_state_runs,
    build_calendar_coverage, overlap_diagnostics, summarize_daily_context,
)

HOURS = (4, 12, 24, 72, 168)
UP = (1, 2, 5, 7, 10)
DOWN = (1, 2, 5, 10)
BAR_MS = 240 * MINUTE_MS
RV_WINDOW = 24
RV_HISTORY = 540
ER_WINDOW = 24
ER_LIMIT = 0.25

def structure_labels(high, low, ts, interval_ms):
    high, low, ts = np.asarray(high, float), np.asarray(low, float), np.asarray(ts, np.int64)
    if not (len(high) == len(low) == len(ts)):
        raise ValueError("high, low and ts lengths differ")
    hp, lp, rows = [], [], []
    for j in range(len(ts)):
        if j >= 4:
            i = j - 2
            if high[i] > np.max(high[i-2:i]) and high[i] > np.max(high[i+1:i+3]):
                hp.append(i)
            if low[i] < np.min(low[i-2:i]) and low[i] < np.min(low[i+1:i+3]):
                lp.append(i)
        if len(hp) < 2 or len(lp) < 2:
            state = "INSUFFICIENT_STRUCTURE"
        else:
            hh = high[hp[-1]] > high[hp[-2]]
            hl = low[lp[-1]] > low[lp[-2]]
            lh = high[hp[-1]] < high[hp[-2]]
            ll = low[lp[-1]] < low[lp[-2]]
            if hh and hl: state = "BULLISH_STRUCTURE"
            elif lh and ll: state = "BEARISH_STRUCTURE"
            else: state = "NEUTRAL_STRUCTURE"
        def fields(ix):
            if len(ix) == 0: return (None, None, None, None)
            if len(ix) == 1:
                b = ix[-1]
                return (None, int(ts[b]), None, int(ts[b+2]+interval_ms))
            a, b = ix[-2], ix[-1]
            return (int(ts[a]), int(ts[b]), int(ts[a+2]+interval_ms), int(ts[b+2]+interval_ms))
        a, b = fields(hp), fields(lp)
        rows.append({
            "bar_ts_ms": int(ts[j]), "available_ts_ms": int(ts[j]+interval_ms),
            "structure_state": state,
            "high_pivot_1_ts_ms": a[0], "high_pivot_2_ts_ms": a[1],
            "high_pivot_1_confirmed_ts_ms": a[2], "high_pivot_2_confirmed_ts_ms": a[3],
            "low_pivot_1_ts_ms": b[0], "low_pivot_2_ts_ms": b[1],
            "low_pivot_1_confirmed_ts_ms": b[2], "low_pivot_2_confirmed_ts_ms": b[3],
        })
    return pd.DataFrame(rows)

def regime_metrics(close):
    c = np.asarray(close, float)
    n = len(c)
    er = np.full(n, np.nan); rv = np.full(n, np.nan)
    threshold = np.full(n, np.nan); rank = np.full(n, np.nan)
    label = np.full(n, "INSUFFICIENT_HISTORY", dtype=object)
    if n < 2: return pd.DataFrame({"er":er,"rv":rv,"rv_threshold":threshold,"rv_percentile_rank":rank,"regime":label})
    returns = np.diff(np.log(c))
    for t in range(n):
        if t >= ER_WINDOW:
            changes = np.abs(np.diff(c[t-ER_WINDOW:t+1]))
            denominator = float(changes.sum())
            er[t] = 0.0 if denominator == 0 else abs(float(c[t]-c[t-ER_WINDOW]))/denominator
        if t >= RV_WINDOW:
            rv[t] = float(np.std(returns[t-RV_WINDOW:t], ddof=0))
        if np.isfinite(rv[t]):
            prior = rv[max(0,t-RV_HISTORY):t]
            prior = prior[np.isfinite(prior)]
            if len(prior) == RV_HISTORY:
                threshold[t] = float(np.quantile(prior, 0.75, method="linear"))
                rank[t] = float(np.count_nonzero(prior <= rv[t]) / RV_HISTORY * 100.0)
                label[t] = "READY"
    return pd.DataFrame({"er":er,"rv":rv,"rv_threshold":threshold,"rv_percentile_rank":rank,"regime":label})

def label_regimes(bars, structure):
    metrics = regime_metrics(bars["close"].to_numpy())
    out = pd.concat([structure.reset_index(drop=True), metrics], axis=1)
    labels = []
    for r in out.itertuples():
        if r.structure_state == "INSUFFICIENT_STRUCTURE" or r.regime != "READY":
            labels.append("INSUFFICIENT_HISTORY")
        elif r.structure_state == "NEUTRAL_STRUCTURE" and r.er <= ER_LIMIT and r.rv >= r.rv_threshold:
            labels.append("CHOPPY_HIGH_VOL")
        else:
            labels.append("NOT_CHOPPY_HIGH_VOL")
    out["regime_label"] = labels
    return out

def first_passage(high, low, ts, ref, ref_ts):
    result = {}
    h,l,t = np.asarray(high,float),np.asarray(low,float),np.asarray(ts,np.int64)
    for p in UP:
        ix=np.flatnonzero(h >= ref*(1+p/100))
        result[f"first_up_{p}pct_minutes"] = int((t[ix[0]]-ref_ts)//MINUTE_MS) if len(ix) else None
    for p in DOWN:
        ix=np.flatnonzero(l <= ref*(1-p/100))
        result[f"first_down_{p}pct_minutes"] = int((t[ix[0]]-ref_ts)//MINUTE_MS) if len(ix) else None
    return result

def measure_path(asset, episode_id, minute, start, hours):
    ts=minute.ts.to_numpy(np.int64); op=minute.open.to_numpy(float)
    hi=minute.high.to_numpy(float); lo=minute.low.to_numpy(float); cl=minute.close.to_numpy(float)
    ref_ts=int(ts[start]); ref=float(op[start]); target=ref_ts+hours*60*MINUTE_MS
    stop=int(np.searchsorted(ts,target,side="left"))
    complete=bool(target <= int(ts[-1])+MINUTE_MS and stop>start)
    end=min(max(stop,start+1),len(ts))
    ph,pl,pt=hi[start:end],lo[start:end],ts[start:end]
    row={"asset":asset,"episode_id":episode_id,"horizon_hours":hours,
         "reference_ts_ms":ref_ts,"reference_open":ref,"horizon_complete":complete,
         "observed_minutes":len(pt),"close_return_pct":None,"upside_excursion_pct":None,
         "downside_excursion_pct":None,"high_low_range_pct":None,
         "minutes_to_upside_extreme":None,"minutes_to_downside_extreme":None}
    if len(pt):
        imax,imin=int(np.argmax(ph)),int(np.argmin(pl))
        row.update(upside_excursion_pct=float((ph[imax]/ref-1)*100),
                   downside_excursion_pct=float((pl[imin]/ref-1)*100),
                   high_low_range_pct=float((ph.max()-pl.min())/ref*100),
                   minutes_to_upside_extreme=int((pt[imax]-ref_ts)//MINUTE_MS),
                   minutes_to_downside_extreme=int((pt[imin]-ref_ts)//MINUTE_MS))
    if complete: row["close_return_pct"]=float((cl[stop-1]/ref-1)*100)
    if hours==168: row.update(first_passage(ph,pl,pt,ref,ref_ts))
    return row

def summarize_paths(paths, by_daily=False):
    if paths.empty: return pd.DataFrame()
    metrics=("close_return_pct","upside_excursion_pct","downside_excursion_pct","high_low_range_pct",
             "minutes_to_upside_extreme","minutes_to_downside_extreme")
    keys=["asset","horizon_hours"]+(["daily_context"] if by_daily else [])
    rows=[]
    for key,g in paths.groupby(keys,sort=True):
        if by_daily: asset,hours,context=key
        else: asset,hours=key; context=None
        complete=g[g.horizon_complete.astype(bool)]
        partial=g[~g.horizon_complete.astype(bool)]
        r={"asset":asset,"horizon_hours":int(hours),"episodes":int(g.episode_id.nunique()),
           "complete_horizons":len(complete),"incomplete_horizons":len(partial)}
        if by_daily: r["daily_context"]=context
        for col in metrics:
            x=pd.to_numeric(complete[col],errors="coerce").dropna()
            y=pd.to_numeric(partial[col],errors="coerce").dropna()
            r[col+"_median"]=float(x.median()) if len(x) else None
            r[col+"_p75"]=float(x.quantile(.75)) if len(x) else None
            r[col+"_partial_observed_median"]=float(y.median()) if len(y) else None
        if int(hours)==168:
            for col in [c for c in g.columns if c.startswith("first_up_") or c.startswith("first_down_")]:
                x=pd.to_numeric(complete[col],errors="coerce")
                y=pd.to_numeric(partial[col],errors="coerce")
                r[col+"_complete_hit_count"]=int(x.notna().sum())
                r[col+"_complete_denominator"]=len(complete)
                r[col+"_hit_rate_pct_of_complete_horizons"]=float(x.notna().mean()*100) if len(complete) else None
                r[col+"_partial_observed_hit_count"]=int(y.notna().sum())
        rows.append(r)
    return pd.DataFrame(rows)


def summarize_episode_metrics(episodes):
    if episodes.empty: return pd.DataFrame()
    rows=[]
    for asset,g in episodes.groupby("asset",sort=True):
        row={"asset":asset,"episodes":int(g.episode_id.nunique())}
        for col in ("er","rv","rv_threshold","rv_percentile_rank","duration_4h_bars"):
            x=pd.to_numeric(g[col],errors="coerce").dropna()
            row[col+"_median"]=float(x.median()) if len(x) else None
            row[col+"_p75"]=float(x.quantile(.75)) if len(x) else None
            row[col+"_max"]=float(x.max()) if len(x) else None
        row["censored_episode_count"]=int(g.episode_end_censored.astype(bool).sum())
        rows.append(row)
    return pd.DataFrame(rows)

def annotate_partial_periods(calendar, metas):
    if calendar.empty: return calendar
    source_start=min(int(x["source_first_ts_ms"]) for x in metas)
    source_end=max(int(x["source_last_ts_ms"]) for x in metas)+MINUTE_MS
    starts=[]; ends=[]; partial=[]
    for row in calendar.to_dict("records"):
        period=row["period"]; kind=row["period_type"]
        if kind=="month":
            start=pd.Timestamp(period+"-01",tz="UTC")
            end=start+pd.DateOffset(months=1)
        elif kind=="quarter":
            year,q=period.split("-Q"); month=(int(q)-1)*3+1
            start=pd.Timestamp(year=int(year),month=month,day=1,tz="UTC")
            end=start+pd.DateOffset(months=3)
        else:
            start=pd.to_datetime(period+"-1",format="%G-W%V-%u",utc=True)
            end=start+pd.Timedelta(days=7)
        a,b=int(start.value//1_000_000),int(end.value//1_000_000)
        starts.append(start.strftime("%Y-%m-%dT%H:%M:%SZ"))
        ends.append(end.strftime("%Y-%m-%dT%H:%M:%SZ"))
        partial.append(bool(source_start>a or source_end<b))
    out=calendar.copy()
    out["period_start_utc"]=starts
    out["period_end_exclusive_utc"]=ends
    out["partial_at_source_edges"]=partial
    return out

def process_asset(asset, minute):
    b4=aggregate_complete_bars(minute,240); b1=aggregate_complete_bars(minute,1440)
    s4=structure_labels(b4.high,b4.low,b4.ts,BAR_MS)
    s1=structure_labels(b1.high,b1.low,b1.ts,1440*MINUTE_MS).rename(columns={"structure_state":"state"})
    lab=label_regimes(b4,s4); states=lab.regime_label.tolist()
    starts=[i for i,x in enumerate(states) if x=="CHOPPY_HIGH_VOL" and (i==0 or states[i-1]!="CHOPPY_HIGH_VOL")]
    ts1=minute.ts.to_numpy(np.int64); episodes=[]; paths=[]
    for no,i in enumerate(starts,1):
        available=int(lab.iloc[i].available_ts_ms)
        nxt=next((k for k in range(i+1,len(states)) if states[k]!="CHOPPY_HIGH_VOL"),None)
        end_i=nxt if nxt is not None else len(states)
        refidx=int(np.searchsorted(ts1,available,side="left"))
        dt=pd.to_datetime(available,unit="ms",utc=True)
        eid=f"{asset}-CHOP-{no:04d}"
        r={"asset":asset,"episode_id":eid,"start_utc_date":dt.strftime("%Y-%m-%d"),
           "start_utc_month":dt.strftime("%Y-%m"),"start_utc_quarter":f"{dt.year}-Q{((dt.month-1)//3)+1}",
           "start_utc_week":dt.strftime("%G-W%V"),"start_4h_bar_ts_ms":int(lab.iloc[i].bar_ts_ms),
           "start_available_ts_ms":available,
           "end_available_ts_ms":int(lab.iloc[nxt].available_ts_ms) if nxt is not None else None,
           "episode_end_censored":nxt is None,"duration_4h_bars":int(end_i-i),
           "reference_1m_ts_ms":int(ts1[refidx]) if refidx<len(ts1) else None,
           "reference_open":float(minute.iloc[refidx].open) if refidx<len(ts1) else None,
           "reference_missing":refidx>=len(ts1),
           "structure_state":lab.iloc[i].structure_state,"er":float(lab.iloc[i].er),
           "rv":float(lab.iloc[i].rv),"rv_threshold":float(lab.iloc[i].rv_threshold),
           "rv_percentile_rank":float(lab.iloc[i].rv_percentile_rank)}
        for c in ("high_pivot_1_ts_ms","high_pivot_2_ts_ms","high_pivot_1_confirmed_ts_ms",
                  "high_pivot_2_confirmed_ts_ms","low_pivot_1_ts_ms","low_pivot_2_ts_ms",
                  "low_pivot_1_confirmed_ts_ms","low_pivot_2_confirmed_ts_ms"):
            r[c]=lab.iloc[i][c]
        r.update(daily_context(s1,available)); episodes.append(r)
        if refidx<len(ts1):
            for h in HOURS:
                p=measure_path(asset,eid,minute,refidx,h); p["daily_context"]=r["daily_context"]; paths.append(p)
    meta={"asset":asset,"one_minute_rows":len(minute),"complete_4h_bars":len(b4),"complete_1d_bars":len(b1),
          "4h_bullish_structure_bars":int((lab.structure_state=="BULLISH_STRUCTURE").sum()),
          "4h_bearish_structure_bars":int((lab.structure_state=="BEARISH_STRUCTURE").sum()),
          "4h_neutral_structure_bars":int((lab.structure_state=="NEUTRAL_STRUCTURE").sum()),
          "4h_insufficient_structure_bars":int((lab.structure_state=="INSUFFICIENT_STRUCTURE").sum()),
          "4h_insufficient_structure_runs":count_state_runs(lab.structure_state.tolist(),"INSUFFICIENT_STRUCTURE"),
          "4h_insufficient_volatility_history_bars":int((lab.regime=="INSUFFICIENT_HISTORY").sum()),
          "4h_insufficient_volatility_history_runs":count_state_runs(lab.regime.tolist(),"INSUFFICIENT_HISTORY"),
          "4h_choppy_high_vol_bars":int((lab.regime_label=="CHOPPY_HIGH_VOL").sum()),
          "choppy_high_vol_episodes":len(episodes),
          "daily_insufficient_structure_bars":int((s1.state=="INSUFFICIENT_STRUCTURE").sum()),\n          "daily_insufficient_structure_runs":count_state_runs(s1.state.tolist(),"INSUFFICIENT_STRUCTURE"),
          "data_end_available_ts_ms":int(lab.iloc[-1].available_ts_ms)}
    return episodes,paths,meta

def run(data_dir,output,preflight):
    frozen=json.loads(preflight.read_text(encoding="utf-8"))
    expected={x["asset"]:x for x in frozen["source_files"]}
    eps,paths,metas=[],[],[]
    for asset in ASSETS:
        if asset not in expected: raise ValueError(f"Missing frozen preflight metadata for {asset}")
        minute=load_and_validate_source(data_dir/f"{asset}_USDT_USDT_1m.csv",expected[asset])
        e,p,m=process_asset(asset,minute); m["source_sha256"]=expected[asset]["sha256"]
        m["source_first_ts_ms"]=int(minute.ts.iloc[0]); m["source_last_ts_ms"]=int(minute.ts.iloc[-1])
        metas.append(m); eps.extend(e); paths.extend(p)
    output.mkdir(parents=True,exist_ok=True)
    edf=pd.DataFrame(eps); pdf=pd.DataFrame(paths)
    sm=summarize_paths(pdf); ds=summarize_paths(pdf,True)
    pooled_paths=pdf.copy()
    if not pooled_paths.empty: pooled_paths["asset"]="ALL_ASSETS_POOLED"
    pooled_sm=summarize_paths(pooled_paths)
    pooled_ds=summarize_paths(pooled_paths,True)
    dependence="Secondary descriptive pool only; episodes overlap across assets and calendar time and are not independent observations."
    if not pooled_sm.empty: pooled_sm["dependence_warning"]=dependence
    if not pooled_ds.empty: pooled_ds["dependence_warning"]=dependence
    metric_summary=summarize_episode_metrics(edf)
    cal=annotate_partial_periods(build_calendar_coverage(edf),metas)
    daily=summarize_daily_context(edf)
    ends={x["asset"]:x["data_end_available_ts_ms"] for x in metas}
    overlap=overlap_diagnostics(edf,ends)
    overlap["peak_concurrent_choppy_high_vol_episodes_across_assets"]=overlap.pop("peak_concurrent_bearish_episodes_across_assets")
    overlap["overlap_definition"]="Half-open [episode_start_available, first_nonqualifying_or_insufficient_close); censored episodes end at the final complete 4H close. Pairs counted only across different assets."
    prefix="phase4_choppy_high_vol"
    for name,frame in [(prefix+"_episode_ledger_v1.csv",edf),(prefix+"_forward_paths_v1.csv",pdf),
                       (prefix+"_forward_summary_v1.csv",sm),(prefix+"_daily_context_forward_summary_v1.csv",ds),
                       (prefix+"_pooled_forward_summary_secondary_v1.csv",pooled_sm),
                       (prefix+"_pooled_daily_context_forward_summary_secondary_v1.csv",pooled_ds),
                       (prefix+"_episode_metric_summary_v1.csv",metric_summary),
                       (prefix+"_calendar_coverage_v1.csv",cal),(prefix+"_daily_context_summary_v1.csv",daily)]:
        frame.to_csv(output/name,index=False)
    metadata={"study":"Phase 4 causal choppy/high-volatility descriptive study V1",
      "protocol":"docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_causal_protocol_v1.md",
      "protocol_commit_sha":"93a0d41aba6eb7d95ca42ee67f47ed09253ac7f9",
      "code_commit_sha":os.environ.get("GITHUB_SHA"),"preflight_metadata_sha256":sha256_file(preflight),
      "workflow_run_id":os.environ.get("GITHUB_RUN_ID"),"assets":list(ASSETS),
      "structure":"strict 2-left/2-right confirmed 4H pivots; four-state classification",
      "efficiency_ratio":"24 close-to-close changes; ER <= 0.25",
      "realized_volatility":"population std of 24 log returns; threshold linear Q75 of previous 540 RV observations excluding current",
      "outcome_horizons_hours":list(HOURS),"upward_first_passage_pct":list(UP),"downward_first_passage_pct":list(DOWN),
      "intrabar_ordering":"not inferred when a 1M candle touches both directions",
      "strategy_execution_profitability_claims":"not included or authorized",
      "asset_results":metas,"episode_count":len(edf),"path_row_count":len(pdf),
      "summary_row_count":len(sm),"daily_context_forward_summary_row_count":len(ds),
      "pooled_summary_row_count":len(pooled_sm),"pooled_daily_context_summary_row_count":len(pooled_ds),
      "episode_metric_summary_row_count":len(metric_summary),
      "calendar_coverage_row_count":len(cal),"daily_context_summary_row_count":len(daily),
      "pooled_summary_warning":dependence,
      "overlap_diagnostics":overlap}
    (output/"run_metadata_v1.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
    return metadata

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir",required=True); p.add_argument("--preflight-metadata",required=True); p.add_argument("--output",required=True)
    a=p.parse_args(); print(json.dumps(run(Path(a.data_dir),Path(a.output),Path(a.preflight_metadata)),indent=2))
if __name__=="__main__": main()
