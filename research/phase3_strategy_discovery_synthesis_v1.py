#!/usr/bin/env python3
"""Reproducible Phase 3 family discovery synthesis from frozen evidence only."""
import argparse, csv, json
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED = {"entry":14280,"path":46698,"conditional":102816,"cluster_review":208}
FAMILIES = ["BREAKOUT_CONTINUATION","FAILED_BREAKOUT_REVERSAL","RESISTANCE_REJECTION","SUPPORT_REJECTION"]
ASSETS = ["BTC","ETH","SOL","DOGE","AVAX"]
TARGETS = {"BREAKOUT_CONTINUATION":"ONE_RANGE_WIDTH_MEASURED_MOVE","FAILED_BREAKOUT_REVERSAL":"RANGE_MIDPOINT","RESISTANCE_REJECTION":"RANGE_MIDPOINT","SUPPORT_REJECTION":"RANGE_MIDPOINT"}
PROVENANCE = {
 "candidate_ledger":{"artifact_id":15265023491,"zip_sha256":"0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935"},
 "entry_opportunity":{"artifact_id":15408643862,"zip_sha256":"ddc0c789fbc56f7d9343b7a22aa9ea996f42215abb61c1ece348c25df66a00e7"},
 "stop_target_path":{"artifact_id":15412151006,"zip_sha256":"8dc592fab14c1510fa178ee102d9441c4a1109d7f95b539f04c751735ee0939a"},
 "conditional_e1_e2":{"artifact_id":15448839765,"zip_sha256":"c68fab548571cd9ce544b8caac003c25a4f715d01df91e99d15b1a179a942a82"},
 "family_cluster_review":{"artifact_id":15449861660,"zip_sha256":"eeda3df0352ec983cedf1928913d14ff677b2f6148277d4239d18997a876f748"}
}

def read_csv(path):
    with Path(path).open(newline="",encoding="utf-8") as f: return list(csv.DictReader(f))

def state(status):
    if status.startswith("STOP_"): return "STOP_FIRST"
    if status.startswith("TARGET_"): return "TARGET_FIRST"
    if status in ("NO_TOUCH_BY_WINDOW_END","EXPIRED_NO_TOUCH","NO_BARRIER_BY_240M","EXPIRED_NO_BARRIER"): return "NO_BARRIER"
    if status=="SAME_BAR_STOP_TARGET_AMBIGUOUS": return "AMBIGUOUS"
    if status.startswith("CENSORED_"): return "CENSORED"
    raise ValueError("unmapped status: "+status)

def cluster_state(states):
    labels=set(states)
    return next(iter(labels)) if len(labels)==1 else "MIXED"

def grouped_path(rows, source_kind):
    candidates=defaultdict(Counter); clusters=defaultdict(list)
    for r in rows:
        method=r["entry_method"]
        if r["stop_model"]!="OUTER_OF_BOTH" or r["geometry_status"]!="VALID_GEOMETRY_ONLY": continue
        if source_kind=="E03":
            scenario="MARKET_REFERENCE_PROXY" if method=="E0_IMMEDIATE_1M" else "CONFIRMATION_REFERENCE_PROXY"
            status=r["status"]
        else:
            if r["fill_scenario"]=="UNFILLED_LOWER_BOUND": continue
            scenario=r["fill_scenario"]; status=r["path_status"]
        st=state(status); base=(method,scenario,r["family"],r["asset"],r["side"],r["target_model"])
        candidates[base][r["candidate_id"]]=st
        clusters[base+(r["overlap_cluster_id"],)].append(st)
    candidate_out=[]
    for key, vals in sorted(candidates.items()):
        method,scenario,family,asset,side,target=key; c=Counter(vals.values()); n=len(vals)
        candidate_out.append({"entry_method":method,"scenario":scenario,"family":family,"asset":asset,"side":side,"target_model":target,"candidate_count":n,"stop_first":c["STOP_FIRST"],"target_first":c["TARGET_FIRST"],"no_barrier":c["NO_BARRIER"],"ambiguous":c["AMBIGUOUS"],"censored":c["CENSORED"]})
    cluster_out=[]; cluster_summary=defaultdict(Counter)
    for key, vals in sorted(clusters.items()):
        method,scenario,family,asset,side,target,cid=key; lab=cluster_state(vals)
        cluster_summary[key[:-1]][lab]+=1
        cluster_out.append({"entry_method":method,"scenario":scenario,"family":family,"asset":asset,"side":side,"target_model":target,"overlap_cluster_id":cid,"candidate_rows":len(vals),"cluster_state":lab})
    cluster_sum=[]
    for key,c in sorted(cluster_summary.items()):
        method,scenario,family,asset,side,target=key
        cluster_sum.append({"entry_method":method,"scenario":scenario,"family":family,"asset":asset,"side":side,"target_model":target,"cluster_count":sum(c.values()),**{k.lower():c[k] for k in ["STOP_FIRST","TARGET_FIRST","NO_BARRIER","MIXED","AMBIGUOUS","CENSORED"]}})
    return candidate_out,cluster_out,cluster_sum

