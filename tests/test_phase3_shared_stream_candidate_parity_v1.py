"""Candidate-event parity across all five assets and all Phase 3 families.

Synthetic-only. Identical verified minute records are fed to the legacy and
unified routes; every emitted event dictionary must match exactly.
"""
import hashlib
import json
import unittest
from datetime import datetime, timezone

from src.expanding_prior_threshold_v1 import ExpandingPriorThresholdState
from src.okx_confirmed_candle_collector_v1 import (
    BUSINESS_WS_URL, CHANNEL, event_identity, timestamp_ms_to_utc,
)
from src.paper_evidence_ledger_v1 import canonical_bytes
from src.phase3_prospective_candidate_engine_v1 import Phase3ProspectiveCandidateEngine
from src.phase3_range_context_v1 import ASSETS, G0_05_SOURCE_MANIFEST_ID
from src.phase3_unified_shared_stream_adapter_v1 import Phase3UnifiedSharedStreamAdapter
from test_phase3_prospective_candidate_engine_v1 import (
    BASE, FOUR_HOURS, FIFTEEN_MIN, breakout_context, raw_breakout,
)

LEDGER_PATH = "data/paper_evidence/events_synthetic.jsonl"


def make_engine(asset):
    paths = [
        f"reports/sideways_detector_original_v1/{asset}_features_original_v1.csv",
        "data/phase3_threshold_seed_v1.json",
    ]
    return Phase3ProspectiveCandidateEngine(
        asset, ExpandingPriorThresholdState(asset),
        G0_05_SOURCE_MANIFEST_ID, paths,
    )


def make_market_candle_record(
    ts, asset, *, open_price=100.0, high=None, low=None, close=100.0
):
    instrument = f"{asset}-USDT-SWAP"
    high = max(open_price, close) if high is None else high
    low = min(open_price, close) if low is None else low
    row = [
        str(ts), str(open_price), str(high), str(low), str(close),
        "10", "10", "1000", "1",
    ]
    raw = json.dumps({
        "arg": {"channel": CHANNEL, "instId": instrument},
        "data": [row],
    }, separators=(",", ":"))
    payload = {
        "source": "OKX business WebSocket",
        "source_url": BUSINESS_WS_URL,
        "channel": CHANNEL,
        "bar_open_ts_ms": str(ts),
        "confirmed": True,
        "confirmation_flag": "1",
        "candle_row": row,
        "candle_sha256": hashlib.sha256(canonical_bytes({"row": row})).hexdigest(),
        "raw_message_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        "raw_message": raw,
    }
    event_id = event_identity(instrument, str(ts))
    received_at = datetime.fromtimestamp(
        (ts + 65_000) / 1000, tz=timezone.utc
    ).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    record = {
        "schema_version": "paper-evidence-ledger-v1",
        "sequence": 1,
        "event_id": event_id,
        "event_type": "market_candle",
        "event_time_utc": timestamp_ms_to_utc(str(ts)),
        "received_at_utc": received_at,
        "instrument": instrument,
        "payload": payload,
        "previous_hash": "0" * 64,
    }
    record["event_hash"] = hashlib.sha256(canonical_bytes(record)).hexdigest()
    return record


class OneShotRejectionState:
    def __init__(self, row):
        self.row = row
        self.sent = False

    def observe_bar(self, bar):
        if not self.sent and bar["ts"] == self.row["first_strong_rejection_ts_ms"]:
            self.sent = True
            return [self.row]
        return []


