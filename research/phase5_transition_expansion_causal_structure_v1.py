#!/usr/bin/env python3
"""Causal Phase 5 directional transition/expansion descriptive study V1."""
from __future__ import annotations
import argparse,json,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from research.phase2_downtrend_causal_structure_v1 import (
    ASSETS,MINUTE_MS,sha256_file,load_and_validate_source,aggregate_complete_bars,
    daily_context,count_state_runs,build_calendar_coverage,overlap_diagnostics,summarize_daily_context,
)
from research.phase4_choppy_high_vol_causal_structure_v1 import (
    BAR_MS,HOURS,UP,DOWN,structure_labels,regime_metrics,measure_path,
    summarize_paths,summarize_episode_metrics,annotate_partial_periods,
)

ER_EXPANSION_MIN=0.50

def label_expansions(bars,structure):
    metrics=regime_metrics(bars.close.to_numpy())
    out=pd.concat([structure.reset_index(drop=True),metrics],axis=1)
    close=bars.close.to_numpy(float); labels=[]; displacement=[]
    for i,r in enumerate(out.itertuples()):
        if i>=24: displacement.append(float((close[i]/close[i-24]-1)*100))
        else: displacement.append(np.nan)
        if r.regime!="READY":
            labels.append("INSUFFICIENT_HISTORY")
        elif r.er>=ER_EXPANSION_MIN:
            if close[i]>close[i-24]: labels.append("UPWARD_EXPANSION")
            elif close[i]<close[i-24]: labels.append("DOWNWARD_EXPANSION")
            else: labels.append("INSUFFICIENT_HISTORY")
        else: labels.append("NOT_EXPANSION")
    out["displacement_24bar_pct"]=displacement
    out["regime_label"]=labels
    return out

def process_asset(asset,minute):
    b4=aggregate_complete_bars(minute,240); b1=aggregate_complete_bars(minute,1440)
    s4=structure_labels(b4.high,b4.low,b4.ts,BAR_MS)
    s1=structure_labels(b1.high,b1.low,b1.ts,1440*MINUTE_MS).rename(columns={"structure_state":"state"})
    lab=label_expansions(b4,s4); states=lab.regime_label.tolist()
    starts=[i for i,x in enumerate(states) if x in ("UPWARD_EXPANSION","DOWNWARD_EXPANSION") and (i==0 or states[i-1]!=x)]
    ts1=minute.ts.to_numpy(np.int64); episodes=[]; paths=[]
    for no,i in enumerate(starts,1):
        direction=states[i]; available=int(lab.iloc[i].available_ts_ms)
        nxt=next((k for k in range(i+1,len(states)) if states[k]!=direction),None)
        end_i=nxt if nxt is not None else len(states)
        refidx=int(np.searchsorted(ts1,available,side="left"))
        dt=pd.to_datetime(available,unit="ms",utc=True); eid=f"{asset}-EXP-{no:04d}"
        r={"asset":asset,"episode_id":eid,"direction":direction,
           "start_utc_date":dt.strftime("%Y-%m-%d"),"start_utc_month":dt.strftime("%Y-%m"),
           "start_utc_quarter":f"{dt.year}-Q{((dt.month-1)//3)+1}","start_utc_week":dt.strftime("%G-W%V"),
           "start_4h_bar_ts_ms":int(lab.iloc[i].bar_ts_ms),"start_available_ts_ms":available,
           "end_available_ts_ms":int(lab.iloc[nxt].available_ts_ms) if nxt is not None else None,
           "episode_end_censored":nxt is None,"duration_4h_bars":int(end_i-i),
           "reference_1m_ts_ms":int(ts1[refidx]) if refidx<len(ts1) else None,
           "reference_open":float(minute.iloc[refidx].open) if refidx<len(ts1) else None,
           "reference_missing":refidx>=len(ts1),"structure_state":lab.iloc[i].structure_state,
           "er":float(lab.iloc[i].er),"rv":float(lab.iloc[i].rv),
           "rv_threshold":float(lab.iloc[i].rv_threshold),
           "rv_percentile_rank":float(lab.iloc[i].rv_percentile_rank),
           "displacement_24bar_pct":float(lab.iloc[i].displacement_24bar_pct)}
        for c in ("high_pivot_1_ts_ms","high_pivot_2_ts_ms","high_pivot_1_confirmed_ts_ms",
                  "high_pivot_2_confirmed_ts_ms","low_pivot_1_ts_ms","low_pivot_2_ts_ms",
                  "low_pivot_1_confirmed_ts_ms","low_pivot_2_confirmed_ts_ms"):
            r[c]=lab.iloc[i][c]
        r.update(daily_context(s1,available)); episodes.append(r)
        if refidx<len(ts1):
            for h in HOURS:
                p=measure_path(asset,eid,minute,refidx,h); p["daily_context"]=r["daily_context"]; paths.append(p)
    meta={"asset":asset,"one_minute_rows":len(minute),"complete_4h_bars":len(b4),"complete_1d_bars":len(b1),
      "4h_upward_expansion_bars":int((lab.regime_label=="UPWARD_EXPANSION").sum()),
      "4h_downward_expansion_bars":int((lab.regime_label=="DOWNWARD_EXPANSION").sum()),
      "4h_not_expansion_bars":int((lab.regime_label=="NOT_EXPANSION").sum()),
      "4h_insufficient_volatility_history_bars":int((lab.regime=="INSUFFICIENT_HISTORY").sum()),
      "4h_insufficient_volatility_history_runs":count_state_runs(lab.regime.tolist(),"INSUFFICIENT_HISTORY"),
      "upward_expansion_episodes":sum(x["direction"]=="UPWARD_EXPANSION" for x in episodes),
      "downward_expansion_episodes":sum(x["direction"]=="DOWNWARD_EXPANSION" for x in episodes),
      "total_expansion_episodes":len(episodes),
      "daily_insufficient_structure_bars":int((s1.state=="INSUFFICIENT_STRUCTURE").sum()),
      "daily_insufficient_structure_runs":count_state_runs(s1.state.tolist(),"INSUFFICIENT_STRUCTURE"),
      "data_end_available_ts_ms":int(lab.iloc[-1].available_ts_ms)}
    return episodes,paths,meta

