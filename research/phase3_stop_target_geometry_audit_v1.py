#!/usr/bin/env python3
"""Predeclared structural stop/target geometry; no stop/target hit simulation or PnL."""
from __future__ import annotations
import argparse, csv, hashlib, json, math, subprocess, sys
from collections import defaultdict
from pathlib import Path
from statistics import median
sys.path.insert(0, str(Path(__file__).resolve().parent))
import phase3_entry_rule_opportunity_audit_v1 as entry

ASSETS=("BTC","ETH","SOL","DOGE","AVAX")
ELIGIBLE="ELIGIBLE_FOR_FURTHER_VALIDATION"
LEDGER_ROWS=4947
ELIGIBLE_ROWS=2856
DISPOSITIONS={"ELIGIBLE_FOR_FURTHER_VALIDATION":2856,"REJECTED":1884,"EXPIRED":207}
METHODS=("E0_IMMEDIATE_1M","E3_3M_CONFIRM","E3_5M_CONFIRM")

def stop_levels(row, sig):
    side=row["side"]; family=row["family"]; boundary_side=row["boundary_side"]
    lower=float(row["frozen_lower_boundary"]); upper=float(row["frozen_upper_boundary"])
    signal_extreme=sig["low"] if side=="LONG" else sig["high"]
    if family=="SUPPORT_REJECTION" or (family=="FAILED_BREAKOUT_REVERSAL" and boundary_side=="LOWER"):
        invalidation=lower
    elif family=="RESISTANCE_REJECTION" or (family=="FAILED_BREAKOUT_REVERSAL" and boundary_side=="UPPER"):
        invalidation=upper
    elif family=="BREAKOUT_CONTINUATION":
        invalidation=upper if boundary_side=="UPPER" else lower
    else:
        raise ValueError("unknown family "+family)
    # Outer is the farther of the two predeclared structural references.
    outer=min(signal_extreme,invalidation) if side=="LONG" else max(signal_extreme,invalidation)
    return {"SIGNAL_EXTREME":signal_extreme,"FAMILY_INVALIDATION_BOUNDARY":invalidation,"OUTER_OF_BOTH":outer}

def target_levels(row):
    lo=float(row["frozen_lower_boundary"]); hi=float(row["frozen_upper_boundary"])
    midpoint=(lo+hi)/2.0
    side=row["side"]; family=row["family"]; bside=row["boundary_side"]
    out={"RANGE_MIDPOINT":midpoint,"OPPOSITE_RANGE_BOUNDARY":hi if side=="LONG" else lo}
    if family=="BREAKOUT_CONTINUATION":
        width=hi-lo
        out["ONE_RANGE_WIDTH_MEASURED_MOVE"]=(hi+width if side=="LONG" and bside=="UPPER"
                                                else lo-width if side=="SHORT" and bside=="LOWER"
                                                else None)
    return out

def geometry(entry_price, side, stop, target):
    if not all(math.isfinite(x) and x>0 for x in (entry_price,stop,target)):
        return {"status":"INVALID_NONPOSITIVE_PRICE","risk_bps":None,"reward_bps":None,"reward_risk":None}
    risk=(entry_price-stop) if side=="LONG" else (stop-entry_price)
    reward=(target-entry_price) if side=="LONG" else (entry_price-target)
    if risk<=0:
        return {"status":"STOP_NOT_BEYOND_ENTRY","risk_bps":None,"reward_bps":None,"reward_risk":None}
    if reward<=0:
        return {"status":"TARGET_NOT_FAVOURABLE_FROM_ENTRY","risk_bps":risk/entry_price*1e4,
                "reward_bps":None,"reward_risk":None}
    return {"status":"VALID_GEOMETRY_ONLY","risk_bps":risk/entry_price*1e4,
            "reward_bps":reward/entry_price*1e4,"reward_risk":reward/risk}

def pct(values,p):
    vals=sorted(x for x in values if x is not None and math.isfinite(x))
    if not vals:return None
    pos=(len(vals)-1)*p/100; a=math.floor(pos); b=math.ceil(pos)
    return vals[a] if a==b else vals[a]*(b-pos)+vals[b]*(pos-a)

