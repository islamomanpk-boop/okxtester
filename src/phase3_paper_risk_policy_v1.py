"""Stage 3B risk-policy readiness guard.

This module deliberately does not choose risk limits or size positions. It
checks whether a complete, explicitly reviewed policy record exists. The
prospective programme remains fail-closed until a separate approval is recorded.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation

# Owner-confirmed risk limits only; wider policy approval and trading remain blocked.
RISK_POLICY_APPROVAL_STATUS = "OWNER_CONFIRMED_RISK_LIMITS_ONLY"
CONFIRMED_RISK_CONTRACT = {
    "risk_fraction_per_position": Decimal("0.005"),
    "max_gross_leverage": Decimal("1"),
    "taker_fee_rate": Decimal("0.0005"),
    "slippage_stress_bps": Decimal("2"),
}
REQUIRED_FIELDS = (
    "policy_id",
    "policy_version",
    "scope",
    "equity_basis",
    "equity_currency",
    "equity_source",
    "equity_reset_policy",
    "equity_replenishment_policy",
    "drawdown_treatment",
    "risk_fraction_per_position",
    "risk_budget_includes_fees_and_slippage",
    "max_gross_leverage",
    "max_total_open_risk_fraction",
    "max_concurrent_positions",
    "max_positions_per_asset",
    "max_positions_per_overlap_cluster",
    "max_overlap_cluster_exposure_fraction",
    "stop_trigger_reference",
    "taker_fee_rate",
    "slippage_stress_bps",
    "instrument_metadata_effective_date_required",
    "contract_rounding_policy",
    "portfolio_conflict_policy",
    "approval_reference",
)

POSITIVE_DECIMAL_FIELDS = (
    "risk_fraction_per_position",
    "max_gross_leverage",
    "max_total_open_risk_fraction",
    "max_overlap_cluster_exposure_fraction",
)
NONNEGATIVE_DECIMAL_FIELDS = ("taker_fee_rate", "slippage_stress_bps")
POSITIVE_INTEGER_FIELDS = (
    "max_concurrent_positions",
    "max_positions_per_asset",
    "max_positions_per_overlap_cluster",
)


class RiskPolicyError(ValueError):
    """Invalid Stage 3B risk policy record."""


def _decimal(value, field):
    if isinstance(value, bool):
        raise RiskPolicyError(f"{field} must be a finite decimal")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise RiskPolicyError(f"{field} must be a finite decimal") from exc
    if not result.is_finite():
        raise RiskPolicyError(f"{field} must be finite")
    return result


def validate_risk_policy_record(policy):
    """Validate completeness and internal consistency; this does not approve it."""
    if not isinstance(policy, dict):
        raise RiskPolicyError("policy must be an object")

    missing = [field for field in REQUIRED_FIELDS if field not in policy or policy[field] is None]
    if missing:
        return {"valid": False, "missing_fields": missing, "errors": []}

    errors = []
    for field in POSITIVE_DECIMAL_FIELDS:
        try:
            value = _decimal(policy[field], field)
            if value <= 0:
                errors.append(f"{field} must be positive")
        except RiskPolicyError as exc:
            errors.append(str(exc))

    for field in NONNEGATIVE_DECIMAL_FIELDS:
        try:
            value = _decimal(policy[field], field)
            if value < 0:
                errors.append(f"{field} must be nonnegative")
        except RiskPolicyError as exc:
            errors.append(str(exc))

    for field in POSITIVE_INTEGER_FIELDS:
        value = policy[field]
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            errors.append(f"{field} must be a positive integer")

    if "risk_fraction_per_position" in policy and "max_total_open_risk_fraction" in policy:
        try:
            per_position = _decimal(policy["risk_fraction_per_position"], "risk_fraction_per_position")
            total = _decimal(policy["max_total_open_risk_fraction"], "max_total_open_risk_fraction")
            if per_position > 1 or total > 1:
                errors.append("risk fractions must not exceed 1")
            if per_position > total:
                errors.append("per-position risk cannot exceed total open-risk cap")
        except RiskPolicyError:
            pass

    if "max_overlap_cluster_exposure_fraction" in policy:
        try:
            cluster = _decimal(
                policy["max_overlap_cluster_exposure_fraction"],
                "max_overlap_cluster_exposure_fraction",
            )
            if cluster > 1:
                errors.append("max_overlap_cluster_exposure_fraction must not exceed 1")
        except RiskPolicyError:
            pass

    if policy.get("risk_budget_includes_fees_and_slippage") is not True:
        errors.append("risk budget must include entry/exit fees and adverse slippage")
    for field, expected in CONFIRMED_RISK_CONTRACT.items():
        try:
            if _decimal(policy.get(field), field) != expected:
                errors.append(f"{field} must match the owner-confirmed risk contract ({expected})")
        except RiskPolicyError:
            pass

    if policy.get("scope") != "PHASE3_PROSPECTIVE_PAPER_ONLY":
        errors.append("scope must be PHASE3_PROSPECTIVE_PAPER_ONLY")
    if policy.get("stop_trigger_reference") not in {"last", "mark", "index"}:
        errors.append("stop_trigger_reference must be an explicitly selected last, mark, or index model")
    if policy.get("equity_basis") not in {"FIXED_HYPOTHETICAL_USDT", "PAPER_VENUE_EQUITY"}:
        errors.append("equity_basis must be explicit")
    if policy.get("instrument_metadata_effective_date_required") is not True:
        errors.append("effective-dated instrument metadata must be required")
    if policy.get("contract_rounding_policy") != "FLOOR_LOT_REJECT_BELOW_MIN":
        errors.append("contract rounding must floor to lot size and reject below minimum")
    if policy.get("portfolio_conflict_policy") not in {
        "ONE_POSITION_PER_ASSET",
        "NET_BY_ASSET",
        "INDEPENDENT_HEDGED_POSITIONS",
    }:
        errors.append("portfolio_conflict_policy must be explicit")
    for field in (
        "policy_id", "policy_version", "scope", "equity_currency", "equity_source",
        "equity_reset_policy", "equity_replenishment_policy",
        "drawdown_treatment", "approval_reference",
    ):
        if not isinstance(policy.get(field), str) or not policy[field].strip():
            errors.append(f"{field} must be a non-empty string")

    if policy.get("equity_basis") == "FIXED_HYPOTHETICAL_USDT":
        try:
            equity_amount = _decimal(
                policy.get("fixed_hypothetical_equity_amount"),
                "fixed_hypothetical_equity_amount",
            )
            if equity_amount <= 0:
                errors.append("fixed_hypothetical_equity_amount must be positive")
        except RiskPolicyError as exc:
            errors.append(str(exc))
    elif policy.get("equity_basis") == "PAPER_VENUE_EQUITY":
        if policy.get("fixed_hypothetical_equity_amount") is not None:
            errors.append("paper-venue equity must not include a fixed hypothetical equity amount")

    return {"valid": not errors, "missing_fields": [], "errors": errors}


def assess_stage3b_readiness(policy=None):
    """Always block activation until policy review and approval are recorded."""
    if policy is None:
        return {
            "ready": False,
            "status": "BLOCKED_POLICY_NOT_DEFINED",
            "approval_status": RISK_POLICY_APPROVAL_STATUS,
            "missing_fields": list(REQUIRED_FIELDS),
            "errors": [],
            "position_sizing_enabled": False,
            "order_emission_enabled": False,
        }

    validation = validate_risk_policy_record(policy)
    if not validation["valid"]:
        return {
            "ready": False,
            "status": "BLOCKED_POLICY_INCOMPLETE_OR_INVALID",
            "approval_status": RISK_POLICY_APPROVAL_STATUS,
            **validation,
            "position_sizing_enabled": False,
            "order_emission_enabled": False,
        }

    return {
        "ready": False,
        "status": "BLOCKED_REQUIRES_SEPARATE_POLICY_APPROVAL",
        "approval_status": RISK_POLICY_APPROVAL_STATUS,
        "missing_fields": [],
        "errors": [],
        "position_sizing_enabled": False,
        "order_emission_enabled": False,
    }