def write_csv(path,rows):
    if not rows: raise ValueError("refusing to write empty output: "+str(path))
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def run(entry_path,path_path,conditional_path,cluster_review_path,out_dir):
    entry=read_csv(entry_path); path=read_csv(path_path); conditional=read_csv(conditional_path); review=read_csv(cluster_review_path)
    for name,rows in [("entry",entry),("path",path),("conditional",conditional),("cluster_review",review)]:
        if len(rows)!=EXPECTED[name]: raise ValueError(f"{name} frozen row count mismatch: {len(rows)} != {EXPECTED[name]}")
    for name,rows in [("entry",entry),("path",path),("conditional",conditional)]:
        if not {r["family"] for r in rows}.issubset(FAMILIES): raise ValueError("unexpected family in "+name)
        if not {r["asset"] for r in rows}.issubset(ASSETS): raise ValueError("unexpected asset in "+name)
    family_n={f:len({r["candidate_id"] for r in entry if r["family"]==f and r["method"]=="E0_IMMEDIATE_1M"}) for f in FAMILIES}
    ec=defaultdict(Counter)
    for r in entry: ec[(r["family"],r["method"])][r["status"]]+=1
    opportunity=[]
    for (fam,method),c in sorted(ec.items()):
        opportunity.append({"family":fam,"method":method,"family_candidate_denominator":family_n[fam],"status_counts":dict(sorted(c.items())),"reference_touch_or_confirmation_count":c["REFERENCE_OPEN"]+c["TOUCH_OPPORTUNITY"]+c["CONFIRMED_REFERENCE_ENTRY"]})
    e03=[r for r in path if r["entry_method"] in ("E0_IMMEDIATE_1M","E3_3M_CONFIRM","E3_5M_CONFIRM")]
    e12=[r for r in conditional if r["entry_method"] in ("E1_SIGNAL_MIDPOINT","E2_RANGE_BOUNDARY")]
    pc,pcl,pcs=grouped_path(e03,"E03"); cc,ccl,ccs=grouped_path(e12,"E12")
    screens=[]
    for fam in FAMILIES:
        target=TARGETS[fam]
        rows=[r for r in pc if r["entry_method"]=="E3_3M_CONFIRM" and r["family"]==fam and r["target_model"]==target]
        clusters=[r for r in pcl if r["entry_method"]=="E3_3M_CONFIRM" and r["family"]==fam and r["target_model"]==target]
        n=sum(r["candidate_count"] for r in rows); totals=Counter()
        for r in rows:
            for k in ("stop_first","target_first","no_barrier","ambiguous","censored"): totals[k]+=r[k]
        cls=Counter(r["cluster_state"] for r in clusters); by_asset=[]
        for asset in ASSETS:
            ar=[r for r in rows if r["asset"]==asset]; ac=Counter()
            for r in ar:
                for k in ("stop_first","target_first","no_barrier"): ac[k]+=r[k]
            an=sum(r["candidate_count"] for r in ar); acl=Counter(r["cluster_state"] for r in clusters if r["asset"]==asset)
            by_asset.append({"asset":asset,"candidate_count":an,"stop_first":ac["stop_first"],"target_first":ac["target_first"],"no_barrier":ac["no_barrier"],"stop_pct":round(100*ac["stop_first"]/an,2) if an else None,"target_pct":round(100*ac["target_first"]/an,2) if an else None,"cluster_target_first":acl["TARGET_FIRST"],"cluster_mixed":acl["MIXED"],"cluster_count":sum(acl.values())})
        screens.append({"family":fam,"entry_method":"E3_3M_CONFIRM","target_model":target,"candidate_count":n,"stop_first":totals["stop_first"],"target_first":totals["target_first"],"no_barrier":totals["no_barrier"],"stop_pct":round(100*totals["stop_first"]/n,2) if n else None,"target_pct":round(100*totals["target_first"]/n,2) if n else None,"no_barrier_pct":round(100*totals["no_barrier"]/n,2) if n else None,"cluster_count":len(clusters),"cluster_states":dict(cls),"assets_with_target_first_clusters":sum(a["cluster_target_first"]>0 for a in by_asset),"asset_breakdown":by_asset})
    dispositions={
      "BREAKOUT_CONTINUATION":("WEAKENED / DO NOT PROMOTE","Under the fixed measured-move target and OUTER_OF_BOTH stop scenario, target-first is sparse while stop-first dominates across all five assets."),
      "FAILED_BREAKOUT_REVERSAL":("UNRESOLVED","Midpoint target-first paths appear across assets, but stop-first remains more common and candidate/cluster outcomes are mixed; no verified fills or cost-adjusted evidence."),
      "RESISTANCE_REJECTION":("FOLLOW-UP CANDIDATE","The fixed E3-3m midpoint scenario shows target-first paths across all five assets and multiple overlap clusters, with a more balanced first-event mix than the other families. This earns only a narrowly bounded follow-up, not strategy selection."),
      "SUPPORT_REJECTION":("UNRESOLVED","Midpoint target-first paths exist across assets, but the magnitude varies materially by asset and stop-first remains more common; keep the family open without promotion.")}
    for x in screens: x["disposition"]={"label":dispositions[x["family"]][0],"reason":dispositions[x["family"]][1]}
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    write_csv(out/"phase3_strategy_discovery_entry_opportunity_by_family_v1.csv",opportunity)
    write_csv(out/"phase3_strategy_discovery_candidate_path_by_asset_v1.csv",pc+cc)
    write_csv(out/"phase3_strategy_discovery_cluster_path_by_asset_v1.csv",pcl+ccl)
    write_csv(out/"phase3_strategy_discovery_cluster_summary_by_asset_v1.csv",pcs+ccs)
    report={"audit_id":"PHASE3_STRATEGY_DISCOVERY_SYNTHESIS_V1","status":"BOUNDED_EXPLORATORY_SCREEN_COMPLETE","candidate_population":{"ledger_rows":4947,"eligible_candidates":2856,"source_event_ids":2856,"overlap_clusters":855,"assets":ASSETS,"family_counts":family_n},"frozen_inputs":{"entry_rows":len(entry),"path_rows":len(path),"conditional_path_rows":len(conditional),"family_asset_cluster_review_rows":len(review),"stop_model":"OUTER_OF_BOTH","family_disposition_screen":"E3_3M_CONFIRM plus the pre-existing family target model; E0/E3 and E1/E2 remain separate in detail tables","provenance":PROVENANCE},"family_screens":screens,"entry_opportunity":opportunity,"limitations":["E0/E3 paths start at the reference-entry bar; E1/E2 scans start strictly after the touch candle and use unverified touch/penetration assumptions","OUTER_OF_BOTH is one fixed comparison stop, not a selected strategy stop","Candidate outcomes, target-model variants and overlap-cluster groups are descriptive, not independent trades or statistical samples","OHLC touches do not establish intrabar order, execution price, queue position, partial fills or verified fills","No PnL, win rate, expectancy, drawdown, profitability or live-readiness claim","No parameter optimization, OOS inspection, new data or fee/funding/L2 re-audit","Gate 0 remains CONDITIONAL HOLD; G0-03/G0-08 unresolved and G0-07/G0-09 accepted only as research limitations"],"next_research_question":"For RESISTANCE_REJECTION only, test whether the E3 confirmation plus midpoint-target gross path pattern remains stable under a predeclared time-segment and overlap-cluster robustness review, without changing candidates, entry rules, stop geometry or target geometry."}
    (out/"phase3_strategy_discovery_summary_v1.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"status":report["status"],"family_screens":screens},indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--entry-csv",type=Path,required=True); p.add_argument("--path-csv",type=Path,required=True); p.add_argument("--conditional-csv",type=Path,required=True); p.add_argument("--cluster-review-csv",type=Path,required=True); p.add_argument("--out-dir",type=Path,required=True); a=p.parse_args(); run(a.entry_csv,a.path_csv,a.conditional_csv,a.cluster_review_csv,a.out_dir)
