#!/usr/bin/env python3
"""Fixed-protocol calendar-quarter and overlap-cluster robustness description."""
import argparse, csv, json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

EXPECTED_COHORT=563
EXPECTED_PATH_ROWS=46698
FAMILY="RESISTANCE_REJECTION"
METHOD="E3_3M_CONFIRM"
STOP="OUTER_OF_BOTH"
TARGET="RANGE_MIDPOINT"
ASSETS=("BTC","ETH","SOL","DOGE","AVAX")
STATUS_MAP={
 "STOP_TOUCHED_EXECUTION_UNRESOLVED":"STOP_FIRST",
 "TARGET_TOUCHED_FILL_UNRESOLVED":"TARGET_FIRST",
 "NO_TOUCH_BY_WINDOW_END":"NO_BARRIER",
 "EXPIRED_NO_TOUCH":"NO_BARRIER",
 "SAME_BAR_STOP_TARGET_AMBIGUOUS":"AMBIGUOUS",
}

def read_csv(path):
 with Path(path).open(newline="",encoding="utf-8") as f: return list(csv.DictReader(f))

def quarter(ts_ms):
 d=datetime.fromtimestamp(int(ts_ms)/1000,tz=timezone.utc)
 return f"{d.year}-Q{(d.month-1)//3+1}"

