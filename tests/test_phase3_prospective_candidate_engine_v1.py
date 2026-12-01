import hashlib
import json
import unittest
from datetime import datetime, timezone

from src.expanding_prior_threshold_v1 import ExpandingPriorThresholdState
from src.okx_confirmed_candle_collector_v1 import (
    BUSINESS_WS_URL,
    CHANNEL,
    event_identity,
    timestamp_ms_to_utc,
)
from src.paper_evidence_ledger_v1 import canonical_bytes
from src.phase3_candidate_event_adapter_v1 import (
    attach_observation_bar_provenance,
    build_breakout_candidate_event,
)
from src.phase3_prospective_candidate_engine_v1 import (
    Phase3ProspectiveCandidateEngine,
)
from src.phase3_range_context_v1 import G0_05_SOURCE_MANIFEST_ID

BASE = 1_796_112_000_000
FOUR_HOURS = 14_400_000
FIFTEEN_MIN = 900_000
SOURCE_PATHS = ["reports/sideways_detector_original_v1/BTC_features_original_v1.csv",
                "data/phase3_threshold_seed_v1.json"]


def make_market_candle_record(ts, *, open_price=100.0, high=None, low=None, close=100.0):
    instrument = "BTC-USDT-SWAP"
    high = max(open_price, close) if high is None else high
    low = min(open_price, close) if low is None else low
    row = [
        str(ts), str(open_price), str(high), str(low),
        str(close), "10", "10", "1000", "1",
    ]
    message = {
        "arg": {"channel": CHANNEL, "instId": instrument},
        "data": [row],
    }
    raw = json.dumps(message, separators=(",", ":"))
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


def breakout_context():
    return {
        "snapshot_ms": BASE,
        "snapshot_next_available_ts_ms": BASE + FOUR_HOURS,
        "upper": 101.0,
        "lower": 99.0,
        "channel_width_pct": 1.2,
        "efficiency": 0.1,
        "overlap": 0.8,
        "threshold_p25": 1.5,
        "threshold_p40": 2.5,
        "threshold_policy_id": "EXPANDING_PRIOR",
        "threshold_population_id": "UNIQUE_4H_FEATURE_ROWS",
        "threshold_prior_observation_count": 200,
        "threshold_calibration_start_ts_ms": BASE - 200 * FOUR_HOURS,
        "threshold_calibration_end_ts_ms": BASE - FOUR_HOURS,
        "source_sha256_manifest_id": "a" * 64,
        "context_source_manifest_sha256": "b" * 64,
        "context_source_bar_timestamps_ms": [
            BASE - (13 - i) * FOUR_HOURS for i in range(13)
        ],
        "context_kind": "HISTORICAL_BREAKOUT_CONTEXT_V1",
        "source_file_paths": SOURCE_PATHS,
    }


def raw_breakout(signal_open, signal_close):
    return {
        "event_id": hashlib.sha256(b"raw-breakout-event").hexdigest(),
        "asset": "BTC",
        "direction": "UPPER",
        "signal_time_ms": signal_close,
        "signal_available_at_ts_ms": signal_close,
        "context_snapshot_ms": BASE,
        "signal_candle_open_ms": signal_open,
        "signal_candle_open": 100.0,
        "signal_candle_high": 102.0,
        "signal_candle_low": 99.5,
        "signal_candle_close": 101.5,
        "frozen_upper_boundary": 101.0,
        "frozen_lower_boundary": 99.0,
        "channel_width_pct": 1.2,
        "efficiency": 0.1,
        "overlap": 0.8,
        "threshold_p25": 1.5,
        "threshold_p40": 2.5,
        "threshold_policy_id": "EXPANDING_PRIOR",
        "threshold_population_id": "UNIQUE_4H_FEATURE_ROWS",
        "threshold_prior_observation_count": 200,
        "threshold_calibration_start_ts_ms": BASE - 200 * FOUR_HOURS,
        "threshold_calibration_end_ts_ms": BASE - FOUR_HOURS,
        "source_sha256_manifest_id": "a" * 64,
        "context_source_manifest_sha256": "b" * 64,
        "context_source_bar_timestamps_ms": [
            BASE - (13 - i) * FOUR_HOURS for i in range(13)
        ],
        "source_file_paths": SOURCE_PATHS,
        "causal_cohort_label": "STRICT_P25",
    }


