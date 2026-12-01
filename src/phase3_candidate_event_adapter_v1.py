"""Family-specific prospective Phase 3 candidate event adapters.

These adapters map already-observed source events into an immutable event
schema. They do not place orders, model fills, rank candidates, or calculate PnL.
"""
from __future__ import annotations

import hashlib
import json
import math
from typing import Any

from research.phase3_g0_05_candidate_contract_v1 import (
    candidate_id as canonical_candidate_id,
    rejection_physical_identity,
)
from src.phase3_candidate_mapping_guard_v1 import (
    validate_availability,
    validate_family_direction,
    validate_prospective_origin,
)
from src.phase3_dependence_metadata_v1 import (
    DECLUSTER_POLICY_ID,
    breakout_repeated_signal_group_id,
    failed_breakout_repeated_signal_group_id,
    rejection_repeated_signal_group_id,
)
from src.phase3_range_context_v1 import ASSETS, EXPECTED_FEATURE_GIT_BLOBS

CANDIDATE_RULE_VERSION = "G0_05_CANDIDATE_RULE_V1"
EVENT_SCHEMA_VERSION = "PAPER_PROSPECTIVE_CANDIDATE_EVENT_V1"
FIFTEEN_MIN_MS = 15 * 60_000
MINUTE_MS = 60_000

FIRST_MINUTE_STATUSES = {"PENDING", "PRESENT", "MISSING"}
COHORT_LABELS = {"STRICT_P25", "BROAD_ONLY", "WARMUP", "NOT_ELIGIBLE"}
CANDIDATE_STATES = {
    "PENDING_FIRST_MINUTE", "ELIGIBLE", "REJECTED", "EXPIRED", "CENSORED",
}


class CandidateEventError(ValueError):
    """Invalid family source event or candidate identity mapping."""


def _int(value: Any, field: str) -> int:
    if isinstance(value, bool):
        raise CandidateEventError(f"{field} must be an integer")
    try:
        result = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise CandidateEventError(f"{field} must be an integer") from exc
    if result != value:
        raise CandidateEventError(f"{field} must be an exact integer")
    return result


def _finite(value: Any, field: str) -> float:
    if isinstance(value, bool):
        raise CandidateEventError(f"{field} must be finite numeric")
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise CandidateEventError(f"{field} must be finite numeric") from exc
    if not math.isfinite(result):
        raise CandidateEventError(f"{field} must be finite numeric")
    return result


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def candidate_ledger_event_id(candidate_id: str, event_type: str, event_time_ms: int) -> str:
    if not candidate_id or not event_type:
        raise CandidateEventError("candidate ledger identity inputs are required")
    return _sha256(f"{candidate_id}|{event_type}|{_int(event_time_ms, 'event_time_ms')}")


def _cohort_from_context(context: dict) -> tuple[str, list[str], float | None, int | None]:
    p25 = context.get("threshold_p25")
    p40 = context.get("threshold_p40")
    width = _finite(context.get("channel_width_pct"), "channel_width_pct")
    efficiency = _finite(context.get("efficiency"), "efficiency")
    overlap = _finite(context.get("overlap"), "overlap")
    prior = _int(context.get("threshold_prior_observation_count"), "threshold_prior_observation_count")
    if p25 is None or p40 is None or prior < 180:
        return "WARMUP", [], None, None
    p25, p40 = _finite(p25, "threshold_p25"), _finite(p40, "threshold_p40")
    if p25 > p40:
        raise CandidateEventError("causal P25 threshold exceeds P40")
    if efficiency > 0.30 or overlap < 0.70:
        return "NOT_ELIGIBLE", [], None, None
    if width <= p25:
        return "STRICT_P25", ["BROAD_P40", "STRICT_P25"], p25, 25
    if width <= p40:
        return "BROAD_ONLY", ["BROAD_P40"], p40, 40
    return "NOT_ELIGIBLE", [], None, None


def _first_minute_state(
    first_minute_status: str,
    first_minute_observed_at_ts_ms: int | None,
    expected_open_ts_ms: int,
) -> tuple[str, str | None, str | None, int | None]:
    if first_minute_status not in FIRST_MINUTE_STATUSES:
        raise CandidateEventError("unknown first eligible minute status")
    if first_minute_status == "PENDING":
        return "PENDING_FIRST_MINUTE", None, None, None
    if first_minute_status == "MISSING":
        observed = None if first_minute_observed_at_ts_ms is None else _int(
            first_minute_observed_at_ts_ms, "first_minute_observed_at_ts_ms"
        )
        return "CENSORED", "CENSORED", "MISSING_OR_GAPPED_FIRST_ELIGIBLE_MINUTE", observed
    observed = _int(first_minute_observed_at_ts_ms, "first_minute_observed_at_ts_ms")
    if observed < expected_open_ts_ms + MINUTE_MS:
        raise CandidateEventError("first eligible minute cannot be observed before its close")
    return "ELIGIBLE", "ELIGIBLE_FOR_FURTHER_VALIDATION", "NONE", observed