def run(data_dir,output,preflight):
    frozen=json.loads(preflight.read_text(encoding="utf-8")); expected={x["asset"]:x for x in frozen["source_files"]}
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
    pooled=pdf.copy()
    if not pooled.empty: pooled["asset"]="ALL_ASSETS_POOLED"
    pooled_sm=summarize_paths(pooled); pooled_ds=summarize_paths(pooled,True)
    dependence="Secondary descriptive pool only; episodes overlap across assets and calendar time and are not independent observations."
    if not pooled_sm.empty: pooled_sm["dependence_warning"]=dependence
    if not pooled_ds.empty: pooled_ds["dependence_warning"]=dependence
    metric_summary=summarize_episode_metrics(edf)
    if not metric_summary.empty:
        for direction in ("UPWARD_EXPANSION","DOWNWARD_EXPANSION"):
            g=edf[edf.direction==direction]
            metric_summary.loc[metric_summary.asset.isin(g.asset.unique()),"directional_episode_rows_"+direction.lower()]=metric_summary.asset.map(g.groupby("asset").episode_id.nunique()).fillna(0)
    cal=annotate_partial_periods(build_calendar_coverage(edf),metas); daily=summarize_daily_context(edf)
    ends={x["asset"]:x["data_end_available_ts_ms"] for x in metas}
    overlap=overlap_diagnostics(edf,ends)
    overlap["peak_concurrent_transition_expansion_episodes_across_assets"]=overlap.pop("peak_concurrent_bearish_episodes_across_assets")
    overlap["overlap_definition"]="Half-open [episode_start_available, first_nonqualifying_or_direction-change_close); censored episodes end at the final complete 4H close."
    prefix="phase5_transition_expansion"
    frames=[(prefix+"_episode_ledger_v1.csv",edf),(prefix+"_forward_paths_v1.csv",pdf),
      (prefix+"_forward_summary_v1.csv",sm),(prefix+"_daily_context_forward_summary_v1.csv",ds),
      (prefix+"_pooled_forward_summary_secondary_v1.csv",pooled_sm),
      (prefix+"_pooled_daily_context_forward_summary_secondary_v1.csv",pooled_ds),
      (prefix+"_episode_metric_summary_v1.csv",metric_summary),
      (prefix+"_calendar_coverage_v1.csv",cal),(prefix+"_daily_context_summary_v1.csv",daily)]
    for name,frame in frames: frame.to_csv(output/name,index=False)
    metadata={"study":"Phase 5 causal transition/expansion descriptive study V1",
      "protocol":"docs/research_checkpoints/2026-12-01_phase5_transition_expansion_causal_protocol_v1.md",
      "protocol_commit_sha":"1e2139727980e467e7aa5d076317420d29bda770",
      "code_commit_sha":os.environ.get("GITHUB_SHA"),"preflight_metadata_sha256":sha256_file(preflight),
      "workflow_run_id":os.environ.get("GITHUB_RUN_ID"),"assets":list(ASSETS),
      "expansion_definition":"ER(24 changes) >=0.50 AND current 24-return population RV >= linear Q75 of prior 540 completed RV observations excluding current",
      "direction_definition":"sign of 24-bar close displacement; structure is context only",
      "outcome_horizons_hours":list(HOURS),"upward_first_passage_pct":list(UP),"downward_first_passage_pct":list(DOWN),
      "strategy_execution_profitability_claims":"not included or authorized",
      "asset_results":metas,"episode_count":len(edf),"path_row_count":len(pdf),
      "summary_row_count":len(sm),"daily_context_forward_summary_row_count":len(ds),
      "pooled_summary_row_count":len(pooled_sm),"pooled_daily_context_summary_row_count":len(pooled_ds),
      "episode_metric_summary_row_count":len(metric_summary),"calendar_coverage_row_count":len(cal),
      "daily_context_summary_row_count":len(daily),"pooled_summary_warning":dependence,
      "overlap_diagnostics":overlap}
    (output/"run_metadata_v1.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
    return metadata

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir",required=True); p.add_argument("--preflight-metadata",required=True); p.add_argument("--output",required=True)
    a=p.parse_args(); print(json.dumps(run(Path(a.data_dir),Path(a.output),Path(a.preflight_metadata)),indent=2))
if __name__=="__main__": main()
