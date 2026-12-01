"""Independent historical parity audit for the unified candle aggregator.

Reads the same hash-pinned VPS CSV + public REST bridge as the historical
replay. A separate streaming batch-style oracle builds 15M/4H/1D bars from
minute constituents. A second 4H cascade reproduces Phase 3's 1M->15M->4H
construction. No source files are changed and no trading events are created.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import tempfile
from pathlib import Path

from src.paper_evidence_ledger_v1 import canonical_bytes
from src.unified_candle_aggregator_v1 import UnifiedCandleAggregator, TIMEFRAMES
from src.phase3_candle_aggregator_v1 import Phase3CandleAggregator
from src.phase3_breakout_failure_observer_v1 import complete_15m_bar, FOUR_HOUR_MS
from src.unified_historical_replay_v1 import (
    ASSETS, _safe_extract_bridge, _validate_bridge_manifest, _sha256_bytes,
)
from src.unified_historical_source_adapter_v1 import iter_verified_confirmed_csv

MINUTE_MS = 60_000
WIDTHS = {"15m": 15, "4h": 240, "1d": 1440}


def _summary(open_ts: int, rows: list[dict], timeframe: str) -> dict:
    width = WIDTHS[timeframe]
    return {
        "bar_open_ts_ms": open_ts,
        "available_ts_ms": open_ts + width * MINUTE_MS,
        "open": rows[0]["open"],
        "high": max(row["high"] for row in rows),
        "low": min(row["low"] for row in rows),
        "close": rows[-1]["close"],
        "vol": sum(row["vol"] for row in rows),
        "vol_ccy": sum(row["vol_ccy"] for row in rows),
        "vol_ccy_quote": sum(row["vol_ccy_quote"] for row in rows),
        "component_minute_count": width,
    }


def _bar_summary(bar: dict) -> dict:
    return {
        key: bar[key] for key in (
            "bar_open_ts_ms", "available_ts_ms", "open", "high", "low",
            "close", "vol", "vol_ccy", "vol_ccy_quote",
            "component_minute_count",
        )
    }


_VOLUME_FIELDS = ("vol", "vol_ccy", "vol_ccy_quote")


def _cascade_equal(left: dict, right: dict) -> bool:
    for key in left:
        if key in _VOLUME_FIELDS:
            if not math.isclose(
                float(left[key]), float(right[key]),
                rel_tol=1e-12, abs_tol=1e-15,
            ):
                return False
        elif left[key] != right[key]:
            return False
    return True


def _digest_normalized(bar: dict) -> dict:
    compact = _bar_summary(bar)
    # The digest proves stream structure and non-volume field identity.
    # Volume is checked separately for every bar: exact equality for the
    # direct minute oracle, and the explicit bounded tolerance for the
    # two-stage cascade. Hashing rounded floats is unsafe because values
    # close to a decimal rounding boundary can hash differently despite
    # satisfying that tolerance.
    for key in _VOLUME_FIELDS:
        compact.pop(key)
    return compact


def _phase3_projection(bar: dict) -> dict:
    return {
        key: bar[key] for key in (
            "bar_open_ts_ms", "available_ts_ms", "open", "high", "low",
            "close", "vol", "component_minute_count",
        )
    }


def _phase3_equal(left: dict, right: dict) -> bool:
    for key in left:
        if key == "vol":
            if not math.isclose(
                float(left[key]), float(right[key]),
                rel_tol=1e-12, abs_tol=1e-15,
            ):
                return False
        elif left[key] != right[key]:
            return False
    return True


def _phase3_digest_row(bar: dict) -> dict:
    projected = _phase3_projection(bar)
    projected["vol"] = float(format(float(projected["vol"]), ".12g"))
    return projected


class _Bucket:
    """Independent fixed-width accumulator; never repairs missing constituents."""

    def __init__(self, timeframe: str, step_ms: int):
        self.timeframe = timeframe
        self.step_ms = step_ms
        self.width_ms = WIDTHS[timeframe] * MINUTE_MS
        self.expected = self.width_ms // step_ms
        self.open_ts = None
        self.rows: list[dict] = []
        self.discarded = 0
        self.last_completed_rows: list[dict] | None = None

    def push(self, ts: int, row: dict) -> dict | None:
        bucket_open = (ts // self.width_ms) * self.width_ms
        if self.open_ts is None:
            if ts != bucket_open:
                self.discarded += 1
                return None
            self.open_ts = bucket_open
            self.rows = []
        expected_ts = self.open_ts + len(self.rows) * self.step_ms
        if ts != expected_ts:
            self.open_ts = None
            self.rows = []
            if ts != bucket_open:
                self.discarded += 1
                return None
            self.open_ts = bucket_open
        self.rows.append(row)
        if len(self.rows) < self.expected:
            return None
        if len(self.rows) != self.expected:
            raise ValueError(f"{self.timeframe} oracle constituent overflow")
        if [self.open_ts + i * self.step_ms for i in range(self.expected)][-1] != ts:
            raise ValueError(f"{self.timeframe} oracle timestamp sequence mismatch")
        self.last_completed_rows = list(self.rows)
        if self.step_ms == MINUTE_MS:
            result = _summary(self.open_ts, self.rows, self.timeframe)
        else:
            # The 4H cascade receives complete 15M bars; sum their volume
            # fields and preserve first/last OHLC exactly.
            result = {
                "bar_open_ts_ms": self.open_ts,
                "available_ts_ms": self.open_ts + self.width_ms,
                "open": self.rows[0]["open"],
                "high": max(item["high"] for item in self.rows),
                "low": min(item["low"] for item in self.rows),
                "close": self.rows[-1]["close"],
                "vol": sum(item["vol"] for item in self.rows),
                "vol_ccy": sum(item["vol_ccy"] for item in self.rows),
                "vol_ccy_quote": sum(item["vol_ccy_quote"] for item in self.rows),
                "component_minute_count": WIDTHS[self.timeframe],
            }
        self.open_ts = None
        self.rows = []
        return result


class _Digest:
    def __init__(self):
        self.count = 0
        self.first = None
        self.last = None
        self.sha = hashlib.sha256()

    def add(self, bar: dict):
        compact = _digest_normalized(bar)
        self.sha.update(canonical_bytes(compact) + b"\n")
        self.count += 1
        if self.first is None:
            self.first = compact["bar_open_ts_ms"]
        self.last = compact["bar_open_ts_ms"]


def audit_asset(asset: str, vps_dir: Path, bridge_dir: Path,
                pins: dict, common_end: int) -> dict:
    vp = pins["vps_snapshot"]["assets"][asset]
    bp = pins["bridge"]["assets"][asset]
    agg = UnifiedCandleAggregator(asset)
    oracle = {
        "15m": _Bucket("15m", MINUTE_MS),
        "4h": _Bucket("4h", MINUTE_MS),
        "1d": _Bucket("1d", MINUTE_MS),
    }
    phase3_cascade_4h = _Bucket("4h", 15 * MINUTE_MS)
    digests = {
        name: {"unified": _Digest(), "independent": _Digest()}
        for name in TIMEFRAMES
    }
    cascade_digest = _Digest()
    mismatch = {name: 0 for name in TIMEFRAMES}
    cascade_mismatch = 0
    cascade_bar_mismatches = 0
    cascade_digest_mismatch = False
    cascade_max_abs_volume_diff = {name: 0.0 for name in _VOLUME_FIELDS}
    cascade_max_rel_volume_diff = {name: 0.0 for name in _VOLUME_FIELDS}
    phase3_engine = Phase3CandleAggregator(asset)
    phase3_15m_mismatches = 0
    phase3_4h_mismatches = 0
    phase3_4h_digest = hashlib.sha256()
    direct_4h_phase3_digest = hashlib.sha256()
    phase3_4h_max_abs_vol_diff = 0.0
    phase3_4h_max_rel_vol_diff = 0.0
    source_rows = {"vps": 0, "rest": 0}
    source_first = {"vps": None, "rest": None}
    source_last = {"vps": None, "rest": None}
    last_ts = None

    def consume(minute: dict):
        nonlocal cascade_mismatch, cascade_bar_mismatches, last_ts
        nonlocal phase3_15m_mismatches, phase3_4h_mismatches
        nonlocal phase3_4h_max_abs_vol_diff, phase3_4h_max_rel_vol_diff
        last_ts = minute["ts"]
        actual = agg.observe_minute(minute)
        oracle_bars = {
            name: oracle[name].push(minute["ts"], minute)
            for name in TIMEFRAMES
        }
        for name in TIMEFRAMES:
            new_bar = actual["completed_bars"][name]
            expected_bar = oracle_bars[name]
            if (new_bar is None) != (expected_bar is None):
                mismatch[name] += 1
            elif new_bar is not None:
                actual_compact = _bar_summary(new_bar)
                if actual_compact != expected_bar:
                    mismatch[name] += 1
                digests[name]["unified"].add(new_bar)
                digests[name]["independent"].add(expected_bar)

        # Independently reproduce Phase 3's two-stage 1M->15M->4H path.
        completed_15m = oracle_bars["15m"]
        if completed_15m is not None:
            independent_4h = phase3_cascade_4h.push(
                completed_15m["bar_open_ts_ms"], completed_15m
            )
            if independent_4h is not None:
                cascade_digest.add(independent_4h)
                direct_4h_for_cascade = oracle_bars["4h"]
                if direct_4h_for_cascade is None or not _cascade_equal(
                    _bar_summary(independent_4h), direct_4h_for_cascade
                ):
                    cascade_mismatch += 1
                    cascade_bar_mismatches += 1
                else:
                    independent_summary = _bar_summary(independent_4h)
                    for field in _VOLUME_FIELDS:
                        delta = abs(float(independent_summary[field]) - float(direct_4h_for_cascade[field]))
                        scale = max(abs(float(independent_summary[field])), abs(float(direct_4h_for_cascade[field])), 1e-300)
                        cascade_max_abs_volume_diff[field] = max(
                            cascade_max_abs_volume_diff[field], delta
                        )
                        cascade_max_rel_volume_diff[field] = max(
                            cascade_max_rel_volume_diff[field], delta / scale
                        )
            component_rows = oracle["15m"].last_completed_rows
            phase3_minute_rows = [
                {key: row[key] for key in ("ts", "open", "high", "low", "close", "vol")}
                for row in component_rows
            ]
            phase3_15m = complete_15m_bar(
                phase3_minute_rows, completed_15m["bar_open_ts_ms"]
            )
            phase3_15m_summary = {
                "bar_open_ts_ms": phase3_15m["ts"],
                "available_ts_ms": phase3_15m["available_at_ts_ms"],
                "open": phase3_15m["open"], "high": phase3_15m["high"],
                "low": phase3_15m["low"], "close": phase3_15m["close"],
                "vol": phase3_15m["vol"],
                "component_minute_count": phase3_15m["component_minute_count"],
            }
            direct_15m_phase3 = {
                "bar_open_ts_ms": completed_15m["bar_open_ts_ms"],
                "available_ts_ms": completed_15m["available_ts_ms"],
                "open": completed_15m["open"], "high": completed_15m["high"],
                "low": completed_15m["low"], "close": completed_15m["close"],
                "vol": completed_15m["vol"],
                "component_minute_count": completed_15m["component_minute_count"],
            }
            if not _phase3_equal(phase3_15m_summary, direct_15m_phase3):
                phase3_15m_mismatches += 1

            phase3_15m["source_minute_event_manifest_sha256"] = hashlib.sha256(
                canonical_bytes({
                    "schema": "PHASE3_PARITY_AUDIT_ONLY_15M_V1",
                    "asset": asset,
                    "bar_open_ts_ms": phase3_15m["ts"],
                    "minute_rows": phase3_minute_rows,
                })
            ).hexdigest()
            phase3_4h = phase3_engine._append_15m_to_4h(phase3_15m)
            if phase3_4h is not None:
                phase3_4h_summary = {
                    "bar_open_ts_ms": phase3_4h["ts"] - FOUR_HOUR_MS,
                    "available_ts_ms": phase3_4h["ts"],
                    "open": phase3_4h["open"], "high": phase3_4h["high"],
                    "low": phase3_4h["low"], "close": phase3_4h["close"],
                    "vol": phase3_4h["vol"],
                    "component_minute_count": phase3_4h["source_minute_event_count"],
                }
                direct_4h = oracle_bars["4h"]
                if direct_4h is None or not _phase3_equal(
                    phase3_4h_summary,
                    {
                        "bar_open_ts_ms": direct_4h["bar_open_ts_ms"],
                        "available_ts_ms": direct_4h["available_ts_ms"],
                        "open": direct_4h["open"], "high": direct_4h["high"],
                        "low": direct_4h["low"], "close": direct_4h["close"],
                        "vol": direct_4h["vol"],
                        "component_minute_count": direct_4h["component_minute_count"],
                    },
                ):
                    phase3_4h_mismatches += 1
                else:
                    phase3_4h_digest.update(
                        canonical_bytes(_phase3_digest_row(phase3_4h_summary)) + b"\\n"
                    )
                    direct_4h_phase3_digest.update(
                        canonical_bytes(_phase3_digest_row({
                            "bar_open_ts_ms": direct_4h["bar_open_ts_ms"],
                            "available_ts_ms": direct_4h["available_ts_ms"],
                            "open": direct_4h["open"], "high": direct_4h["high"],
                            "low": direct_4h["low"], "close": direct_4h["close"],
                            "vol": direct_4h["vol"],
                            "component_minute_count": direct_4h["component_minute_count"],
                        })) + b"\\n"
                    )
                    delta = abs(float(phase3_4h_summary["vol"]) - float(direct_4h["vol"]))
                    scale = max(abs(float(phase3_4h_summary["vol"])), abs(float(direct_4h["vol"])), 1e-300)
                    phase3_4h_max_abs_vol_diff = max(phase3_4h_max_abs_vol_diff, delta)
                    phase3_4h_max_rel_vol_diff = max(phase3_4h_max_rel_vol_diff, delta / scale)
        return

    for source_name, path, pin, source_type in (
        ("vps", vps_dir / vp["file"], vp, "OKX_VPS_CONFIRMED_CSV"),
        ("rest", bridge_dir / bp["file"], bp, "OKX_REST_HISTORY_CANDLES"),
    ):
        iterator = iter_verified_confirmed_csv(
            path, asset=asset, expected_file_sha256=pin["sha256"],
            source_type=source_type,
        )
        for minute in iterator:
            source_rows[source_name] += 1
            if source_first[source_name] is None:
                source_first[source_name] = minute["ts"]
            source_last[source_name] = minute["ts"]
            if source_name == "rest" and minute["ts"] <= vp["last_ts_ms"]:
                raise ValueError(f"{asset} REST bridge overlaps VPS confirmed tail")
            if minute["ts"] <= common_end:
                consume(minute)

    if last_ts != common_end:
        raise ValueError(f"{asset} did not end at the common replay timestamp")
    if source_rows != {"vps": vp["rows"], "rest": bp["rows"]}:
        raise ValueError(f"{asset} source row counts differ from pins")
    if source_first != {
        "vps": pins["vps_snapshot"]["first_ts_ms"],
        "rest": bp["first_ts_ms"],
    } or source_last != {
        "vps": vp["last_ts_ms"],
        "rest": bp["last_ts_ms"],
    }:
        raise ValueError(f"{asset} source timestamp bounds differ from pins")
    if bp["first_ts_ms"] != vp["last_ts_ms"] + MINUTE_MS:
        raise ValueError(f"{asset} REST source does not begin after VPS tail")
    for name in TIMEFRAMES:
        left = digests[name]["unified"]
        right = digests[name]["independent"]
        if (left.count, left.first, left.last, left.sha.hexdigest()) != (
            right.count, right.first, right.last, right.sha.hexdigest()
        ):
            mismatch[name] += 1
        if oracle[name].discarded != agg.discarded_minutes[name]:
            mismatch[name] += 1
    direct_4h_digest = digests["4h"]["independent"]
    cascade_digest_mismatch = (
        cascade_digest.count != direct_4h_digest.count
        or cascade_digest.sha.hexdigest() != direct_4h_digest.sha.hexdigest()
    )
    if cascade_digest_mismatch:
        cascade_mismatch += 1
    if phase3_4h_digest.hexdigest() != direct_4h_phase3_digest.hexdigest():
        phase3_4h_mismatches += 1
    return {
        "asset": asset,
        "source_rows_verified": source_rows,
        "common_endpoint_ts_ms": last_ts,
        "gap_count": agg.gap_count,
        "timeframes": {
            name: {
                "bar_count": digests[name]["unified"].count,
                "first_open_ts_ms": digests[name]["unified"].first,
                "last_open_ts_ms": digests[name]["unified"].last,
                "unified_stream_sha256": digests[name]["unified"].sha.hexdigest(),
                "independent_stream_sha256": digests[name]["independent"].sha.hexdigest(),
                "mismatch_count": mismatch[name],
                "discarded_incomplete_minutes": oracle[name].discarded,
                "unified_discarded_minutes": agg.discarded_minutes[name],
            }
            for name in TIMEFRAMES
        },
        "independent_two_stage_4h": {
            "bar_count": cascade_digest.count,
            "stream_sha256": cascade_digest.sha.hexdigest(),
            "mismatch_count_vs_direct_4h": cascade_mismatch,
            "bar_mismatch_count_vs_direct_4h": cascade_bar_mismatches,
            "digest_mismatch_vs_direct_4h": cascade_digest_mismatch,
            "direct_4h_bar_count": direct_4h_digest.count,
            "direct_4h_stream_sha256": direct_4h_digest.sha.hexdigest(),
            "max_abs_volume_difference": cascade_max_abs_volume_diff,
            "max_relative_volume_difference": cascade_max_rel_volume_diff,
        },
        "phase3_engine_reference": {
            "completed_15m_mismatch_count": phase3_15m_mismatches,
            "completed_4h_mismatch_count": phase3_4h_mismatches,
            "completed_4h_stream_sha256": phase3_4h_digest.hexdigest(),
            "direct_4h_common_fields_sha256": direct_4h_phase3_digest.hexdigest(),
            "max_abs_4h_vol_difference": phase3_4h_max_abs_vol_diff,
            "max_relative_4h_vol_difference": phase3_4h_max_rel_vol_diff,
        },
        "pass": (
            all(value == 0 for value in mismatch.values())
            and cascade_mismatch == 0
            and phase3_15m_mismatches == 0
            and phase3_4h_mismatches == 0
        ),
    }


def run(vps_dir: Path, artifact_zip: Path, pins_path: Path, output_path: Path) -> dict:
    pins_bytes = pins_path.read_bytes()
    pins = json.loads(pins_bytes)
    if pins.get("schema") != "UNIFIED_HISTORICAL_SOURCE_PINS_V1":
        raise ValueError("historical source pin schema mismatch")
    bridge_pin = pins["bridge"]
    digest = hashlib.sha256(artifact_zip.read_bytes()).hexdigest()
    if digest != bridge_pin["artifact_zip_sha256"]:
        raise ValueError("bridge artifact ZIP SHA-256 mismatch")
    names = {bridge_pin["assets"][a]["file"] for a in ASSETS}
    with tempfile.TemporaryDirectory(prefix="unified-parity-") as temp:
        root = Path(temp)
        _safe_extract_bridge(artifact_zip, root, names)
        manifest_path = root / "public_history_bridge_manifest.json"
        if _sha256_bytes(manifest_path.read_bytes()) != bridge_pin["manifest_sha256"]:
            raise ValueError("bridge manifest SHA-256 mismatch")
        _validate_bridge_manifest(json.loads(manifest_path.read_bytes()), pins)
        results = [
            audit_asset(
                asset, vps_dir, root / "bridge", pins,
                pins["replay_policy"]["common_end_ts_ms"],
            )
            for asset in ASSETS
        ]
    report = {
        "schema": "UNIFIED_HISTORICAL_PARITY_AUDIT_V1",
        "source_pins_sha256": _sha256_bytes(pins_bytes),
        "bridge_artifact_sha256": digest,
        "common_endpoint_utc": pins["replay_policy"]["common_end_utc"],
        "assets": results,
        "all_five_assets_pass": len(results) == 5 and all(item["pass"] for item in results),
        "source_data_modified": False,
        "orders_or_fills_created": False,
        "live_runtime_started": False,
        "scope_note": (
            "Independent OHLCV/time-boundary aggregation parity only. The 4H "
            "cascade reproduces Phase 3's two-stage construction; it is not a "
            "historical execution of the legacy WebSocket receipt validator. "
            "No detector-state, strategy-performance, or paper-readiness claim."
        ),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "all_five_assets_pass": report["all_five_assets_pass"],
        "assets": {
            item["asset"]: {
                name: item["timeframes"][name]["mismatch_count"]
                for name in TIMEFRAMES
            } | {
                "independent_4h_mismatches": item["independent_two_stage_4h"]["mismatch_count_vs_direct_4h"],
                "independent_4h_bar_mismatches": item["independent_two_stage_4h"]["bar_mismatch_count_vs_direct_4h"],
                "independent_4h_digest_mismatch": item["independent_two_stage_4h"]["digest_mismatch_vs_direct_4h"],
                "independent_4h_bar_count": item["independent_two_stage_4h"]["bar_count"],
                "phase3_15m_mismatches": item["phase3_engine_reference"]["completed_15m_mismatch_count"],
                "phase3_4h_mismatches": item["phase3_engine_reference"]["completed_4h_mismatch_count"],
            }
            for item in results
        },
        "output": str(output_path),
    }, indent=2))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vps-dir", type=Path, required=True)
    parser.add_argument("--bridge-artifact-zip", type=Path, required=True)
    parser.add_argument("--pins", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run(args.vps_dir, args.bridge_artifact_zip, args.pins, args.output)
    if not report["all_five_assets_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