def attach_observation_bar_provenance(
    event: dict,
    bar: dict,
    *,
    source_ledger_path: str | None = None,
) -> dict:
    """Bind a candidate observation to the exact 15 completed 1m ledger rows."""
    updated = dict(event)
    ids = bar.get("source_minute_event_ids")
    hashes = bar.get("source_minute_event_hashes")
    manifest = bar.get("source_minute_event_manifest_sha256")
    if (not isinstance(ids, list) or len(ids) != 15
            or not isinstance(hashes, list) or len(hashes) != 15
            or any(not isinstance(x, str) or not x.startswith("okx-candle1m-")
                   or len(x.removeprefix("okx-candle1m-")) != 64
                   or any(ch not in "0123456789abcdef" for ch in x.removeprefix("okx-candle1m-"))
                   for x in ids)
            or any(not isinstance(x, str) or len(x) != 64
                   or any(ch not in "0123456789abcdef" for ch in x)
                   for x in hashes)
            or not isinstance(manifest, str) or len(manifest) != 64
            or any(ch not in "0123456789abcdef" for ch in manifest)):
        raise CandidateEventError("observation bar lacks exact 15-minute source provenance")
    bar_open_ts = _int(bar.get("ts"), "observation_15m_bar_open_ts_ms")
    expected_manifest = hashlib.sha256(json.dumps({
        "schema": "PHASE3_15M_SOURCE_MANIFEST_V1",
        "bar_open_ts_ms": bar_open_ts,
        "source_event_ids": ids,
        "source_event_hashes": hashes,
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()
    if manifest != expected_manifest:
        raise CandidateEventError("observation 15m source manifest does not match its minute ledger rows")
    updated.update({
        "observation_15m_bar_open_ts_ms": bar_open_ts,
        "observation_15m_bar_available_at_ts_ms": _int(
            bar.get("available_at_ts_ms"), "observation_15m_bar_available_at_ts_ms"
        ),
        "observation_15m_source_minute_event_ids": list(ids),
        "observation_15m_source_minute_event_hashes": list(hashes),
        "observation_15m_source_minute_event_manifest_sha256": manifest,
        "observation_15m_source_minute_event_count": 15,
    })
    if updated.get("signal_available_at_ts_ms") is not None:
        if updated["observation_15m_bar_available_at_ts_ms"] != updated["signal_available_at_ts_ms"]:
            raise CandidateEventError("signal 15m bar availability does not match its source observation bar")
        updated.update({
            "signal_15m_bar_open_ts_ms": updated["observation_15m_bar_open_ts_ms"],
            "signal_15m_source_minute_event_ids": list(ids),
            "signal_15m_source_minute_event_hashes": list(hashes),
            "signal_15m_source_minute_event_manifest_sha256": manifest,
            "signal_15m_source_minute_event_count": 15,
        })
    if source_ledger_path:
        paths = list(updated.get("source_file_paths") or [])
        if source_ledger_path not in paths:
            paths.append(source_ledger_path)
        updated["source_file_paths"] = paths
    validate_candidate_event(updated)
    return updated


def attach_first_minute_source_provenance(
    event: dict,
    minute_record: dict,
    *,
    status: str,
) -> dict:
    """Retain the exact first-minute row or the first later row proving a gap."""
    if status not in {"PRESENT", "MISSING"}:
        raise CandidateEventError("first-minute provenance status must be PRESENT or MISSING")
    event_id = minute_record.get("event_id")
    event_hash = minute_record.get("event_hash")
    if (not isinstance(event_id, str) or not event_id.startswith("okx-candle1m-")
            or len(event_id.removeprefix("okx-candle1m-")) != 64
            or any(ch not in "0123456789abcdef" for ch in event_id.removeprefix("okx-candle1m-"))
            or not isinstance(event_hash, str) or len(event_hash) != 64
            or any(ch not in "0123456789abcdef" for ch in event_hash)):
        raise CandidateEventError("first-minute ledger event ID/hash is missing")
    updated = dict(event)
    prefix = "first_eligible_minute" if status == "PRESENT" else "first_later_minute_after_gap"
    updated[f"{prefix}_source_event_id"] = event_id
    updated[f"{prefix}_source_event_hash"] = event_hash
    return updated


def resolve_first_minute_candidate(
    event: dict,
    *,
    status: str,
    observed_at_ts_ms: int,
) -> dict:
    """Resolve the exact first 1m bar after a candidate signal became available."""
    validate_candidate_event(event)
    if event.get("candidate_state") != "PENDING_FIRST_MINUTE":
        raise CandidateEventError("only pending candidates can resolve their first eligible minute")
    if status not in {"PRESENT", "MISSING", "SOURCE_END"}:
        raise CandidateEventError("first-minute resolution must be PRESENT, MISSING or SOURCE_END")
    observed = _int(observed_at_ts_ms, "observed_at_ts_ms")
    expected = _int(event.get("first_eligible_minute_open_ts_ms"), "first_eligible_minute_open_ts_ms")
    updated = dict(event)
    updated["event_observed_at_ts_ms"] = observed
    updated["first_eligible_minute_status"] = status
    updated["first_eligible_minute_observed_at_ts_ms"] = observed
    if status == "SOURCE_END" and observed < expected + MINUTE_MS:
        raise CandidateEventError("source end cannot be declared before the first eligible minute could have closed")
    if status == "PRESENT":
        if observed < expected + MINUTE_MS:
            raise CandidateEventError("first eligible 1m candle cannot be confirmed before its close")
        updated.update({
            "candidate_state": "ELIGIBLE",
            "candidate_status": "ELIGIBLE_FOR_FURTHER_VALIDATION",
            "exclusion_reason": None,
            "censoring_reason": None,
            "first_eligible_execution_bar_open_ts_ms": expected,
            "candidate_available_event_id": candidate_ledger_event_id(
                updated["candidate_id"], "candidate_available", observed
            ),
            "candidate_disposition_event_id": None,
        })
    else:
        censor_reason = (
            "SOURCE_END_BEFORE_FIRST_ELIGIBLE_MINUTE"
            if status == "SOURCE_END"
            else "MISSING_OR_GAPPED_FIRST_ELIGIBLE_MINUTE"
        )
        updated.update({
            "candidate_state": "CENSORED",
            "candidate_status": "CENSORED",
            "exclusion_reason": None,
            "censoring_reason": censor_reason,
            "first_eligible_minute_status": "SOURCE_END" if status == "SOURCE_END" else "MISSING",
            "first_eligible_execution_bar_open_ts_ms": None,
            "candidate_available_event_id": None,
            "candidate_disposition_event_id": candidate_ledger_event_id(
                updated["candidate_id"], "candidate_disposition", observed
            ),
        })
    validate_candidate_event(updated)
    return updated


def _base_event(
    *,
    asset: str,
    family: str,
    side: str,
    boundary_side: str,
    source_event_id: str,
    source_event_row_ids: list[str],
    snapshot_id: str,
    snapshot_index: int,
    snapshot_available_at_ts_ms: int,
    snapshot_valid_until_ts_ms: int,
    context: dict,
    repeated_group_id: str,
    causal_cohort_label: str,
    causal_cohort_memberships: list[str],
    source_event_type: str,
    source_reconciliation_status: str,
    source_join_cardinality: str,
) -> dict:
    if asset not in ASSETS:
        raise CandidateEventError("asset is outside the frozen five-asset universe")
    if not source_event_row_ids or any(not isinstance(x, str) or not x for x in source_event_row_ids):
        raise CandidateEventError("immutable source event row IDs are required")
    if not source_event_id:
        raise CandidateEventError("source_event_id is required")
    candidate = canonical_candidate_id(source_event_id, family, CANDIDATE_RULE_VERSION)
    feature_blob = EXPECTED_FEATURE_GIT_BLOBS[asset]
    event = {
        "candidate_event_schema_version": EVENT_SCHEMA_VERSION,
        "candidate_id": candidate,
        "source_event_id": source_event_id,
        "source_event_row_ids": list(source_event_row_ids),
        "candidate_rule_version": CANDIDATE_RULE_VERSION,
        "family": family,
        "asset": asset,
        "instrument_id": f"{asset}-USDT-SWAP",
        "side": side,
        "boundary_side": boundary_side,
        "snapshot_id": snapshot_id,
        "snapshot_index": snapshot_index,
        "snapshot_available_at_ts_ms": snapshot_available_at_ts_ms,
        "snapshot_valid_from_ts_ms": snapshot_available_at_ts_ms,
        "snapshot_valid_until_ts_ms": snapshot_valid_until_ts_ms,
        "frozen_upper_boundary": _finite(context.get("upper"), "upper"),
        "frozen_lower_boundary": _finite(context.get("lower"), "lower"),
        "channel_width_pct": _finite(context.get("channel_width_pct"), "channel_width_pct"),
        "threshold_p25": context.get("threshold_p25"),
        "threshold_p40": context.get("threshold_p40"),
        "threshold_value": None,
        "threshold_percentile": None,
        "threshold_policy_id": context.get("threshold_policy_id"),
        "threshold_population_id": context.get("threshold_population_id"),
        "threshold_prior_observation_count": _int(
            context.get("threshold_prior_observation_count"),
            "threshold_prior_observation_count",
        ),
        "threshold_calibration_start_ts_ms": context.get("threshold_calibration_start_ts_ms"),
        "threshold_calibration_end_ts_ms": context.get("threshold_calibration_end_ts_ms"),
        "efficiency_value": _finite(context.get("efficiency"), "efficiency"),
        "efficiency_max": 0.30,
        "overlap_value": _finite(context.get("overlap"), "overlap"),
        "overlap_min": 0.70,
        "causal_cohort_label": causal_cohort_label,
        "causal_cohort_memberships": list(causal_cohort_memberships),
        "regime_definition_version": context.get("context_kind"),
        "source_pipeline_version": "G0_04_CAUSAL_RECONSTRUCTION_V1",
        "source_sha256_manifest_id": context.get("source_sha256_manifest_id"),
        "context_source_manifest_sha256": context.get("context_source_manifest_sha256"),
        "context_source_bar_timestamps_ms": list(context.get("context_source_bar_timestamps_ms") or []),
        "source_file_paths": list(context.get("source_file_paths") or []),
        "source_git_blob_ids": [feature_blob],
        "repeated_signal_group_id": repeated_group_id,
        "decluster_policy_id": DECLUSTER_POLICY_ID,
        "overlap_cluster_status": "PENDING",
        "overlap_cluster_id": None,
        "overlap_cluster_size": None,
        "overlap_window_start_ts_ms": None,
        "overlap_window_end_ts_ms": None,
        "overlap_observed_bars": 0,
        "candidate_state": None,
        "candidate_status": None,
        "exclusion_reason": None,
        "censoring_reason": None,
        "invalidation_reference_type": "NOT_APPLICABLE",
        "invalidation_reference_value": None,
        "invalidation_reference_ts_ms": None,
        "expiry_rule_id": "NOT_APPLICABLE",
        "expiry_ts_ms": None,
        "source_breakout_candidate_id": "NOT_APPLICABLE",
        "source_event_type": source_event_type,
        "source_reconciliation_status": source_reconciliation_status,
        "source_join_cardinality": source_join_cardinality,
        "event_origin": "PROSPECTIVE_MARKET_OBSERVATION",
        "execution_mode": "NONE",
    }
    return event


def _finish_candidate_state(
    event: dict,
    *,
    state: str,
    status: str | None,
    reason: str | None,
    observed_at_ts_ms: int,
    first_minute_status: str,
    first_minute_observed_at_ts_ms: int | None,
    expected_first_minute_open_ts_ms: int,
) -> dict:
    event.update({
        "candidate_state": state,
        "candidate_status": status,
        "exclusion_reason": reason if state in {"REJECTED", "EXPIRED"} else None,
        "censoring_reason": reason if state == "CENSORED" else None,
        "event_observed_at_ts_ms": _int(observed_at_ts_ms, "event_observed_at_ts_ms"),
        "first_eligible_minute_open_ts_ms": expected_first_minute_open_ts_ms,
        "first_eligible_minute_status": first_minute_status,
        "first_eligible_minute_observed_at_ts_ms": first_minute_observed_at_ts_ms,
        "first_eligible_execution_bar_open_ts_ms": (
            expected_first_minute_open_ts_ms if state == "ELIGIBLE" else None
        ),
    })
    event["candidate_source_observed_event_id"] = candidate_ledger_event_id(
        event["candidate_id"], "candidate_source_observed", event["event_observed_at_ts_ms"]
    )
    event["candidate_available_event_id"] = candidate_ledger_event_id(
        event["candidate_id"], "candidate_available", event["event_observed_at_ts_ms"]
    ) if state == "ELIGIBLE" else None
    event["candidate_disposition_event_id"] = candidate_ledger_event_id(
        event["candidate_id"], "candidate_disposition", event["event_observed_at_ts_ms"]
    ) if state in {"REJECTED", "EXPIRED", "CENSORED"} else None
    validate_prospective_origin(event["event_origin"], event["execution_mode"])
    validate_candidate_event(event)
    return event


def validate_candidate_event(event: dict) -> None:
    if not isinstance(event, dict) or event.get("candidate_event_schema_version") != EVENT_SCHEMA_VERSION:
        raise CandidateEventError("unsupported prospective candidate event schema")
    validate_prospective_origin(event.get("event_origin"), event.get("execution_mode"))
    asset, family = event.get("asset"), event.get("family")
    side, boundary = event.get("side"), event.get("boundary_side")
    if family == "SUPPORT_REJECTION":
        validate_family_direction(family, boundary, side)
    elif family == "RESISTANCE_REJECTION":
        validate_family_direction(family, boundary, side)
    elif family == "BREAKOUT_CONTINUATION":
        validate_family_direction(f"BREAKOUT_CONTINUATION_{boundary}", boundary, side)
    elif family == "FAILED_BREAKOUT_REVERSAL":
        validate_family_direction(f"FAILED_{boundary}_BREAKOUT", boundary, side)
    else:
        raise CandidateEventError("unknown prospective candidate family")
    if asset not in ASSETS or event.get("instrument_id") != f"{asset}-USDT-SWAP":
        raise CandidateEventError("candidate asset/instrument mismatch")
    expected_id = canonical_candidate_id(
        event.get("source_event_id"), family, event.get("candidate_rule_version")
    )
    if event.get("candidate_id") != expected_id:
        raise CandidateEventError("candidate_id does not match frozen G0-05 identity")
    if not event.get("source_event_row_ids") or not event.get("repeated_signal_group_id"):
        raise CandidateEventError("candidate source rows and repeated-signal group are required")
    if event.get("candidate_rule_version") != CANDIDATE_RULE_VERSION:
        raise CandidateEventError("candidate rule version mismatch")
    if event.get("candidate_id") != _sha256("\x1f".join((
        event.get("source_event_id", ""), family, CANDIDATE_RULE_VERSION
    ))):
        raise CandidateEventError("candidate identity hash mismatch")
    manifest_id = event.get("source_sha256_manifest_id")
    if (not isinstance(manifest_id, str) or len(manifest_id) != 64
            or any(ch not in "0123456789abcdef" for ch in manifest_id)):
        raise CandidateEventError("candidate source manifest identity is malformed")
    context_source_manifest = event.get("context_source_manifest_sha256")
    context_source_times = event.get("context_source_bar_timestamps_ms")
    if (not isinstance(context_source_manifest, str) or len(context_source_manifest) != 64
            or any(ch not in "0123456789abcdef" for ch in context_source_manifest)
            or not isinstance(context_source_times, list) or len(context_source_times) != 13):
        raise CandidateEventError("candidate 4H context source manifest is incomplete")
    context_source_times = [_int(x, "context_source_bar_timestamp") for x in context_source_times]
    if any(b - a != 14_400_000 for a, b in zip(context_source_times, context_source_times[1:])):
        raise CandidateEventError("candidate 4H context source timestamps are not consecutive")
    expected_context_end = (
        _int(event["snapshot_available_at_ts_ms"], "snapshot_available_at_ts_ms")
        if family in {"SUPPORT_REJECTION", "RESISTANCE_REJECTION"}
        else _int(event["snapshot_available_at_ts_ms"], "snapshot_available_at_ts_ms") - 14_400_000
    )
    if context_source_times[-1] != expected_context_end:
        raise CandidateEventError("candidate context source window does not match family lag contract")
    if (not isinstance(event.get("source_file_paths"), list) or not event["source_file_paths"]
            or any(not isinstance(x, str) or not x for x in event["source_file_paths"])):
        raise CandidateEventError("candidate source provenance paths are missing")
    blobs = event.get("source_git_blob_ids")
    if (not isinstance(blobs, list) or blobs != [EXPECTED_FEATURE_GIT_BLOBS[asset]]):
        raise CandidateEventError("candidate source Git blob identity does not match the frozen feature file")
    expected_memberships = (
        ["BROAD_P40", "STRICT_P25"] if event["causal_cohort_label"] == "STRICT_P25"
        else ["BROAD_P40"] if event["causal_cohort_label"] == "BROAD_ONLY" else []
    )
    if event.get("causal_cohort_memberships") != expected_memberships:
        raise CandidateEventError("causal cohort memberships do not match the cohort label")
    if event.get("overlap_window_start_ts_ms") is None:
        raise CandidateEventError("candidate overlap observation window start is required")
    if event.get("signal_available_at_ts_ms") is not None:
        signal_open = _int(event.get("signal_candle_open_ts_ms"), "signal_candle_open_ts_ms")
        signal_close = _int(event.get("signal_candle_close_ts_ms"), "signal_candle_close_ts_ms")
        signal_available = _int(event.get("signal_available_at_ts_ms"), "signal_available_at_ts_ms")
        validate_availability(signal_open, signal_close, signal_available, FIFTEEN_MIN_MS)
        expected_first = event.get("first_eligible_minute_open_ts_ms")
        if expected_first is not None and _int(expected_first, "first_eligible_minute_open_ts_ms") != signal_available:
            raise CandidateEventError("first eligible minute must begin exactly at signal availability")
    if event.get("causal_cohort_label") not in COHORT_LABELS:
        raise CandidateEventError("unknown causal cohort label")
    if event.get("candidate_state") not in CANDIDATE_STATES:
        raise CandidateEventError("unknown candidate state")
    if event.get("overlap_cluster_status") not in {"PENDING", "FINALIZED"}:
        raise CandidateEventError("unknown overlap cluster status")
    if event["overlap_cluster_status"] == "PENDING":
        if any(event.get(k) is not None for k in (
            "overlap_cluster_id", "overlap_cluster_size", "overlap_window_end_ts_ms"
        )):
            raise CandidateEventError("pending overlap cluster cannot claim final metadata")
    else:
        if (not event.get("overlap_cluster_id")
                or _int(event.get("overlap_cluster_size"), "overlap_cluster_size") < 1
                or _int(event.get("overlap_window_end_ts_ms"), "overlap_window_end_ts_ms")
                   <= _int(event.get("overlap_window_start_ts_ms"), "overlap_window_start_ts_ms")):
            raise CandidateEventError("finalized overlap cluster metadata is invalid")
    if event.get("candidate_state") == "PENDING_FIRST_MINUTE":
        if (event.get("candidate_status") is not None
                or event.get("first_eligible_minute_status") != "PENDING"):
            raise CandidateEventError("pending first minute must not claim final candidate status")
    elif event.get("candidate_state") == "ELIGIBLE":
        if event.get("candidate_status") != "ELIGIBLE_FOR_FURTHER_VALIDATION":
            raise CandidateEventError("eligible candidate status mismatch")
        if (event.get("first_eligible_minute_status") != "PRESENT"
                or event.get("first_eligible_minute_observed_at_ts_ms") is None
                or event.get("first_eligible_execution_bar_open_ts_ms")
                   != event.get("first_eligible_minute_open_ts_ms")):
            raise CandidateEventError("eligible candidate lacks exact first-minute evidence")
    elif event.get("candidate_state") == "REJECTED":
        if event.get("candidate_status") != "REJECTED" or not event.get("exclusion_reason"):
            raise CandidateEventError("rejected candidate requires an exclusion reason")
    elif event.get("candidate_state") == "EXPIRED":
        if event.get("candidate_status") != "EXPIRED" or not event.get("exclusion_reason"):
            raise CandidateEventError("expired candidate requires an expiry reason")
    elif event.get("candidate_state") == "CENSORED":
        if event.get("candidate_status") != "CENSORED" or not event.get("censoring_reason"):
            raise CandidateEventError("censored candidate requires a censoring reason")
        if event.get("signal_available_at_ts_ms") is not None:
            if event.get("first_eligible_minute_status") not in {"MISSING", "SOURCE_END"}:
                raise CandidateEventError("censored first-minute candidate must record the missing minute or source end")
        elif event.get("first_eligible_minute_status") != "NOT_APPLICABLE":
            raise CandidateEventError("non-confirmed failed breakout must not invent a first minute")
    if not isinstance(event.get("source_sha256_manifest_id"), str) or len(event["source_sha256_manifest_id"]) != 64:
        raise CandidateEventError("candidate source manifest identity is missing")
    if not event.get("source_file_paths") or not event.get("source_git_blob_ids"):
        raise CandidateEventError("candidate source provenance paths/blob IDs are missing")


def build_rejection_candidate_event(
    cohort_rows: list[dict],
    context: dict,
    *,
    first_minute_status: str = "PENDING",
    first_minute_observed_at_ts_ms: int | None = None,
) -> dict:
    if not isinstance(cohort_rows, list) or not cohort_rows:
        raise CandidateEventError("at least one broad/strict rejection source row is required")
    if context.get("context_kind") != "SIDEWAYS_DETECTOR_ORIGINAL_V1":
        raise CandidateEventError("rejection family requires current sideways detector context")
    source_rows = []
    for row in cohort_rows:
        if not isinstance(row, dict):
            raise CandidateEventError("rejection cohort row must be an object")
        raw_definition = str(row.get("definition", "")).upper()
        definition = {
            "BROAD": "BROAD_P40", "STRICT": "STRICT_P25",
            "BROAD_P40": "BROAD_P40", "STRICT_P25": "STRICT_P25",
        }.get(raw_definition)
        if definition is None:
            raise CandidateEventError("rejection row has an unknown causal cohort definition")
        identity = rejection_physical_identity(row)
        source_rows.append({
            **row,
            "definition": definition,
            "event_id": _sha256(f"{identity}|{definition}|PROSPECTIVE_REJECTION_SOURCE_V1"),
        })
    identities = {rejection_physical_identity(row) for row in source_rows}
    if len(identities) != 1:
        raise CandidateEventError("broad/strict rows do not describe one physical rejection event")
    if len({row["definition"] for row in source_rows}) != len(source_rows):
        raise CandidateEventError("duplicate rejection cohort membership")
    identity = next(iter(identities))
    direction = str(source_rows[0]["direction"]).upper()
    asset = source_rows[0]["asset"]
    family = "SUPPORT_REJECTION" if direction == "LOWER" else "RESISTANCE_REJECTION"
    boundary_side, side = ("LOWER", "LONG") if direction == "LOWER" else ("UPPER", "SHORT")
    validate_family_direction(family, boundary_side, side)
    label, memberships, threshold_value, percentile = _cohort_from_context(context)
    if label == "STRICT_P25" and set(row["definition"] for row in source_rows) != {"BROAD_P40", "STRICT_P25"}:
        raise CandidateEventError("strict rejection event must retain both broad and strict source rows")
    if label == "BROAD_ONLY" and {row["definition"] for row in source_rows} != {"BROAD_P40"}:
        raise CandidateEventError("broad-only rejection event must contain only broad source row")
    collapsed_rows = [
        {
            "asset": row["asset"], "direction": row["direction"],
            "snapshot_index": row["snapshot_index"], "segment_id": row["segment_id"],
            "test_rank": row["test_rank"], "test_start_ts_ms": row["test_start_ts_ms"],
            "definition": row["definition"], "event_id": row["event_id"],
        }
        for row in source_rows
    ]
    # The accepted collapse primitive validates the strict-within-broad relationship.
    from research.phase3_g0_05_candidate_contract_v1 import collapse_rejection_cohort_rows
    collapsed = collapse_rejection_cohort_rows(collapsed_rows)[0]
    snapshot_ms = _int(context["snapshot_ms"], "snapshot_ms")
    snapshot_end = _int(context["snapshot_next_available_ts_ms"], "snapshot_next_available_ts_ms")
    signal_open = _int(source_rows[0]["first_strong_rejection_ts_ms"], "first_strong_rejection_ts_ms")
    signal_close = signal_open + FIFTEEN_MIN_MS
    validate_availability(signal_open, signal_close, signal_close, FIFTEEN_MIN_MS)
    if snapshot_ms != _int(source_rows[0]["snapshot_index"], "snapshot_index") * 14_400_000:
        # snapshot_index is the stable epoch-aligned 4H bucket index in this prospective pipeline.
        raise CandidateEventError("rejection source snapshot index does not match context snapshot")
    state, status, reason, observed = _first_minute_state(
        first_minute_status, first_minute_observed_at_ts_ms, signal_close
    )
    if signal_close >= snapshot_end:
        state, status, reason = "EXPIRED", "EXPIRED", "SNAPSHOT_EXPIRED_BEFORE_CONFIRMATION"
    elif label in {"WARMUP", "NOT_ELIGIBLE"}:
        state, status, reason = "REJECTED", "REJECTED", (
            "CAUSAL_THRESHOLD_WARMUP" if label == "WARMUP" else "CAUSAL_REGIME_NOT_ELIGIBLE"
        )
    event = _base_event(
        asset=asset, family=family, side=side, boundary_side=boundary_side,
        source_event_id=identity, source_event_row_ids=collapsed["source_event_row_ids"],
        snapshot_id=f"{asset}|{snapshot_ms}", snapshot_index=_int(context["snapshot_index"], "snapshot_index"),
        snapshot_available_at_ts_ms=snapshot_ms, snapshot_valid_until_ts_ms=snapshot_end,
        context=context, repeated_group_id=rejection_repeated_signal_group_id(
            asset, direction, _int(context["snapshot_index"], "snapshot_index"),
            _int(source_rows[0]["segment_id"], "segment_id"),
        ),
        causal_cohort_label=label, causal_cohort_memberships=memberships,
        source_event_type="REJECTION_BOUNDARY_TEST",
        source_reconciliation_status="EXACT_PHYSICAL_EVENT_COLLAPSE",
        source_join_cardinality="ONE_PHYSICAL_EVENT_TO_ONE_OR_TWO_COHORT_ROWS",
    )
    event.update({
        "threshold_value": threshold_value,
        "threshold_percentile": percentile,
        "signal_candle_open_ts_ms": signal_open,
        "signal_candle_close_ts_ms": signal_close,
        "signal_available_at_ts_ms": signal_close,
        "confirmation_rule_id": "STRONG_REJECTION_15M_CLOSE_V1",
        "confirmation_interval_ms": FIFTEEN_MIN_MS,
        "confirmation_status": "CONFIRMED",
        "ambiguity_flags": [],
        "source_event_identity_scheme": "G0_05_REJECTION_PHYSICAL_IDENTITY_V1",
        "source_definition_rows": [row["definition"] for row in source_rows],
        "overlap_window_start_ts_ms": signal_close,
    })
    return _finish_candidate_state(
        event, state=state, status=status, reason=reason,
        observed_at_ts_ms=signal_close if observed is None else observed,
        first_minute_status=first_minute_status,
        first_minute_observed_at_ts_ms=observed,
        expected_first_minute_open_ts_ms=signal_close,
    )


def build_breakout_candidate_event(
    raw_event: dict,
    *,
    first_minute_status: str = "PENDING",
    first_minute_observed_at_ts_ms: int | None = None,
) -> dict:
    if not isinstance(raw_event, dict):
        raise CandidateEventError("raw breakout event must be an object")
    asset = raw_event.get("asset")
    direction = str(raw_event.get("direction", "")).upper()
    boundary_side = direction
    family = "BREAKOUT_CONTINUATION"
    side = "LONG" if direction == "UPPER" else "SHORT" if direction == "LOWER" else None
    validate_family_direction(f"BREAKOUT_CONTINUATION_{direction}", boundary_side, side)
    context = {
        "asset": asset,
        "snapshot_ms": raw_event.get("context_snapshot_ms"),
        "snapshot_next_available_ts_ms": raw_event.get("context_snapshot_ms", 0) + 14_400_000,
        "upper": raw_event.get("frozen_upper_boundary"),
        "lower": raw_event.get("frozen_lower_boundary"),
        "channel_width_pct": raw_event.get("channel_width_pct"),
        "efficiency": raw_event.get("efficiency"),
        "overlap": raw_event.get("overlap"),
        "threshold_p25": raw_event.get("threshold_p25"),
        "threshold_p40": raw_event.get("threshold_p40"),
        "threshold_policy_id": raw_event.get("threshold_policy_id"),
        "threshold_population_id": raw_event.get("threshold_population_id"),
        "threshold_prior_observation_count": raw_event.get("threshold_prior_observation_count"),
        "threshold_calibration_start_ts_ms": raw_event.get("threshold_calibration_start_ts_ms"),
        "threshold_calibration_end_ts_ms": raw_event.get("threshold_calibration_end_ts_ms"),
        "source_sha256_manifest_id": raw_event.get("source_sha256_manifest_id"),
        "context_source_manifest_sha256": raw_event.get("context_source_manifest_sha256"),
        "context_source_bar_timestamps_ms": raw_event.get("context_source_bar_timestamps_ms"),
        "source_file_paths": raw_event.get("source_file_paths"),
        "context_kind": "HISTORICAL_BREAKOUT_CONTEXT_V1",
    }
    label_map = {
        "THRESHOLD_WARMUP": "WARMUP",
        "REGIME_INELIGIBLE": "NOT_ELIGIBLE",
        "ABOVE_BROAD_THRESHOLD": "NOT_ELIGIBLE",
        "STRICT_P25": "STRICT_P25",
        "BROAD_ONLY": "BROAD_ONLY",
    }
    raw_label = raw_event.get("causal_cohort_label")
    if raw_label not in label_map:
        raise CandidateEventError("unknown raw breakout causal cohort label")
    label = label_map[raw_label]
    memberships = (
        ["BROAD_P40", "STRICT_P25"] if label == "STRICT_P25"
        else ["BROAD_P40"] if label == "BROAD_ONLY" else []
    )
    signal_open = _int(
        raw_event.get("signal_candle_open_ms", raw_event.get("signal_candle_open_ts_ms")),
        "signal_candle_open_ms",
    )
    signal_close = _int(raw_event.get("signal_time_ms"), "signal_time_ms")
    if raw_event.get("signal_available_at_ts_ms") != signal_close:
        raise CandidateEventError("raw breakout availability timestamp mismatch")
    validate_availability(signal_open, signal_close, signal_close, FIFTEEN_MIN_MS)
    snapshot_ms = _int(raw_event.get("context_snapshot_ms"), "context_snapshot_ms")
    snapshot_end = snapshot_ms + 14_400_000
    source_event_id = "|".join((
        str(asset), direction, str(signal_close), str(snapshot_ms)
    ))
    row_id = raw_event.get("event_id")
    if not isinstance(row_id, str) or len(row_id) != 64:
        raise CandidateEventError("raw breakout event must retain its immutable observer event ID")
    state, status, reason, observed = _first_minute_state(
        first_minute_status, first_minute_observed_at_ts_ms, signal_close
    )
    if signal_close >= snapshot_end:
        state, status, reason = "EXPIRED", "EXPIRED", "SNAPSHOT_EXPIRED_BEFORE_CONFIRMATION"
    elif label in {"WARMUP", "NOT_ELIGIBLE"}:
        state, status, reason = "REJECTED", "REJECTED", (
            "CAUSAL_THRESHOLD_WARMUP" if label == "WARMUP" else "CAUSAL_REGIME_NOT_ELIGIBLE"
        )
    candidate_context = {
        **context,
        "snapshot_id": f"{asset}|{snapshot_ms}",
        "snapshot_index": snapshot_ms // 14_400_000,
        "snapshot_available_at_ts_ms": snapshot_ms,
    }
    event = _base_event(
        asset=asset, family=family, side=side, boundary_side=boundary_side,
        source_event_id=source_event_id, source_event_row_ids=[row_id],
        snapshot_id=f"{asset}|{snapshot_ms}", snapshot_index=snapshot_ms // 14_400_000,
        snapshot_available_at_ts_ms=snapshot_ms, snapshot_valid_until_ts_ms=snapshot_end,
        context=candidate_context,
        repeated_group_id=breakout_repeated_signal_group_id(asset, direction, snapshot_ms),
        causal_cohort_label=label, causal_cohort_memberships=memberships,
        source_event_type="RAW_BREAKOUT_CROSSING",
        source_reconciliation_status="EXACT_RAW_CROSSING",
        source_join_cardinality="ONE_RAW_CROSSING_TO_ONE_CANDIDATE",
    )
    event.update({
        "threshold_value": raw_event.get("threshold_p25") if label == "STRICT_P25" else (
            raw_event.get("threshold_p40") if label == "BROAD_ONLY" else None
        ),
        "threshold_percentile": 25 if label == "STRICT_P25" else 40 if label == "BROAD_ONLY" else None,
        "signal_candle_open_ts_ms": signal_open,
        "signal_candle_close_ts_ms": signal_close,
        "signal_available_at_ts_ms": signal_close,
        "confirmation_rule_id": "15M_CLOSE_CROSSES_FROZEN_BOUNDARY_V1",
        "confirmation_interval_ms": FIFTEEN_MIN_MS,
        "confirmation_status": "CONFIRMED",
        "ambiguity_flags": [],
        "source_event_identity_scheme": "G0_04_RAW_CROSSING_ID_V1",
        "overlap_window_start_ts_ms": signal_close,
    })
    return _finish_candidate_state(
        event, state=state, status=status, reason=reason,
        observed_at_ts_ms=signal_close if observed is None else observed,
        first_minute_status=first_minute_status,
        first_minute_observed_at_ts_ms=observed,
        expected_first_minute_open_ts_ms=signal_close,
    )


def build_failed_breakout_candidate_event(
    source_breakout: dict,
    failure_result: dict,
    *,
    first_minute_status: str = "PENDING",
    first_minute_observed_at_ts_ms: int | None = None,
) -> dict:
    if (not isinstance(source_breakout, dict)
            or source_breakout.get("family") != "BREAKOUT_CONTINUATION"
            or source_breakout.get("candidate_state") != "ELIGIBLE"
            or source_breakout.get("candidate_status") != "ELIGIBLE_FOR_FURTHER_VALIDATION"):
        raise CandidateEventError("failed-breakout reversal must link an eligible prospective breakout")
    if failure_result.get("source_breakout_candidate_id") != source_breakout.get("candidate_id"):
        raise CandidateEventError("failed-breakout source candidate link mismatch")
    if failure_result.get("source_breakout_source_event_id") != source_breakout.get("source_event_id"):
        raise CandidateEventError("failed-breakout source event link mismatch")
    if (failure_result.get("asset") != source_breakout.get("asset")
            or failure_result.get("source_direction") != source_breakout.get("boundary_side")
            or failure_result.get("repeated_signal_group_id") != source_breakout.get("repeated_signal_group_id")):
        raise CandidateEventError("failed-breakout source asset/direction/group mismatch")
    if not isinstance(failure_result, dict):
        raise CandidateEventError("failed-breakout observation result is required")
    status = failure_result.get("confirmation_status")
    if status not in {"CONFIRMED", "NOT_CONFIRMED", "CENSORED"}:
        raise CandidateEventError("unknown failed-breakout confirmation status")
    source_id = source_breakout["candidate_id"]
    if status == "CONFIRMED":
        confirmation_identity = str(_int(
            failure_result.get("confirmation_available_at_ts_ms"),
            "confirmation_available_at_ts_ms",
        ))
    elif (status == "CENSORED"
          and failure_result.get("disposition_reason") == "INCOMPLETE_15M_CONFIRMATION"):
        confirmation_identity = str(_int(
            failure_result.get("event_observed_at_ts_ms"),
            "event_observed_at_ts_ms",
        ))
    else:
        confirmation_identity = "NO_CONFIRMATION"
    source_event_id = "|".join((source_id, confirmation_identity, CANDIDATE_RULE_VERSION))
    candidate_id = canonical_candidate_id(
        source_event_id, "FAILED_BREAKOUT_REVERSAL", CANDIDATE_RULE_VERSION
    )
    boundary = source_breakout["boundary_side"]
    side = "SHORT" if boundary == "UPPER" else "LONG"
    validate_family_direction(f"FAILED_{boundary}_BREAKOUT", boundary, side)
    context = {
        "upper": source_breakout["frozen_upper_boundary"],
        "lower": source_breakout["frozen_lower_boundary"],
        "channel_width_pct": source_breakout["channel_width_pct"],
        "efficiency": source_breakout["efficiency_value"],
        "overlap": source_breakout["overlap_value"],
        "threshold_p25": source_breakout["threshold_p25"],
        "threshold_p40": source_breakout["threshold_p40"],
        "threshold_policy_id": source_breakout["threshold_policy_id"],
        "threshold_population_id": source_breakout["threshold_population_id"],
        "threshold_prior_observation_count": source_breakout["threshold_prior_observation_count"],
        "threshold_calibration_start_ts_ms": source_breakout["threshold_calibration_start_ts_ms"],
        "threshold_calibration_end_ts_ms": source_breakout["threshold_calibration_end_ts_ms"],
        "source_sha256_manifest_id": source_breakout["source_sha256_manifest_id"],
        "context_source_manifest_sha256": source_breakout["context_source_manifest_sha256"],
        "context_source_bar_timestamps_ms": source_breakout["context_source_bar_timestamps_ms"],
        "source_file_paths": source_breakout["source_file_paths"],
        "context_kind": "HISTORICAL_BREAKOUT_CONTEXT_V1",
    }
    event = _base_event(
        asset=source_breakout["asset"], family="FAILED_BREAKOUT_REVERSAL",
        side=side, boundary_side=boundary, source_event_id=source_event_id,
        source_event_row_ids=[_sha256(f"{source_event_id}|FAILED_BREAKOUT_SOURCE_ROW_V1")],
        snapshot_id=source_breakout["snapshot_id"],
        snapshot_index=source_breakout["snapshot_index"],
        snapshot_available_at_ts_ms=source_breakout["snapshot_available_at_ts_ms"],
        snapshot_valid_until_ts_ms=source_breakout["snapshot_valid_until_ts_ms"],
        context=context,
        repeated_group_id=failed_breakout_repeated_signal_group_id(
            source_breakout["repeated_signal_group_id"]
        ),
        causal_cohort_label=source_breakout["causal_cohort_label"],
        causal_cohort_memberships=source_breakout["causal_cohort_memberships"],
        source_event_type="FAILED_BREAKOUT_RETURN_OBSERVATION",
        source_reconciliation_status="EXACT_LINKED_SOURCE_BREAKOUT",
        source_join_cardinality="ONE_FAILED_BREAKOUT_TO_ONE_SOURCE_BREAKOUT",
    )
    # Failed-breakout reversal inherits the original breakout's overlap state.
    for key in (
        "overlap_cluster_status", "overlap_cluster_id", "overlap_cluster_size",
        "overlap_window_start_ts_ms", "overlap_window_end_ts_ms", "overlap_observed_bars",
        "decluster_policy_id",
    ):
        event[key] = source_breakout[key]
    event["source_breakout_candidate_id"] = source_id
    event["expiry_rule_id"] = "SOURCE_BREAKOUT_12H_RETURN_INSIDE_V1"
    event["expiry_ts_ms"] = _int(failure_result.get("horizon_end_ts_ms"), "horizon_end_ts_ms")
    event["confirmation_rule_id"] = "RETURN_INSIDE_15M_CLOSE_V1"
    event["confirmation_interval_ms"] = FIFTEEN_MIN_MS
    event["confirmation_status"] = status
    event["ambiguity_flags"] = list(failure_result.get("ambiguity_flags") or [])
    event["source_event_identity_scheme"] = "G0_05_FAILED_BREAKOUT_LINKED_ID_V1"
    event["threshold_value"] = source_breakout["threshold_value"]
    event["threshold_percentile"] = source_breakout["threshold_percentile"]

    if status == "CONFIRMED":
        signal_open = _int(failure_result["confirmation_candle_open_ts_ms"], "confirmation_candle_open_ts_ms")
        signal_close = _int(failure_result["confirmation_available_at_ts_ms"], "confirmation_available_at_ts_ms")
        validate_availability(signal_open, signal_close, signal_close, FIFTEEN_MIN_MS)
        state, candidate_status, reason, observed = _first_minute_state(
            first_minute_status, first_minute_observed_at_ts_ms, signal_close
        )
        event.update({
            "signal_candle_open_ts_ms": signal_open,
            "signal_candle_close_ts_ms": signal_close,
            "signal_available_at_ts_ms": signal_close,
            "overlap_window_start_ts_ms": source_breakout["overlap_window_start_ts_ms"],
        })
        event = _finish_candidate_state(
            event, state=state, status=candidate_status, reason=reason,
            observed_at_ts_ms=signal_close if observed is None else observed,
            first_minute_status=first_minute_status,
            first_minute_observed_at_ts_ms=observed,
            expected_first_minute_open_ts_ms=signal_close,
        )
    else:
        if status == "NOT_CONFIRMED":
            state, candidate_status, reason = (
                "EXPIRED", "EXPIRED", "EXPIRED_NO_RETURN_INSIDE_WITHIN_12H"
            )
        else:
            state, candidate_status, reason = (
                "CENSORED", "CENSORED", failure_result.get("disposition_reason") or "INCOMPLETE_SOURCE_WINDOW"
            )
        observed = _int(
            failure_result.get("event_observed_at_ts_ms", event["expiry_ts_ms"]),
            "event_observed_at_ts_ms",
        )
        event.update({
            "signal_candle_open_ts_ms": None,
            "signal_candle_close_ts_ms": None,
            "signal_available_at_ts_ms": None,
            "first_eligible_minute_open_ts_ms": None,
            "first_eligible_minute_status": "NOT_APPLICABLE",
            "first_eligible_minute_observed_at_ts_ms": None,
            "first_eligible_execution_bar_open_ts_ms": None,
        })
        event["candidate_state"] = state
        event["candidate_status"] = candidate_status
        event["candidate_source_observed_event_id"] = candidate_ledger_event_id(
            event["candidate_id"], "candidate_source_observed", observed
        )
        event["exclusion_reason"] = reason if state == "EXPIRED" else None
        event["censoring_reason"] = reason if state == "CENSORED" else None
        event["event_observed_at_ts_ms"] = observed
        event["candidate_available_event_id"] = None
        event["candidate_disposition_event_id"] = candidate_ledger_event_id(
            event["candidate_id"], "candidate_disposition", observed
        )
        validate_prospective_origin(event["event_origin"], event["execution_mode"])
        validate_candidate_event(event)
    return event
