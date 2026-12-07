import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from paper_observation_watchdog import (
    build_snapshot,
    collector_process_matches,
    discover_collector_pid,
    latest_record_age_seconds,
)


class WatchdogSnapshotTests(unittest.TestCase):
    def test_process_match_requires_expected_collector_command(self):
        with tempfile.TemporaryDirectory() as directory:
            proc = Path(directory) / "123"
            proc.mkdir()
            cmdline = proc / "cmdline"
            cmdline.write_bytes(b"/usr/bin/python\0/home/user/okx_public_market_observation_collector.py\0")
            self.assertTrue(collector_process_matches(123, proc_root=directory))
            cmdline.write_bytes(b"/usr/bin/python\0/home/user/unrelated.py\0")
            self.assertFalse(collector_process_matches(123, proc_root=directory))
            self.assertFalse(collector_process_matches(999, proc_root=directory))

    def test_discovery_requires_exactly_one_matching_output_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            capture = root / "capture"
            capture.mkdir()
            proc = root / "proc"
            for pid in (101, 202):
                item = proc / str(pid)
                item.mkdir(parents=True)
                (item / "cmdline").write_bytes(
                    b"/usr/bin/python\\0/home/user/okx_public_market_observation_collector.py\\0--output-dir\\0" +
                    str(capture).encode() + b"\\0"
                )
            raw = capture / "market.jsonl"
            with self.assertRaisesRegex(ValueError, "multiple collector"):
                discover_collector_pid(raw, proc_root=str(proc))
            (proc / "202" / "cmdline").write_bytes(b"/usr/bin/python\\0/home/user/unrelated.py\\0")
            self.assertEqual(discover_collector_pid(raw, proc_root=str(proc)), 101)

    def test_discovery_fails_closed_when_output_directory_does_not_match(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            capture = root / "capture"
            capture.mkdir()
            proc = root / "proc" / "101"
            proc.mkdir(parents=True)
            (proc / "cmdline").write_bytes(
                b"/usr/bin/python\\0/home/user/okx_public_market_observation_collector.py\\0--output-dir\\0" +
                str(root / "different").encode() + b"\\0"
            )
            with self.assertRaisesRegex(ValueError, "no collector"):
                discover_collector_pid(capture / "market.jsonl", proc_root=str(root / "proc"))

    def test_latest_complete_record_age_uses_received_at(self):
        now = datetime(2026, 12, 7, 15, 0, 30, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "events.jsonl"
            raw.write_text(
                json.dumps({"record_type": "market_data", "received_at_utc": "2026-12-07T15:00:00Z"}) + "\n",
                encoding="utf-8",
            )
            self.assertEqual(latest_record_age_seconds(raw, now=now), 30.0)

    def test_later_control_record_does_not_mask_stale_market_data(self):
        now = datetime(2026, 12, 7, 15, 5, 0, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "events.jsonl"
            raw.write_text(
                json.dumps({"record_type": "market_data", "received_at_utc": "2026-12-07T15:00:00Z"}) + "\n" +
                json.dumps({"record_type": "connection_lifecycle", "at_utc": "2026-12-07T15:04:59Z"}) + "\n",
                encoding="utf-8",
            )
            self.assertEqual(latest_record_age_seconds(raw, now=now), 300.0)

    def test_missing_market_data_is_rejected_even_with_recent_control_record(self):
        now = datetime(2026, 12, 7, 15, 0, 30, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "events.jsonl"
            raw.write_text(
                json.dumps({"record_type": "connection_lifecycle", "at_utc": "2026-12-07T15:00:29Z"}) + "\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "no market_data"):
                latest_record_age_seconds(raw, now=now)

    def test_incomplete_latest_jsonl_record_fails_closed(self):
        now = datetime(2026, 12, 7, 15, 0, 30, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "events.jsonl"
            raw.write_text(
                '{"record_type":"market_data","received_at_utc":"2026-12-07T15:00:00Z"}\n{"partial":',
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "incomplete or invalid"):
                latest_record_age_seconds(raw, now=now)

    def test_future_timestamp_is_rejected(self):
        now = datetime(2026, 12, 7, 15, 0, 0, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "events.jsonl"
            raw.write_text('{"record_type":"market_data","at_utc":"2026-12-07T15:00:01Z"}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "future"):
                latest_record_age_seconds(raw, now=now)

    def test_snapshot_is_read_only_and_reports_healthy_state(self):
        now = datetime(2026, 12, 7, 15, 0, 30, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as directory:
            proc = Path(directory) / "proc"
            (proc / "123").mkdir(parents=True)
            capture = Path(directory) / "capture"
            capture.mkdir()
            (proc / "123" / "cmdline").write_bytes(
                b"/usr/bin/python\\0/home/user/okx_public_market_observation_collector.py\\0--output-dir\\0" + str(capture).encode() + b"\\0"
            )
            raw = capture / "events.jsonl"
            raw.write_text('{"record_type":"market_data","received_at_utc":"2026-12-07T15:00:00Z"}\n', encoding="utf-8")
            with patch("paper_observation_watchdog.clock_sync_snapshot", return_value={"status": "PASS", "ntp_synchronized": True}), \
                 patch("paper_observation_watchdog.shutil.disk_usage", return_value=SimpleNamespace(free=20_000, total=100_000)):
                report = build_snapshot(
                    123, raw, directory, 10_000, 5_000, 60,
                    now=now, proc_root=str(proc),
                )
            self.assertFalse(report["safe_stop_recommended"])
            self.assertEqual(report["process"]["status"], "OK")
            self.assertEqual(report["storage"]["status"], "OK")
            self.assertEqual(report["clock"]["status"], "PASS")
            self.assertEqual(report["actions_taken"], [])
            self.assertFalse(report["notifications_sent"])
            self.assertFalse(report["persistent_watchdog"])

    def test_missing_process_fails_closed_without_signalling(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "events.jsonl"
            raw.write_text('{"record_type":"market_data","received_at_utc":"2026-12-07T15:00:00Z"}\n', encoding="utf-8")
            with patch("paper_observation_watchdog.clock_sync_snapshot", return_value={"status": "PASS"}), \
                 patch("paper_observation_watchdog.shutil.disk_usage", return_value=SimpleNamespace(free=20_000, total=100_000)):
                report = build_snapshot(
                    999, raw, directory, 10_000, 5_000, 60,
                    now=datetime(2026, 12, 7, 15, 0, 30, tzinfo=timezone.utc),
                    proc_root=directory,
                )
            self.assertTrue(report["safe_stop_recommended"])
            self.assertEqual(report["process"]["status"], "PROCESS_DOWN")
            self.assertEqual(report["actions_taken"], [])


if __name__ == "__main__":
    unittest.main()
