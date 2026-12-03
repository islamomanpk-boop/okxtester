import hashlib

import pytest

from src.phase3_breakout_failure_observer_v1 import (
    BreakoutContinuationObserver,
    FailedBreakoutObserver,
    FIFTEEN_MIN_MS,
    FOUR_HOUR_MS,
    FAILURE_HORIZON_MS,
    MINUTE_MS,
    complete_15m_bar,
)

SNAPSHOT_MS = 181 * FOUR_HOUR_MS


def context(snapshot, upper=110.0, lower=90.0, width=10.0, p25=10.0, p40=12.0):
    return {
        "snapshot_ms": snapshot,
        "snapshot_next_available_ts_ms": snapshot + FOUR_HOUR_MS,
        "upper": upper,
        "lower": lower,
        "channel_width_pct": width,
        "efficiency": 0.2,
        "overlap": 0.8,
        "threshold_p25": p25,
        "threshold_p40": p40,
        "threshold_policy_id": "EXPANDING_PRIOR",
        "threshold_population_id": "UNIQUE_4H_FEATURE_ROWS",
        "threshold_prior_observation_count": 180,
        "threshold_calibration_start_ts_ms": FOUR_HOUR_MS,
        "threshold_calibration_end_ts_ms": snapshot - FOUR_HOUR_MS,
        "source_sha256_manifest_id": "a" * 64,
        "source_file_paths": ["data/market_1m/BTC_USDT_USDT_1m.csv"],
    }


def bar(ts, open_=100.0, high=None, low=None, close=100.0):
    high = max(105.0, open_, close) if high is None else high
    low = min(95.0, open_, close) if low is None else low
    return {
        "ts": ts, "open": open_, "high": high, "low": low, "close": close,
        "available_at_ts_ms": ts + FIFTEEN_MIN_MS,
        "component_minute_count": 15,
    }


def minute_rows(start, open_=100.0, high=105.0, low=95.0, close=100.0):
    return [
        {"ts": start + i * MINUTE_MS, "open": open_, "high": high,
         "low": low, "close": close, "vol": 1.0}
        for i in range(15)
    ]


def source(direction="UPPER", available=FIFTEEN_MIN_MS):
    source_event_id = "source-event-1"
    rule_version = "G0_05_CANDIDATE_RULE_V1"
    candidate_id = hashlib.sha256(
        "\x1f".join((source_event_id, "BREAKOUT_CONTINUATION", rule_version)).encode("utf-8")
    ).hexdigest()
    side = "LONG" if direction == "UPPER" else "SHORT"
    return {
        "candidate_id": candidate_id,
        "source_event_id": source_event_id,
        "family": "BREAKOUT_CONTINUATION",
        "candidate_rule_version": rule_version,
        "candidate_status": "ELIGIBLE_FOR_FURTHER_VALIDATION",
        "asset": "BTC",
        "boundary_side": direction,
        "side": side,
        "signal_candle_open_ts_ms": available - FIFTEEN_MIN_MS,
        "signal_candle_close_ts_ms": available,
        "signal_available_at_ts_ms": available,
        "frozen_upper_boundary": 110.0,
        "frozen_lower_boundary": 90.0,
        "repeated_signal_group_id": "repeat-group-1",
    }


def test_complete_15m_requires_exact_consecutive_component_minutes():
    rows = [
        {"ts": i * MINUTE_MS, "open": 100, "high": 102, "low": 99, "close": 101, "vol": 1}
        for i in range(15)
    ]
    result = complete_15m_bar(rows, 0)
    assert result["available_at_ts_ms"] == FIFTEEN_MIN_MS
    assert result["component_minute_count"] == 15
    assert result["open"] == 100
    assert result["close"] == 101
    with pytest.raises(ValueError, match="15 consecutive"):
        complete_15m_bar(rows[:-1], 0)
    rows[7]["ts"] += MINUTE_MS
    with pytest.raises(ValueError, match="15 consecutive"):
        complete_15m_bar(rows, 0)


