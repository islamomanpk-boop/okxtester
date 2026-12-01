#!/usr/bin/env python3
"""Bounded, cost-modelled Phase 3 resistance-rejection strategy test.

Uses only the frozen G0-05 eligible resistance-rejection cohort and committed
1m OHLCV. Funding is intentionally excluded and all returns are before funding.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math
from array import array
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path

ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
EXPECTED_COHORT = 563
LEDGER_ARTIFACT_ID = 15265023491
LEDGER_SHA256 = "0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935"
MINUTE = 60_000
CONFIRM_MS = 3 * MINUTE
MAX_CONFIRM_WAIT = 60 * MINUTE
MAX_HOLD = 240 * MINUTE
EXPECTED_COMMON_START = 1760950200000  # 2025-10-20 08:50 UTC
EXPECTED_COMMON_END = 1795097640000    # 2026-11-19 14:14 UTC
EXPECTED_COMMON_ROWS = 569125
FEE_RATE = 0.0005
SLIPPAGE_BPS = 2.0
RISK_FRACTION = 0.005
INITIAL_EQUITY = 1000.0
MAX_LEVERAGE = 1.0

VARIANTS = (
    {"id":"A_FIXED_075_SL_150_TP","stop":"FIXED_0_75_PCT","target":"FIXED_1_50_PCT"},
    {"id":"B_SIGNAL_HIGH_1R","stop":"SIGNAL_HIGH","target":"1R"},
    {"id":"C_SIGNAL_HIGH_1_5R","stop":"SIGNAL_HIGH","target":"1_5R"},
    {"id":"D_UPPER_BOUNDARY_1R","stop":"UPPER_BOUNDARY","target":"1R"},
    {"id":"E_UPPER_BOUNDARY_1_5R","stop":"UPPER_BOUNDARY","target":"1_5R"},
    {"id":"F_OUTER_BOTH_1R","stop":"OUTER_OF_BOTH","target":"1R"},
    {"id":"G_OUTER_BOTH_1_5R","stop":"OUTER_OF_BOTH","target":"1_5R"},
)

def sha256(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def as_int(row, key):
    v=row.get(key,"")
    if v in ("",None,"NOT_APPLICABLE"): return None
    return int(v)

class MinuteBars:
    def __init__(self,path):
        self.path=Path(path); self.sha256=sha256(path)
        self.ts=array("q"); self.o=array("d"); self.h=array("d"); self.l=array("d"); self.c=array("d")
        with self.path.open(newline="",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if not {"ts","open","high","low","close"}.issubset(reader.fieldnames or []):
                raise ValueError(f"{path}: missing OHLC columns")
            prev=None
            for n,r in enumerate(reader,2):
                ts=int(r["ts"]); o,h,l,c=(float(r[k]) for k in ("open","high","low","close"))
                if ts<=0 or not all(math.isfinite(x) and x>0 for x in (o,h,l,c)):
                    raise ValueError(f"{path}:{n}: invalid timestamp/OHLC")
                if l>min(o,c) or h<max(o,c) or l>h:
                    raise ValueError(f"{path}:{n}: inconsistent OHLC")
                if prev is not None and ts-prev!=MINUTE:
                    raise ValueError(f"{path}:{n}: missing/duplicate/out-of-order 1m candle")
                self.ts.append(ts); self.o.append(o); self.h.append(h); self.l.append(l); self.c.append(c); prev=ts
        if not self.ts: raise ValueError(f"{path}: empty source")
    def index(self,ts): return bisect_left(self.ts,int(ts))

def load_ledger(path):
    with Path(path).open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
    if len(rows)!=4947: raise ValueError(f"canonical ledger row count {len(rows)} != 4947")
    cohort=[r for r in rows if r.get("family")=="RESISTANCE_REJECTION" and r.get("candidate_status")=="ELIGIBLE_FOR_FURTHER_VALIDATION"]
    if len(cohort)!=EXPECTED_COHORT: raise ValueError(f"eligible resistance cohort {len(cohort)} != {EXPECTED_COHORT}")
    ids=[r["candidate_id"] for r in cohort]
    if len(set(ids))!=len(ids): raise ValueError("duplicate candidate IDs in frozen resistance cohort")
    if {r["asset"] for r in cohort}!=set(ASSETS): raise ValueError("five-asset cohort mismatch")
    if any(r.get("side")!="SHORT" or r.get("boundary_side")!="UPPER" for r in cohort):
        raise ValueError("resistance-rejection direction contract mismatch")
    return cohort

def signal_candle(bars,row):
    start=as_int(row,"signal_candle_open_ts_ms")
    available=as_int(row,"signal_available_at_ts_ms")
    close_ts=as_int(row,"signal_candle_close_ts_ms")
    if start is None or available!=start+15*MINUTE or close_ts!=available:
        raise ValueError(f"{row['candidate_id']}: invalid 15m signal timestamps")
    i=bars.index(start)
    if i+15>len(bars.ts) or list(bars.ts[i:i+15])!=[start+k*MINUTE for k in range(15)]:
        raise ValueError(f"{row['candidate_id']}: incomplete 15m signal candle")
    return {"high":max(bars.h[i:i+15]),"low":min(bars.l[i:i+15]),"close":bars.c[i+14]}

def confirmation_entry(bars,row,sig_close):
    available=as_int(row,"signal_available_at_ts_ms")
    deadline=available+MAX_CONFIRM_WAIT
    exp=as_int(row,"expiry_ts_ms")
    if exp is not None: deadline=min(deadline,exp)
    i=bars.index(available)
    while i<len(bars.ts) and bars.ts[i]<deadline:
        bar_open=bars.ts[i]
        if bar_open%CONFIRM_MS:
            i+=1; continue
        if bar_open+CONFIRM_MS>deadline: break
        if i+3>len(bars.ts): return {"status":"CENSORED_DATA_END"}
        expected=[bar_open+k*MINUTE for k in range(3)]
        if list(bars.ts[i:i+3])!=expected: return {"status":"CENSORED_DATA_GAP"}
        close=bars.c[i+2]
        if close<sig_close:
            entry_ts=bar_open+CONFIRM_MS
            ei=bars.index(entry_ts)
            if ei>=len(bars.ts) or bars.ts[ei]!=entry_ts: return {"status":"CENSORED_NO_NEXT_OPEN"}
            return {"status":"CONFIRMED","entry_ts":entry_ts,"entry_i":ei,"raw_entry":bars.o[ei]}
        i+=3
    if i>=len(bars.ts) and bars.ts[-1]<deadline-MINUTE: return {"status":"CENSORED_DATA_END"}
    return {"status":"NO_CONFIRMATION"}

def levels(variant,entry,signal_high,upper):
    stop_model=variant["stop"]
    if stop_model=="FIXED_0_75_PCT": stop=entry*(1+0.0075)
    elif stop_model=="SIGNAL_HIGH": stop=signal_high
    elif stop_model=="UPPER_BOUNDARY": stop=upper
    elif stop_model=="OUTER_OF_BOTH": stop=max(signal_high,upper)
    else: raise ValueError("unknown stop model")
    if not math.isfinite(stop) or stop<=entry: return None
    risk=stop-entry
    tm=variant["target"]
    if tm=="FIXED_1_50_PCT": target=entry*(1-0.015)
    elif tm=="1R": target=entry-risk
    elif tm=="1_5R": target=entry-1.5*risk
    else: raise ValueError("unknown target model")
    if not math.isfinite(target) or target<=0 or target>=entry: return None
    return stop,target

def simulate(bars,entry_i,entry_ts,raw_entry,stop,target,equity):
    slip=SLIPPAGE_BPS/10000.0
    entry=raw_entry*(1-slip)  # adverse sell-side entry slippage
    stop_exit_reference=stop*(1+slip)
    risk_per_unit=(stop_exit_reference-entry)+FEE_RATE*(entry+stop_exit_reference)
    risk_budget=equity*RISK_FRACTION
    qty=min(risk_budget/risk_per_unit,equity*MAX_LEVERAGE/entry)
    if not math.isfinite(qty) or qty<=0: raise ValueError("invalid position quantity")
    end_ts=entry_ts+MAX_HOLD
    last_i=entry_i-1
    raw_exit=None; exit_ts=None; reason=None
    busy_until=None
    for i in range(entry_i,len(bars.ts)):
        ts=bars.ts[i]
        if ts>=end_ts: break
        if i>entry_i and ts!=bars.ts[i-1]+MINUTE:
            return {"status":"CENSORED_DATA_GAP","busy_until":bars.ts[-1]+MINUTE}
        o,h,l=bars.o[i],bars.h[i],bars.l[i]
        if o>=stop: raw_exit=o; reason="STOP_GAP"
        elif o<=target: raw_exit=target; reason="TARGET_GAP"
        elif h>=stop: raw_exit=stop; reason="STOP"
        elif l<=target: raw_exit=target; reason="TARGET"
        if raw_exit is not None:
            exit_ts=ts; busy_until=ts+MINUTE; last_i=i; break
        last_i=i
    if raw_exit is None:
        if last_i<entry_i or bars.ts[last_i]!=end_ts-MINUTE:
            return {"status":"CENSORED_DATA_END","busy_until":bars.ts[-1]+MINUTE}
        raw_exit=bars.c[last_i]; exit_ts=end_ts; busy_until=end_ts; reason="TIME_EXIT_240M"
    exit_fill=raw_exit*(1+slip)  # adverse buy-side exit slippage
    gross=qty*(raw_entry-raw_exit)
    slippage_cost=qty*(abs(entry-raw_entry)+abs(exit_fill-raw_exit))
    fees=FEE_RATE*qty*(entry+exit_fill)
    net=gross-slippage_cost-fees
    planned_risk=qty*risk_per_unit
    return {
        "status":"TRADE","busy_until":busy_until,"entry_ts":entry_ts,"exit_ts":exit_ts,
        "raw_entry":raw_entry,"entry_fill":entry,"raw_exit":raw_exit,"exit_fill":exit_fill,
        "stop_price":stop,"target_price":target,"quantity":qty,"risk_budget":risk_budget,
        "planned_cost_adjusted_risk":planned_risk,"gross_pnl":gross,
        "slippage_cost":slippage_cost,"fees":fees,"net_pnl_before_funding":net,
        "net_r":net/planned_risk if planned_risk else None,"exit_reason":reason,
        "holding_minutes":(exit_ts-entry_ts)//MINUTE,
    }

def metrics(trades,starting_equity):
    completed=[t for t in trades if t["status"]=="TRADE"]
    wins=[t for t in completed if t["net_pnl_before_funding"]>0]
    losses=[t for t in completed if t["net_pnl_before_funding"]<0]
    gp=sum(t["net_pnl_before_funding"] for t in wins)
    gl=-sum(t["net_pnl_before_funding"] for t in losses)
    eq=starting_equity; peak=eq; maxdd=0.0; maxdd_pct=0.0
    for t in sorted(completed,key=lambda x:(x["exit_ts"],x["entry_ts"])):
        eq+=t["net_pnl_before_funding"]; peak=max(peak,eq)
        dd=peak-eq; maxdd=max(maxdd,dd)
        if peak>0: maxdd_pct=max(maxdd_pct,dd/peak*100)
    total=sum(t["net_pnl_before_funding"] for t in completed)
    n=len(completed)
    return {
        "completed_trades":n,"wins":len(wins),"losses":len(losses),
        "win_rate_pct":round(100*len(wins)/n,4) if n else None,
        "gross_pnl_usd":round(sum(t["gross_pnl"] for t in completed),6),
        "fees_usd":round(sum(t["fees"] for t in completed),6),
        "slippage_cost_usd":round(sum(t["slippage_cost"] for t in completed),6),
        "net_pnl_before_funding_usd":round(total,6),
        "return_on_starting_equity_pct":round(100*total/starting_equity,4),
        "average_win_usd":round(gp/len(wins),6) if wins else None,
        "average_loss_usd":round(-gl/len(losses),6) if losses else None,
        "expectancy_usd":round(total/n,6) if n else None,
        "expectancy_r":round(sum(t["net_r"] for t in completed)/n,6) if n else None,
        "profit_factor":round(gp/gl,6) if gl else (None if not gp else "INF"),
        "max_drawdown_usd":round(maxdd,6),"max_drawdown_pct":round(maxdd_pct,4),
        "median_holding_minutes":sorted(t["holding_minutes"] for t in completed)[n//2] if n else None,
        "stop_exits":sum(t["exit_reason"] in ("STOP","STOP_GAP") for t in completed),
        "target_exits":sum(t["exit_reason"] in ("TARGET","TARGET_GAP") for t in completed),
        "time_exits":sum(t["exit_reason"]=="TIME_EXIT_240M" for t in completed),
    }

def run(ledger_path,data_dir,out_dir,run_sha="UNKNOWN"):
    cohort=load_ledger(ledger_path)
    bars={a:MinuteBars(Path(data_dir)/(a+"_USDT_USDT_1m.csv")) for a in ASSETS}
    # The canonical five-asset source is the exact common timestamp intersection.
    # Trim in memory only; never rewrite the committed source files.
    common_start=max(bars[a].ts[0] for a in ASSETS)
    common_end=min(bars[a].ts[-1] for a in ASSETS)
    if common_start!=EXPECTED_COMMON_START or common_end!=EXPECTED_COMMON_END:
        raise ValueError(f"common source bounds changed: {common_start}..{common_end}")
    expected_count=(common_end-common_start)//MINUTE+1
    if expected_count!=EXPECTED_COMMON_ROWS:
        raise ValueError(f"common source row count {expected_count} != {EXPECTED_COMMON_ROWS}")
    for a in ASSETS:
        b=bars[a]
        left=bisect_left(b.ts,common_start)
        right=bisect_left(b.ts,common_end+MINUTE)
        for field in ("ts","o","h","l","c"):
            setattr(b,field,getattr(b,field)[left:right])
        if len(b.ts)!=EXPECTED_COMMON_ROWS or b.ts[0]!=common_start or b.ts[-1]!=common_end:
            raise ValueError(f"{a}: does not fully cover the frozen common 1m window")
    ref=bars[ASSETS[0]].ts
    for a in ASSETS[1:]:
        if bars[a].ts!=ref: raise ValueError(f"{a}: 1m timeline differs from common five-asset timeline")
    if len(ref)<MAX_HOLD//MINUTE+2: raise ValueError("insufficient 1m source window")
    entry_rows=[]
    for row in cohort:
        a=row["asset"]; b=bars[a]; sig=signal_candle(b,row)
        e=confirmation_entry(b,row,sig["close"])
        entry_rows.append({**row,"signal_high":sig["high"],"signal_low":sig["low"],"signal_close":sig["close"],**e})
    # The entry population is frozen and shared by all variants.
    output=Path(out_dir); output.mkdir(parents=True,exist_ok=True)
    trade_rows=[]; summary_rows=[]; attrition_rows=[]
    source_hashes={a:bars[a].sha256 for a in ASSETS}
    for v in VARIANTS:
        by_asset={}
        for a in ASSETS:
            ar=[r for r in entry_rows if r["asset"]==a]
            ar.sort(key=lambda r:(r.get("entry_ts",10**30),r["candidate_id"]))
            equity=INITIAL_EQUITY; busy_until=-1; local=[]; counts=Counter()
            for r in ar:
                status=r["status"]
                if status!="CONFIRMED":
                    counts[status]+=1
                    attrition_rows.append({"variant":v["id"],"asset":a,"candidate_id":r["candidate_id"],"overlap_cluster_id":r["overlap_cluster_id"],"status":status})
                    continue
                entry_ts=r["entry_ts"]
                if entry_ts<busy_until:
                    counts["SKIPPED_WHILE_OPEN"]+=1
                    attrition_rows.append({"variant":v["id"],"asset":a,"candidate_id":r["candidate_id"],"overlap_cluster_id":r["overlap_cluster_id"],"status":"SKIPPED_WHILE_OPEN"})
                    continue
                upper=float(r["frozen_upper_boundary"])
                modeled_entry=float(r["raw_entry"])*(1-SLIPPAGE_BPS/10000.0)
                geom=levels(v,modeled_entry,float(r["signal_high"]),upper)
                if geom is None:
                    counts["INVALID_GEOMETRY"]+=1
                    attrition_rows.append({"variant":v["id"],"asset":a,"candidate_id":r["candidate_id"],"overlap_cluster_id":r["overlap_cluster_id"],"status":"INVALID_GEOMETRY"})
                    continue
                stop,target=geom
                result=simulate(bars[a],r["entry_i"],entry_ts,float(r["raw_entry"]),stop,target,equity)
                if result["status"]!="TRADE":
                    counts[result["status"]]+=1; busy_until=result["busy_until"]
                    attrition_rows.append({"variant":v["id"],"asset":a,"candidate_id":r["candidate_id"],"overlap_cluster_id":r["overlap_cluster_id"],"status":result["status"]})
                    continue
                result.update({"variant":v["id"],"candidate_id":r["candidate_id"],"source_event_id":r["source_event_id"],
                               "overlap_cluster_id":r["overlap_cluster_id"],"asset":a,"side":"SHORT","stop_model":v["stop"],"target_model":v["target"]})
                local.append(result); trade_rows.append(result)
                equity+=result["net_pnl_before_funding"]; busy_until=result["busy_until"]
                counts["TRADE"]+=1
                attrition_rows.append({"variant":v["id"],"asset":a,"candidate_id":r["candidate_id"],"overlap_cluster_id":r["overlap_cluster_id"],"status":"TRADE"})
            by_asset[a]={"trades":local,"counts":counts,"equity":equity}
        for a in ASSETS:
            m=metrics(by_asset[a]["trades"],INITIAL_EQUITY)
            summary_rows.append({"variant":v["id"],"asset":a,"frozen_candidates":sum(r["asset"]==a for r in cohort),
                                 "confirmed_entries":sum(r["asset"]==a and r["status"]=="CONFIRMED" for r in entry_rows),
                                 "no_confirmation":sum(r["asset"]==a and r["status"]=="NO_CONFIRMATION" for r in entry_rows),
                                 "invalid_geometry":by_asset[a]["counts"]["INVALID_GEOMETRY"],
                                 "skipped_while_open":by_asset[a]["counts"]["SKIPPED_WHILE_OPEN"],
                                 "censored":by_asset[a]["counts"]["CENSORED_DATA_GAP"]+by_asset[a]["counts"]["CENSORED_DATA_END"],
                                 **m})
        combined=[t for a in ASSETS for t in by_asset[a]["trades"]]
        cm=metrics(combined,INITIAL_EQUITY*len(ASSETS))
        summary_rows.append({"variant":v["id"],"asset":"ALL_FIVE_INDEPENDENT_LEDGERS",
                             "frozen_candidates":len(cohort),
                             "confirmed_entries":sum(r["status"]=="CONFIRMED" for r in entry_rows),
                             "no_confirmation":sum(r["status"]=="NO_CONFIRMATION" for r in entry_rows),
                             "invalid_geometry":sum(by_asset[a]["counts"]["INVALID_GEOMETRY"] for a in ASSETS),
                             "skipped_while_open":sum(by_asset[a]["counts"]["SKIPPED_WHILE_OPEN"] for a in ASSETS),
                             "censored":sum(by_asset[a]["counts"]["CENSORED_DATA_GAP"]+by_asset[a]["counts"]["CENSORED_DATA_END"] for a in ASSETS),
                             **cm})
    # Dependence and concentration are reported from actual completed trades.
    cluster_rows=[]
    for v in VARIANTS:
        groups=defaultdict(list)
        for t in trade_rows:
            if t["variant"]==v["id"]: groups[(t["asset"],t["overlap_cluster_id"])].append(t)
        for (asset,cid),items in sorted(groups.items()):
            cluster_rows.append({"variant":v["id"],"asset":asset,"overlap_cluster_id":cid,
                                 "trade_count":len(items),"net_pnl_before_funding_usd":round(sum(x["net_pnl_before_funding"] for x in items),6),
                                 "wins":sum(x["net_pnl_before_funding"]>0 for x in items),
                                 "losses":sum(x["net_pnl_before_funding"]<0 for x in items)})
    def write(name,rows):
        if not rows: raise ValueError("refusing empty output "+name)
        with (output/name).open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    write("phase3_resistance_rejection_strategy_trades_v1.csv",trade_rows)
    write("phase3_resistance_rejection_strategy_metrics_v1.csv",summary_rows)
    write("phase3_resistance_rejection_strategy_attrition_v1.csv",attrition_rows)
    write("phase3_resistance_rejection_strategy_clusters_v1.csv",cluster_rows)
    report={
        "audit_id":"PHASE3_RESISTANCE_REJECTION_EXECUTABLE_STRATEGY_TEST_V1",
        "status":"EXPLORATORY_COST_MODELLED_BACKTEST_BEFORE_FUNDING",
        "authorization_protocol":"docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_executable_strategy_test_protocol_v1.md",
        "git_commit":run_sha,"candidate_ledger_artifact_id":LEDGER_ARTIFACT_ID,"candidate_ledger_zip_sha256":LEDGER_SHA256,
        "candidate_ledger_csv_sha256":sha256(ledger_path),"source_1m_sha256":source_hashes,
        "frozen_candidates":len(cohort),"assets":list(ASSETS),"common_1m_window":{"start_ts_ms":EXPECTED_COMMON_START,"end_ts_ms":EXPECTED_COMMON_END,"rows":EXPECTED_COMMON_ROWS},"entry_rule":"completed 3m close below completed 15m signal close; next 1m open",
        "max_confirmation_wait_minutes":60,"max_holding_minutes":240,
        "fee_rate_per_side":FEE_RATE,"slippage_bps_per_side":SLIPPAGE_BPS,"risk_fraction":RISK_FRACTION,
        "initial_equity_per_asset":INITIAL_EQUITY,"max_gross_leverage_per_asset":MAX_LEVERAGE,
        "funding":"EXCLUDED — all reported net PnL is before funding",
        "variants":list(VARIANTS),"summary_rows":summary_rows,
        "limitations":["Reference entry is not a verified exchange fill","OHLC cannot resolve intrabar path; stop wins when both barriers touched in one minute",
                       "Funding excluded; returns are before funding","All source data has already been inspected; this is not out-of-sample validation",
                       "Independent per-asset ledgers; combined row sums five independent $1,000 ledgers, not a shared-capital portfolio",
                       "Overlap clusters remain dependent; cluster summaries are descriptive","No live trading or deployment authorization; Gate 0 remains CONDITIONAL HOLD"]
    }
    (output/"phase3_resistance_rejection_strategy_report_v1.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"frozen_candidates":len(cohort),"variants":len(VARIANTS),"trades":len(trade_rows),"summary_rows":len(summary_rows)},indent=2))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--ledger",type=Path,required=True); p.add_argument("--data-dir",type=Path,required=True)
    p.add_argument("--out-dir",type=Path,required=True); p.add_argument("--git-sha",default="UNKNOWN")
    a=p.parse_args(); run(a.ledger,a.data_dir,a.out_dir,a.git_sha)

if __name__=="__main__": main()
