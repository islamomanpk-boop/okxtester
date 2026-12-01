#!/usr/bin/env python3
"""Independent raw-1M reconstruction and 168h arithmetic audit for Phase 4."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd

ASSETS=("BTC","ETH","SOL","DOGE","AVAX")
MINUTE_MS=60_000
BAR_MS=240*MINUTE_MS
UP=(1,2,5,7,10)
DOWN=(1,2,5,10)

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def read_raw(path, expected):
    if digest(path)!=expected["sha256"]: raise AssertionError(f"{path.name}: SHA mismatch")
    d=pd.read_csv(path,usecols=["ts","open","high","low","close","vol"])
    if len(d)!=int(expected["rows"]): raise AssertionError(f"{path.name}: row count mismatch")
    for c in d.columns: d[c]=pd.to_numeric(d[c],errors="raise")
    t=d.ts.to_numpy(np.int64)
    if len(t)==0 or np.any(np.diff(t)!=MINUTE_MS): raise AssertionError(f"{path.name}: discontinuous 1M timestamps")
    if np.any(t%MINUTE_MS): raise AssertionError(f"{path.name}: unaligned 1M timestamps")
    return d

def aggregate_independently(raw):
    # Integer epoch-bucket grouping, separate from the production resampler.
    d=raw.copy()
    d["bucket_id"]=d.ts.astype("int64")//BAR_MS
    g=d.groupby("bucket_id",sort=True)
    b=g.agg(open=("open","first"),high=("high","max"),low=("low","min"),
            close=("close","last"),source_rows=("ts","size")).reset_index()
    b=b[b.source_rows==240].copy()
    b["ts"]=b.bucket_id.astype("int64")*BAR_MS
    b=b.sort_values("ts").reset_index(drop=True)
    if len(b)>1 and not np.all(np.diff(b.ts.to_numpy(np.int64))==BAR_MS):
        raise AssertionError("independent complete 4H buckets are not contiguous")
    return b

def reconstruct_structure(bars):
    h=bars.high.to_numpy(float); l=bars.low.to_numpy(float); t=bars.ts.to_numpy(np.int64)
    ph=[]; pl=[]; states=[]
    for j in range(len(t)):
        if j>=4:
            i=j-2
            if h[i]>max(h[i-2:i]) and h[i]>max(h[i+1:i+3]): ph.append(i)
            if l[i]<min(l[i-2:i]) and l[i]<min(l[i+1:i+3]): pl.append(i)
        if len(ph)<2 or len(pl)<2: states.append("INSUFFICIENT_STRUCTURE"); continue
        high_up=h[ph[-1]]>h[ph[-2]]; low_up=l[pl[-1]]>l[pl[-2]]
        high_dn=h[ph[-1]]<h[ph[-2]]; low_dn=l[pl[-1]]<l[pl[-2]]
        if high_up and low_up: states.append("BULLISH_STRUCTURE")
        elif high_dn and low_dn: states.append("BEARISH_STRUCTURE")
        else: states.append("NEUTRAL_STRUCTURE")
    return states

def reconstruct_metrics(close):
    c=np.asarray(close,float); n=len(c); ret=np.diff(np.log(c))
    er=np.full(n,np.nan); rv=np.full(n,np.nan); q=np.full(n,np.nan); rank=np.full(n,np.nan)
    for i in range(n):
        if i>=24:
            den=float(np.abs(np.diff(c[i-24:i+1])).sum())
            er[i]=0.0 if den==0 else abs(float(c[i]-c[i-24]))/den
            rv[i]=float(np.std(ret[i-24:i],ddof=0))
        if i>=564 and np.isfinite(rv[i]):
            prior=rv[i-540:i]
            prior=prior[np.isfinite(prior)]
            if len(prior)!=540: raise AssertionError("independent prior RV history is not exactly 540")
            q[i]=float(np.quantile(np.sort(prior),.75,method="linear"))
            rank[i]=float(np.sum(prior<=rv[i])/540*100)
    return er,rv,q,rank

def regime_labels(structure,er,rv,q,close):
    out=[]; c=np.asarray(close,float)
    for i,(e,v,threshold) in enumerate(zip(er,rv,q)):
        if not np.isfinite(threshold) or i<24:
            out.append("INSUFFICIENT_HISTORY")
        elif e>=.50 and c[i]>c[i-24]:
            out.append("UPWARD_EXPANSION")
        elif e>=.50 and c[i]<c[i-24]:
            out.append("DOWNWARD_EXPANSION")
        else:
            out.append("NOT_EXPANSION")
    return out

def compare_num(a,b,label,tol=1e-9):
    if pd.isna(a) and pd.isna(b): return 0
    if pd.isna(a) or pd.isna(b) or not np.isclose(float(a),float(b),rtol=0,atol=tol):
        raise AssertionError(f"{label}: {a!r} != {b!r}")
    return 0

def independent_path(raw, idx, episode_id, asset):
    t=raw.ts.to_numpy(np.int64); op=raw.open.to_numpy(float)
    hi=raw.high.to_numpy(float); lo=raw.low.to_numpy(float); cl=raw.close.to_numpy(float)
    ref_ts=int(t[idx]); ref=float(op[idx]); target=ref_ts+168*60*MINUTE_MS
    stop=int(np.searchsorted(t,target,side="left"))
    complete=bool(target<=int(t[-1])+MINUTE_MS and stop>idx)
    end=min(max(stop,idx+1),len(t))
    pt=t[idx:end]; ph=hi[idx:end]; pl=lo[idx:end]
    if not len(pt): raise AssertionError(f"{episode_id}: no observed 1M path")
    imax=int(np.argmax(ph)); imin=int(np.argmin(pl))
    row={"asset":asset,"episode_id":episode_id,"horizon_hours":168,
         "reference_ts_ms":ref_ts,"reference_open":ref,"horizon_complete":complete,
         "observed_minutes":len(pt),
         "close_return_pct":float((cl[stop-1]/ref-1)*100) if complete else np.nan,
         "upside_excursion_pct":float((ph[imax]/ref-1)*100),
         "downside_excursion_pct":float((pl[imin]/ref-1)*100),
         "high_low_range_pct":float((ph.max()-pl.min())/ref*100),
         "minutes_to_upside_extreme":int((pt[imax]-ref_ts)//MINUTE_MS),
         "minutes_to_downside_extreme":int((pt[imin]-ref_ts)//MINUTE_MS)}
    for p in UP:
        ix=np.flatnonzero(ph>=ref*(1+p/100))
        row[f"first_up_{p}pct_minutes"]=int((pt[ix[0]]-ref_ts)//MINUTE_MS) if len(ix) else np.nan
    for p in DOWN:
        ix=np.flatnonzero(pl<=ref*(1-p/100))
        row[f"first_down_{p}pct_minutes"]=int((pt[ix[0]]-ref_ts)//MINUTE_MS) if len(ix) else np.nan
    return row

def audit_summary(independent, production, asset_name):
    a=independent[independent.asset==asset_name]
    p=production[(production.asset==asset_name)&(production.horizon_hours==168)]
    if len(p)!=1: raise AssertionError(f"{asset_name}: expected one production 168h summary row")
    p=p.iloc[0]; complete=a[a.horizon_complete.astype(bool)]; partial=a[~a.horizon_complete.astype(bool)]
    checks=0
    for col in ("close_return_pct","upside_excursion_pct","downside_excursion_pct","high_low_range_pct",
                "minutes_to_upside_extreme","minutes_to_downside_extreme"):
        for stat,values in (("median",complete[col].dropna()),("p75",complete[col].dropna())):
            expected=float(values.median()) if stat=="median" and len(values) else (
                float(values.quantile(.75)) if stat=="p75" and len(values) else np.nan)
            compare_num(p[col+"_"+stat],expected,f"{asset_name} {col} {stat}"); checks+=1
        vals=partial[col].dropna()
        expected=float(vals.median()) if len(vals) else np.nan
        compare_num(p[col+"_partial_observed_median"],expected,f"{asset_name} {col} partial median"); checks+=1
    for col in [x for x in a.columns if x.startswith("first_up_") or x.startswith("first_down_")]:
        hits=int(complete[col].notna().sum()); denom=len(complete)
        rate=float(hits/denom*100) if denom else np.nan
        compare_num(p[col+"_complete_hit_count"],hits,f"{asset_name} {col} hit count")
        compare_num(p[col+"_complete_denominator"],denom,f"{asset_name} {col} denominator")
        compare_num(p[col+"_hit_rate_pct_of_complete_horizons"],rate,f"{asset_name} {col} hit rate")
        compare_num(p[col+"_partial_observed_hit_count"],int(partial[col].notna().sum()),f"{asset_name} {col} partial hits")
        checks+=4
    return checks

def run(data_dir,preflight_path,archive_dir,output):
    frozen=json.loads(preflight_path.read_text())
    expected={x["asset"]:x for x in frozen["source_files"]}
    ledger=pd.read_csv(archive_dir/"phase5_transition_expansion_episode_ledger_v1.csv")
    paths=pd.read_csv(archive_dir/"phase5_transition_expansion_forward_paths_v1.csv")
    summaries=pd.read_csv(archive_dir/"phase5_transition_expansion_forward_summary_v1.csv")
    pooled=pd.read_csv(archive_dir/"phase5_transition_expansion_pooled_forward_summary_secondary_v1.csv")
    total_labels=total_paths=summary_checks=0; details=[]
    independent_rows=[]
    for asset in ASSETS:
        raw=read_raw(data_dir/f"{asset}_USDT_USDT_1m.csv",expected[asset])
        bars=aggregate_independently(raw)
        structure=reconstruct_structure(bars)
        er,rv,q,rank=reconstruct_metrics(bars.close.to_numpy())
        labels=regime_labels(structure,er,rv,q,bars.close.to_numpy())
        starts=[i for i,x in enumerate(labels) if x in ("UPWARD_EXPANSION","DOWNWARD_EXPANSION") and (i==0 or labels[i-1]!=x)]
        expected_asset=ledger[ledger.asset==asset].sort_values("start_available_ts_ms").reset_index(drop=True)
        if len(starts)!=len(expected_asset):
            raise AssertionError(f"{asset}: episode count {len(starts)} != archived {len(expected_asset)}")
        for n,i in enumerate(starts):
            row=expected_asset.iloc[n]; available=int(bars.iloc[i].ts)+BAR_MS
            if int(row.start_available_ts_ms)!=available: raise AssertionError(f"{asset}: episode {n+1} start mismatch")
            if row.direction!=labels[i]: raise AssertionError(f"{asset}: episode {n+1} direction mismatch")
            compare_num(row.er,er[i],f"{asset} episode {n+1} ER")
            compare_num(row.rv,rv[i],f"{asset} episode {n+1} RV")
            compare_num(row.rv_threshold,q[i],f"{asset} episode {n+1} RV threshold")
            compare_num(row.rv_percentile_rank,rank[i],f"{asset} episode {n+1} RV percentile")
            displacement=float((bars.close.iloc[i]/bars.close.iloc[i-24]-1)*100)
            compare_num(row.displacement_24bar_pct,displacement,f"{asset} episode {n+1} displacement")
            total_labels+=1
            # independently check the raw 1M next-open reference and 168h path
            t=raw.ts.to_numpy(np.int64); refidx=int(np.searchsorted(t,available,side="left"))
            if refidx>=len(t): raise AssertionError(f"{asset}: missing next-1M reference")
            if int(row.reference_1m_ts_ms)!=int(t[refidx]): raise AssertionError(f"{asset}: reference timestamp mismatch")
            compare_num(row.reference_open,float(raw.iloc[refidx].open),f"{asset} reference open")
            independent_rows.append(independent_path(raw,refidx,str(row.episode_id),asset))
            total_paths+=1
        details.append({"asset":asset,"independent_4h_bars":len(bars),"episodes_reconstructed":len(starts),
                        "episode_start_and_metric_matches":len(starts),"source_sha256":expected[asset]["sha256"]})
    independent=pd.DataFrame(independent_rows)
    archived_168=paths[paths.horizon_hours==168].copy()
    if len(archived_168)!=len(independent): raise AssertionError("168h path row count mismatch")
    compare_fields=["reference_ts_ms","reference_open","horizon_complete","observed_minutes",
        "close_return_pct","upside_excursion_pct","downside_excursion_pct","high_low_range_pct",
        "minutes_to_upside_extreme","minutes_to_downside_extreme"] +         [f"first_{d}_{p}pct_minutes" for d,ps in (("up",UP),("down",DOWN)) for p in ps]
    for r in independent.to_dict("records"):
        prod=archived_168[archived_168.episode_id==r["episode_id"]]
        if len(prod)!=1: raise AssertionError(f"{r['episode_id']}: archived path missing/duplicate")
        prod=prod.iloc[0]
        for col in compare_fields: compare_num(prod[col],r[col],f"{r['episode_id']} {col}")
    for asset in ASSETS:
        summary_checks+=audit_summary(independent,summaries,asset)
    independent_pooled=independent.copy(); independent_pooled["asset"]="ALL_ASSETS_POOLED"
    summary_checks+=audit_summary(independent_pooled,pooled,"ALL_ASSETS_POOLED")
    report={"audit":"Independent raw-1M Phase 5 detector and 168h path audit V1",
      "assets":details,"independent_episode_count":total_labels,
      "independent_168h_path_count":total_paths,"episode_start_and_metric_mismatches":0,
      "168h_path_field_mismatches":0,"independent_summary_fields_reproduced":summary_checks,
      "production_archive":"reports/phase5_transition_expansion_research_v1/causal_structure_v1",
      "method":"independent integer-bucket aggregation and separately implemented pivot, ER, RV, prior-540 quantile, displacement direction, next-1M path and rollup calculations",
      "limitations":"This is a deterministic reconstruction check, not an execution, strategy, profitability, or independent market-data-source validation."}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+"\n")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir",required=True); p.add_argument("--preflight-metadata",required=True)
    p.add_argument("--archive-dir",required=True); p.add_argument("--output",required=True)
    a=p.parse_args(); print(json.dumps(run(Path(a.data_dir),Path(a.preflight_metadata),Path(a.archive_dir),Path(a.output)),indent=2))
if __name__=="__main__": main()
