#!/usr/bin/env python3
"""Read-only full historical replay of the Phase 3 breakout observer."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd

ASSETS=("BTC","ETH","SOL","DOGE","AVAX")
G004_RAW_SHA256="d8c5958f74b4fe4b75b876eb057642a2dae56167c7fc616764d170983901df20"
G004_THRESHOLDS_SHA256="39bc0a66112bdce96282a46ef9caac82765131d0ff36ee9e722497bd5c908b0d"
G005_MANIFEST_ID="8458ca73f07db7d3ff4517123dd0d6b33acb39e99174ecd39056b585a9988c82"
EXPECTED_COHORTS={"STRICT_P25":794,"BROAD_ONLY":244,"REGIME_INELIGIBLE":1306,"ABOVE_BROAD_THRESHOLD":255,"THRESHOLD_WARMUP":262}
EXPECTED_SHA256={
"reports/sideways_boundary_events_historical_v1/boundary_tests_historical_v1.csv":"a58060c7699e8c7be27b0551ec6fd88bf6a97eb0a943e2228f62b981fab7019b",
"reports/sideways_phase3_research_archive_v1/episode_retest_anatomy_v1/event_anatomy_v1.csv":"d808f3f93848bd9063b368ca7435798c7b06fb2c6144192b7bf8bbe854392261",
"reports/sideways_detector_original_v1/BTC_features_original_v1.csv":"c8c3bbb2e3942eb22dc78fae8f310ce8dd9963f58b3865500ea8225bc55c395f",
"reports/sideways_detector_original_v1/ETH_features_original_v1.csv":"88a0131775977bf30c914be5118c7998dd1570f1b42340a4201477b5388bfb44",
"reports/sideways_detector_original_v1/SOL_features_original_v1.csv":"d8766f8071d48c77fa7bd7dbe5b5f8f787b886f0ba74d06238b27b1e6f409228",
"reports/sideways_detector_original_v1/DOGE_features_original_v1.csv":"f8b4e60a0feb1784521694ffd7008ca8a7b806c260b9cc3f8c8ee020f6c2d05f",
"reports/sideways_detector_original_v1/AVAX_features_original_v1.csv":"d5394e5fce3a642a452a854101c6b60a7012e2a257a13867bfe2cd74f7bc87cf",
"reports/phase3_breakout_lifecycle_v1_1/breakout_lifecycle_events_v1_1.csv":"d47cc0c480f5175c7c07bc09b3878d00f30e847223df5aee517435bd6216c861"}
SOURCE_PATHS=[
"data/market_1m/BTC_USDT_USDT_1m.csv","data/market_1m/ETH_USDT_USDT_1m.csv",
"data/market_1m/SOL_USDT_USDT_1m.csv","data/market_1m/DOGE_USDT_USDT_1m.csv",
"data/market_1m/AVAX_USDT_USDT_1m.csv",*EXPECTED_SHA256.keys()]
KEYS=["asset","direction","signal_time_ms","context_snapshot_ms"]

def sha256(path):
 h=hashlib.sha256()
 with Path(path).open("rb") as f:
  for chunk in iter(lambda:f.read(1<<20),b""): h.update(chunk)
 return h.hexdigest()
def fail(message): raise RuntimeError("OBSERVER HISTORICAL REPLAY FAIL-CLOSED: "+message)
def load_g004(root):
 path=root/"research/phase3_g0_04_causal_breakout_reconstruction_v1.py"
 spec=importlib.util.spec_from_file_location("g004_reconstruction",path)
 if spec is None or spec.loader is None: fail("cannot import G0-04 reconstruction")
 mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
def verify_g005_sources(root):
 audit={}
 for rel,expected in EXPECTED_SHA256.items():
  path=root/rel
  if not path.is_file(): fail(f"missing pinned G0-05 source: {rel}")
  actual=sha256(path)
  if actual!=expected: fail(f"SHA-256 mismatch for {rel}: {actual}")
  audit[rel]={"sha256":actual,"bytes":path.stat().st_size}
 return audit
def ms(ts): return int(ts.value//1_000_000)

def replay_asset(g004,asset,minute,observer_cls):
 b15=g004.bars(minute,"15min",15); b4=g004.bars(minute,"4h",240)
 legacy=g004.historical_breakout_context(b4); z=g004.joined15(b15,legacy)
 coverage=z.groupby("snapshot").size(); full=coverage[coverage==16].index
 finite=legacy.dropna(subset=["upper","lower","channel_width","efficiency","overlap"])
 prior_clock=finite.loc[finite.index.isin(full)].sort_index()
 thresholds,_=g004.thresholds(finite,z,asset)
 selected=thresholds[(thresholds.policy=="EXPANDING_PRIOR")&(thresholds.population=="UNIQUE_4H_FEATURE_ROWS")].copy()
 if selected.snapshot_ms.duplicated().any(): fail(f"{asset}: duplicate threshold snapshots")
 threshold_by_snapshot=selected.set_index("snapshot_ms").to_dict("index")
 observer=observer_cls(asset)
 for row in z.itertuples(index=False):
  if pd.isna(row.snapshot): continue
  if pd.isna(row.upper) or pd.isna(row.lower) or pd.isna(row.channel_width): continue
  snapshot_ms=ms(row.snapshot); available_ms=ms(row.signal_time)
  if not snapshot_ms<=available_ms<snapshot_ms+g004.H4: fail(f"{asset}: context outside validity interval")
  prior=prior_clock.index[prior_clock.index<row.snapshot]; prior_count=len(prior)
  threshold=threshold_by_snapshot.get(snapshot_ms)
  if prior_count<g004.WARMUP:
   if threshold is not None: fail(f"{asset}: threshold exists before warmup")
   p25=p40=start=end=None
  else:
   if threshold is None: fail(f"{asset}: mature snapshot lacks threshold")
   if int(threshold["prior_context_count"])!=prior_count: fail(f"{asset}: prior count mismatch")
   p25=float(threshold["p25"]); p40=float(threshold["p40"])
   start=int(threshold["first_prior_context_ms"]); end=int(threshold["last_prior_context_ms"])
   if end>=snapshot_ms: fail(f"{asset}: calibration not strictly prior")
  optional=lambda x: None if pd.isna(x) else float(x)
  context={
   "snapshot_ms":snapshot_ms,"snapshot_next_available_ts_ms":snapshot_ms+g004.H4,
   "upper":float(row.upper),"lower":float(row.lower),"channel_width_pct":float(row.channel_width),
   "efficiency":optional(row.efficiency),"overlap":optional(row.overlap),
   "threshold_p25":p25,"threshold_p40":p40,"threshold_policy_id":"EXPANDING_PRIOR",
   "threshold_population_id":"UNIQUE_4H_FEATURE_ROWS","threshold_prior_observation_count":prior_count,
   "threshold_calibration_start_ts_ms":start,"threshold_calibration_end_ts_ms":end,
   "source_sha256_manifest_id":G005_MANIFEST_ID,"source_file_paths":SOURCE_PATHS}
  bar={"ts":available_ms-g004.M1*15,"open":float(row.open),"high":float(row.high),
       "low":float(row.low),"close":float(row.close),"available_at_ts_ms":available_ms,
       "component_minute_count":15}
  observer.observe(bar,context)
 if observer.gap_count: fail(f"{asset}: {observer.gap_count} unexplained 15m gaps")
 return observer.events,{"asset":asset,"minute_rows_common":len(minute),"bars_15m":len(b15),
  "bars_4h":len(b4),"fully_covered_contexts":len(prior_clock),"observer_gaps":observer.gap_count,
  "raw_events":len(observer.events)}

def compare_reference(events,reference):
 observed=pd.DataFrame(events)
 if len(observed)!=2861 or len(reference)!=2861: fail(f"raw rows differ: observer={len(observed)}, G0-04={len(reference)}")
 if observed.duplicated(KEYS).any() or reference.duplicated(KEYS).any(): fail("duplicate raw identity")
 left=observed.set_index(KEYS).sort_index(); right=reference.set_index(KEYS).sort_index()
 if not left.index.equals(right.index):
  fail(f"raw identity mismatch: missing={len(right.index.difference(left.index))}, extra={len(left.index.difference(right.index))}")
 fields=[("frozen_upper_boundary","upper"),("frozen_lower_boundary","lower"),
         ("channel_width_pct","channel_width_pct"),("efficiency","efficiency"),("overlap","overlap")]
 for a,b in fields:
  x=pd.to_numeric(left[a],errors="coerce").to_numpy(float); y=pd.to_numeric(right[b],errors="coerce").to_numpy(float)
  if not np.isclose(x,y,rtol=0,atol=1e-9,equal_nan=True).all(): fail(f"field mismatch {a}/{b}")
 cohorts=Counter(x["causal_cohort_label"] for x in events)
 if dict(cohorts)!=EXPECTED_COHORTS: fail(f"cohort counts mismatch: {dict(cohorts)}")
 if sum(cohorts.values())!=2861: fail("cohort total is not 2,861")
 expected_sol={
  ("LOWER",int(pd.Timestamp("2025-10-22T18:15:00Z").timestamp()*1000)),
  ("LOWER",int(pd.Timestamp("2025-10-22T19:30:00Z").timestamp()*1000))}
 sol={(x["direction"],x["signal_time_ms"]):x for x in events if x["asset"]=="SOL"}
 for key in expected_sol:
  event=sol.get(key)
  if event is None: fail(f"known SOL warmup event missing: {key}")
  if event["causal_cohort_label"]!="THRESHOLD_WARMUP": fail(f"known SOL warmup misclassified: {key}")
  if event["efficiency"] is not None or event["overlap"] is not None: fail(f"known SOL warmup metrics not null: {key}")
 return {"raw_identity_match":2861,"raw_identity_missing":0,"raw_identity_extra":0,
  "cohort_counts":dict(sorted(cohorts.items())),"known_sol_joint_null_warmup_events":2,
  "numeric_fields_checked":[x[0] for x in fields]}

def run(root,out,artifact_dir):
 root=root.resolve(); artifact_dir=artifact_dir.resolve(); out.mkdir(parents=True,exist_ok=True)
 g004=load_g004(root); source_audit=verify_g005_sources(root)
 g004_out=out/"g004_reference"; g004.run(root,g004_out)
 raw_path=g004_out/"unique_raw_crossing_events_with_six_variants.csv"
 threshold_path=g004_out/"causal_thresholds_by_context.csv"
 artifact_raw=next(iter(artifact_dir.rglob("unique_raw_crossing_events_with_six_variants.csv")),None)
 artifact_thresholds=next(iter(artifact_dir.rglob("causal_thresholds_by_context.csv")),None)
 if artifact_raw is None or artifact_thresholds is None: fail("accepted G0-04 artifact is missing required reference ledgers")
 if sha256(artifact_raw)!=G004_RAW_SHA256: fail("accepted artifact raw ledger SHA mismatch")
 if sha256(artifact_thresholds)!=G004_THRESHOLDS_SHA256: fail("accepted artifact threshold ledger SHA mismatch")
 if sha256(raw_path)!=G004_RAW_SHA256: fail("rebuilt G0-04 raw ledger differs from accepted artifact")
 if sha256(threshold_path)!=G004_THRESHOLDS_SHA256: fail("rebuilt G0-04 threshold ledger differs from accepted artifact")
 reference=pd.read_csv(artifact_raw)
 minutes,input_audit,common=g004.load_sources(root)
 all_events=[]; asset_audits=[]
 observer_path=root/"src/phase3_breakout_failure_observer_v1.py"
 observer_spec=importlib.util.spec_from_file_location("phase3_breakout_failure_observer_v1",observer_path)
 if observer_spec is None or observer_spec.loader is None: fail("cannot load observer module by file path")
 observer_module=importlib.util.module_from_spec(observer_spec)
 observer_spec.loader.exec_module(observer_module)
 BreakoutContinuationObserver=observer_module.BreakoutContinuationObserver
 for asset in ASSETS:
  events,audit=replay_asset(g004,asset,minutes[asset],BreakoutContinuationObserver)
  all_events.extend(events); asset_audits.append(audit)
 comparison=compare_reference(all_events,reference)
 pd.DataFrame(all_events).sort_values(KEYS).to_csv(out/"observer_historical_replay_events.csv",index=False)
 pd.DataFrame(asset_audits).to_csv(out/"asset_replay_audit.csv",index=False)
 meta={"status":"OBSERVER_FULL_HISTORICAL_REPLAY_PASS",
  "scope":"read-only descriptive replay; no candidates, orders, fills, outcomes, execution, PnL or strategy selection",
  "g005_source_manifest_id":G005_MANIFEST_ID,"g004_raw_ledger_sha256":sha256(raw_path),
  "g004_threshold_ledger_sha256":sha256(threshold_path),"input_manifest":input_audit,
  "g005_source_sha256":source_audit,"common_1m_timestamps":int(len(common)),
  "asset_audits":asset_audits,"comparison":comparison,
  "observer_code_sha256":sha256(root/"src/phase3_breakout_failure_observer_v1.py"),
  "replay_code_sha256":sha256(root/"research/phase3_observer_historical_replay_v1.py"),
  "g004_code_sha256":sha256(root/"research/phase3_g0_04_causal_breakout_reconstruction_v1.py")}
 (out/"observer_historical_replay_report.json").write_text(json.dumps(meta,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 print(meta["status"]); print(json.dumps(comparison,sort_keys=True))
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--repo-root",type=Path,default=Path(__file__).resolve().parents[1])
 p.add_argument("--output-dir",type=Path,default=Path("observer_historical_replay_output"))
 p.add_argument("--g004-artifact-dir",type=Path,required=True)
 a=p.parse_args(); run(a.repo_root,a.output_dir,a.g004_artifact_dir)
if __name__=="__main__": main()