class Phase3SharedStreamCandidateParityTests(unittest.TestCase):
    def make_routes(self, asset):
        legacy = make_engine(asset)
        shared = Phase3UnifiedSharedStreamAdapter(make_engine(asset))
        return legacy, shared

    def compare_record(self, legacy, shared, ts, *, close=100.0,
                       open_price=100.0, high=None, low=None):
        record = make_market_candle_record(
            ts, legacy.asset, open_price=open_price, high=high, low=low, close=close
        )
        left = legacy.process_record(record, source_ledger_path=LEDGER_PATH)
        right = shared.process_record(record, source_ledger_path=LEDGER_PATH)
        self.assertEqual(right, left)
        return left

    def test_breakout_continuation_and_failed_breakout_reversal_event_parity(self):
        for asset in ASSETS:
            with self.subTest(asset=asset):
                legacy, shared = self.make_routes(asset)
                signal_open = BASE + FIFTEEN_MIN
                signal_close = signal_open + FIFTEEN_MIN
                raw = raw_breakout(signal_open, signal_close)
                raw["asset"] = asset
                context = breakout_context()
                context["source_file_paths"] = [
                    f"reports/sideways_detector_original_v1/{asset}_features_original_v1.csv",
                    "data/phase3_threshold_seed_v1.json",
                ]
                for engine in (legacy, shared.engine):
                    engine.current_context_wrapper = {"breakout_context": context}
                    engine.breakout_observer.observe = (
                        lambda bar, ctx, raw=raw, close_ts=signal_close:
                        [raw] if bar["available_at_ts_ms"] == close_ts else []
                    )

                emitted = []
                for minute in range(15):
                    emitted.extend(self.compare_record(
                        legacy, shared, signal_open + minute * 60_000,
                        open_price=100.0, high=102.0, low=99.5, close=101.5,
                    ))
                self.assertEqual([row["event_type"] for row in emitted],
                                 ["candidate_source_observed"])
                self.assertEqual(emitted[0]["payload"]["family"], "BREAKOUT_CONTINUATION")
                pending = emitted[0]["payload"]

                available = self.compare_record(legacy, shared, signal_close)
                self.assertEqual([row["event_type"] for row in available],
                                 ["candidate_available"])
                self.assertEqual(available[0]["payload"]["candidate_id"], pending["candidate_id"])

                # Restore both routes with the eligible breakout source and a
                # partially accumulated next 15m/4h bucket.
                legacy = Phase3ProspectiveCandidateEngine.restore(legacy.checkpoint())
                shared = Phase3UnifiedSharedStreamAdapter.restore(shared.checkpoint())

                failure_close = signal_close + FIFTEEN_MIN
                failure_events = []
                for minute in range(1, 15):
                    failure_events.extend(self.compare_record(
                        legacy, shared, signal_close + minute * 60_000, close=100.0
                    ))
                self.assertEqual([row["event_type"] for row in failure_events],
                                 ["candidate_source_observed"])
                failed = failure_events[0]["payload"]
                self.assertEqual(failed["family"], "FAILED_BREAKOUT_REVERSAL")
                self.assertEqual(failed["source_breakout_candidate_id"], pending["candidate_id"])

                reversal_available = self.compare_record(legacy, shared, failure_close)
                self.assertEqual([row["event_type"] for row in reversal_available],
                                 ["candidate_available"])
                self.assertEqual(reversal_available[0]["payload"]["family"],
                                 "FAILED_BREAKOUT_REVERSAL")

    def test_support_and_resistance_rejection_event_parity(self):
        for asset in ASSETS:
            for direction in ("lower", "upper"):
                with self.subTest(asset=asset, direction=direction):
                    legacy, shared = self.make_routes(asset)
                    signal_open = BASE + 30 * 60_000
                    signal_close = signal_open + FIFTEEN_MIN
                    context = {
                        "snapshot_ms": BASE,
                        "snapshot_next_available_ts_ms": BASE + FOUR_HOURS,
                        "snapshot_index": BASE // FOUR_HOURS,
                        "upper": 101.0,
                        "lower": 99.0,
                        "channel_width_pct": 2.0,
                        "efficiency": 0.1,
                        "overlap": 0.8,
                        "threshold_p25": 1.5,
                        "threshold_p40": 2.5,
                        "threshold_policy_id": "EXPANDING_PRIOR",
                        "threshold_population_id": "UNIQUE_4H_FEATURE_ROWS",
                        "threshold_prior_observation_count": 200,
                        "threshold_calibration_start_ts_ms": BASE - 200 * FOUR_HOURS,
                        "threshold_calibration_end_ts_ms": BASE - FOUR_HOURS,
                        "source_sha256_manifest_id": G0_05_SOURCE_MANIFEST_ID,
                        "context_source_manifest_sha256": "c" * 64,
                        "context_source_bar_timestamps_ms": [
                            BASE - (12 - i) * FOUR_HOURS for i in range(13)
                        ],
                        "context_kind": "SIDEWAYS_DETECTOR_ORIGINAL_V1",
                        "source_file_paths": [
                            f"reports/sideways_detector_original_v1/{asset}_features_original_v1.csv",
                            "data/phase3_threshold_seed_v1.json",
                        ],
                    }
                    row = {
                        "asset": asset,
                        "definition": "broad",
                        "direction": direction,
                        "snapshot_index": BASE // FOUR_HOURS,
                        "snapshot_available_at_ts_ms": BASE,
                        "snapshot_next_available_ts_ms": BASE + FOUR_HOURS,
                        "segment_id": 2,
                        "test_rank": 3,
                        "test_start_ts_ms": signal_open - FIFTEEN_MIN,
                        "test_end_ts_ms": signal_open,
                        "first_strong_rejection_ts_ms": signal_open,
                        "rejection_open": 99.2 if direction == "lower" else 100.8,
                        "rejection_high": 100.1 if direction == "lower" else 101.2,
                        "rejection_low": 98.8 if direction == "lower" else 100.2,
                        "rejection_close": 99.8 if direction == "lower" else 100.4,
                    }
                    for engine in (legacy, shared.engine):
                        engine.active_rejection_context = context
                        engine.active_rejection_states = {
                            "BROAD_P40": OneShotRejectionState(row)
                        }

                    emitted = []
                    for minute in range(15):
                        emitted.extend(self.compare_record(
                            legacy, shared, signal_open + minute * 60_000
                        ))
                    self.assertEqual([item["event_type"] for item in emitted],
                                     ["candidate_source_observed"])
                    expected_family = (
                        "SUPPORT_REJECTION" if direction == "lower"
                        else "RESISTANCE_REJECTION"
                    )
                    self.assertEqual(emitted[0]["payload"]["family"], expected_family)
                    available = self.compare_record(legacy, shared, signal_close)
                    self.assertEqual([item["event_type"] for item in available],
                                     ["candidate_available"])
                    self.assertEqual(available[0]["payload"]["candidate_state"], "ELIGIBLE")

                    # Restart after candidate eligibility while the next 15m
                    # and 4h buckets are still partial.
                    legacy = Phase3ProspectiveCandidateEngine.restore(legacy.checkpoint())
                    shared = Phase3UnifiedSharedStreamAdapter.restore(shared.checkpoint())
                    for minute in range(1, 15):
                        resumed_events = self.compare_record(
                            legacy, shared, signal_close + minute * 60_000
                        )
                        self.assertEqual(resumed_events, [])


if __name__ == "__main__":
    unittest.main()
