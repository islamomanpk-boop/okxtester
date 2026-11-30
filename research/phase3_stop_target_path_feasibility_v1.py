#!/usr/bin/env python3
"""Conservative 1m stop/target path feasibility; no fill prices or PnL."""
import argparse,csv,json,sys
from collections import defaultdict
from pathlib import Path
from statistics import median
sys.path.insert(0,str(Path(__file__).resolve().parent))
import phase3_entry_rule_opportunity_audit_v1 as entry
ASSETS=("BTC","ETH","SOL","DOGE","AVAX")
MAX_HORIZON_MS=240*60_000
EXPECTED_GEOMETRY_ROWS=46698

def scan_path(bars,entry_ts,side,stop,target,end_ts):
    i=bars.index(entry_ts)
    if i>=len(bars.ts) or bars.ts[i]!=entry_ts:
        return {"status":"CENSORED_NO_ENTRY_BAR","event_ts_ms":None,"bars_scanned":0}
    scanned=0; last_ts=None
    while i<len(bars.ts) and bars.ts[i]<end_ts:
        ts=bars.ts[i]
        if last_ts is not None and ts!=last_ts+60_000:
            return {"status":"CENSORED_DATA_GAP","event_ts_ms":None,"bars_scanned":scanned}
        o,h,l=bars.open[i],bars.high[i],bars.low[i]
        scanned+=1
        stop_gap=(o<stop if side=="LONG" else o>stop)
        stop_equal=(o==stop)
        target_gap=(o>target if side=="LONG" else o<target)
        target_equal=(o==target)
        if stop_gap: return {"status":"STOP_GAP_OPEN","event_ts_ms":ts,"bars_scanned":scanned}
        if stop_equal: return {"status":"STOP_OPEN_TOUCH_EXECUTION_UNRESOLVED","event_ts_ms":ts,"bars_scanned":scanned}
        if target_gap: return {"status":"TARGET_GAP_OPEN_FILL_UNRESOLVED","event_ts_ms":ts,"bars_scanned":scanned}
        if target_equal: return {"status":"TARGET_OPEN_TOUCH_FILL_UNRESOLVED","event_ts_ms":ts,"bars_scanned":scanned}
        stop_hit=(l<=stop if side=="LONG" else h>=stop)
        target_hit=(h>=target if side=="LONG" else l<=target)
        if stop_hit and target_hit: return {"status":"SAME_BAR_STOP_TARGET_AMBIGUOUS","event_ts_ms":ts,"bars_scanned":scanned}
        if stop_hit: return {"status":"STOP_TOUCHED_EXECUTION_UNRESOLVED","event_ts_ms":ts,"bars_scanned":scanned}
        if target_hit: return {"status":"TARGET_TOUCHED_FILL_UNRESOLVED","event_ts_ms":ts,"bars_scanned":scanned}
        last_ts=ts; i+=1
    if last_ts is None: return {"status":"CENSORED_DATA_END","event_ts_ms":None,"bars_scanned":0}
    if last_ts<end_ts-60_000: return {"status":"CENSORED_DATA_END","event_ts_ms":None,"bars_scanned":scanned}
    return {"status":"NO_TOUCH_BY_WINDOW_END","event_ts_ms":None,"bars_scanned":scanned}

