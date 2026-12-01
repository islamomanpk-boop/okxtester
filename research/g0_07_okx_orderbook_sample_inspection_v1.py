#!/usr/bin/env python3
"""Download and inspect one small official OKX 400lv/5000lv AVAX sample day."""
import argparse
import collections
import csv
import datetime as dt
import gzip
import hashlib
import io
import json
import tarfile
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://www.okx.com/api/v5/public/market-data-history"
DAY = "2026-11-19"
FAMILY = "AVAX-USDT"


def utc_bounds(day):
    start=dt.datetime.strptime(day,"%Y-%m-%d").replace(tzinfo=dt.timezone.utc)
    begin=int(start.timestamp()*1000)
    return str(begin),str(begin+86_400_000-1)


def walk_dicts(node):
    if isinstance(node,dict):
        yield node
        for v in node.values(): yield from walk_dicts(v)
    elif isinstance(node,list):
        for v in node: yield from walk_dicts(v)


def request_download_link(module, opener=None):
    begin,end=utc_bounds(DAY)
    params={"module":str(module),"instType":"SWAP","dateAggrType":"daily",
            "begin":begin,"end":end,"instFamilyList":FAMILY}
    url=API+"?"+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; OKXResearchSample/1.0)",
                                            "Accept":"application/json"})
    open_fn=opener or urllib.request.urlopen
    with open_fn(req,timeout=25) as resp:
        payload=json.loads(resp.read().decode("utf-8"))
    if str(payload.get("code"))!="0":
        raise RuntimeError("OKX API error: "+str(payload.get("code"))+" "+str(payload.get("msg")))
    expected=f"{FAMILY}-SWAP-L2orderbook-{'400lv' if str(module)=='4' else '5000lv'}-{DAY}"
    for obj in walk_dicts(payload):
        name=str(obj.get("filename") or obj.get("fileName") or "")
        url_value=obj.get("url") or obj.get("fileUrl") or obj.get("fileHref")
        if expected in name and url_value:
            size=obj.get("sizeMB",obj.get("sizeMb",obj.get("size")))
            return {"filename":name,"url":url_value,"size_metadata":size}
    raise RuntimeError("matching archive URL not found in response")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def inspect_csv_stream(stream, member_name):
    text=io.TextIOWrapper(stream,encoding="utf-8",errors="replace",newline="")
    reader=csv.DictReader(text)
    fields=reader.fieldnames or []
    action=collections.Counter(); side=collections.Counter()
    count=0; first_ts=None; last_ts=None; prev_ts=None
    distinct_ts=0; monotonic_violations=0; samples=[]
    ts_key=next((k for k in fields if k.lower() in ("ts","timestamp","time")),None)
    action_key=next((k for k in fields if k.lower()=="action"),None)
    side_key=next((k for k in fields if k.lower()=="side"),None)
    for row in reader:
        count+=1
        if len(samples)<2: samples.append({k:row.get(k) for k in fields[:min(8,len(fields))]})
        if action_key: action[row.get(action_key,"")]+=1
        if side_key: side[row.get(side_key,"")]+=1
        ts=row.get(ts_key) if ts_key else None
        if ts not in (None,""):
            if first_ts is None: first_ts=ts
            if ts!=prev_ts: distinct_ts+=1
            try:
                if prev_ts is not None and int(ts)<int(prev_ts): monotonic_violations+=1
            except ValueError: pass
            prev_ts=ts; last_ts=ts
    return {"member":member_name,"format":"CSV","headers":fields,"rows":count,
            "timestamp_field":ts_key,"first_timestamp":first_ts,"last_timestamp":last_ts,
            "consecutive_timestamp_groups":distinct_ts,"timestamp_order_violations":monotonic_violations,
            "action_counts":dict(action),"side_counts":dict(side),"sample_rows":samples}


