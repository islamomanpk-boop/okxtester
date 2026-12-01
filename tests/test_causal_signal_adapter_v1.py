import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from causal_signal_adapter_v1 import (
    ASSETS,
    COMMON_FIRST_TS_MS,
    COMMON_LAST_TS_MS,
    COMMON_ROWS,
    MINUTE_MS,
    TIMEFRAMES_MS,
    _validate_source_frame,
    aggregate_complete_bars,
    append_asset_signals,
    build_asset_signal_frame,
    calculate_atr14,
    deterministic_event_id,
)
from paper_evidence_ledger_v1 import PaperEvidenceLedger, verify_ledger
from price_action_signals import SIGNAL_COLUMNS


def minute_frame(start_ms=0, rows=16):
    ts = np.arange(rows, dtype=np.int64) * MINUTE_MS + start_ms
    close = 100.0 + np.arange(rows, dtype=float) * 0.01
    open_ = close - 0.005
    high = close + 0.02
    low = open_ - 0.02
    return pd.DataFrame({
        "ts": ts,
        "open": open_,
        "high": high,
        "low": low,
        "close": close,
        "vol": np.ones(rows, dtype=float),
    })


def test_frozen_source_contract_constants():
    assert ASSETS == ("BTC", "ETH", "SOL", "DOGE", "AVAX")
    assert COMMON_ROWS == 569125
    assert COMMON_LAST_TS_MS - COMMON_FIRST_TS_MS == (COMMON_ROWS - 1) * MINUTE_MS


def test_aggregate_only_complete_utc_aligned_15m_bar():
    result = aggregate_complete_bars(minute_frame(rows=16), TIMEFRAMES_MS["15m"])
    assert len(result) == 1
    row = result.iloc[0]
    assert int(row.ts) == 0
    assert row.open == pytest.approx(minute_frame(rows=15).iloc[0].open)
    assert row.close == pytest.approx(minute_frame(rows=15).iloc[-1].close)
    assert row.vol == 15


def test_incomplete_leading_and_trailing_buckets_are_dropped():
    # Minutes 5..34 contain exactly one complete [15,30) bucket.
    frame = minute_frame(start_ms=5 * MINUTE_MS, rows=30)
    result = aggregate_complete_bars(frame, TIMEFRAMES_MS["15m"])
    assert result.ts.tolist() == [15 * MINUTE_MS]


def test_missing_minute_fails_closed_before_aggregation():
    frame = minute_frame(rows=30).drop(index=10).reset_index(drop=True)
    with pytest.raises(ValueError, match="missing|irregular"):
        _validate_source_frame(frame, "TEST")
    with pytest.raises(ValueError, match="gap|irregular"):
        aggregate_complete_bars(frame, TIMEFRAMES_MS["15m"])


def test_duplicate_and_out_of_order_minutes_fail_closed():
    duplicate = minute_frame(rows=20)
    duplicate.loc[5, "ts"] = duplicate.loc[4, "ts"]
    with pytest.raises(ValueError, match="duplicate"):
        _validate_source_frame(duplicate, "TEST")

    out_of_order = minute_frame(rows=20)
    out_of_order.loc[[5, 6], "ts"] = out_of_order.loc[[6, 5], "ts"].to_numpy()
    with pytest.raises(ValueError, match="out-of-order|irregular"):
        _validate_source_frame(out_of_order, "TEST")


def test_atr14_matches_existing_wilder_style_calculation():
    frame = pd.DataFrame({
        "high": [11.0, 12.0, 13.0, 12.5, 14.0, 15.0, 14.5, 16.0,
                 17.0, 16.5, 18.0, 19.0, 18.5, 20.0, 21.0, 20.5],
        "low": [9.0, 10.0, 11.0, 10.5, 12.0, 13.0, 12.5, 14.0,
                15.0, 14.5, 16.0, 17.0, 16.5, 18.0, 19.0, 18.5],
        "close": [10.0, 11.0, 12.0, 11.5, 13.0, 14.0, 13.5, 15.0,
                  16.0, 15.5, 17.0, 18.0, 17.5, 19.0, 20.0, 19.5],
    })
    previous_close = frame.close.shift(1)
    tr = pd.concat([
        frame.high - frame.low,
        (frame.high - previous_close).abs(),
        (frame.low - previous_close).abs(),
    ], axis=1).max(axis=1)
    expected = tr.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    pd.testing.assert_series_equal(
        calculate_atr14(frame), expected, check_names=False
    )


