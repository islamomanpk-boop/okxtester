import hashlib
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from src.paper_evidence_ledger_v1 import PaperEvidenceLedger, canonical_bytes, verify_ledger
from src.phase3_candidate_event_adapter_v1 import candidate_ledger_event_id

NOW = "2026-12-01T10:00:00.000Z"
RECEIVED = "2026-12-01T10:01:00.000Z"
CANDIDATE = "a" * 64


def source_provenance(bar_open_ts_ms, label):
    ids = [
        "okx-candle1m-" + hashlib.sha256(f"{label}-id-{i}".encode()).hexdigest()
        for i in range(15)
    ]
    hashes = [
        hashlib.sha256(f"{label}-hash-{i}".encode()).hexdigest()
        for i in range(15)
    ]
    manifest = hashlib.sha256(canonical_bytes({
        "schema": "PHASE3_15M_SOURCE_MANIFEST_V1",
        "bar_open_ts_ms": bar_open_ts_ms,
        "source_event_ids": ids,
        "source_event_hashes": hashes,
    })).hexdigest()
    return ids, hashes, manifest


def payload(state="PENDING_FIRST_MINUTE"):
    bar_open = 1796111100000
    bar_available = 1796112000000
    obs_ids, obs_hashes, obs_manifest = source_provenance(bar_open, "observation")
    event = {
        "candidate_event_schema_version": "PAPER_PROSPECTIVE_CANDIDATE_EVENT_V1",
        "candidate_id": CANDIDATE,
        "event_origin": "PROSPECTIVE_MARKET_OBSERVATION",
        "execution_mode": "NONE",
        "candidate_state": state,
        "candidate_status": None,
        "source_file_paths": ["data/paper_evidence/events_20261201.jsonl"],
        "context_source_manifest_sha256": "b" * 64,
        "context_source_bar_timestamps_ms": [
            1796112000000 - (12 - i) * 14_400_000 for i in range(13)
        ],
        "signal_available_at_ts_ms": bar_available,
        "signal_15m_bar_open_ts_ms": bar_open,
        "signal_15m_source_minute_event_ids": obs_ids,
        "signal_15m_source_minute_event_hashes": obs_hashes,
        "signal_15m_source_minute_event_manifest_sha256": obs_manifest,
        "signal_15m_source_minute_event_count": 15,
        "observation_15m_bar_open_ts_ms": bar_open,
        "observation_15m_bar_available_at_ts_ms": bar_available,
        "observation_15m_source_minute_event_ids": obs_ids,
        "observation_15m_source_minute_event_hashes": obs_hashes,
        "observation_15m_source_minute_event_manifest_sha256": obs_manifest,
        "observation_15m_source_minute_event_count": 15,
        "first_eligible_minute_open_ts_ms": bar_available,
        "first_eligible_minute_status": "PENDING",
        "first_eligible_minute_observed_at_ts_ms": None,
        "first_eligible_execution_bar_open_ts_ms": None,
    }
    event["candidate_source_observed_event_id"] = candidate_ledger_event_id(
        CANDIDATE, "candidate_source_observed", bar_available
    )
    return event


