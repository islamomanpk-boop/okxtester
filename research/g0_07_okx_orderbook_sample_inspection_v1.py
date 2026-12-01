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