def test_observer_requires_exact_minute_aggregation_metadata():
    observer = BreakoutContinuationObserver("BTC")
    ctx = context(SNAPSHOT_MS)
    invalid = bar(SNAPSHOT_MS)
    invalid["component_minute_count"] = 14
    with pytest.raises(ValueError, match="exact 15-minute component"):
        observer.observe(invalid, ctx)


def test_observe_minutes_aggregates_exact_15_components():
    observer = BreakoutContinuationObserver("BTC")
    ctx = context(SNAPSHOT_MS)
    rows = minute_rows(SNAPSHOT_MS)
    assert observer.observe_minutes(rows, SNAPSHOT_MS, ctx) == []
    with pytest.raises(ValueError, match="15 consecutive"):
        observer.observe_minutes(rows[:-1], SNAPSHOT_MS + FIFTEEN_MIN_MS, ctx)


def test_upper_crossing_uses_equal_prior_close_and_strict_current_close():
    observer = BreakoutContinuationObserver("BTC")
    ctx = context(SNAPSHOT_MS)
    assert observer.observe(bar(SNAPSHOT_MS, close=110), ctx) == []
    events = observer.observe(
        bar(SNAPSHOT_MS + FIFTEEN_MIN_MS, open_=110, high=112, close=110.01), ctx
    )
    assert len(events) == 1
    assert events[0]["direction"] == "UPPER"
    assert events[0]["signal_time_ms"] == SNAPSHOT_MS + 2 * FIFTEEN_MIN_MS
    assert events[0]["signal_available_at_ts_ms"] == events[0]["signal_time_ms"]
    assert events[0]["signal_candle_open_ts_ms"] + FIFTEEN_MIN_MS == events[0]["signal_time_ms"]
    assert events[0]["causal_cohort_label"] == "STRICT_P25"
    assert events[0]["execution_mode"] == "NONE"
    assert events[0]["source_sha256_manifest_id"] == "a" * 64


def test_lower_crossing_uses_equal_prior_close_and_strict_current_close():
    observer = BreakoutContinuationObserver("ETH")
    ctx = context(SNAPSHOT_MS)
    observer.observe(bar(SNAPSHOT_MS, close=90), ctx)
    events = observer.observe(
        bar(SNAPSHOT_MS + FIFTEEN_MIN_MS, open_=90, low=88, close=89.99), ctx
    )
    assert len(events) == 1
    assert events[0]["direction"] == "LOWER"


def test_no_crossing_across_context_change_or_first_bar_after_change():
    observer = BreakoutContinuationObserver("BTC")
    old_snapshot = SNAPSHOT_MS - FOUR_HOUR_MS
    observer.observe(
        bar(SNAPSHOT_MS - 2 * FIFTEEN_MIN_MS, close=110), context(old_snapshot)
    )
    assert observer.observe(
        bar(SNAPSHOT_MS, close=111), context(SNAPSHOT_MS)
    ) == []
    assert observer.observe(
        bar(SNAPSHOT_MS + FIFTEEN_MIN_MS, close=112), context(SNAPSHOT_MS)
    ) == []


def test_gap_resets_prior_close_and_duplicate_or_reordered_bar_fails():
    observer = BreakoutContinuationObserver("BTC")
    ctx = context(SNAPSHOT_MS)
    observer.observe(bar(SNAPSHOT_MS, close=110), ctx)
    gap_bar_ts = SNAPSHOT_MS + 2 * FIFTEEN_MIN_MS
    assert observer.observe(bar(gap_bar_ts, close=111), ctx) == []
    assert observer.gap_count == 1
    with pytest.raises(ValueError, match="duplicate or out-of-order"):
        observer.observe(bar(gap_bar_ts, close=112), ctx)


def test_checkpoint_restart_preserves_prior_close_without_duplicate_crossing():
    observer = BreakoutContinuationObserver("BTC")
    ctx = context(SNAPSHOT_MS)
    observer.observe(bar(SNAPSHOT_MS, close=110), ctx)
    restored = BreakoutContinuationObserver.restore(observer.checkpoint())
    events = restored.observe(bar(SNAPSHOT_MS + FIFTEEN_MIN_MS, close=111), ctx)
    assert len(events) == 1
    assert restored.events[0]["event_id"] == events[0]["event_id"]