def test_signal_frame_uses_completed_candles_and_backward_htf_context():
    rows = 2 * 24 * 60
    ts = np.arange(rows, dtype=np.int64) * MINUTE_MS
    x = np.arange(rows, dtype=float)
    close = 100 + 0.0005 * x + 0.8 * np.sin(x / 47.0)
    open_ = close - 0.15 * np.sin(x / 13.0)
    high = np.maximum(open_, close) + 0.1
    low = np.minimum(open_, close) - 0.1
    minutes = pd.DataFrame({
        "ts": ts, "open": open_, "high": high, "low": low,
        "close": close, "vol": np.ones(rows),
    })

    result = build_asset_signal_frame(minutes)
    assert len(result) == 2 * 24 * 4
    assert np.array_equal(
        result.signal_available_at.to_numpy(dtype=np.int64),
        result.ts.to_numpy(dtype=np.int64) + TIMEFRAMES_MS["15m"],
    )
    for prefix in ("four_hour", "daily"):
        matched = result[f"{prefix}_structure_available_at"].notna()
        assert (
            result.loc[matched, f"{prefix}_structure_available_at"]
            <= result.loc[matched, "signal_available_at"]
        ).all()


def test_event_id_is_deterministic_and_bound_to_source_version():
    first = deterministic_event_id("a" * 64, "BTC", "support_rejection", 12345)
    same = deterministic_event_id("a" * 64, "BTC", "support_rejection", 12345)
    changed = deterministic_event_id("b" * 64, "BTC", "support_rejection", 12345)
    assert first == same
    assert first != changed


def test_signal_append_writes_signal_only_and_verifiable_ledger(tmp_path):
    row = {
        "ts": 0,
        "signal_available_at": TIMEFRAMES_MS["15m"],
        "open": 100.0, "high": 102.0, "low": 99.0, "close": 101.0,
        "vol": 12.0, "atr14": 1.2,
        "four_hour_structure_available_at": np.nan,
        "four_hour_structure": "NO_STRUCTURE_AVAILABLE",
        "four_hour_pivot_high_confirmed": False,
        "four_hour_pivot_low_confirmed": False,
        "four_hour_confirmed_pivot_high": np.nan,
        "four_hour_confirmed_pivot_low": np.nan,
        "four_hour_bos_bullish": False,
        "four_hour_bos_bearish": False,
        "four_hour_bos_level": np.nan,
        "daily_structure_available_at": np.nan,
        "daily_structure": "NO_STRUCTURE_AVAILABLE",
        "daily_pivot_high_confirmed": False,
        "daily_pivot_low_confirmed": False,
        "daily_confirmed_pivot_high": np.nan,
        "daily_confirmed_pivot_low": np.nan,
        "daily_bos_bullish": False,
        "daily_bos_bearish": False,
        "daily_bos_level": np.nan,
    }
    for name in SIGNAL_COLUMNS:
        row[name] = False
    row["support_rejection"] = True
    frame = pd.DataFrame([row])

    ledger_path = tmp_path / "signals.jsonl"
    ledger = PaperEvidenceLedger(ledger_path)
    counts = append_asset_signals(
        ledger, frame, "BTC", "c" * 64, "2026-12-01T00:00:00.000Z"
    )
    assert counts["support_rejection"] == 1
    integrity = verify_ledger(ledger_path)
    assert integrity["valid"] is True
    assert integrity["rows"] == 1
    assert integrity["event_types"] == {"signal": 1}
    record = __import__("json").loads(ledger_path.read_text().splitlines()[0])
    assert record["payload"]["event_origin"] == "HISTORICAL_BOOTSTRAP"
    assert record["payload"]["execution_mode"] == "NONE"
    assert "order_intent" not in record["event_type"]
    assert "paper_fill" not in record["event_type"]