def write_csv(path,rows):
 if not rows: raise ValueError(f"empty output: {path}")
 with Path(path).open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def run(ledger_path,path_path,out_dir):
 ledger=read_csv(ledger_path); paths=read_csv(path_path)
 if len(paths)!=EXPECTED_PATH_ROWS: raise ValueError(f"path row count {len(paths)} != {EXPECTED_PATH_ROWS}")
 eligible=[r for r in ledger if r["family"]==FAMILY and r["candidate_status"]=="ELIGIBLE_FOR_FURTHER_VALIDATION"]
 if len(eligible)!=EXPECTED_COHORT: raise ValueError(f"frozen resistance cohort {len(eligible)} != {EXPECTED_COHORT}")
 ids={r["candidate_id"] for r in eligible}
 if len(ids)!=EXPECTED_COHORT: raise ValueError("duplicate eligible candidate IDs")
 cluster_members=defaultdict(list)
 for r in eligible: cluster_members[r["overlap_cluster_id"]].append(r)
 cluster_quarter={}
 for cid,members in cluster_members.items():
  assets={x["asset"] for x in members}
  if len(assets)!=1: raise ValueError(f"overlap cluster crosses assets: {cid}")
  cluster_quarter[cid]=quarter(min(int(x["signal_candle_open_ts_ms"]) for x in members))
 assigned={r["candidate_id"]:cluster_quarter[r["overlap_cluster_id"]] for r in eligible}
 cross_boundary=0
 for cid,members in cluster_members.items():
  qset={quarter(r["signal_candle_open_ts_ms"]) for r in members}
  if len(qset)>1: cross_boundary+=len(members)
 cohort_q=defaultdict(list)
 for r in eligible: cohort_q[assigned[r["candidate_id"]]].append(r)
 cohort_rows=[]; quarter_eligible={}
 for q,members in sorted(cohort_q.items()):
  per_asset={}
  for a in ASSETS:
   ar=[r for r in members if r["asset"]==a]
   per_asset[a]={"eligible_candidates":len(ar),"clusters":len({r["overlap_cluster_id"] for r in ar})}
  qualified_assets=sum(v["eligible_candidates"]>=5 and v["clusters"]>=3 for v in per_asset.values())
  ok=len(members)>=50 and len({r["overlap_cluster_id"] for r in members})>=20 and qualified_assets>=4
  quarter_eligible[q]=ok
  cohort_rows.append({"quarter_utc":q,"segment_status":"ELIGIBLE_FOR_POOLED_OUTCOME_DESCRIPTION" if ok else "COVERAGE_ONLY","eligible_candidates":len(members),"overlap_clusters":len({r["overlap_cluster_id"] for r in members}),"assets_meeting_cohort_coverage":qualified_assets,"asset_coverage_json":json.dumps(per_asset,sort_keys=True)})
 # Strictly select the single predeclared geometry.
 selected=[r for r in paths if r["candidate_id"] in ids and r["family"]==FAMILY and r["entry_method"]==METHOD and r["stop_model"]==STOP and r["target_model"]==TARGET]
 by_id={}
 for r in selected:
  if r["candidate_id"] in by_id: raise ValueError("duplicate candidate in frozen geometry: "+r["candidate_id"])
  by_id[r["candidate_id"]]=r
 outcome_rows=[]
 for cid,r in by_id.items():
  if r["geometry_status"]!="VALID_GEOMETRY_ONLY": continue
  status=r["status"]
  if status not in STATUS_MAP: raise ValueError("unmapped path status: "+status)
  outcome_rows.append({"candidate_id":cid,"source_event_id":r["source_event_id"],"overlap_cluster_id":r["overlap_cluster_id"],"quarter_utc":assigned[cid],"asset":r["asset"],"side":r["side"],"first_event_state":STATUS_MAP[status],"raw_status":status,"entry_ts_ms":r["entry_ts_ms"],"event_ts_ms":r["event_ts_ms"],"bars_scanned":r["bars_scanned"]})
 if len(outcome_rows)!=490: raise ValueError(f"valid primary geometry rows {len(outcome_rows)} != 490")
 cluster_groups=defaultdict(list)
 for r in outcome_rows: cluster_groups[(r["quarter_utc"],r["asset"],r["side"],r["overlap_cluster_id"])].append(r)
 cluster_rows=[]
 for (q,a,s,cid),members in sorted(cluster_groups.items()):
  states={r["first_event_state"] for r in members}
  state=next(iter(states)) if len(states)==1 else "MIXED"
  cluster_rows.append({"quarter_utc":q,"asset":a,"side":s,"overlap_cluster_id":cid,"candidate_count":len(members),"cluster_state":state,"stop_first_candidates":sum(r["first_event_state"]=="STOP_FIRST" for r in members),"target_first_candidates":sum(r["first_event_state"]=="TARGET_FIRST" for r in members),"no_barrier_candidates":sum(r["first_event_state"]=="NO_BARRIER" for r in members)})
 # Candidate and cluster outcomes per quarter × asset × side.
 cells=[]
 for q in sorted(cohort_q):
  for a in ASSETS:
   for side in ("LONG","SHORT"):
    cr=[r for r in outcome_rows if r["quarter_utc"]==q and r["asset"]==a and r["side"]==side]
    cl=[r for r in cluster_rows if r["quarter_utc"]==q and r["asset"]==a and r["side"]==side]
    counts=Counter(r["first_event_state"] for r in cr); ccounts=Counter(r["cluster_state"] for r in cl)
    candidates=len(cr); clusters=len(cl); low=candidates<5 or clusters<3
    cells.append({"quarter_utc":q,"asset":a,"side":side,"valid_geometry_candidates":candidates,"represented_clusters":clusters,"coverage":"LOW_COVERAGE" if low else "REPORTABLE_DESCRIPTIVELY","stop_first":counts["STOP_FIRST"],"target_first":counts["TARGET_FIRST"],"no_barrier":counts["NO_BARRIER"],"ambiguous":counts["AMBIGUOUS"],"stop_pct":round(100*counts["STOP_FIRST"]/candidates,2) if candidates else None,"target_pct":round(100*counts["TARGET_FIRST"]/candidates,2) if candidates else None,"cluster_stop_first":ccounts["STOP_FIRST"],"cluster_target_first":ccounts["TARGET_FIRST"],"cluster_no_barrier":ccounts["NO_BARRIER"],"cluster_mixed":ccounts["MIXED"],"clusters_with_any_target_first":sum(r["target_first_candidates"]>0 for r in cl)})
 quarter_rows=[]
 for q in sorted(cohort_q):
  eligible_assets=[]
  for a in ASSETS:
   cr=[r for r in outcome_rows if r["quarter_utc"]==q and r["asset"]==a]
   cl=[r for r in cluster_rows if r["quarter_utc"]==q and r["asset"]==a]
   if len(cr)>=5 and len(cl)>=3: eligible_assets.append(a)
  covered=[r for r in outcome_rows if r["quarter_utc"]==q and r["asset"] in eligible_assets]
  covered_clusters=[r for r in cluster_rows if r["quarter_utc"]==q and r["asset"] in eligible_assets]
  target_assets={r["asset"] for r in covered if r["first_event_state"]=="TARGET_FIRST"}
  target_cluster_assets={r["asset"] for r in covered_clusters if r["target_first_candidates"]>0}
  direction=(quarter_eligible[q] and len(eligible_assets)>=4 and len(target_assets)>=4 and len(target_cluster_assets)>=3)
  quarter_rows.append({"quarter_utc":q,"cohort_segment_eligible":quarter_eligible[q],"valid_geometry_candidates":sum(r["quarter_utc"]==q for r in outcome_rows),"represented_clusters":len({r["overlap_cluster_id"] for r in cluster_rows if r["quarter_utc"]==q}),"assets_meeting_outcome_coverage":len(eligible_assets),"assets_with_target_first_candidates":len(target_assets),"assets_with_target_first_clusters":len(target_cluster_assets),"directionally_consistent_by_frozen_rule":direction,"interpretation":"DIRECTIONALLY_CONSISTENT_DESCRIPTIVELY" if direction else ("COVERAGE_LIMITED" if not quarter_eligible[q] or len(eligible_assets)<4 else "NOT_DIRECTIONALLY_CONSISTENT_BY_FROZEN_RULE")})
 # Global segment summary and exact attrition.
 out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
 write_csv(out/"phase3_resistance_rejection_quarter_coverage_v1.csv",cohort_rows)
 write_csv(out/"phase3_resistance_rejection_candidate_outcomes_v1.csv",outcome_rows)
 write_csv(out/"phase3_resistance_rejection_cluster_outcomes_v1.csv",cluster_rows)
 write_csv(out/"phase3_resistance_rejection_quarter_asset_side_v1.csv",cells)
 write_csv(out/"phase3_resistance_rejection_quarter_summary_v1.csv",quarter_rows)
 report={"audit_id":"PHASE3_RESISTANCE_REJECTION_ROBUSTNESS_V1","status":"PREDECLARED_ROBUSTNESS_DESCRIPTION_COMPLETE","frozen_protocol":"docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_robustness_protocol_v1.md","cohort":{"eligible_candidates":len(eligible),"overlap_clusters":len(cluster_members),"assets":list(ASSETS),"candidate_ids_unchanged":True},"fixed_scenario":{"entry_method":METHOD,"stop_model":STOP,"target_model":TARGET,"valid_geometry_candidates":len(outcome_rows),"valid_geometry_statuses":dict(Counter(r["first_event_state"] for r in outcome_rows))},"time_assignment":{"unit":"UTC calendar quarter","cluster_anchor":"earliest signal_candle_open_ts_ms within each eligible resistance-rejection overlap cluster","candidates_in_clusters_crossing_calendar_quarter":cross_boundary,"quarters":quarter_rows},"coverage_rules":{"minimum_candidates":50,"minimum_clusters":20,"minimum_assets":4,"per_asset_minimum_candidates":5,"per_asset_minimum_clusters":3,"minimum_valid_outcome_candidates_per_asset_segment":5,"minimum_valid_outcome_clusters_per_asset_segment":3},"global_temporal_robustness":"DESCRIPTIVELY_SUPPORTED" if sum(r["directionally_consistent_by_frozen_rule"] for r in quarter_rows)>=3 else "UNRESOLVED","limitations":["OHLC first-bar touches are not verified fills or intrabar ordering","Only fixed E3 3m, midpoint target and OUTER_OF_BOTH stop scenario is included","Candidate and overlap-cluster outcomes are descriptive and dependent; no significance tests or confidence intervals","No PnL, costs, expectancy, realized R, drawdown, profitability or live-readiness claims","Partial 2026-Q4 must not be interpreted as a full quarter","No new data, candidates, parameter changes, fee/funding/L2 audit or OOS tuning"],"next_step":"Stop this robustness branch after interpretation. Decide whether the research-only Phase 3 scope is sufficient for formal closeout; do not add further variations."}
 (out/"phase3_resistance_rejection_robustness_summary_v1.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 print(json.dumps({"status":report["status"],"global_temporal_robustness":report["global_temporal_robustness"],"quarters":quarter_rows},indent=2))

if __name__=="__main__":
 p=argparse.ArgumentParser(); p.add_argument("--ledger-csv",type=Path,required=True); p.add_argument("--path-csv",type=Path,required=True); p.add_argument("--out-dir",type=Path,required=True); a=p.parse_args(); run(a.ledger_csv,a.path_csv,a.out_dir)