def run(ledger_path,data_dir,out_dir):
    out_dir.mkdir(parents=True,exist_ok=True)
    with ledger_path.open(newline="",encoding="utf-8") as f: ledger=list(csv.DictReader(f))
    counts={}
    for r in ledger: counts[r.get("candidate_status","MISSING")]=counts.get(r.get("candidate_status","MISSING"),0)+1
    if len(ledger)!=LEDGER_ROWS or counts!=DISPOSITIONS: raise ValueError(f"ledger population mismatch: {len(ledger)} {counts}")
    eligible=[r for r in ledger if r["candidate_status"]==ELIGIBLE]
    if len(eligible)!=ELIGIBLE_ROWS or len({r["candidate_id"] for r in eligible})!=ELIGIBLE_ROWS:
        raise ValueError("eligible candidate identity/count mismatch")
    bars={a:entry.MinuteBars(data_dir/f"{a}_USDT_USDT_1m.csv") for a in ASSETS}
    manifest={}
    for a,b in bars.items():
        rel=(data_dir/f"{a}_USDT_USDT_1m.csv").resolve().relative_to(Path.cwd().resolve()).as_posix()
        manifest[a]={"path":rel,"git_blob_id":subprocess.check_output(["git","rev-parse",f"HEAD:{rel}"],text=True).strip(),
                     "sha256":b.sha256,"rows":len(b.ts)}
    rows=[]
    for r in eligible:
        a=r["asset"]
        if a not in bars: raise ValueError("unexpected asset "+a)
        b=bars[a]; available=int(r["signal_available_at_ts_ms"])
        if int(r["first_eligible_execution_bar_open_ts_ms"])!=available: raise ValueError("first eligible mismatch")
        sig=entry.signal_ohlc(b,r); start=b.index(available)
        if start>=len(b.ts) or b.ts[start]!=available: raise ValueError("missing availability bar")
        refs={"E0_IMMEDIATE_1M":(available,b.open[start])}
        for mins in (3,5):
            raw=entry.confirmation_entry(b,r,sig["close"],start,mins)
            if raw["entry_ts_ms"] is not None: refs[f"E3_{mins}M_CONFIRM"]=(raw["entry_ts_ms"],raw["entry_price"])
        stops=stop_levels(r,sig); targets=target_levels(r)
        for method in METHODS:
            if method not in refs:
                rows.append({"candidate_id":r["candidate_id"],"source_event_id":r["source_event_id"],
                    "overlap_cluster_id":r["overlap_cluster_id"],"repeated_signal_group_id":r["repeated_signal_group_id"],
                    "asset":a,"family":r["family"],"side":r["side"],"boundary_side":r["boundary_side"],
                    "entry_method":method,"entry_ts_ms":None,"entry_price":None,"stop_model":"NOT_EVALUATED_NO_CONFIRMATION",
                    "target_model":"NOT_EVALUATED_NO_CONFIRMATION","stop_price":None,"target_price":None,
                    "geometry_status":"NO_ENTRY_REFERENCE","risk_bps":None,"reward_bps":None,"reward_risk":None})
                continue
            ts,price=refs[method]
            for sm,sp in stops.items():
                for tm,tp in targets.items():
                    if tp is None: status={"status":"NOT_APPLICABLE_TARGET_FAMILY"}
                    else: status=geometry(price,r["side"],sp,tp)
                    rows.append({"candidate_id":r["candidate_id"],"source_event_id":r["source_event_id"],
                        "overlap_cluster_id":r["overlap_cluster_id"],"repeated_signal_group_id":r["repeated_signal_group_id"],
                        "asset":a,"family":r["family"],"side":r["side"],"boundary_side":r["boundary_side"],
                        "entry_method":method,"entry_ts_ms":ts,"entry_price":price,"stop_model":sm,"target_model":tm,
                        "stop_price":sp,"target_price":tp,"geometry_status":status["status"],
                        "risk_bps":status.get("risk_bps"),"reward_bps":status.get("reward_bps"),
                        "reward_risk":status.get("reward_risk")})
    outcsv=out_dir/"phase3_stop_target_geometry_by_candidate_v1.csv"
    with outcsv.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    groups=defaultdict(list); clusters=defaultdict(list)
    for x in rows:
        key=(x["entry_method"],x["family"],x["asset"],x["side"],x["stop_model"],x["target_model"])
        groups[key].append(x)
        if x["geometry_status"]=="VALID_GEOMETRY_ONLY":
            clusters[key+(x["overlap_cluster_id"],)].append(x["reward_risk"])
    summary=[]
    for key,items in sorted(groups.items()):
        valid=[x for x in items if x["geometry_status"]=="VALID_GEOMETRY_ONLY"]
        risks=[x["risk_bps"] for x in valid]; rewards=[x["reward_bps"] for x in valid]; rr=[x["reward_risk"] for x in valid]
        cluster_medians=[median(v) for k,v in clusters.items() if k[:-1]==key and v]
        summary.append({"entry_method":key[0],"family":key[1],"asset":key[2],"side":key[3],
            "stop_model":key[4],"target_model":key[5],"rows":len(items),
            "status_counts":{s:sum(x["geometry_status"]==s for x in items) for s in sorted({x["geometry_status"] for x in items})},
            "valid_geometry_n":len(valid),"risk_bps_p50":pct(risks,50),"risk_bps_p90":pct(risks,90),
            "reward_bps_p50":pct(rewards,50),"reward_risk_p50":pct(rr,50),"reward_risk_p90":pct(rr,90),
            "overlap_clusters_with_valid_geometry":len(cluster_medians),
            "cluster_median_reward_risk_p50":pct(cluster_medians,50),
            "cluster_median_reward_risk_p90":pct(cluster_medians,90)})
    report={"audit_id":"PHASE3_STRUCTURAL_STOP_TARGET_GEOMETRY_V1","status":"DESCRIPTIVE_GEOMETRY_ONLY",
        "candidate_artifact_id":15265023491,"candidate_artifact_zip_sha256":"0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935",
        "ledger_rows":len(ledger),"disposition_counts":counts,"eligible_candidates":len(eligible),
        "candidate_method_stop_target_rows":len(rows),"entry_methods":list(METHODS),
        "stop_definitions":{"SIGNAL_EXTREME":"signal candle low for LONG / high for SHORT",
            "FAMILY_INVALIDATION_BOUNDARY":"frozen boundary consistent with family invalidation contract",
            "OUTER_OF_BOTH":"farther adverse of signal extreme and family invalidation boundary"},
        "target_definitions":{"RANGE_MIDPOINT":"midpoint of frozen lower/upper boundaries",
            "OPPOSITE_RANGE_BOUNDARY":"opposite frozen boundary in trade direction",
            "ONE_RANGE_WIDTH_MEASURED_MOVE":"one frozen range width beyond breakout boundary; breakout continuation only"},
        "source_manifest":manifest,"summary":summary,
        "limitations":["geometry only; no stop/target hit simulation, intrabar path ordering, fill, PnL, win rate, expectancy or profitability",
            "E0/E3 are OHLC reference prices, not verified exchange fills",
            "no-touch E1/E2 limit references are excluded because touch is not a fill",
            "candidate rows and clusters are dependent; cluster summaries are descriptive",
            "no parameter selection; Gate 0 remains CONDITIONAL HOLD"]}
    (out_dir/"phase3_stop_target_geometry_summary_v1.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"eligible":len(eligible),"rows":len(rows),"summary_groups":len(summary),
        "output_csv":str(outcsv),"report":"phase3_stop_target_geometry_summary_v1.json"},indent=2))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--ledger",type=Path,required=True);p.add_argument("--data-dir",type=Path,required=True);p.add_argument("--out-dir",type=Path,required=True)
    a=p.parse_args();run(a.ledger,a.data_dir,a.out_dir)
if __name__=="__main__": main()
