"""Fail-closed boundary between eligible candidate evidence and exposure validation.

This module binds already-validated candidate events to explicitly supplied
exposure records. It never calculates exposure, approves policy, sizes positions,
creates order intents, or changes the observation-only candidate engine.
"""
from __future__ import annotations

from src.phase3_candidate_event_adapter_v1 import validate_candidate_event
from src.phase3_paper_portfolio_concurrency_v1 import validate_portfolio_concurrency
from src.phase3_paper_risk_policy_v1 import assess_stage3b_readiness


class CandidateExposureBoundaryError(ValueError):
    pass


def assess_candidate_exposure_boundary(candidate_events, position_records, policy):
    """Validate one-to-one candidate/exposure bindings; always remain non-executable."""
    if not isinstance(candidate_events, (list, tuple)):
        raise CandidateExposureBoundaryError("candidate_events must be a list or tuple")
    if not isinstance(position_records, (list, tuple)):
        raise CandidateExposureBoundaryError("position_records must be a list or tuple")

    candidates = {}
    errors = []
    for index, event in enumerate(candidate_events):
        try:
            validate_candidate_event(event)
        except (ValueError, TypeError, KeyError) as exc:
            errors.append(f"candidate_events[{index}] failed frozen event validation: {exc}")
            continue
        if event.get("candidate_state") != "ELIGIBLE" or event.get("candidate_status") != "ELIGIBLE_FOR_FURTHER_VALIDATION":
            errors.append(f"candidate_events[{index}] is not eligible")
            continue
        if event.get("overlap_cluster_status") != "FINALIZED" or not event.get("overlap_cluster_id"):
            errors.append(f"candidate_events[{index}] overlap cluster is not finalized")
            continue
        cid = event.get("candidate_id")
        if not isinstance(cid, str) or not cid:
            errors.append(f"candidate_events[{index}] candidate_id is missing")
        elif cid in candidates:
            errors.append(f"duplicate candidate_id: {cid}")
        else:
            candidates[cid] = event

    positions = {}
    for index, record in enumerate(position_records):
        if not isinstance(record, dict):
            errors.append(f"position_records[{index}] must be an object")
            continue
        cid = record.get("candidate_id")
        if not isinstance(cid, str) or not cid:
            errors.append(f"position_records[{index}] candidate_id is missing")
        elif cid in positions:
            errors.append(f"duplicate exposure binding for candidate_id: {cid}")
        else:
            positions[cid] = record

    if set(candidates) != set(positions):
        errors.append("candidate/exposure bindings must be a complete one-to-one set")
    for cid in sorted(set(candidates) & set(positions)):
        event, record = candidates[cid], positions[cid]
        expected = {
            "asset": event.get("asset"),
            "instrument": event.get("instrument_id"),
            "direction": event.get("side"),
            "overlap_cluster": event.get("overlap_cluster_id"),
        }
        for field, value in expected.items():
            if record.get(field) != value:
                errors.append(f"candidate {cid} exposure {field} does not match candidate evidence")

    if errors:
        return {
            "valid": False, "status": "BLOCKED_CANDIDATE_EXPOSURE_BINDING",
            "errors": errors, "risk_policy": assess_stage3b_readiness(policy),
            "concurrency": None, "position_sizing_enabled": False,
            "order_emission_enabled": False,
        }

    concurrency = validate_portfolio_concurrency(policy, list(position_records))
    risk = assess_stage3b_readiness(policy)
    return {
        "valid": bool(concurrency["valid"] and risk["ready"]),
        "status": "BLOCKED_REQUIRES_SEPARATE_POLICY_APPROVAL",
        "errors": list(concurrency["errors"]),
        "risk_policy": risk,
        "concurrency": concurrency,
        "candidate_count": len(candidates),
        "position_sizing_enabled": False,
        "order_emission_enabled": False,
    }
