#!/usr/bin/env python3
"""Read-only event-window sample of OKX dual-volume historical SWAP candles."""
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
USER_AGENT = "okxtester-g0-08-event-window-audit/1.0"
BAR_MS = 60_000
LIMIT = 20
WINDOWS = {
    "BTC": {
        "2022_04_21_pre": "2022-04-21T08:50:00+00:00",
        "2022_04_21_post": "2022-04-21T09:40:00+00:00",
        "2024_11_01_pre": "2024-11-01T05:30:00+00:00",
        "2024_11_01_post": "2024-11-01T08:30:00+00:00",
    },
    "ETH": {
        "2022_04_21_pre": "2022-04-21T08:50:00+00:00",
        "2022_04_21_post": "2022-04-21T09:40:00+00:00",
        "2024_11_01_pre": "2024-11-01T05:30:00+00:00",
        "2024_11_01_post": "2024-11-01T08:30:00+00:00",
    },
    "SOL": {
        "2022_04_21_pre": "2022-04-21T08:50:00+00:00",
        "2022_04_21_post": "2022-04-21T09:40:00+00:00",
        "2024_11_07_pre": "2024-11-07T01:30:00+00:00",
        "2024_11_07_post": "2024-11-07T10:30:00+00:00",
    },
    "DOGE": {
        "2022_04_14_pre": "2022-04-14T08:50:00+00:00",
        "2022_04_14_post": "2022-04-14T09:40:00+00:00",
        "2024_11_07_pre": "2024-11-07T01:30:00+00:00",
        "2024_11_07_post": "2024-11-07T10:30:00+00:00",
    },
    "AVAX": {
        "2022_04_21_pre": "2022-04-21T08:50:00+00:00",
        "2022_04_21_post": "2022-04-21T09:40:00+00:00",
        "2024_11_07_pre": "2024-11-07T01:30:00+00:00",
        "2024_11_07_post": "2024-11-07T10:30:00+00:00",
    },
}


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


def analyze(asset, window, start_iso, rows):
    start_ms = to_ms(start_iso)
    ratios = Counter()
    selected = []
    skipped = {"outside_window": 0, "unconfirmed": 0, "zero_contract_volume": 0}
    for row in rows:
        if not isinstance(row, list) or len(row) < 9:
            raise ValueError(f"{asset}/{window}: malformed candle row")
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
        ratio = base / contracts
        ratio_text = format(ratio.normalize(), "f")
        ratios[ratio_text] += 1
        selected.append({
            "ts_ms": ts,
            "vol_contracts": str(contracts),
            "volCcy_base": str(base),
            "implied_ctVal": ratio_text,
            "confirm": str(row[8]),
        })
    return {
        "asset": asset,
        "instrument": f"{asset}-USDT-SWAP",
        "window": window,
        "window_start_utc": start_iso,
        "window_end_utc_exclusive": datetime.fromtimestamp(
            (start_ms + LIMIT * BAR_MS) / 1000, tz=datetime.now().astimezone().tzinfo
        ).astimezone(__import__("datetime").timezone.utc).isoformat(),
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
        "audit_id": "G0-08_OKX_HISTORICAL_EVENT_WINDOW_DUAL_VOLUME_V1",
        "endpoint": "GET /api/v5/market/history-candles",
        "field_semantics": {
            "vol": "derivative contract count",
            "volCcy": "derivative base-currency volume",
            "confirm": "1 means completed candle",
        },
        "method": (
            "For each target window, request 20 one-minute candles using after at the "
            "exclusive window end, then filter to the exact UTC window. Compute volCcy/vol "
            "with Decimal arithmetic for completed nonzero-volume candles."
        ),
        "event_context": {
            "2022_04_14": "secondary-source DOGE contract-size notice lead; not verified as completed",
            "2022_04_21": "secondary-source BTC/ETH/SOL/AVAX contract-size notice lead; not verified as completed",
            "2024_11_01": "official OKX Demo-to-Live alignment maintenance for BTC/USDT and ETH/USDT",
            "2024_11_07": "official OKX Demo-to-Live alignment maintenance for AVAX/USDT, DOGE/USDT and SOL/USDT",
        },
        "limits_per_window": LIMIT,
        "results": [],
        "errors": {},
        "limitations": [
            "The 2022 dates are secondary-source scheduled-change leads, not verified completed changes.",
            "A candle ratio only reports the unit implied by the market data at that candle; it does not prove a change's exact effective timestamp.",
            "Sparse windows do not prove continuous historical plateaus between sampled times.",
            "This audit addresses contract face value only, not tick size, lot/minimum/maximum size, tiers, fees, or L2 semantics.",
        ],
    }
    expected = sum(len(v) for v in WINDOWS.values())
    for asset, windows in WINDOWS.items():
        for window, start_iso in windows.items():
            key = f"{asset}/{window}"
            try:
                rows = get_candles(f"{asset}-USDT-SWAP", to_ms(start_iso))
                result = analyze(asset, window, start_iso, rows)
                report["results"].append(result)
                if result["valid_completed_nonzero_candles"] == 0:
                    report["errors"][key] = "No completed nonzero-volume candle in target window"
            except (HTTPError, URLError, TimeoutError, ValueError, RuntimeError) as exc:
                report["errors"][key] = f"{type(exc).__name__}: {exc}"
            time.sleep(0.15)
    valid = sum(1 for r in report["results"] if r["valid_completed_nonzero_candles"] > 0)
    report["summary"] = {
        "expected_asset_windows": expected,
        "asset_windows_with_valid_candles": valid,
        "total_valid_candles": sum(r["valid_completed_nonzero_candles"] for r in report["results"]),
        "status": "ALL_WINDOWS_RETURNED" if valid == expected and not report["errors"] else "INCOMPLETE_REVIEW_ERRORS",
    }
    out = Path("reports/g0_08_historical_contract_value_event_windows_v1.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("G0-08 HISTORICAL EVENT-WINDOW DUAL-VOLUME AUDIT")
    print(f"Status: {report['summary']['status']}")
    print(f"Asset/windows: {valid}/{expected}; valid candles: {report['summary']['total_valid_candles']}")
    for result in report["results"]:
        print(
            f"{result['asset']} {result['window']}: "
            f"valid={result['valid_completed_nonzero_candles']} "
            f"ratios={result['ratio_frequency']}"
        )
    if report["errors"]:
        print("Errors:", json.dumps(report["errors"], sort_keys=True))
    print(f"Report: {out}")
    if report["summary"]["status"] != "ALL_WINDOWS_RETURNED":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
