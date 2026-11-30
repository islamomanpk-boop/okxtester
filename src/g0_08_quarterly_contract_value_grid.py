#!/usr/bin/env python3
"""Read-only quarterly grid of OKX historical dual-volume SWAP candles."""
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
USER_AGENT = "okxtester-g0-08-quarterly-ctval-grid/1.0"
ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
ANCHORS = {
    "2021-12-01_1200": "2021-12-01T12:00:00+00:00",
    "2022-03-01_1200": "2022-03-01T12:00:00+00:00",
    "2022-06-01_1200": "2022-06-01T12:00:00+00:00",
    "2022-09-01_1200": "2022-09-01T12:00:00+00:00",
    "2022-12-01_1200": "2022-12-01T12:00:00+00:00",
    "2023-03-01_1200": "2023-03-01T12:00:00+00:00",
    "2023-06-01_1200": "2023-06-01T12:00:00+00:00",
    "2023-09-01_1200": "2023-09-01T12:00:00+00:00",
    "2023-12-01_1200": "2023-12-01T12:00:00+00:00",
    "2024-03-01_1200": "2024-03-01T12:00:00+00:00",
    "2024-06-01_1200": "2024-06-01T12:00:00+00:00",
    "2024-09-01_1200": "2024-09-01T12:00:00+00:00",
    "2024-12-01_1200": "2024-12-01T12:00:00+00:00",
    "2025-03-01_1200": "2025-03-01T12:00:00+00:00",
    "2025-06-01_1200": "2025-06-01T12:00:00+00:00",
    "2025-09-01_1200": "2025-09-01T12:00:00+00:00",
    "2025-10-20_sample_start": "2025-10-20T08:50:00+00:00",
    "2025-12-01_1200": "2025-12-01T12:00:00+00:00",
    "2026-03-01_1200": "2026-03-01T12:00:00+00:00",
    "2026-06-01_1200": "2026-06-01T12:00:00+00:00",
    "2026-09-01_1200": "2026-09-01T12:00:00+00:00",
    "2026-11-19_sample_end": "2026-11-19T14:00:00+00:00",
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
            raise ValueError(f"{asset}/{anchor}: malformed candle row")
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
        "window_end_utc_exclusive": datetime.fromtimestamp(
            (start_ms + LIMIT * BAR_MS) / 1000, tz=timezone.utc
        ).isoformat(),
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
        "audit_id": "G0-08_OKX_QUARTERLY_CONTRACT_VALUE_GRID_V1",
        "endpoint": "GET /api/v5/market/history-candles",
        "assets": list(ASSETS),
        "anchors_utc": ANCHORS,
        "method": (
            "For each asset/anchor, request 20 one-minute candles using after at the "
            "exclusive window end, filter to the exact UTC window, and calculate "
            "volCcy/vol with Decimal arithmetic for completed nonzero-volume candles."
        ),
        "field_semantics": {
            "vol": "derivative contract count",
            "volCcy": "derivative base-currency volume",
            "confirm": "1 means completed candle",
        },
        "results": [],
        "errors": {},
        "limitations": [
            "This is a coarse grid, not a continuous daily reconstruction.",
            "A ratio difference bounds a possible change only between sampled windows; it does not prove an exact effective timestamp.",
            "A constant ratio at sampled windows does not rule out a temporary change between them.",
            "This audit addresses contract face value only, not tick/lot/minimum/maximum size, position tiers, fees, or L2 semantics.",
        ],
    }
    expected = len(ASSETS) * len(ANCHORS)
    for asset in ASSETS:
        for anchor, start_iso in ANCHORS.items():
            key = f"{asset}/{anchor}"
            try:
                rows = get_candles(f"{asset}-USDT-SWAP", to_ms(start_iso))
                result = analyze(asset, anchor, start_iso, rows)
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
    out = Path("reports/g0_08_quarterly_contract_value_grid_v1.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("G0-08 QUARTERLY HISTORICAL CONTRACT-VALUE GRID")
    print(f"Status: {report['summary']['status']}")
    print(f"Asset/windows: {valid}/{expected}; valid candles: {report['summary']['total_valid_candles']}")
    for result in report["results"]:
        print(
            f"{result['asset']} {result['anchor']}: "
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