class CandidateEvidenceLedgerTests(unittest.TestCase):
    def test_candidate_source_observed_event_is_hash_chained_and_verifiable(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidate_events.jsonl"
            ledger = PaperEvidenceLedger(path)
            event = payload()
            ledger.append(
                "candidate_source_observed", event,
                event_time_utc=NOW, received_at_utc=RECEIVED,
                instrument="BTC-USDT-SWAP",
                event_id=event["candidate_source_observed_event_id"],
            )
            result = verify_ledger(path)
        self.assertTrue(result["valid"])
        self.assertEqual(result["rows"], 1)
        self.assertEqual(result["event_types"], {"candidate_source_observed": 1})

    def test_candidate_available_requires_eligible_state_and_matching_id(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "candidate_events.jsonl")
            event = payload("ELIGIBLE")
            event["candidate_status"] = "ELIGIBLE_FOR_FURTHER_VALIDATION"
            event["first_eligible_minute_status"] = "PRESENT"
            event["first_eligible_minute_source_event_id"] = "okx-candle1m-" + hashlib.sha256(b"first-minute-id").hexdigest()
            event["first_eligible_minute_source_event_hash"] = hashlib.sha256(b"first-minute-hash").hexdigest()
            event["candidate_available_event_id"] = candidate_ledger_event_id(
                CANDIDATE, "candidate_available", 1796112060000
            )
            ledger.append(
                "candidate_available", event,
                event_time_utc=NOW, received_at_utc=RECEIVED,
                instrument="BTC-USDT-SWAP",
                event_id=event["candidate_available_event_id"],
            )
            invalid = dict(event)
            invalid["candidate_state"] = "PENDING_FIRST_MINUTE"
            with self.assertRaises(ValueError):
                ledger.append(
                    "candidate_available", invalid,
                    event_time_utc=NOW, received_at_utc=RECEIVED,
                    instrument="BTC-USDT-SWAP",
                    event_id=event["candidate_available_event_id"] + "x",
                )

    def test_candidate_disposition_requires_terminal_state(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "candidate_events.jsonl")
            event = payload("CENSORED")
            event["candidate_status"] = "CENSORED"
            event["signal_available_at_ts_ms"] = None
            event["first_eligible_minute_status"] = "NOT_APPLICABLE"
            event["candidate_disposition_event_id"] = candidate_ledger_event_id(
                CANDIDATE, "candidate_disposition", 1796112120000
            )
            ledger.append(
                "candidate_disposition", event,
                event_time_utc=NOW, received_at_utc=RECEIVED,
                instrument="BTC-USDT-SWAP",
                event_id=event["candidate_disposition_event_id"],
            )
            invalid = dict(event)
            invalid["candidate_state"] = "ELIGIBLE"
            with self.assertRaises(ValueError):
                ledger.append(
                    "candidate_disposition", invalid,
                    event_time_utc=NOW, received_at_utc=RECEIVED,
                    instrument="BTC-USDT-SWAP",
                    event_id=event["candidate_disposition_event_id"] + "x",
                )

    def test_candidate_cluster_finalization_requires_final_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "candidate_events.jsonl")
            event = payload("ELIGIBLE")
            event["candidate_status"] = "ELIGIBLE_FOR_FURTHER_VALIDATION"
            event["first_eligible_minute_status"] = "PRESENT"
            event["first_eligible_minute_source_event_id"] = "okx-candle1m-" + hashlib.sha256(b"first-minute-id").hexdigest()
            event["first_eligible_minute_source_event_hash"] = hashlib.sha256(b"first-minute-hash").hexdigest()
            event.update({
                "overlap_cluster_status": "FINALIZED",
                "candidate_cluster_finalized_event_id": candidate_ledger_event_id(
                    CANDIDATE, "candidate_cluster_finalized", 1796112120000
                ),
            })
            ledger.append(
                "candidate_cluster_finalized", event,
                event_time_utc=NOW, received_at_utc=RECEIVED,
                instrument="BTC-USDT-SWAP",
                event_id=event["candidate_cluster_finalized_event_id"],
            )

    def test_candidate_events_cannot_claim_paper_or_live_order_execution(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "candidate_events.jsonl")
            event = payload()
            event["execution_mode"] = "PAPER"
            with self.assertRaises(ValueError):
                ledger.append(
                    "candidate_source_observed", event,
                    event_time_utc=NOW, received_at_utc=RECEIVED,
                    instrument="BTC-USDT-SWAP",
                    event_id=event["candidate_source_observed_event_id"],
                )
            event = payload()
            event["exchange_order_id"] = "never-allowed"
            with self.assertRaises(ValueError):
                ledger.append(
                    "candidate_source_observed", event,
                    event_time_utc=NOW, received_at_utc=RECEIVED,
                    instrument="BTC-USDT-SWAP",
                    event_id=event["candidate_source_observed_event_id"],
                )


    def test_order_lifecycle_event_writes_are_disabled_pending_approval(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "candidate_events.jsonl")
            for event_type in ("order_intent", "order_state", "paper_fill"):
                with self.subTest(event_type=event_type):
                    with self.assertRaisesRegex(ValueError, "disabled pending separate Stage 3/5 approval"):
                        ledger.append(
                            event_type, {"execution_mode": "PAPER"},
                            event_time_utc=NOW, received_at_utc=RECEIVED,
                            instrument="BTC-USDT-SWAP",
                        )
            self.assertEqual(verify_ledger(ledger.path)["rows"], 0)
            with patch("src.paper_evidence_ledger_v1.ORDER_LIFECYCLE_RECORDING_ENABLED", True):
                with self.assertRaisesRegex(ValueError, "disabled pending separate Stage 3/5 approval"):
                    ledger.append("order_intent", {"execution_mode": "PAPER"}, event_time_utc=NOW, received_at_utc=RECEIVED)

    def test_idempotent_order_lifecycle_writes_are_also_disabled(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "candidate_events.jsonl")
            with self.assertRaisesRegex(ValueError, "disabled pending separate Stage 3/5 approval"):
                ledger.append_idempotent(
                    "order_intent", {"execution_mode": "PAPER"},
                    event_id="synthetic-order-event",
                    event_time_utc=NOW, received_at_utc=RECEIVED,
                    instrument="BTC-USDT-SWAP",
                )
            self.assertEqual(verify_ledger(ledger.path)["rows"], 0)

    def test_append_idempotent_returns_original_record_on_exact_replay(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidate_events.jsonl"
            ledger = PaperEvidenceLedger(path)
            event = payload()
            event_id = event["candidate_source_observed_event_id"]
            first = ledger.append_idempotent(
                "candidate_source_observed", event,
                event_id=event_id, event_time_utc=NOW,
                received_at_utc=RECEIVED, instrument="BTC-USDT-SWAP",
            )
            second = ledger.append_idempotent(
                "candidate_source_observed", event,
                event_id=event_id, event_time_utc=NOW,
                received_at_utc="2026-12-01T10:05:00.000Z",
                instrument="BTC-USDT-SWAP",
            )
            self.assertEqual(first, second)
            self.assertEqual(verify_ledger(path)["rows"], 1)

    def test_append_idempotent_rejects_conflicting_payload(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidate_events.jsonl"
            ledger = PaperEvidenceLedger(path)
            event = payload()
            event_id = event["candidate_source_observed_event_id"]
            ledger.append_idempotent(
                "candidate_source_observed", event,
                event_id=event_id, event_time_utc=NOW,
                received_at_utc=RECEIVED, instrument="BTC-USDT-SWAP",
            )
            changed = dict(event)
            changed["candidate_state"] = "REJECTED"
            with self.assertRaises(ValueError):
                ledger.append_idempotent(
                    "candidate_source_observed", changed,
                    event_id=event_id, event_time_utc=NOW,
                    received_at_utc=RECEIVED, instrument="BTC-USDT-SWAP",
                )


if __name__ == "__main__":
    unittest.main()