def test_expanding_prior_warmup_preserves_raw_crossing_without_eligibility():
    observer = BreakoutContinuationObserver("BTC")
    warmup = context(SNAPSHOT_MS)
    warmup["threshold_p25"] = None
    warmup["threshold_p40"] = None
    warmup["threshold_prior_observation_count"] = 179
    warmup["threshold_calibration_start_ts_ms"] = None
    warmup["threshold_calibration_end_ts_ms"] = None
    observer.observe(bar(SNAPSHOT_MS, close=110), warmup)
    events = observer.observe(
        bar(SNAPSHOT_MS + FIFTEEN_MIN_MS, close=111), warmup
    )
    assert len(events) == 1
    assert events[0]["event_type"] == "RAW_BREAKOUT_CROSSING"
    assert events[0]["threshold_mature"] is False
    assert events[0]["broad_eligible"] is False
    assert events[0]["causal_cohort_label"] == "THRESHOLD_WARMUP"


def test_missing_regime_metrics_are_allowed_only_for_threshold_warmup():
    observer = BreakoutContinuationObserver("SOL")
    warmup = context(SNAPSHOT_MS)
    warmup["efficiency"] = None
    warmup["overlap"] = None
    warmup["threshold_p25"] = None
    warmup["threshold_p40"] = None
    warmup["threshold_prior_observation_count"] = 0
    warmup["threshold_calibration_start_ts_ms"] = None
    warmup["threshold_calibration_end_ts_ms"] = None

    observer.observe(bar(SNAPSHOT_MS, close=90), warmup)
    events = observer.observe(
        bar(SNAPSHOT_MS + FIFTEEN_MIN_MS, close=89.9), warmup
    )
    assert len(events) == 1
    event = events[0]
    assert event["event_type"] == "RAW_BREAKOUT_CROSSING"
    assert event["efficiency"] is None
    assert event["overlap"] is None
    assert event["regime_eligible"] is False
    assert event["threshold_mature"] is False
    assert event["broad_eligible"] is False
    assert event["strict_eligible"] is False
    assert event["causal_cohort_label"] == "THRESHOLD_WARMUP"

    one_missing = context(SNAPSHOT_MS)
    one_missing["efficiency"] = None
    with pytest.raises(ValueError, match="jointly present or jointly absent"):
        BreakoutContinuationObserver("SOL").observe(bar(SNAPSHOT_MS, close=100), one_missing)

    mature_missing = context(SNAPSHOT_MS)
    mature_missing["efficiency"] = None
    mature_missing["overlap"] = None
    with pytest.raises(ValueError, match="mature context requires efficiency and overlap"):
        BreakoutContinuationObserver("SOL").observe(bar(SNAPSHOT_MS, close=100), mature_missing)


def test_historical_efficiency_above_one_is_preserved_but_invalid_overlap_fails():
    observer = BreakoutContinuationObserver("BTC")
    ctx = context(SNAPSHOT_MS)
    ctx["efficiency"] = 1.12
    observer.observe(bar(SNAPSHOT_MS, close=100), ctx)
    observer.observe(bar(SNAPSHOT_MS + FIFTEEN_MIN_MS, close=110.1), ctx)
    assert observer.events[0]["efficiency"] == 1.12

    invalid = context(SNAPSHOT_MS)
    invalid["overlap"] = 1.01
    with pytest.raises(ValueError, match="overlap within"):
        BreakoutContinuationObserver("ETH").observe(bar(SNAPSHOT_MS, close=100), invalid)

    negative = context(SNAPSHOT_MS)
    negative["efficiency"] = -0.01
    with pytest.raises(ValueError, match="efficiency must be non-negative"):
        BreakoutContinuationObserver("SOL").observe(bar(SNAPSHOT_MS, close=100), negative)