class ProspectiveCandidateEngineTests(unittest.TestCase):
    """Synthetic-only lifecycle tests; no exchange connectivity or orders.

    These cases exercise exact minute provenance and checkpoint restoration.
    """
    def make_engine(self):
        return Phase3ProspectiveCandidateEngine(
            "BTC",
            ExpandingPriorThresholdState("BTC"),
            G0_05_SOURCE_MANIFEST_ID,
            SOURCE_PATHS,
        )

    def process_breakout_signal(self, engine, *, gap_first_minute=False):
        signal_open = BASE + FIFTEEN_MIN
        signal_close = signal_open + FIFTEEN_MIN
        engine.current_context_wrapper = {
            "breakout_context": breakout_context(),
        }
        raw = raw_breakout(signal_open, signal_close)
        engine.breakout_observer.observe = (
            lambda bar, context: [raw]
            if bar["available_at_ts_ms"] == signal_close else []
        )
        source_events = []
        for minute in range(15):
            ts = signal_open + minute * 60_000
            source_events.extend(engine.process_record(
                make_market_candle_record(
                    ts, open_price=100.0, high=102.0, low=99.5, close=101.5
                ),
                source_ledger_path="data/paper_evidence/events_20261201.jsonl",
            ))
        self.assertEqual(
            [event["event_type"] for event in source_events],
            ["candidate_source_observed"],
        )
        return signal_close, source_events[0]["payload"]

    def test_breakout_candidate_waits_for_exact_first_minute_then_becomes_eligible(self):
        engine = self.make_engine()
        signal_close, pending = self.process_breakout_signal(engine)
        self.assertEqual(pending["candidate_state"], "PENDING_FIRST_MINUTE")
        self.assertEqual(len(pending["observation_15m_source_minute_event_ids"]), 15)

        events = engine.process_record(
            make_market_candle_record(signal_close),
            source_ledger_path="data/paper_evidence/events_20261201.jsonl",
        )
        self.assertEqual([event["event_type"] for event in events], ["candidate_available"])
        available = events[0]["payload"]
        self.assertEqual(available["candidate_state"], "ELIGIBLE")
        self.assertEqual(available["first_eligible_minute_status"], "PRESENT")
        self.assertTrue(available["first_eligible_minute_source_event_id"].startswith("okx-candle1m-"))
        expected_event_time = datetime.fromtimestamp(
            available["event_observed_at_ts_ms"] / 1000, tz=timezone.utc
        ).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        self.assertEqual(events[0]["event_time_utc"], expected_event_time)
        self.assertEqual(available["candidate_id"], pending["candidate_id"])
        self.assertIn(available["candidate_id"], engine.breakout_candidates)
        self.assertIn(available["candidate_id"], engine.failed_breakout_observer.sources)

    def test_missing_exact_first_minute_is_censored_with_later_row_provenance(self):
        engine = self.make_engine()
        signal_close, pending = self.process_breakout_signal(engine)
        events = engine.process_record(
            make_market_candle_record(signal_close + 60_000),
            source_ledger_path="data/paper_evidence/events_20261201.jsonl",
        )
        self.assertEqual([event["event_type"] for event in events], ["candidate_disposition"])
        censored = events[0]["payload"]
        self.assertEqual(censored["candidate_state"], "CENSORED")
        self.assertEqual(censored["first_eligible_minute_status"], "MISSING")
        self.assertTrue(censored["first_later_minute_after_gap_source_event_id"].startswith("okx-candle1m-"))
        self.assertEqual(censored["candidate_id"], pending["candidate_id"])


    def test_failed_breakout_reversal_is_linked_to_eligible_breakout_source(self):
        engine = self.make_engine()
        signal_close, source_pending = self.process_breakout_signal(engine)
        engine.process_record(make_market_candle_record(signal_close))
        failure_close = signal_close + FIFTEEN_MIN
        failure_events = []
        # The exact first minute at signal_close was already processed above.
        for minute in range(1, 15):
            ts = signal_close + minute * 60_000
            failure_events.extend(engine.process_record(
                make_market_candle_record(ts, close=100.0),
                source_ledger_path="data/paper_evidence/events_20261201.jsonl",
            ))
        self.assertEqual(
            [event["event_type"] for event in failure_events],
            ["candidate_source_observed"],
        )
        failed = failure_events[0]["payload"]
        self.assertEqual(failed["family"], "FAILED_BREAKOUT_REVERSAL")
        self.assertEqual(failed["side"], "SHORT")
        self.assertEqual(failed["candidate_state"], "PENDING_FIRST_MINUTE")
        self.assertEqual(failed["source_breakout_candidate_id"], source_pending["candidate_id"])

        available_events = engine.process_record(
            make_market_candle_record(failure_close),
            source_ledger_path="data/paper_evidence/events_20261201.jsonl",
        )
        self.assertEqual([event["event_type"] for event in available_events], ["candidate_available"])
        self.assertEqual(available_events[0]["payload"]["family"], "FAILED_BREAKOUT_REVERSAL")
        self.assertEqual(available_events[0]["payload"]["candidate_state"], "ELIGIBLE")

    def test_support_and_resistance_rejection_families_use_distinct_directions(self):
        class OneShotState:
            def __init__(self, row):
                self.row = row
                self.sent = False

            def observe_bar(self, bar):
                if not self.sent and bar["ts"] == self.row["first_strong_rejection_ts_ms"]:
                    self.sent = True
                    return [self.row]
                return []

        def run_rejection(direction):
            engine = self.make_engine()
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
                "source_file_paths": SOURCE_PATHS,
            }
            row = {
                "asset": "BTC",
                "definition": "broad",
                "direction": direction,
                "snapshot_index": BASE // FOUR_HOURS,
                "snapshot_available_at_ts_ms": BASE,
                "snapshot_next_available_at_ts_ms": BASE + FOUR_HOURS,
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
            engine.active_rejection_context = context
            engine.active_rejection_states = {"BROAD_P40": OneShotState(row)}
            emitted = []
            for minute in range(15):
                ts = signal_open + minute * 60_000
                emitted.extend(engine.process_record(
                    make_market_candle_record(ts),
                    source_ledger_path="data/paper_evidence/events_20261201.jsonl",
                ))
            self.assertEqual([item["event_type"] for item in emitted], ["candidate_source_observed"])
            pending = emitted[0]["payload"]
            self.assertEqual(pending["family"], "SUPPORT_REJECTION" if direction == "lower" else "RESISTANCE_REJECTION")
            self.assertEqual(pending["side"], "LONG" if direction == "lower" else "SHORT")
            available = engine.process_record(
                make_market_candle_record(signal_close),
                source_ledger_path="data/paper_evidence/events_20261201.jsonl",
            )
            self.assertEqual([item["event_type"] for item in available], ["candidate_available"])
            self.assertEqual(available[0]["payload"]["candidate_state"], "ELIGIBLE")

        run_rejection("lower")
        run_rejection("upper")

    def test_engine_checkpoint_restore_preserves_partial_aggregation_and_observers(self):
        engine = self.make_engine()
        signal_close, _ = self.process_breakout_signal(engine)
        engine.process_record(make_market_candle_record(signal_close))
        checkpoint = engine.checkpoint()
        restored = Phase3ProspectiveCandidateEngine.restore(checkpoint)
        self.assertEqual(restored.checkpoint(), checkpoint)
        self.assertIn(
            next(iter(engine.breakout_candidates)),
            restored.failed_breakout_observer.sources,
        )

    def test_engine_rejects_out_of_scope_instrument(self):
        engine = self.make_engine()
        record = make_market_candle_record(BASE)
        record["instrument"] = "XRP-USDT-SWAP"
        with self.assertRaises(Exception):
            engine.process_record(record)


if __name__ == "__main__":
    unittest.main()
