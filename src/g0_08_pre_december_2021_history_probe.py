#!/usr/bin/env python3
"""Read-only probe for earliest OKX dual-volume candle coverage before Dec 2021."""
import json
import time
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API_BASE = "https://www.okx.com/api/v5"
USER_AGENT = "okxtester-g0-08-early-history-probe/1.0"
ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
ANCHORS = {
    "2021-01-25_1200": "2021-01-25T12:00:00+00:00",
    "2021-02-01_1200": "2021-02-01T12:00:00+00:00",
    "2021-03-01_1200": "2021-03-01T12:00:00+00:00",
    "2021-04-01_1200": "2021-04-01T12:00:00+00:00",
    "2021-05-01_1200": "2021-05-01T12:00:00+00:00",
    "2021-06-01_1200": "2021-06-01T12:00:00+00:00",
    "2021-09-01_1200": "2021-09-01T12:00:00+00:00",
    "2021-11-01_1200": "2021-11-01T12:00:00+00:00",
    "2021-12-01_1200": "2021-12-01T12:00:00+00:00",
}
BAR_MS = 60_000
LIMIT = 20


def to_ms(value):
    return int(datetime.fromisoformat(value).timestamp() * 1000)


def decimal(value, field):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{field} invalid decimal: {value!r}") from exc
    if not result.is_finite():
        raise ValueError(f"{field} must be finite")
    return result


def get_candles(inst_id, start_ms):
    params = {
        "instId": inst_id,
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


def analyze(asset, anchor, start_iso, rows):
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
        contracts = decimal(row[5], "vol")
        base = decimal(row[6], "volCcy")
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
        "asset": asset,
        "instrument": f"{asset}-USDT-SWAP",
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
        "audit_id": "G0-08_OKX_PRE_DECEMBER_2021_HISTORY_PROBE_V1",
        "endpoint": "GET /api/v5/market/history-candles",
        "assets": list(ASSETS),
        "anchors_utc": ANCHORS,
        "method": (
            "Probe nine bounded 20-minute UTC windows per asset across 2021, "
            "using after at each exclusive window end. Preserve raw volume fields "
            "and calculate volCcy/vol for completed nonzero-volume candles."
        ),
        "results": [],
        "errors": {},
        "limitations": [
            "A no-data result can mean the instrument was not yet listed, the API archive does not serve the date, or no usable trade volume occurred in the window.",
            "A valid ratio is an implied contract value for that window, not an exact listing specification or effective-date record.",
            "This probe does not resolve tick/lot/minimum/maximum size, position tiers, fees, or L2 semantics.",
        ],
    }
    for asset in ASSETS:
        for anchor, start_iso in ANCHORS.items():
            key = f"{asset}/{anchor}"
            try:
                rows = get_candles(f"{asset}-USDT-SWAP", to_ms(start_iso))
                report["results"].append(analyze(asset, anchor, start_iso, rows))
            except (HTTPError, URLError, TimeoutError, ValueError, RuntimeError) as exc:
                report["errors"][key] = f"{type(exc).__name__}: {exc}"
            time.sleep(0.15)
    expected = len(ASSETS) * len(ANCHORS)
    valid = sum(1 for r in report["results"] if r["valid_completed_nonzero_candles"] > 0)
    no_data = sum(1 for r in report["results"] if r["valid_completed_nonzero_candles"] == 0)
    report["summary"] = {
        "expected_asset_windows": expected,
        "windows_with_valid_candles": valid,
        "windows_with_no_valid_candles": no_data,
        "api_or_data_errors": len(report["errors"]),
        "total_valid_candles": sum(r["valid_completed_nonzero_candles"] for r in report["results"]),
        "status": "PROBE_COMPLETED",
    }
    out = Path("reports/g0_08_pre_december_2021_history_probe_v1.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("G0-08 PRE-DECEMBER 2021 HISTORY PROBE")
    print(f"Status: {report['summary']['status']}")
    print(
        f"Asset/windows: {valid} with candles, {no_data} with no valid candles, "
        f"{len(report['errors'])} API/data errors; valid candles: {report['summary']['total_valid_candles']}"
    )
    for result in report["results"]:
        print(
            f"{result['asset']} {result['anchor']}: "
            f"valid={result['valid_completed_nonzero_candles']} "
            f"ratios={result['ratio_frequency']}"
        )
    if report["errors"]:
        print("Errors:", json.dumps(report["errors"], sort_keys=True))
    print(f"Report: {out}")


if __name__ == "__main__":
    main()
