"""Pure Phase 3 execution-contract primitives; no exchange-fill claims."""
from bisect import bisect_left
from decimal import Decimal

MINUTE_MS = 60_000
LIMIT_SCENARIOS = {"UNFILLED_LOWER_BOUND", "TOUCH_UPPER_BOUND", "PENETRATION_PROXY"}


def next_bar_index_at_or_after(timestamps_ms, available_ts_ms):
    """Return first index whose bar-open timestamp is >= availability; None if absent."""
    i = bisect_left(timestamps_ms, available_ts_ms)
    return i if i < len(timestamps_ms) else None


def limit_order_expiry(signal_available_ts_ms, source_expiry_ts_ms=None,
                       invalidation_ts_ms=None, max_wait_minutes=60):
    """Earliest applicable time cap; returns an exclusive expiry timestamp."""
    if max_wait_minutes <= 0:
        raise ValueError("max_wait_minutes must be positive")
    ends = [signal_available_ts_ms + max_wait_minutes * MINUTE_MS]
    if source_expiry_ts_ms is not None:
        ends.append(source_expiry_ts_ms)
    if invalidation_ts_ms is not None:
        ends.append(invalidation_ts_ms)
    return min(ends)


def classify_limit_entry(side, limit_price, open_price, high, low,
                         scenario, invalidated_same_bar=False):
    """Classify one active limit-order candle under an explicit fill proxy."""
    if side not in ("LONG", "SHORT"):
        raise ValueError("side must be LONG or SHORT")
    if scenario not in LIMIT_SCENARIOS:
        raise ValueError("unknown limit fill scenario")
    limit_d = Decimal(str(limit_price))
    open_d = Decimal(str(open_price))
    high_d = Decimal(str(high))
    low_d = Decimal(str(low))
    # Numerical-noise tolerance only; not a tick-size or execution buffer.
    tolerance = Decimal("1e-12") * max(abs(limit_d), Decimal("1"))
    touched = (low_d <= limit_d + tolerance) if side == "LONG" else (high_d >= limit_d - tolerance)
    if not touched:
        return "INVALIDATED" if invalidated_same_bar else "NO_TOUCH"
    if invalidated_same_bar:
        return "AMBIGUOUS_ENTRY"
    open_through = (open_d < limit_d - tolerance) if side == "LONG" else (open_d > limit_d + tolerance)
    if open_through:
        return "OPEN_THROUGH_LIMIT_UNVERIFIED"
    if scenario == "UNFILLED_LOWER_BOUND":
        return "UNFILLED_LIMIT"
    penetrated = (low_d < limit_d - tolerance) if side == "LONG" else (high_d > limit_d + tolerance)
    if scenario == "PENETRATION_PROXY":
        return "LIMIT_PENETRATION_PROXY" if penetrated else "UNFILLED_LIMIT"
    return "LIMIT_TOUCH_UPPER_BOUND"


def classify_barrier_bar(side, stop_price, target_price, open_price, high, low):
    """Classify first-barrier state from one OHLC candle without inferring intrabar order."""
    if side not in ("LONG", "SHORT"):
        raise ValueError("side must be LONG or SHORT")
    stop_gap = open_price < stop_price if side == "LONG" else open_price > stop_price
    if stop_gap:
        return "STOP_GAP"
    target_open_through = open_price > target_price if side == "LONG" else open_price < target_price
    if target_open_through:
        return "TARGET_OPEN_THROUGH_UNVERIFIED"
    stop_touched = low <= stop_price if side == "LONG" else high >= stop_price
    target_touched = high >= target_price if side == "LONG" else low <= target_price
    if stop_touched and target_touched:
        return "SAME_BAR_BARRIER_AMBIGUITY"
    if stop_touched:
        if open_price == stop_price:
            return "STOP_OPEN_TOUCH_UNVERIFIED"
        return "STOP_TOUCH_UNVERIFIED"
    if target_touched:
        return "TARGET_TOUCH_UNVERIFIED"
    return "NO_BARRIER_BY_HORIZON"


def check_minute_continuity(previous_ts_ms, current_ts_ms):
    """Return DATA_GAP_CENSORED unless bars are exactly one minute apart."""
    return "CONTIGUOUS" if current_ts_ms - previous_ts_ms == MINUTE_MS else "DATA_GAP_CENSORED"
