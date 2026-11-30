#!/usr/bin/env python3
"""Read-only AVAX-USDT-SWAP candle probe around the reported 2020 listing date."""
import json
import time
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API_BASE = "https://www.okx.com/api/v5"
USER_AGENT = "okxtester-g0-08-avax-2020-listing-probe/1.0"
WINDOWS = {
    "2020-09-23_reported_listing_date": "2020-09-23T12:00:00+00:00",
    "2020-09-24": "2020-09-24T12:00:00+00:00",
    "2020-10-01": "2020-10-01T12:00:00+00:00",
    "2020-11-01": "2020-11-01T12:00:00+00:00",
    "2020-12-01": "2020-12-01T12:00:00+00:00",
}
BAR_MS = 60_000
LIMIT = 20


def to_ms(value):
    return int(datetime.fromisoformat(value).timestamp() * 1000)


def get_candles(start_ms):
    params = {
        "instId": "AVAX-USDT-SWAP",
        "bar": "1m",
        "after": str(start_ms + LIMIT * BAR_MS),
        "limit": str(LIMIT),
    }
    url = f"{API_BASE}/market/history-candles?{urlencode(params)}"
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=25) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict) or payload.get("code") != "0":
        raise RuntimeError(f"OKX API error: {payload!r}")
    rows = payload.get("data")
    if not isinstance(rows, list):
        raise ValueError("candle response data is not a list")
    return rows


def analyze(anchor, start_iso, rows):
    start_ms = to_ms(start_iso)
    ratios = Counter()
    selected = []
    skipped = {"outside_window": 0, "unconfirmed": 0, "zero_contract_volume": 0}
    for row in rows:
        if not isinstance(row, list) or len(row) < 9:
            raise ValueError("malformed candle row")
        ts = int(row[0])
        if not start_ms <= ts < start_ms + LIMIT * BAR_MS:
            skipped["outside_window"] += 1
            continue
        if str(row[8]) != "1":
            skipped["unconfirmed"] += 1
            continue
        try:
            contracts = Decimal(str(row[5]))
            base = Decimal(str(row[6]))
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise ValueError("invalid volume decimal") from exc
        if contracts <= 0:
            skipped["zero_contract_volume"] += 1
            continue
        if base <= 0:
            raise ValueError("positive contract volume but non-positive base volume")
        ratio = format((base / contracts).normalize(), "f")
        ratios[ratio] += 1
        selected.append({
            "ts_ms": ts,
            "vol_contracts": str(contracts),
            "volCcy_base": str(base),
            "implied_ctVal": ratio,
            "confirm": str(row[8]),
        })
    return {
        "asset": "AVAX",
        "instrument": "AVAX-USDT-SWAP",
        "anchor": anchor,
        "window_start_utc": start_iso,
        "rows_returned": len(rows),
        "valid_completed_nonzero_candles": len(selected),
        "ratio_frequency": [
            {"implied_ctVal_base_per_contract": ratio, "candles": count}
            for ratio, count in ratios.most_common()
        ],
        "skipped": skipped,
        "candles": selected,
    }


def main():
    report = {
        "audit_id": "G0-08_AVAX_2020_LISTING_WINDOW_PROBE_V1",
        "endpoint": "GET /api/v5/market/history-candles",
        "instrument": "AVAX-USDT-SWAP",
        "candidate_listing_date": "2020-09-23",
        "candidate_date_source": "third-party listing-history lead; not official OKX evidence",
        "method": (
            "Probe five bounded 20-minute UTC windows around the third-party reported "
            "2020-09-23 AVAX perpetual listing date. Compute volCcy/vol for completed "
            "nonzero-volume candles and preserve raw volume fields."
        ),
        "results": [],
        "errors": {},
        "limitations": [
            "The 2020-09-23 date is an unverified third-party lead, not an official OKX listing notice.",
            "No candle result may mean the instrument was not listed, the API archive does not serve the date, or no usable volume occurred.",
            "A valid ratio is an implied contract value at that window, not proof of the official listing specification.",
        ],
    }
    for anchor, start_iso in WINDOWS.items():
        try:
            rows = get_candles(to_ms(start_iso))
            report["results"].append(analyze(anchor, start_iso, rows))
        except (HTTPError, URLError, TimeoutError, ValueError, RuntimeError) as exc:
            report["errors"][anchor] = f"{type(exc).__name__}: {exc}"
        time.sleep(0.15)
    valid = sum(1 for r in report["results"] if r["valid_completed_nonzero_candles"] > 0)
    no_data = sum(1 for r in report["results"] if r["valid_completed_nonzero_candles"] == 0)
    report["summary"] = {
        "expected_windows": len(WINDOWS),
        "windows_with_valid_candles": valid,
        "windows_with_no_valid_candles": no_data,
        "api_or_data_errors": len(report["errors"]),
        "total_valid_candles": sum(r["valid_completed_nonzero_candles"] for r in report["results"]),
        "status": "PROBE_COMPLETED",
    }
    out = Path("reports/g0_08_avax_2020_listing_window_probe_v1.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("G0-08 AVAX 2020 LISTING-WINDOW PROBE")
    print(f"Status: {report['summary']['status']}")
    print(
        f"Windows: {valid} with candles, {no_data} with no valid candles, "
        f"{len(report['errors'])} API/data errors; valid candles: {report['summary']['total_valid_candles']}"
    )
    for result in report["results"]:
        print(
            f"{result['anchor']}: valid={result['valid_completed_nonzero_candles']} "
            f"ratios={result['ratio_frequency']}"
        )
    if report["errors"]:
        print("Errors:", json.dumps(report["errors"], sort_keys=True))
    print(f"Report: {out}")


if __name__ == "__main__":
    main()
