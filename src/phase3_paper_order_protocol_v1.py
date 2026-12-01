"""Fail-closed Stage 3 paper-order protocol primitives.

These functions classify hypothetical order readiness only. They do not submit
orders, create fills, calculate PnL, or enable paper-order emission.
"""
from __future__ import annotations

ENTRY_METHODS = {"E0", "E3_3M", "E3_5M", "E1", "E2"}
ORDER_EMISSION_ENABLED = False
POSITION_SIZING_POLICY = None
MAX_CONCURRENT_POSITIONS = None
MAX_ORDER_WAIT_MS = 60 * 60 * 1000


class PaperOrderProtocolError(ValueError):
    """Invalid or internally inconsistent paper-order protocol input."""


def _timestamp(value: int | None, field: str, *, optional: bool = False) -> int | None:
    if value is None and optional:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise PaperOrderProtocolError(f"{field} must be a positive integer millisecond timestamp")
    return value


def order_activation_time(
    entry_method: str,
    signal_available_at_ms: int,
    confirmation_available_at_ms: int | None = None,
) -> tuple[str, int | None]:
    """Return activation policy and timestamp; never activate before causality permits."""
    if entry_method not in ENTRY_METHODS:
        raise PaperOrderProtocolError(f"unsupported entry method: {entry_method}")
    signal_at = _timestamp(signal_available_at_ms, "signal_available_at_ms")
    confirmation_at = _timestamp(
        confirmation_available_at_ms, "confirmation_available_at_ms", optional=True
    )

    if entry_method in {"E3_3M", "E3_5M"}:
        if confirmation_at is None:
            return "WAIT_FOR_COMPLETED_CONFIRMATION", None
        if confirmation_at < signal_at:
            raise PaperOrderProtocolError("confirmation cannot precede signal availability")
        return "ACTIVATE_AFTER_CONFIRMATION", confirmation_at

    if confirmation_at is not None:
        raise PaperOrderProtocolError("confirmation timestamp is not applicable to this entry method")
    if entry_method in {"E0", "E1", "E2"}:
        return "ACTIVATE_AFTER_SIGNAL", signal_at
    raise PaperOrderProtocolError("unreachable entry method")


def order_expiry_time(
    activation_at_ms: int,
    *,
    source_expiry_at_ms: int | None = None,
    family_invalidation_at_ms: int | None = None,
    max_wait_ms: int = MAX_ORDER_WAIT_MS,
) -> int:
    """Exclusive expiry: earliest of timeout, source expiry and family invalidation."""
    activation = _timestamp(activation_at_ms, "activation_at_ms")
    source_expiry = _timestamp(source_expiry_at_ms, "source_expiry_at_ms", optional=True)
    invalidation = _timestamp(
        family_invalidation_at_ms, "family_invalidation_at_ms", optional=True
    )
    if isinstance(max_wait_ms, bool) or not isinstance(max_wait_ms, int) or max_wait_ms <= 0:
        raise PaperOrderProtocolError("max_wait_ms must be a positive integer")
    candidates = [activation + max_wait_ms]
    if source_expiry is not None:
        if source_expiry <= activation:
            raise PaperOrderProtocolError("source expiry must be after activation")
        candidates.append(source_expiry)
    if invalidation is not None:
        if invalidation < activation:
            raise PaperOrderProtocolError("family invalidation cannot precede activation")
        candidates.append(invalidation)
    return min(candidates)


def classify_order_readiness(
    entry_method: str,
    *,
    signal_available_at_ms: int,
    observation_at_ms: int,
    confirmation_available_at_ms: int | None = None,
    source_expiry_at_ms: int | None = None,
    family_invalidation_at_ms: int | None = None,
    max_wait_ms: int = MAX_ORDER_WAIT_MS,
) -> str:
    """Classify a candidate's hypothetical order readiness without creating an order."""
    observation = _timestamp(observation_at_ms, "observation_at_ms")
    activation_state, activation = order_activation_time(
        entry_method, signal_available_at_ms, confirmation_available_at_ms
    )
    if activation is None:
        return activation_state
    expiry = order_expiry_time(
        activation,
        source_expiry_at_ms=source_expiry_at_ms,
        family_invalidation_at_ms=family_invalidation_at_ms,
        max_wait_ms=max_wait_ms,
    )
    if observation < activation:
        return "NOT_YET_ACTIVE"
    if observation >= expiry:
        # Only the event that sets the earliest expiry determines the terminal
        # label. A later invalidation cannot overwrite an earlier source expiry
        # or timeout. In a tie, invalidation remains the explicit terminal cause.
        if family_invalidation_at_ms == expiry:
            return "INVALIDATED"
        return "EXPIRED"
    if entry_method in {"E0", "E3_3M", "E3_5M"}:
        return "MARKET_REFERENCE_PROXY_ONLY"
    return "LIMIT_HYPOTHESIS_ACTIVE_NO_FILL_CLAIM"


def paper_order_emission_gate(
    *,
    protocol_accepted: bool,
    risk_policy_accepted: bool,
    explicit_paper_venue_approved: bool,
) -> bool:
    """Fail closed: code-level default remains disabled regardless of caller flags."""
    if not all(isinstance(v, bool) for v in (
        protocol_accepted, risk_policy_accepted, explicit_paper_venue_approved
    )):
        raise PaperOrderProtocolError("all approval flags must be booleans")
    return bool(
        ORDER_EMISSION_ENABLED
        and POSITION_SIZING_POLICY is not None
        and MAX_CONCURRENT_POSITIONS is not None
        and protocol_accepted
        and risk_policy_accepted
        and explicit_paper_venue_approved
    )
