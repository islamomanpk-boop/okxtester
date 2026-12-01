import json
import tempfile
import unittest
from pathlib import Path

from src.paper_evidence_ledger_v1 import PaperEvidenceLedger, verify_ledger
from src.phase3_candidate_event_adapter_v1 import candidate_ledger_event_id

NOW = "2026-12-01T10:00:00.000Z"
RECEIVED = "2026-12-01T10:01:00.000Z"
CANDIDATE = "a" * 64


def payload(state="PENDING_FIRST_MINUTE"):
    event = {
        "candidate_event_schema_version": "PAPER_PROSPECTIVE_CANDIDATE_EVENT_V1",
        "candidate_id": CANDIDATE,
        "event_origin": "PROSPECTIVE_MARKET_OBSERVATION",
        "execution_mode": "NONE",
        "candidate_state": state,
        "candidate_status": None,
    }
    event["candidate_source_observed_event_id"] = candidate_ledger_event_id(
        CANDIDATE, "candidate_source_observed", 1796112000000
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
