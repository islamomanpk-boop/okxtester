#!/usr/bin/env python3
"""Metadata-only probe of OKX public historical order-book archive availability."""
import argparse
import datetime as dt
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://www.okx.com/api/v5/public/market-data-history"
FAMILIES = ["BTC-USDT", "ETH-USDT", "SOL-USDT", "DOGE-USDT", "AVAX-USDT"]
DATES_MODULE4 = ["2025-10-20", "2025-11-01", "2026-06-01", "2026-11-19"]
DATES_MODULE5 = ["2025-11-01", "2026-06-01", "2026-11-19"]


def utc_day_bounds(day):
    start = dt.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc)
    begin = int(start.timestamp() * 1000)
    end = begin + 86_400_000 - 1
    return str(begin), str(end)


def walk_dicts(node):
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from walk_dicts(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk_dicts(value)


def extract_file_metadata(payload):
    filename_keys = {"filename", "fileName".lower(), "name"}
    size_keys = {"sizemb", "filesize", "filesizebytes", "size"}
    date_keys = {"time", "date", "filedate", "daterangestarttime", "daterangeendtime"}
    family_keys = {"instfamily", "instid"}
    result = []
    seen = set()
    for obj in walk_dicts(payload):
        lowered = {str(k).lower(): v for k, v in obj.items()}
        if not any(k in lowered for k in filename_keys):
            continue
        record = {}
        for k in filename_keys | size_keys | date_keys | family_keys:
            if k in lowered:
                record[k] = lowered[k]
        signature = json.dumps(record, sort_keys=True, default=str)
        if signature not in seen:
            seen.add(signature)
            result.append(record)
    return result


def query_one(module, day, opener=None, pause=0.5):
    begin, end = utc_day_bounds(day)
    params = {
        "module": str(module),
        "instType": "SWAP",
        "dateAggrType": "daily",
        "begin": begin,
        "end": end,
        "instFamilyList": ",".join(FAMILIES),
    }
    url = API + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; OKXResearchMetadataAudit/1.0)",
        "Accept": "application/json",
    })
    try:
        open_fn = opener or urllib.request.urlopen
        with open_fn(request, timeout=25) as response:
            status_code = getattr(response, "status", 200)
            payload = json.loads(response.read().decode("utf-8"))
        code = str(payload.get("code", ""))
        data = payload.get("data", [])
        files = extract_file_metadata(payload)
        if code != "0":
            status = "API_ERROR"
        elif files:
            status = "FILE_METADATA_RETURNED"
        elif data:
            status = "API_SUCCESS_UNPARSED_DATA"
        else:
            status = "API_SUCCESS_NO_DATA"
        result = {
            "module": str(module), "module_name": {"4":"400_LEVEL_ORDERBOOK","5":"5000_LEVEL_ORDERBOOK"}.get(str(module), "UNKNOWN"),
            "date_utc": day, "inst_type": "SWAP", "families_requested": FAMILIES,
            "http_status": status_code, "api_code": code, "api_message": payload.get("msg", ""),
            "availability_status": status, "data_item_count": len(data) if isinstance(data, list) else None,
            "top_level_keys": sorted(payload.keys()), "file_metadata": files,
            "raw_data_keys": sorted(data[0].keys()) if isinstance(data, list) and data and isinstance(data[0], dict) else [],
        }
    except Exception as exc:
        result = {
            "module": str(module), "module_name": {"4":"400_LEVEL_ORDERBOOK","5":"5000_LEVEL_ORDERBOOK"}.get(str(module), "UNKNOWN"),
            "date_utc": day, "inst_type": "SWAP", "families_requested": FAMILIES,
            "availability_status": "REQUEST_ERROR", "error": type(exc).__name__ + ": " + str(exc),
        }
    time.sleep(pause)
    return result


def run(out_path):
    results = []
    for day in DATES_MODULE4:
        results.append(query_one(4, day))
    for day in DATES_MODULE5:
        results.append(query_one(5, day))
    report = {
        "audit_id": "G0_07_OKX_HISTORICAL_ORDERBOOK_METADATA_AVAILABILITY_V1",
        "status": "METADATA_ONLY_NO_ARCHIVE_DOWNLOAD",
        "api": API,
        "query_semantics": "GET; module 4/5; SWAP; daily; begin/end UTC day bounds; 5 USDT-margined instrument families",
        "module_4_dates": DATES_MODULE4,
        "module_5_dates": DATES_MODULE5,
        "results": results,
        "limitations": [
            "file metadata availability does not prove archive completeness or update continuity",
            "this probe does not download or parse any order-book archive",
            "module 5 documented start date is 2025-11-01; pre-start date intentionally not queried",
            "archive response ordering/truncation and per-family mapping must be inspected before bulk use",
        ],
    }
    Path(out_path).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "queries": len(results),
        "statuses": [{"module":r["module"],"date":r["date_utc"],"status":r["availability_status"],
                      "files":len(r.get("file_metadata",[]))} for r in results]
    }, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    run(a.out)