def test_regime_ineligible_crossing_is_preserved_and_separately_classified():
    observer = BreakoutContinuationObserver("BTC")
    ctx = context(SNAPSHOT_MS)
    ctx["efficiency"] = 0.8
    observer.observe(bar(SNAPSHOT_MS, close=110), ctx)
    events = observer.observe(
        bar(SNAPSHOT_MS + FIFTEEN_MIN_MS, close=111), ctx
    )
    assert len(events) == 1
    assert events[0]["event_type"] == "RAW_BREAKOUT_CROSSING"
    assert events[0]["regime_eligible"] is False
    assert events[0]["broad_eligible"] is False
    assert events[0]["causal_cohort_label"] == "REGIME_INELIGIBLE"


def test_future_or_unproven_context_is_rejected():
    observer = BreakoutContinuationObserver("BTC")
    with pytest.raises(ValueError, match="half-open validity interval"):
        observer.observe(bar(SNAPSHOT_MS, close=100), context(SNAPSHOT_MS + FOUR_HOUR_MS))
    expired = context(SNAPSHOT_MS - FOUR_HOUR_MS)
    with pytest.raises(ValueError, match="half-open validity interval"):
        observer.observe(bar(SNAPSHOT_MS, close=100), expired)
    bad = context(SNAPSHOT_MS)
    bad["source_sha256_manifest_id"] = "not-a-hash"
    with pytest.raises(ValueError, match="manifest identity"):
        observer.observe(bar(SNAPSHOT_MS, close=100), bad)


def test_source_signal_time_must_equal_completed_close_availability():
    observer = FailedBreakoutObserver("BTC")
    invalid = source()
    invalid["signal_candle_close_ts_ms"] -= FIFTEEN_MIN_MS
    with pytest.raises(ValueError, match="completed 15m candle close"):
        observer.add_source_breakout(invalid)
    invalid_open = source()
    invalid_open["signal_candle_open_ts_ms"] -= FIFTEEN_MIN_MS
    with pytest.raises(ValueError, match="completed 15m candle close"):
        observer.add_source_breakout(invalid_open)


def test_failed_upper_breakout_uses_original_boundary_and_first_return_only():
    observer = FailedBreakoutObserver("BTC")
    src = source("UPPER")
    observer.add_source_breakout(src)
    first = observer.observe(
        bar(FIFTEEN_MIN_MS, open_=111, high=113, low=109, close=109.5)
    )
    assert len(first) == 1
    assert first[0]["confirmation_status"] == "CONFIRMED"
    assert first[0]["signal_time_ms"] == src["signal_candle_close_ts_ms"]
    assert first[0]["horizon_end_ts_ms"] == src["signal_candle_close_ts_ms"] + FAILURE_HORIZON_MS
    assert first[0]["side"] == "SHORT"
    assert first[0]["original_boundary"] == 110.0
    assert set(first[0]["ambiguity_flags"]) == {
        "CONFIRMATION_CANDLE_OPEN_OUTSIDE_CLOSE_INSIDE",
        "CONFIRMATION_CANDLE_WICK_OUTSIDE_CLOSE_INSIDE",
    }
    assert observer.observe(bar(2 * FIFTEEN_MIN_MS, close=108)) == []


def test_failed_observe_minutes_aggregates_exact_confirmation_candle():
    observer = FailedBreakoutObserver("BTC")
    observer.add_source_breakout(source("UPPER"))
    rows = minute_rows(FIFTEEN_MIN_MS, open_=111, high=113, low=109, close=109.5)
    result = observer.observe_minutes(rows, FIFTEEN_MIN_MS)
    assert len(result) == 1
    assert result[0]["confirmation_status"] == "CONFIRMED"
    with pytest.raises(ValueError, match="15 consecutive"):
        observer.observe_minutes(rows[:-1], 2 * FIFTEEN_MIN_MS)


def test_failed_lower_breakout_maps_to_long():
    observer = FailedBreakoutObserver("BTC")
    observer.add_source_breakout(source("LOWER"))
    result = observer.observe(
        bar(FIFTEEN_MIN_MS, open_=89, high=91, low=87, close=90.5)
    )
    assert result[0]["side"] == "LONG"
    assert result[0]["original_boundary"] == 90.0