def run(geometry_csv,ledger_path,data_dir,out_dir):
    out_dir.mkdir(parents=True,exist_ok=True)
    with ledger_path.open(newline="",encoding="utf-8") as f: ledger=list(csv.DictReader(f))
    if len(ledger)!=4947: raise ValueError("canonical candidate ledger row count mismatch")
    eligible={r["candidate_id"] for r in ledger if r.get("candidate_status")=="ELIGIBLE_FOR_FURTHER_VALIDATION"}
    if len(eligible)!=2856: raise ValueError("eligible candidate count mismatch")
    expiry={r["candidate_id"]:int(r["expiry_ts_ms"]) for r in ledger if r.get("expiry_ts_ms") not in ("",None,"NOT_APPLICABLE")}
    with geometry_csv.open(newline="",encoding="utf-8") as f: geom=list(csv.DictReader(f))
    if len(geom)!=EXPECTED_GEOMETRY_ROWS: raise ValueError("geometry row count mismatch: "+str(len(geom)))
    if {r["candidate_id"] for r in geom}-eligible: raise ValueError("geometry includes non-eligible candidate")
    bars={a:entry.MinuteBars(data_dir/(a+"_USDT_USDT_1m.csv")) for a in ASSETS}
    out=[]; groups=defaultdict(list); cluster=defaultdict(list)
    for r in geom:
        base={k:r[k] for k in ("candidate_id","source_event_id","overlap_cluster_id","repeated_signal_group_id","asset","family","side","boundary_side","entry_method","stop_model","target_model","entry_ts_ms","entry_price","stop_price","target_price","geometry_status")}
        if r["geometry_status"]!="VALID_GEOMETRY_ONLY":
            result={"status":"NOT_EVALUATED_GEOMETRY_INVALID","event_ts_ms":None,"bars_scanned":0}
        elif not r["entry_ts_ms"] or not r["entry_price"]:
            result={"status":"NOT_EVALUATED_NO_ENTRY_REFERENCE","event_ts_ms":None,"bars_scanned":0}
        else:
            a=r["asset"]; side=r["side"]; ts=int(r["entry_ts_ms"])
            if a not in bars or side not in ("LONG","SHORT"): raise ValueError("invalid asset/side")
            exp=expiry.get(r["candidate_id"]); end=ts+MAX_HORIZON_MS
            if exp is not None:
                if exp<=ts: result={"status":"ENTRY_AT_OR_AFTER_SOURCE_EXPIRY","event_ts_ms":None,"bars_scanned":0}; end=ts
                else: end=min(end,exp)
            if end>ts:
                result=scan_path(bars[a],ts,side,float(r["stop_price"]),float(r["target_price"]),end)
                if result["status"]=="NO_TOUCH_BY_WINDOW_END" and exp is not None and end==exp and exp<ts+MAX_HORIZON_MS:
                    result["status"]="EXPIRED_NO_TOUCH"
        item={**base,**result}; out.append(item)
        key=(item["entry_method"],item["family"],item["asset"],item["side"],item["stop_model"],item["target_model"])
        groups[key].append(item)
        if item["status"] not in ("NOT_EVALUATED_GEOMETRY_INVALID","NOT_EVALUATED_NO_ENTRY_REFERENCE"): cluster[key+(item["overlap_cluster_id"],)].append(item["status"])
    with (out_dir/"phase3_stop_target_path_by_candidate_v1.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    summary=[]
    for key,items in sorted(groups.items()):
        counts=defaultdict(int)
        for x in items: counts[x["status"]]+=1
        cgroups=[(k,v) for k,v in cluster.items() if k[:-1]==key]
        event_delays=[(x["event_ts_ms"]-int(x["entry_ts_ms"]))/60000 for x in items if x["event_ts_ms"] and x["entry_ts_ms"]]
        summary.append({"entry_method":key[0],"family":key[1],"asset":key[2],"side":key[3],"stop_model":key[4],"target_model":key[5],
          "candidate_rows":len(items),"status_counts":dict(sorted(counts.items())),
          "overlap_clusters_evaluated":len(cgroups),
          "clusters_with_same_bar_ambiguity":sum("SAME_BAR_STOP_TARGET_AMBIGUOUS" in v for _,v in cgroups),
          "clusters_with_stop_event":sum(any(s.startswith("STOP_") for s in v) for _,v in cgroups),
          "clusters_with_target_event":sum(any(s.startswith("TARGET_") for s in v) for _,v in cgroups),
          "event_delay_minutes_p50":median(event_delays) if event_delays else None})
    report={"audit_id":"PHASE3_STOP_TARGET_1M_PATH_FEASIBILITY_V1","status":"CONSERVATIVE_OHLC_PATH_FEASIBILITY_ONLY",
      "geometry_rows":len(geom),"eligible_candidates":len(eligible),"max_horizon_minutes":240,"summary_groups":len(summary),"summary":summary,
      "limitations":["OHLC cannot establish intrabar order when stop and target occur in one candle","stop touch does not specify execution price or slippage; target touch does not guarantee limit fill","gap-through stop is labelled separately; no assumed fill price","candidate and cluster observations are dependent","no PnL, win rate, expectancy, drawdown, profitability or strategy selection","Gate 0 remains CONDITIONAL HOLD"]}
    (out_dir/"phase3_stop_target_path_summary_v1.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"geometry_rows":len(geom),"path_rows":len(out),"summary_groups":len(summary)},indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--geometry",type=Path,required=True); p.add_argument("--ledger",type=Path,required=True); p.add_argument("--data-dir",type=Path,required=True); p.add_argument("--out-dir",type=Path,required=True); a=p.parse_args()
    run(a.geometry,a.ledger,a.data_dir,a.out_dir)