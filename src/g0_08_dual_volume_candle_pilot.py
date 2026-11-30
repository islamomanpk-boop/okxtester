#!/usr/bin/env python3
"""Small read-only pilot of OKX historical SWAP candle volume semantics.

Fetches 20 completed 1m candles in three bounded windows for each of the five
research USDT perpetuals. Uses only public market-data endpoints; no API keys,
private account endpoints, trading, or strategy calculations.
"""
import hashlib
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
USER_AGENT = "okxtester-g0-08-dual-volume-pilot/1.0"
ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
ANCHORS = {
    "sample_start": "2025-10-20T08:50:00+00:00",
    "sample_middle": "2026-05-20T12:00:00+00:00",
    "sample_end": "2026-11-19T14:00:00+00:00",
}
BAR_MS = 60_000
LIMIT = 20


def to_ms(iso_value):
    return int(datetime.fromisoformat(iso_value).timestamp() * 1000)


def dec(value, field):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{field} is not a valid decimal: {value!r}") from exc
    if not result.is_finite():
        raise ValueError(f"{field} must be finite")
    return result


def request_json(endpoint, params, timeout=25):
    query = urlencode(params)
    url = f"{API_BASE}{endpoint}?{query}"
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict) or payload.get("code") != "0":
        raise RuntimeError(
            f"OKX API error: code={payload.get('code') if isinstance(payload, dict) else None} "
            f"msg={payload.get('msg') if isinstance(payload, dict) else None}"
        )
    rows = payload.get("data")
    if not isinstance(rows, list):
        raise ValueError("OKX candle response data is not a list")
    return payload


def analyze_candles(asset, anchor_name, anchor_ms, rows):
    selected = []
    skipped = {"outside_window": 0, "unconfirmed": 0, "zero_contract_volume": 0}
    for row in rows:
        if not isinstance(row, list) or len(row) < 9:
            raise ValueError(f"{asset}/{anchor_name}: malformed candle row: {row!r}")
        ts = int(row[0])
        if not (anchor_ms <= ts < anchor_ms + LIMIT * BAR_MS):
            skipped["outside_window"] += 1
            continue
        if str(row[8]) != "1":
            skipped["unconfirmed"] += 1
            continue
        contracts = dec(row[5], "vol")
        base_volume = dec(row[6], "volCcy")
        if contracts <= 0:
            skipped["zero_contract_volume"] += 1
            continue
        if base_volume <= 0:
            raise ValueError(
                f"{asset}/{anchor_name}: positive contract volume with non-positive volCcy"
            )
        ratio = base_volume / contracts
        selected.append({
            "ts_ms": ts,
            "vol_contracts": str(contracts),
            "volCcy_base": str(base_volume),
            "volCcyQuote": str(row[7]),
            "implied_ctVal_base_per_contract": str(ratio.normalize()),
            "confirm": str(row[8]),
        })

    ratios = Counter(item["implied_ctVal_base_per_contract"] for item in selected)
    return {
        "asset": asset,
        "anchor": anchor_name,
        "anchor_utc": ANCHORS[anchor_name],
        "rows_returned": len(rows),
        "completed_nonzero_volume_rows": len(selected),
        "distinct_exact_ratios": len(ratios),
        "ratio_frequency": [
            {"implied_ctVal": value, "candle_count": count}
            for value, count in ratios.most_common()
        ],
        "skipped": skipped,
        "candles": selected,
    }


def main():
    report = {
        "audit_id": "G0-08_OKX_DUAL_VOLUME_CANDLE_PILOT_V1",
        "source": {
            "endpoint": "GET /api/v5/market/history-candles",
            "instrument_ids": [f"{asset}-USDT-SWAP" for asset in ASSETS],
            "bar": "1m",
            "limit_per_asset_anchor": LIMIT,
            "authentication": "public endpoint; no credentials used",
            "field_semantics": {
                "vol": "number of contracts for derivatives",
                "volCcy": "base-currency amount for derivatives",
                "confirm": "1 means completed candle",
            },
        },
        "method": (
            "Each sample request is bounded by both after and before cursors to isolate " 
            "the intended 20-minute UTC window. For completed nonzero-volume linear USDT SWAP candles, calculate "
            "volCcy / vol using Decimal arithmetic as an implied base-currency "
            "contract value. This pilot samples three short windows only."
        ),
        "anchors_utc": ANCHORS,
        "results": [],
        "errors": {},
        "limitations": [
            "This is a sparse pilot, not a full-window historical reconstruction.",
            "A ratio in one candle is an implied value, not by itself proof of a change effective timestamp.",
            "The after cursor is set to the exclusive end of each target window; returned rows are then filtered to the exact window.",
            "No-trade candles cannot establish contract value.",
            "Exact ratio uniqueness can be affected by venue volume precision; preserve raw fields.",
            "This does not test tick size, lot size, minimum/maximum quantity, position tiers, or fees.",
        ],
    }

    for asset in ASSETS:
        for anchor_name, anchor_iso in ANCHORS.items():
            anchor_ms = to_ms(anchor_iso)
            key = f"{asset}/{anchor_name}"
            try:
                payload = request_json(
                    "/market/history-candles",
                    {
                        "instId": f"{asset}-USDT-SWAP",
                        "bar": "1m",
                        "after": str(anchor_ms + LIMIT * BAR_MS),
                        "after": str(anchor_ms + LIMIT * BAR_MS),
                        "limit": str(LIMIT),
                    },
                )
                result = analyze_candles(asset, anchor_name, anchor_ms, payload["data"])
                report["results"].append(result)
                if result["completed_nonzero_volume_rows"] == 0:
                    report["errors"][key] = "No completed nonzero-volume candle in requested window"
            except (HTTPError, URLError, TimeoutError, ValueError, RuntimeError) as exc:
                report["errors"][key] = f"{type(exc).__name__}: {exc}"
            time.sleep(0.15)

    expected = len(ASSETS) * len(ANCHORS)
    valid = sum(
        1 for item in report["results"]
        if item["completed_nonzero_volume_rows"] > 0
    )
    report["summary"] = {
        "asset_anchor_pairs_expected": expected,
        "asset_anchor_pairs_with_valid_candles": valid,
        "total_completed_nonzero_volume_candles": sum(
            item["completed_nonzero_volume_rows"] for item in report["results"]
        ),
        "status": (
            "PILOT_DATA_RETURNED_ALL_FIVE_ASSETS"
            if valid == expected and not report["errors"]
            else "PILOT_INCOMPLETE_REVIEW_ERRORS_AND_COVERAGE"
        ),
    }

    raw = json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    report["source"]["report_sha256_before_hash_field"] = hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()
    output = Path("reports/g0_08_dual_volume_candle_pilot_v1.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )

    print("G0-08 OKX DUAL-VOLUME HISTORICAL CANDLE PILOT")
    print(f"Status: {report['summary']['status']}")
    print(
        f"Asset/date pairs: {valid}/{expected}; "
        f"completed nonzero-volume candles: "
        f"{report['summary']['total_completed_nonzero_volume_candles']}"
    )
    for item in report["results"]:
        top = item["ratio_frequency"][:3]
        print(
            f"{item['asset']} {item['anchor']}: "
            f"valid={item['completed_nonzero_volume_rows']} "
            f"distinct_ratios={item['distinct_exact_ratios']} top={top}"
        )
    if report["errors"]:
        print("Errors:", json.dumps(report["errors"], sort_keys=True))
    print(f"Report: {output}")
    if report["summary"]["status"] != "PILOT_DATA_RETURNED_ALL_FIVE_ASSETS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