def test_late_first_failure_observation_is_censored():
    observer = FailedBreakoutObserver("BTC")
    observer.add_source_breakout(source("UPPER"))
    result = observer.observe(bar(2 * FIFTEEN_MIN_MS, close=109))
    assert len(result) == 1
    assert result[0]["confirmation_status"] == "CENSORED"
    assert result[0]["disposition_reason"] == "MISSING_OR_GAPPED_MINUTES"


def test_failure_checkpoint_restart_preserves_source_and_boundary():
    observer = FailedBreakoutObserver("BTC")
    src = source("UPPER")
    observer.add_source_breakout(src)
    restored = FailedBreakoutObserver.restore(observer.checkpoint())
    result = restored.observe(
        bar(FIFTEEN_MIN_MS, open_=111, high=112, low=109, close=109)
    )
    assert result[0]["source_breakout_candidate_id"] == src["candidate_id"]
    assert result[0]["source_breakout_source_event_id"] == src["source_event_id"]
    assert result[0]["original_boundary"] == 110.0


def test_last_completed_close_before_12h_endpoint_can_confirm():
    observer = FailedBreakoutObserver("BTC")
    src = source("UPPER")
    observer.add_source_breakout(src)
    result = []
    count = FAILURE_HORIZON_MS // FIFTEEN_MIN_MS - 1
    for index in range(count):
        ts = src["signal_available_at_ts_ms"] + index * FIFTEEN_MIN_MS
        close = 109.5 if index == count - 1 else 111.0
        result.extend(observer.observe(bar(ts, open_=111, high=113, low=109, close=close)))
    assert len(result) == 1
    assert result[0]["confirmation_status"] == "CONFIRMED"
    assert result[0]["confirmation_available_at_ts_ms"] < src["signal_available_at_ts_ms"] + FAILURE_HORIZON_MS


def test_exact_12h_endpoint_is_not_a_confirmation():
    observer = FailedBreakoutObserver("BTC")
    src = source("UPPER")
    observer.add_source_breakout(src)
    result = []
    count = FAILURE_HORIZON_MS // FIFTEEN_MIN_MS
    for index in range(count):
        ts = src["signal_available_at_ts_ms"] + index * FIFTEEN_MIN_MS
        result.extend(observer.observe(bar(ts, close=111)))
    assert len(result) == 1
    assert result[0]["confirmation_status"] == "NOT_CONFIRMED"
    assert result[0]["disposition_reason"] == "FULL_12H_WINDOW_NO_RETURN"


def test_partial_source_horizon_is_censored_on_finalize():
    observer = FailedBreakoutObserver("BTC")
    observer.add_source_breakout(source("UPPER"))
    result = observer.finalize(2 * FIFTEEN_MIN_MS, coverage_complete=False)
    assert result[0]["confirmation_status"] == "CENSORED"
    assert result[0]["disposition_reason"] == "SOURCE_END_BEFORE_RESOLUTION"


def test_source_identity_and_asset_are_mandatory():
    observer = FailedBreakoutObserver("BTC")
    with pytest.raises(ValueError, match="asset mismatch"):
        observer.add_source_breakout({**source(), "asset": "ETH"})
    with pytest.raises(ValueError, match="source_event_id"):
        observer.add_source_breakout({**source(), "source_event_id": ""})
    with pytest.raises(ValueError, match="not eligible"):
        observer.add_source_breakout({**source(), "candidate_status": "REJECTED"})
    with pytest.raises(ValueError, match="BREAKOUT_CONTINUATION"):
        observer.add_source_breakout({**source(), "family": "FAILED_BREAKOUT_REVERSAL"})
    with pytest.raises(ValueError, match="canonical identity"):
        observer.add_source_breakout({**source(), "candidate_id": "c" * 64})
    with pytest.raises(ValueError, match="direction/side mapping"):
        observer.add_source_breakout({**source(), "side": "SHORT"})
