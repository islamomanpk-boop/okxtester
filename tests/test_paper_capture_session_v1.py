import tempfile
import unittest
from pathlib import Path

from paper_evidence_ledger_v1 import PaperEvidenceLedger, verify_ledger
from paper_capture_session_v1 import (
    find_open_capture_sessions,
    mark_interrupted_capture_sessions,
)


class CaptureSessionRecoveryTests(unittest.TestCase):
    def test_unclosed_session_is_marked_interrupted_without_rewriting_history(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events_20261202.jsonl"
            ledger = PaperEvidenceLedger(path)
            start = {
                "event": "capture_session_started",
                "session_id": "session-a",
            }
            ledger.append("connection", start,
                          event_time_utc="2026-12-02T10:00:00Z",
                          received_at_utc="2026-12-02T10:00:00Z")
            original_bytes = path.read_bytes()
            appended = []

            def append_event(event):
                appended.append(event)
                ledger.append(
                    event["event_type"], event["payload"],
                    event_time_utc=event["event_time_utc"],
                    received_at_utc=event["received_at_utc"],
                    instrument=event["instrument"],
                )

            found = mark_interrupted_capture_sessions(
                temp, append_event, received_at_utc="2026-12-02T10:05:00Z"
            )
            self.assertEqual(found, ["session-a"])
            self.assertEqual(len(appended), 1)
            self.assertEqual(
                appended[0]["payload"]["event"], "capture_session_interrupted"
            )
            self.assertTrue(appended[0]["payload"]["coverage_gap"])
            self.assertTrue(path.read_bytes().startswith(original_bytes))
            self.assertEqual(find_open_capture_sessions(temp), [])
            self.assertTrue(verify_ledger(path)["valid"])

    def test_normally_closed_session_is_not_marked_interrupted(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events_20261202.jsonl"
            ledger = PaperEvidenceLedger(path)
            for event, timestamp in (
                ("capture_session_started", "2026-12-02T10:00:00Z"),
                ("capture_session_ended", "2026-12-02T10:01:00Z"),
            ):
                ledger.append(
                    "connection", {"event": event, "session_id": "session-b"},
                    event_time_utc=timestamp, received_at_utc=timestamp,
                )
            self.assertEqual(find_open_capture_sessions(temp), [])
            self.assertEqual(
                mark_interrupted_capture_sessions(
                    temp, lambda event: self.fail("unexpected interruption"),
                    received_at_utc="2026-12-02T10:02:00Z",
                ),
                [],
            )

    def test_damaged_ledger_fails_closed_and_is_not_modified(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events_20261202.jsonl"
            path.write_bytes(b'{"torn":')
            original = path.read_bytes()
            with self.assertRaises(ValueError):
                find_open_capture_sessions(temp)
            self.assertEqual(path.read_bytes(), original)

    def test_terminal_marker_without_start_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events_20261202.jsonl"
            ledger = PaperEvidenceLedger(path)
            ledger.append(
                "connection",
                {"event": "capture_session_ended", "session_id": "orphan"},
                event_time_utc="2026-12-02T10:00:00Z",
                received_at_utc="2026-12-02T10:00:00Z",
            )
            with self.assertRaisesRegex(ValueError, "no open start"):
                find_open_capture_sessions(temp)


if __name__ == "__main__":
    unittest.main()
