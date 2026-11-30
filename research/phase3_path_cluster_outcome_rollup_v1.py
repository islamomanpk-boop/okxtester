#!/usr/bin/env python3
"""Dependence-aware cluster rollup of frozen 1m path-feasibility output."""
import argparse,csv,json
from collections import Counter,defaultdict
from pathlib import Path

def classify(status):
    if status.startswith("STOP_"): return "STOP_FIRST"
    if status.startswith("TARGET_"): return "TARGET_FIRST"
    if status in ("NO_TOUCH_BY_WINDOW_END","EXPIRED_NO_TOUCH"): return "NO_TOUCH"
    return "OTHER_OR_CENSORED"

def run(input_csv,out_dir):
    out_dir.mkdir(parents=True,exist_ok=True)
    with input_csv.open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
    if len(rows)!=46698: raise ValueError("unexpected path row count: "+str(len(rows)))
    clusters=defaultdict(list)
    for r in rows:
        if r["stop_model"]!="OUTER_OF_BOTH" or r["geometry_status"]!="VALID_GEOMETRY_ONLY": continue
        key=(r["entry_method"],r["family"],r["asset"],r["side"],r["target_model"],r["overlap_cluster_id"])
        clusters[key].append(classify(r["status"]))
    per_cluster=[]; grouped=defaultdict(Counter)
    for key,states in sorted(clusters.items()):
        labels=set(states)
        cls=next(iter(labels)) if len(labels)==1 else "MIXED_WITHIN_CLUSTER"
        row={"entry_method":key[0],"family":key[1],"asset":key[2],"side":key[3],"target_model":key[4],
             "overlap_cluster_id":key[5],"candidate_rows":len(states),"cluster_first_event_class":cls}
        per_cluster.append(row); grouped[key[:2]+(key[4],)][cls]+=1
    summary=[]
    for key,c in sorted(grouped.items()):
        summary.append({"entry_method":key[0],"family":key[1],"target_model":key[2],
                        "cluster_count":sum(c.values()),"cluster_class_counts":dict(sorted(c.items()))})
    with (out_dir/"phase3_path_cluster_outcomes_v1.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(per_cluster[0])); w.writeheader(); w.writerows(per_cluster)
    report={"audit_id":"PHASE3_PATH_CLUSTER_OUTCOME_ROLLUP_V1","source_path_rows":len(rows),
            "stop_model":"OUTER_OF_BOTH","valid_geometry_cluster_groups":len(per_cluster),
            "cluster_definition":"same entry method, family, asset, side, target model and overlap_cluster_id",
            "classification":"uniform first-event class if all candidate variants in the cluster agree; otherwise MIXED_WITHIN_CLUSTER",
            "summary":summary,
            "limitations":["cluster groups are dependence-aware descriptive units, not independent statistical samples",
                           "mixed clusters retain disagreement between constituent candidate outcomes",
                           "stop/target touches are not verified fills; no PnL, win rate or profitability",
                           "only OUTER_OF_BOTH stop model included; all other stop variants remain in source artifact"]}
    (out_dir/"phase3_path_cluster_outcomes_summary_v1.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"clusters":len(per_cluster),"summary_groups":len(summary)},indent=2))

if __name__=="__main__":
 p=argparse.ArgumentParser(); p.add_argument("--input",type=Path,required=True); p.add_argument("--out-dir",type=Path,required=True); a=p.parse_args(); run(a.input,a.out_dir)