def inspect_ndjson_stream(stream, member_name):
    actions=collections.Counter()
    inst_ids=collections.Counter()
    snapshot_asks=[]; snapshot_bids=[]; snapshot_ts=[]
    update_asks_rows=0; update_bids_rows=0; update_both_empty=0
    update_zero_ask_ops=0; update_zero_bid_ops=0
    snapshot_empty_asks=0; snapshot_empty_bids=0
    snapshot_missing_asks=0; snapshot_missing_bids=0
    count=0; parse_errors=0; first_ts=None; last_ts=None; prev_ts=None
    distinct_ts=0; monotonic_violations=0; fields=set(); samples=[]
    for raw in stream:
        if not raw.strip(): continue
        try: obj=json.loads(raw)
        except Exception:
            parse_errors+=1
            continue
        if not isinstance(obj,dict):
            parse_errors+=1
            continue
        count+=1
        fields.update(obj.keys())
        if len(samples)<2:
            samples.append({k:(len(v) if isinstance(v,list) else v) for k,v in obj.items()})
        action=str(obj.get("action",""))
        actions[action]+=1
        if obj.get("instId"): inst_ids[str(obj["instId"])]+=1
        ts=obj.get("ts")
        if ts not in (None,""):
            ts=str(ts)
            if first_ts is None: first_ts=ts
            if ts!=prev_ts: distinct_ts+=1
            try:
                if prev_ts is not None and int(ts)<int(prev_ts): monotonic_violations+=1
            except ValueError: pass
            prev_ts=ts; last_ts=ts
        asks=obj.get("asks")
        bids=obj.get("bids")
        if action=="snapshot":
            if asks is None: snapshot_missing_asks+=1
            else:
                snapshot_asks.append(len(asks))
                if len(asks)==0: snapshot_empty_asks+=1
            if bids is None: snapshot_missing_bids+=1
            else:
                snapshot_bids.append(len(bids))
                if len(bids)==0: snapshot_empty_bids+=1
            if ts not in (None,""):
                try: snapshot_ts.append(int(ts))
                except ValueError: pass
        elif action=="update":
            if asks: update_asks_rows+=1
            if bids: update_bids_rows+=1
            if not asks and not bids: update_both_empty+=1
            if isinstance(asks,list):
                update_zero_ask_ops += sum(1 for x in asks if len(x)>1 and str(x[1]) in ("0","0.0"))
            if isinstance(bids,list):
                update_zero_bid_ops += sum(1 for x in bids if len(x)>1 and str(x[1]) in ("0","0.0"))
    def stats(values):
        if not values: return {"min":None,"median":None,"max":None}
        ordered=sorted(values)
        return {"min":min(values),"median":ordered[len(ordered)//2],"max":max(values)}
    intervals=[(snapshot_ts[i]-snapshot_ts[i-1]) for i in range(1,len(snapshot_ts))]
    return {
        "member":member_name,"format":"NDJSON","rows":count,"parse_errors":parse_errors,
        "record_fields":sorted(fields),"action_counts":dict(actions),"instrument_counts":dict(inst_ids),
        "first_timestamp":first_ts,"last_timestamp":last_ts,"consecutive_timestamp_groups":distinct_ts,
        "timestamp_order_violations":monotonic_violations,
        "snapshot_count":actions.get("snapshot",0),"update_count":actions.get("update",0),
        "snapshot_ask_depth":stats(snapshot_asks),"snapshot_bid_depth":stats(snapshot_bids),
        "snapshot_empty_asks":snapshot_empty_asks,"snapshot_empty_bids":snapshot_empty_bids,
        "snapshot_missing_asks":snapshot_missing_asks,"snapshot_missing_bids":snapshot_missing_bids,
        "snapshot_interval_ms":stats(intervals),
        "update_records_with_ask_changes":update_asks_rows,
        "update_records_with_bid_changes":update_bids_rows,
        "update_records_with_both_sides_empty":update_both_empty,
        "update_zero_size_ask_operations":update_zero_ask_ops,
        "update_zero_size_bid_operations":update_zero_bid_ops,
        "sample_records":samples,
    }


def inspect_archive(blob, filename):
    members=[]
    with tarfile.open(fileobj=io.BytesIO(blob),mode="r:gz") as tf:
        for member in tf:
            if not member.isfile(): continue
            item={"member":member.name,"uncompressed_bytes":member.size}
            extracted=tf.extractfile(member)
            if extracted is None:
                item["format"]="UNREADABLE"
            elif member.name.lower().endswith(".csv"):
                item.update(inspect_csv_stream(extracted,member.name))
            elif member.name.lower().endswith(".csv.gz"):
                with gzip.GzipFile(fileobj=extracted,mode="rb") as gz:
                    item.update(inspect_csv_stream(gz,member.name))
            elif member.name.lower().endswith(".data") or member.name.lower().endswith(".jsonl"):
                item.update(inspect_ndjson_stream(extracted,member.name))
            else:
                first=extracted.read(4096)
                try: preview=first.decode("utf-8")
                except UnicodeDecodeError: preview="<binary>"
                item.update({"format":"OTHER","first_bytes_preview":preview[:1000]})
            members.append(item)
    return {"filename":filename,"compressed_bytes":len(blob),"sha256":sha256(blob),
            "tar_members":members}


def run(out):
    results=[]
    for module in (4,5):
        link=request_download_link(module)
        with urllib.request.urlopen(link["url"],timeout=180) as resp:
            blob=resp.read()
        if len(blob)>100*1024*1024:
            raise ValueError("sample archive exceeds 100 MiB safety cap")
        results.append({
            "module":str(module),"depth":"400-level" if module==4 else "5000-level",
            "metadata_size_mb":link["size_metadata"],
            "archive":inspect_archive(blob,link["filename"]),
        })
    report={
        "audit_id":"G0_07_OKX_ORDERBOOK_SAMPLE_FORMAT_INSPECTION_V1",
        "status":"ONE_DAY_AVAX_SAMPLE_INSPECTED",
        "date_utc":DAY,"instrument_family":FAMILY,
        "results":results,
        "limitations":[
            "one asset and one day only; not a continuity or full-period coverage audit",
            "sample file structure does not establish exchange matching-engine queue or fill semantics",
            "no bulk archive download and no replay claim",
        ],
    }
    Path(out).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps([{"depth":r["depth"],"compressed_bytes":r["archive"]["compressed_bytes"],
        "members":[{"name":m["member"],"rows":m.get("rows"),"format":m.get("format"),
                    "actions":m.get("action_counts"),"sides":m.get("side_counts")}
                   for m in r["archive"]["tar_members"]]} for r in results],indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--out",type=Path,required=True)
    a=p.parse_args(); run(a.out)
