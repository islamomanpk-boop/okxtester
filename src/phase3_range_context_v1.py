"""Incremental Phase 3 range-context reconstruction and causal threshold seed.

This module computes the accepted 4H detector features and prior-only
EXPANDING_PRIOR / UNIQUE_4H_FEATURE_ROWS thresholds. It emits contexts only;
it does not create candidates, orders, fills, trades, or PnL.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from collections import deque
from pathlib import Path
from typing import Any

from src.expanding_prior_threshold_v1 import (
    ExpandingPriorThresholdState,
    FOUR_HOURS_MS,
    POLICY_ID,
    POPULATION_ID,
)

MINUTE_MS = 60_000
FIFTEEN_MINUTES_MS = 900_000
FIFTEEN_MINUTES_PER_CONTEXT = 16
FEATURE_ROWS_PER_ASSET = 2358
HISTORICAL_CONTEXTS_PER_ASSET = 2357
MATURED_PRIOR_CONTEXTS_PER_ASSET = 2356
COVERAGE_EXCEPTION_SNAPSHOT_MS = 1_795_089_600_000
COVERAGE_EXCEPTION_ROWS = 10
SCHEMA_VERSION = "PHASE3_RANGE_CONTEXT_V1"
THRESHOLD_SEED_SCHEMA = "PHASE3_THRESHOLD_SEED_V1"

ASSETS = ("BTC", "ETH", "SOL", "DOGE", "AVAX")
EXPECTED_FEATURE_GIT_BLOBS = {
    "BTC": "e422073b993cf5d9d11050216509165277339710",
    "ETH": "c38641d3846931afd6e44a7f39318251fe3c5653",
    "SOL": "5ba90a99a33924f3de6bcbe9cd1d76aa0a9dd207",
    "DOGE": "5fb8cb621628e069b1e2500f8047eb908b031909",
    "AVAX": "06b6f7ee947ef5e62b8cf2b9cc64fb7caaa523e5",
}
G0_04_ARTIFACT_ZIP_SHA256 = (
    "ef6204b546b49880675514bf76b4f6cb86e2821ba2b0d1d5412549927388f0a1"
)
G0_04_THRESHOLD_CSV_SHA256 = (
    "39bc0a66112bdce96282a46ef9caac82765131d0ff36ee9e722497bd5c908b0d"
)
G0_05_SOURCE_MANIFEST_ID = (
    "8458ca73f07db7d3ff4517123dd0d6b33acb39e99174ecd39056b585a9988c82"
)


class RangeContextError(RuntimeError):
    """Fail-closed context or threshold reconstruction error."""


def canonical_json_bytes(value: dict[str, Any]) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")


def sha256_hex(value: bytes | str) -> str:
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def _integer(value: Any, field: str) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{field} must be an exact integer")
    try:
        result = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{field} must be an exact integer") from exc
    if result != value:
        raise ValueError(f"{field} must be an exact integer")
    return result


def _finite(value: Any, field: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{field} must be finite numeric")
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{field} must be finite numeric") from exc
    if not math.isfinite(result):
        raise ValueError(f"{field} must be finite numeric")
    return result


def _feature_rows(path: Path, asset: str, *, verify_git_blob: bool) -> dict[int, float]:
    raw = path.read_bytes()
    if verify_git_blob:
        actual_blob = git_blob_sha1(raw)
        expected_blob = EXPECTED_FEATURE_GIT_BLOBS[asset]
        if actual_blob != expected_blob:
            raise RangeContextError(
                f"{asset}: historical detector feature Git blob mismatch"
            )
    text = raw.decode("utf-8")
    rows = list(csv.DictReader(text.splitlines()))
    if len(rows) != FEATURE_ROWS_PER_ASSET:
        raise RangeContextError(
            f"{asset}: expected {FEATURE_ROWS_PER_ASSET} historical feature rows, got {len(rows)}"
        )
    output: dict[int, float] = {}
    for row in rows:
        snapshot_text = row.get("available_at_ts_ms")
        if not isinstance(snapshot_text, str) or not snapshot_text.strip().isdigit():
            raise RangeContextError(f"{asset}: available_at_ts_ms must be an integer CSV field")
        snapshot = int(snapshot_text.strip())
        width = _finite(row.get("channel_width_pct"), "channel_width_pct")
        if snapshot <= 0 or snapshot % FOUR_HOURS_MS or width < 0:
            raise RangeContextError(f"{asset}: invalid historical feature snapshot/width")
        if snapshot in output:
            raise RangeContextError(f"{asset}: duplicate historical feature snapshot")
        output[snapshot] = width
    return output


def build_threshold_seed(
    features_dir: Path,
    *,
    verify_git_blobs: bool = True,
) -> dict[str, Any]:
    """Replay the accepted historical feature rows into five causal threshold states."""
    features_dir = Path(features_dir)
    assets: dict[str, dict] = {}
    summaries: dict[str, dict] = {}
    for asset in ASSETS:
        path = features_dir / f"{asset}_features_original_v1.csv"
        if not path.is_file():
            raise FileNotFoundError(path)
        feature_by_available = _feature_rows(
            path, asset, verify_git_blob=verify_git_blobs
        )
        context_times = sorted(
            stamp for stamp in feature_by_available
            if stamp - FOUR_HOURS_MS in feature_by_available
        )
        if len(context_times) != HISTORICAL_CONTEXTS_PER_ASSET:
            raise RangeContextError(
                f"{asset}: expected {HISTORICAL_CONTEXTS_PER_ASSET} lagged contexts, got {len(context_times)}"
            )
        if context_times[-1] != COVERAGE_EXCEPTION_SNAPSHOT_MS:
            raise RangeContextError(f"{asset}: final historical coverage exception timestamp mismatch")
        state = ExpandingPriorThresholdState(asset)
        selected_thresholds = 0
        for snapshot_ms in context_times:
            calibration_width = feature_by_available[snapshot_ms - FOUR_HOURS_MS]
            threshold = state.threshold_for(snapshot_ms)
            if threshold is not None:
                selected_thresholds += 1
            completed_rows = (
                COVERAGE_EXCEPTION_ROWS
                if snapshot_ms == COVERAGE_EXCEPTION_SNAPSHOT_MS
                else FIFTEEN_MINUTES_PER_CONTEXT
            )
            state.observe_context(snapshot_ms, calibration_width, completed_rows)
        if selected_thresholds != 2177:
            raise RangeContextError(f"{asset}: expected 2177 selected threshold rows, got {selected_thresholds}")
        if state.prior_context_count != MATURED_PRIOR_CONTEXTS_PER_ASSET:
            raise RangeContextError(
                f"{asset}: expected {MATURED_PRIOR_CONTEXTS_PER_ASSET} matured priors, got {state.prior_context_count}"
            )
        if state._last_observed_snapshot_ms != context_times[-1]:
            raise RangeContextError(f"{asset}: final historical snapshot mismatch")
        assets[asset] = state.to_dict()
        summaries[asset] = {
            "historical_feature_rows": len(feature_by_available),
            "historical_lagged_contexts": len(context_times),
            "selected_threshold_rows": selected_thresholds,
            "matured_prior_contexts": state.prior_context_count,
            "last_observed_snapshot_ms": state._last_observed_snapshot_ms,
        }

    manifest = {
        "schema_version": THRESHOLD_SEED_SCHEMA,
        "policy_id": POLICY_ID,
        "population_id": POPULATION_ID,
        "g0_04_artifact_zip_sha256": G0_04_ARTIFACT_ZIP_SHA256,
        "g0_04_threshold_csv_sha256": G0_04_THRESHOLD_CSV_SHA256,
        "g0_05_source_manifest_id": G0_05_SOURCE_MANIFEST_ID,
        "feature_git_blob_ids": EXPECTED_FEATURE_GIT_BLOBS,
        "coverage_exception": {
            "snapshot_ms": COVERAGE_EXCEPTION_SNAPSHOT_MS,
            "completed_15m_rows": COVERAGE_EXCEPTION_ROWS,
        },
        "assets": summaries,
    }
    manifest_id = sha256_hex(canonical_json_bytes(manifest))
    return {
        "schema_version": THRESHOLD_SEED_SCHEMA,
        "source_manifest": manifest,
        "source_manifest_id": manifest_id,
        "states": assets,
    }


def verify_threshold_seed(seed: dict[str, Any]) -> dict[str, ExpandingPriorThresholdState]:
    if not isinstance(seed, dict) or seed.get("schema_version") != THRESHOLD_SEED_SCHEMA:
        raise RangeContextError("unsupported Phase 3 threshold seed schema")
    manifest = seed.get("source_manifest")
    if not isinstance(manifest, dict) or manifest.get("schema_version") != THRESHOLD_SEED_SCHEMA:
        raise RangeContextError("threshold seed source manifest is missing or unsupported")
    expected_id = sha256_hex(canonical_json_bytes(manifest))
    if seed.get("source_manifest_id") != expected_id:
        raise RangeContextError("threshold seed source manifest hash mismatch")
    if manifest.get("policy_id") != POLICY_ID or manifest.get("population_id") != POPULATION_ID:
        raise RangeContextError("threshold seed policy/population mismatch")
    if manifest.get("g0_04_artifact_zip_sha256") != G0_04_ARTIFACT_ZIP_SHA256:
        raise RangeContextError("threshold seed G0-04 artifact identity mismatch")
    if manifest.get("g0_04_threshold_csv_sha256") != G0_04_THRESHOLD_CSV_SHA256:
        raise RangeContextError("threshold seed threshold artifact identity mismatch")
    if manifest.get("feature_git_blob_ids") != EXPECTED_FEATURE_GIT_BLOBS:
        raise RangeContextError("threshold seed feature Git blob identities mismatch")
    if manifest.get("coverage_exception") != {
        "snapshot_ms": COVERAGE_EXCEPTION_SNAPSHOT_MS,
        "completed_15m_rows": COVERAGE_EXCEPTION_ROWS,
    }:
        raise RangeContextError("threshold seed coverage exception mismatch")
    raw_states = seed.get("states")
    if not isinstance(raw_states, dict) or set(raw_states) != set(ASSETS):
        raise RangeContextError("threshold seed must contain exactly the five approved assets")
    states = {
        asset: ExpandingPriorThresholdState.from_dict(raw_states[asset])
        for asset in ASSETS
    }
    for asset, state in states.items():
        if state.asset != asset:
            raise RangeContextError(f"{asset}: threshold seed asset identity mismatch")
        if state.prior_context_count != MATURED_PRIOR_CONTEXTS_PER_ASSET:
            raise RangeContextError(f"{asset}: unexpected seeded prior count")
        summary = manifest.get("assets", {}).get(asset, {})
        if summary.get("matured_prior_contexts") != MATURED_PRIOR_CONTEXTS_PER_ASSET:
            raise RangeContextError(f"{asset}: threshold seed manifest prior count mismatch")
        if summary.get("last_observed_snapshot_ms") != state._last_observed_snapshot_ms:
            raise RangeContextError(f"{asset}: threshold seed manifest snapshot mismatch")
    return states


def _pair_overlap(high_a: float, low_a: float, high_b: float, low_b: float) -> float | None:
    intersection = max(0.0, min(high_a, high_b) - max(low_a, low_b))
    smaller = min(high_a - low_a, high_b - low_b)
    if smaller == 0:
        return None
    return min(1.0, max(0.0, intersection / smaller))


class Phase3RangeContextBuilder:
    """Incrementally reconstruct distinct current and one-bar-lagged 4H contexts."""

    def __init__(
        self,
        asset: str,
        threshold_state: ExpandingPriorThresholdState,
        source_manifest_id: str,
        source_file_paths: list[str],
    ):
        if asset not in ASSETS:
            raise ValueError("asset is not in the approved five-asset universe")
        if not isinstance(source_manifest_id, str) or len(source_manifest_id) != 64:
            raise ValueError("source_manifest_id must be a SHA-256 hex identity")
        if any(ch not in "0123456789abcdef" for ch in source_manifest_id):
            raise ValueError("source_manifest_id must be lowercase SHA-256 hex")
        if (not isinstance(source_file_paths, list) or not source_file_paths
                or any(not isinstance(item, str) or not item.strip() for item in source_file_paths)):
            raise ValueError("source_file_paths are required and must be non-empty strings")
        self.asset = asset
        self.threshold_state = threshold_state
        if threshold_state.asset != asset:
            raise ValueError("threshold state asset mismatch")
        self.source_manifest_id = source_manifest_id
        self.source_file_paths = list(source_file_paths)
        self.bars: deque[dict] = deque(maxlen=13)
        self.last_bar_ts_ms: int | None = None
        self.previous_feature_snapshot: dict | None = None
        self.pending_context: dict | None = None
        self.gap_count = 0
        self.context_count = 0

    @staticmethod
    def _validate_4h_bar(bar: dict) -> dict:
        if not isinstance(bar, dict):
            raise ValueError("4H bar must be an object")
        ts = _integer(bar.get("ts"), "4H bar ts")
        if ts <= 0 or ts % FOUR_HOURS_MS:
            raise ValueError("4H bar timestamp must be a positive epoch-aligned close")
        values = {key: _finite(bar.get(key), f"4H bar {key}")
                  for key in ("open", "high", "low", "close", "vol")}
        o, h, l, c, v = (values[key] for key in ("open", "high", "low", "close", "vol"))
        if min(o, h, l, c) <= 0 or v < 0 or h < max(o, l, c) or l > min(o, h, c):
            raise ValueError("invalid 4H OHLCV geometry")
        count = _integer(bar.get("component_15m_count"), "component_15m_count")
        if count != 16:
            raise ValueError("4H context requires exactly 16 complete 15m component bars")
        minute_count = _integer(bar.get("source_minute_event_count"), "source_minute_event_count")
        bar_count = _integer(bar.get("source_15m_bar_count"), "source_15m_bar_count")
        manifests = bar.get("source_15m_bar_manifest_ids")
        source_manifest = bar.get("source_minute_event_manifest_sha256")
        if minute_count != 240 or bar_count != 16:
            raise ValueError("4H source provenance must represent 240 minutes and 16 15m bars")
        if (not isinstance(manifests, list) or len(manifests) != 16
                or any(not isinstance(item, str) or len(item) != 64
                       or any(ch not in "0123456789abcdef" for ch in item)
                       for item in manifests)):
            raise ValueError("4H source provenance requires 16 SHA-256 15m manifests")
        if (not isinstance(source_manifest, str) or len(source_manifest) != 64
                or any(ch not in "0123456789abcdef" for ch in source_manifest)):
            raise ValueError("4H source minute manifest SHA-256 is missing")
        expected_source_manifest = sha256_hex(canonical_json_bytes({
            "schema": "PHASE3_4H_SOURCE_MANIFEST_V1",
            "four_hour_open_ts_ms": ts - FOUR_HOURS_MS,
            "source_15m_manifest_ids": manifests,
            "source_minute_event_count": 240,
        }))
        if source_manifest != expected_source_manifest:
            raise ValueError("4H source minute manifest does not match its 15M source manifests")
        return {
            "ts": ts, **values, "component_15m_count": count,
            "source_minute_event_count": minute_count,
            "source_15m_bar_count": bar_count,
            "source_15m_bar_manifest_ids": list(manifests),
            "source_minute_event_manifest_sha256": source_manifest,
        }

    def _mark_pending_incomplete(self) -> None:
        if self.pending_context is None:
            return
        snapshot = self.pending_context["snapshot_ms"]
        width = self.pending_context["calibration_width_pct"]
        if snapshot > (self.threshold_state._last_observed_snapshot_ms or 0):
            self.threshold_state.observe_context(
                snapshot, 0.0 if width is None else width, 0
            )
        self.pending_context = None

    def _commit_pending_complete(self) -> None:
        if self.pending_context is None:
            return
        snapshot = self.pending_context["snapshot_ms"]
        width = self.pending_context["calibration_width_pct"]
        if snapshot > (self.threshold_state._last_observed_snapshot_ms or 0):
            self.threshold_state.observe_context(
                snapshot, 0.0 if width is None else width,
                0 if width is None else 16,
            )
        self.pending_context = None

    def _serialize_context(
        self, ts: int, feature: dict, threshold: dict | None,
        prior_count: int, context_kind: str,
    ) -> dict:
        return {
            "asset": self.asset,
            "snapshot_id": f"{self.asset}|{ts}",
            "snapshot_index": ts // FOUR_HOURS_MS,
            "snapshot_ms": ts,
            "snapshot_available_at_ts_ms": ts,
            "snapshot_next_available_ts_ms": ts + FOUR_HOURS_MS,
            "snapshot_valid_from_ts_ms": ts,
            "snapshot_valid_until_ts_ms": ts + FOUR_HOURS_MS,
            "upper": feature["upper"],
            "lower": feature["lower"],
            "channel_width_pct": feature["channel_width_pct"],
            "efficiency": feature["efficiency"],
            "overlap": feature["overlap"],
            "threshold_p25": None if threshold is None else threshold["p25"],
            "threshold_p40": None if threshold is None else threshold["p40"],
            "threshold_policy_id": POLICY_ID,
            "threshold_population_id": POPULATION_ID,
            "threshold_prior_observation_count": prior_count,
            "threshold_calibration_start_ts_ms": (
                None if threshold is None else threshold["first_prior_context_ms"]
            ),
            "threshold_calibration_end_ts_ms": (
                None if threshold is None else threshold["last_prior_context_ms"]
            ),
            "source_sha256_manifest_id": self.source_manifest_id,
            "source_file_paths": list(self.source_file_paths),
            "context_feature_version": context_kind,
            "context_kind": context_kind,
            "context_source_manifest_sha256": feature["context_source_manifest_sha256"],
            "context_source_bar_timestamps_ms": list(feature["context_source_bar_timestamps_ms"]),
            "context_available_at_ts_ms": ts,
            "execution_mode": "NONE",
        }

    def observe_4h_bar(self, bar: dict) -> dict | None:
        current = self._validate_4h_bar(bar)
        ts = current["ts"]
        if self.last_bar_ts_ms is not None and ts <= self.last_bar_ts_ms:
            raise ValueError("4H bars must be strictly increasing")
        contiguous = (
            self.last_bar_ts_ms is not None
            and ts - self.last_bar_ts_ms == FOUR_HOURS_MS
        )
        if self.last_bar_ts_ms is not None and not contiguous:
            self._mark_pending_incomplete()
            self.bars.clear()
            self.previous_feature_snapshot = None
            self.gap_count += 1
        elif contiguous:
            self._commit_pending_complete()

        self.bars.append(current)
        self.last_bar_ts_ms = ts
        if len(self.bars) < 13:
            return None

        channel = list(self.bars)[-12:]
        closes = [item["close"] for item in self.bars]
        upper = max(item["high"] for item in channel)
        lower = min(item["low"] for item in channel)
        if lower <= 0 or upper < lower:
            raise RangeContextError("invalid 12-bar channel geometry")
        width_pct = (upper / lower - 1.0) * 100.0
        if not math.isfinite(width_pct) or width_pct <= 0:
            raise RangeContextError("12-bar channel width must be positive and finite")
        path = sum(abs(b - a) for a, b in zip(closes, closes[1:]))
        efficiency = 0.0 if path == 0 else abs(closes[-1] - closes[0]) / path
        overlaps = [
            ratio for a, b in zip(channel, channel[1:])
            if (ratio := _pair_overlap(a["high"], a["low"], b["high"], b["low"])) is not None
        ]
        overlap = None if not overlaps else sum(overlaps) / len(overlaps)
        context_source_rows = [
            {
                "four_hour_close_ts_ms": item["ts"],
                "source_minute_event_manifest_sha256": item["source_minute_event_manifest_sha256"],
            }
            for item in list(self.bars)
        ]
        context_source_manifest = {
            "schema_version": "PHASE3_4H_CONTEXT_SOURCE_MANIFEST_V1",
            "asset": self.asset,
            "bars": context_source_rows,
        }
        context_source_manifest_sha256 = sha256_hex(canonical_json_bytes(context_source_manifest))
        current_feature = {
            "upper": upper,
            "lower": lower,
            "channel_width_pct": width_pct,
            "efficiency": efficiency,
            "overlap": overlap,
            "context_source_manifest_sha256": context_source_manifest_sha256,
            "context_source_bar_timestamps_ms": [item["ts"] for item in list(self.bars)],
        }

        threshold = self.threshold_state.threshold_for(ts)
        prior_count = self.threshold_state.prior_context_count
        rejection_context = None
        if overlap is not None and math.isfinite(overlap):
            rejection_context = self._serialize_context(
                ts, current_feature, threshold, prior_count,
                "SIDEWAYS_DETECTOR_ORIGINAL_V1",
            )

        breakout_context = None
        previous = self.previous_feature_snapshot
        if (previous is not None and previous.get("overlap") is not None
                and math.isfinite(previous["overlap"])):
            breakout_context = self._serialize_context(
                ts, previous, threshold, prior_count,
                "HISTORICAL_BREAKOUT_CONTEXT_V1",
            )

        calibration_width = (
            None if previous is None else previous["channel_width_pct"]
        )
        self.pending_context = {
            "snapshot_ms": ts,
            "calibration_width_pct": calibration_width,
        }
        self.previous_feature_snapshot = current_feature
        self.context_count += 1
        return {
            "asset": self.asset,
            "snapshot_id": f"{self.asset}|{ts}",
            "snapshot_index": ts // FOUR_HOURS_MS,
            "snapshot_ms": ts,
            "snapshot_available_at_ts_ms": ts,
            "snapshot_next_available_ts_ms": ts + FOUR_HOURS_MS,
            "rejection_context": rejection_context,
            "breakout_context": breakout_context,
            "context_feature_status": (
                "VALID" if rejection_context is not None else "OVERLAP_UNAVAILABLE"
            ),
            "source_sha256_manifest_id": self.source_manifest_id,
            "source_file_paths": list(self.source_file_paths),
            "execution_mode": "NONE",
        }

    def checkpoint(self) -> dict:
        return {
            "schema_version": SCHEMA_VERSION,
            "asset": self.asset,
            "source_manifest_id": self.source_manifest_id,
            "source_file_paths": list(self.source_file_paths),
            "threshold_state": self.threshold_state.to_dict(),
            "bars": list(self.bars),
            "last_bar_ts_ms": self.last_bar_ts_ms,
            "previous_feature_snapshot": self.previous_feature_snapshot,
            "pending_context": self.pending_context,
            "gap_count": self.gap_count,
            "context_count": self.context_count,
        }

    @classmethod
    def restore(cls, payload: dict) -> "Phase3RangeContextBuilder":
        if not isinstance(payload, dict) or payload.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("unsupported Phase 3 range-context checkpoint")
        threshold = ExpandingPriorThresholdState.from_dict(payload.get("threshold_state"))
        obj = cls(
            payload.get("asset"), threshold, payload.get("source_manifest_id"),
            payload.get("source_file_paths"),
        )
        bars = payload.get("bars")
        if not isinstance(bars, list) or len(bars) > 13:
            raise ValueError("invalid 4H bar checkpoint buffer")
        obj.bars = deque((obj._validate_4h_bar(row) for row in bars), maxlen=13)
        last = payload.get("last_bar_ts_ms")
        obj.last_bar_ts_ms = None if last is None else _integer(last, "last_bar_ts_ms")
        if obj.bars and obj.bars[-1]["ts"] != obj.last_bar_ts_ms:
            raise ValueError("4H checkpoint buffer does not end at last_bar_ts_ms")
        if not obj.bars and obj.last_bar_ts_ms is not None:
            raise ValueError("empty 4H checkpoint cannot have a last timestamp")
        if any(b["ts"] - a["ts"] != FOUR_HOURS_MS for a, b in zip(obj.bars, list(obj.bars)[1:])):
            raise ValueError("4H checkpoint bar buffer contains a gap")
        previous = payload.get("previous_feature_snapshot")
        if previous is not None:
            if not isinstance(previous, dict):
                raise ValueError("previous_feature_snapshot must be an object")
            required = (
                "upper", "lower", "channel_width_pct", "efficiency", "overlap",
                "context_source_manifest_sha256", "context_source_bar_timestamps_ms",
            )
            if any(key not in previous for key in required):
                raise ValueError("previous_feature_snapshot is incomplete")
            obj.previous_feature_snapshot = {
                "upper": _finite(previous["upper"], "previous upper"),
                "lower": _finite(previous["lower"], "previous lower"),
                "channel_width_pct": _finite(previous["channel_width_pct"], "previous width"),
                "efficiency": _finite(previous["efficiency"], "previous efficiency"),
                "overlap": None if previous["overlap"] is None else _finite(previous["overlap"], "previous overlap"),
                "context_source_manifest_sha256": previous["context_source_manifest_sha256"],
                "context_source_bar_timestamps_ms": [
                    _integer(item, "previous context source bar timestamp")
                    for item in previous["context_source_bar_timestamps_ms"]
                ],
            }
            source_times = obj.previous_feature_snapshot["context_source_bar_timestamps_ms"]
            if (len(obj.previous_feature_snapshot["context_source_manifest_sha256"]) != 64
                    or any(ch not in "0123456789abcdef" for ch in obj.previous_feature_snapshot["context_source_manifest_sha256"])
                    or len(source_times) != 13):
                raise ValueError("previous feature context source manifest is incomplete")
            expected_times = [item["ts"] for item in obj.bars]
            if source_times != expected_times or obj.last_bar_ts_ms != source_times[-1]:
                raise ValueError("previous feature source timestamps do not match the 13-bar checkpoint buffer")
            source_rows = [
                {
                    "four_hour_close_ts_ms": item["ts"],
                    "source_minute_event_manifest_sha256": item["source_minute_event_manifest_sha256"],
                }
                for item in list(obj.bars)
            ]
            expected_context_manifest = sha256_hex(canonical_json_bytes({
                "schema_version": "PHASE3_4H_CONTEXT_SOURCE_MANIFEST_V1",
                "asset": obj.asset,
                "bars": source_rows,
            }))
            if expected_context_manifest != obj.previous_feature_snapshot["context_source_manifest_sha256"]:
                raise ValueError("previous feature context source manifest hash mismatch")
        pending = payload.get("pending_context")
        if pending is not None:
            if not isinstance(pending, dict):
                raise ValueError("pending_context must be an object")
            pending_ts = _integer(pending.get("snapshot_ms"), "pending snapshot_ms")
            pending_width = pending.get("calibration_width_pct")
            if pending_width is not None:
                pending_width = _finite(pending_width, "pending calibration width")
            if obj.last_bar_ts_ms != pending_ts:
                raise ValueError("pending context does not match latest 4H snapshot")
            obj.pending_context = {
                "snapshot_ms": pending_ts,
                "calibration_width_pct": pending_width,
            }
        obj.gap_count = _integer(payload.get("gap_count"), "gap_count")
        obj.context_count = _integer(payload.get("context_count"), "context_count")
        if obj.gap_count < 0 or obj.context_count < 0:
            raise ValueError("invalid range-context checkpoint counters")
        if len(obj.bars) == 13 and obj.previous_feature_snapshot is None:
            raise ValueError("matured 13-bar checkpoint is missing its feature snapshot")
        if len(obj.bars) < 13 and obj.previous_feature_snapshot is not None:
            raise ValueError("immature checkpoint cannot contain a matured feature snapshot")
        return obj
