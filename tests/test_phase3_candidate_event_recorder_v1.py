import tempfile
import unittest
from pathlib import Path

from src.paper_evidence_ledger_v1 import PaperEvidenceLedger, canonical_bytes, verify_ledger
from src.phase3_candidate_event_adapter_v1 import (
    attach_first_minute_source_provenance,
    attach_observation_bar_provenance,
    build_breakout_candidate_event,
    candidate_ledger_event_id,
)
from src.phase3_candidate_event_recorder_v1 import (
    CandidateEventRecorderError,
    record_candidate_state,
)
from tests.test_phase3_candidate_event_adapter_v1 import (
    MANIFEST, SOURCE_PATHS, breakout_raw_event,
)

RECEIVED = "2026-12-01T14:00:00.000Z"


def build(state="PENDING"):
    import hashlib

    raw = breakout_raw_event()
    if state == "PENDING":
        event = build_breakout_candidate_event(raw)
    elif state == "ELIGIBLE":
        event = build_breakout_candidate_event(
            raw, first_minute_status="PRESENT",
            first_minute_observed_at_ts_ms=raw["signal_time_ms"] + 60_000,
        )
    elif state == "REJECTED":
        raw["causal_cohort_label"] = "ABOVE_BROAD_THRESHOLD"
        raw["channel_width_pct"] = 3.0
        event = build_breakout_candidate_event(raw)
    else:
        raise AssertionError(state)

    signal_open = raw["signal_candle_open_ms"]
    signal_close = raw["signal_time_ms"]
    source_ids = [
        "okx-candle1m-" + hashlib.sha256(f"observation-id-{i}".encode()).hexdigest()
        for i in range(15)
    ]
    source_hashes = [
        hashlib.sha256(f"observation-hash-{i}".encode()).hexdigest()
        for i in range(15)
    ]
    source_manifest = hashlib.sha256(canonical_bytes({
        "schema": "PHASE3_15M_SOURCE_MANIFEST_V1",
        "bar_open_ts_ms": signal_open,
        "source_event_ids": source_ids,
        "source_event_hashes": source_hashes,
    })).hexdigest()
    bar = {
        "ts": signal_open,
        "available_at_ts_ms": signal_close,
        "source_minute_event_ids": source_ids,
        "source_minute_event_hashes": source_hashes,
        "source_minute_event_manifest_sha256": source_manifest,
    }
    event = attach_observation_bar_provenance(event, bar)
    if state == "ELIGIBLE":
        event = attach_first_minute_source_provenance(
            event,
            {
                "event_id": "okx-candle1m-" + hashlib.sha256(b"first-minute-event").hexdigest(),
                "event_hash": hashlib.sha256(b"first-minute-hash").hexdigest(),
            },
            status="PRESENT",
        )
    return event


class CandidateEventRecorderTests(unittest.TestCase):
    def test_pending_source_observation_is_recorded_once_on_replay(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidate.jsonl"
            ledger = PaperEvidenceLedger(path)
            event = build("PENDING")
            first = record_candidate_state(ledger, event, received_at_utc=RECEIVED)
            replay = record_candidate_state(
                ledger, event, received_at_utc="2026-12-01T14:05:00.000Z"
            )
            self.assertEqual(len(first), 1)
            self.assertEqual(first, replay)
            self.assertEqual(verify_ledger(path)["rows"], 1)

    def test_eligible_candidate_writes_source_and_available_events(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidate.jsonl"
            ledger = PaperEvidenceLedger(path)
            event = build("ELIGIBLE")
            records = record_candidate_state(ledger, event, received_at_utc=RECEIVED)
            self.assertEqual([x["event_type"] for x in records],
                             ["candidate_source_observed", "candidate_available"])
            self.assertEqual(verify_ledger(path)["rows"], 2)

    def test_rejected_candidate_writes_source_and_terminal_disposition(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidate.jsonl"
            ledger = PaperEvidenceLedger(path)
            event = build("REJECTED")
            records = record_candidate_state(ledger, event, received_at_utc=RECEIVED)
            self.assertEqual([x["event_type"] for x in records],
                             ["candidate_source_observed", "candidate_disposition"])
            self.assertEqual(records[-1]["payload"]["candidate_state"], "REJECTED")

    def test_finalized_cluster_requires_and_records_deterministic_cluster_event(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidate.jsonl"
            ledger = PaperEvidenceLedger(path)
            event = build("ELIGIBLE")
            event.update({
                "overlap_cluster_status": "FINALIZED",
                "overlap_cluster_id": "BTC|overlap|0001",
                "overlap_cluster_size": 1,
                "overlap_window_start_ts_ms": event["signal_available_at_ts_ms"],
                "overlap_window_end_ts_ms": event["signal_available_at_ts_ms"] + 60_000,
                "cluster_finalized_at_ts_ms": event["signal_available_at_ts_ms"] + 60_000,
            })
            event["candidate_cluster_finalized_event_id"] = candidate_ledger_event_id(
                event["candidate_id"], "candidate_cluster_finalized",
                event["cluster_finalized_at_ts_ms"],
            )
            records = record_candidate_state(ledger, event, received_at_utc=RECEIVED)
            self.assertEqual([x["event_type"] for x in records], [
                "candidate_source_observed", "candidate_available",
                "candidate_cluster_finalized",
            ])
            self.assertEqual(verify_ledger(path)["rows"], 3)

    def test_invalid_event_is_rejected_before_ledger_mutation(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidate.jsonl"
            ledger = PaperEvidenceLedger(path)
            event = build("PENDING")
            event["execution_mode"] = "PAPER"
            with self.assertRaises(CandidateEventRecorderError):
                record_candidate_state(ledger, event, received_at_utc=RECEIVED)
            self.assertEqual(verify_ledger(path)["rows"], 0)

    def test_bad_timestamp_is_rejected(self):
        with self.assertRaises(CandidateEventRecorderError):
            from src.phase3_candidate_event_recorder_v1 import timestamp_ms_to_utc
            timestamp_ms_to_utc(True, "timestamp")


if __name__ == "__main__":
    unittest.main()
