import json
import signal
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from okx_public_market_observation_collector import (
    EXPECTED_IDS,
    CaptureStop,
    JsonlWriter,
    build_subscriptions,
    capture_provenance,
    classify_book_sequence,
    clock_health_snapshot,
    decode_object,
    parse_instrument_response,
    record_message,
    sha256_hex,
)


class PublicObservationCollectorTests(unittest.TestCase):
    def test_capture_provenance_hashes_effective_config_and_revision(self):
        with patch.dict("os.environ", {"GITHUB_SHA": "a" * 40}):
            first = capture_provenance(60, 1000000)
            second = capture_provenance(60, 1000000)
            changed = capture_provenance(61, 1000000)
            disk_changed = capture_provenance(60, 1000000, 500, 100)
        self.assertEqual(first["config_sha256"], second["config_sha256"])
        self.assertNotEqual(first["config_sha256"], changed["config_sha256"])
        self.assertNotEqual(first["config_sha256"], disk_changed["config_sha256"])
        self.assertEqual(disk_changed["effective_config"]["min_free_bytes"], 500)
        self.assertEqual(disk_changed["effective_config"]["hard_free_bytes"], 100)
        self.assertEqual(first["software_revision"], "a" * 40)
        self.assertEqual(len(first["software_revision_sha256"]), 64)
        self.assertEqual(first["effective_config"]["expected_instrument_ids"], list(EXPECTED_IDS))

    def test_clock_snapshot_is_explicit_when_sync_tools_unavailable(self):
        with patch("okx_public_market_observation_collector.shutil.which", return_value=None):
            snapshot = clock_health_snapshot()
        self.assertIsNone(snapshot["ntp_synchronized"])
        self.assertIsNone(snapshot["clock_offset_seconds"])
        self.assertIsNone(snapshot["clock_uncertainty_seconds"])
        self.assertEqual(snapshot["clock_status_source"], "unavailable")
        self.assertIsInstance(snapshot["wall_time_ns"], int)
        self.assertIsInstance(snapshot["monotonic_ns"], int)

    def test_builds_five_asset_public_subscription_set(self):
        args = build_subscriptions()
        self.assertEqual(len(args), 21)
        self.assertEqual(
            sum(1 for item in args if item["channel"] == "instruments"), 1
        )
        for channel in ("books", "trades", "mark-price", "funding-rate"):
            self.assertEqual(
                sum(1 for item in args if item["channel"] == channel), 5
            )
        self.assertTrue(all(item.get("instId") in EXPECTED_IDS
                            for item in args if "instId" in item))

    def test_instrument_mapping_requires_all_expected_ids(self):
        payload = {
            "code": "0",
            "data": [{"instId": inst_id, "tickSz": "0.1"}
                     for inst_id in reversed(EXPECTED_IDS)],
        }
        rows = parse_instrument_response(payload)
        self.assertEqual([row["instId"] for row in rows], list(EXPECTED_IDS))

    def test_instrument_mapping_fails_closed_on_missing_id(self):
        payload = {"code": "0", "data": [{"instId": EXPECTED_IDS[0]}]}
        with self.assertRaisesRegex(ValueError, "Missing expected"):
            parse_instrument_response(payload)

    def test_instrument_mapping_rejects_api_error(self):
        with self.assertRaisesRegex(ValueError, "code is not 0"):
            parse_instrument_response({"code": "500", "data": []})

    def test_decode_requires_json_object(self):
        self.assertEqual(decode_object('{"code":"0"}')["code"], "0")
        with self.assertRaises(ValueError):
            decode_object("[1,2]")
        with self.assertRaises(ValueError):
            decode_object("not-json")

    def test_books_message_uses_instrument_id_from_arg(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "books.jsonl"
            writer = JsonlWriter(path, 100000)
            counts = {"books_messages": 0, "book_sequence_anomalies": 0}
            book_state = {}

            payload = {
                "arg": {"channel": "books", "instId": "BTC-USDT-SWAP"},
                "action": "snapshot",
                "data": [{
                    "asks": [["50001", "2", "0", "1"]],
                    "bids": [["50000", "3", "0", "1"]],
                    "ts": "1796530000000",
                    "prevSeqId": -1,
                    "seqId": 10
                }]
            }

            try:
                parsed = record_message(
                    writer, json.dumps(payload), 1, book_state, counts
                )
            finally:
                writer.close()

            self.assertEqual(parsed["arg"]["instId"], "BTC-USDT-SWAP")
            self.assertEqual(counts["books_messages"], 1)
            self.assertEqual(counts["book_sequence_anomalies"], 0)

            records = [
                json.loads(line)
                for line in path.read_text().splitlines()
            ]
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]["record_type"], "market_data")
            self.assertEqual(records[0]["channel"], "books")
            self.assertEqual(records[0]["inst_id"], "BTC-USDT-SWAP")
            self.assertEqual(records[0]["book_sequence_status"], "SNAPSHOT_RESET")

    def test_market_data_count_increments_only_after_successful_write(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "limited_books.jsonl"
            writer = JsonlWriter(path, 1)
            counts = {"books_messages": 0, "book_sequence_anomalies": 0}
            payload = {
                "arg": {"channel": "books", "instId": "BTC-USDT-SWAP"},
                "action": "snapshot",
                "data": [{
                    "asks": [["50001", "2", "0", "1"]],
                    "bids": [["50000", "3", "0", "1"]],
                    "ts": "1796530000000",
                    "prevSeqId": -1,
                    "seqId": 10
                }]
            }
            try:
                with self.assertRaises(CaptureStop):
                    record_message(writer, json.dumps(payload), 1, {}, counts)
            finally:
                writer.close()

            self.assertEqual(counts["books_messages"], 0)
            self.assertEqual(path.read_text(encoding="utf-8"), "")

    def test_book_sequence_snapshot_and_normal_update(self):
        self.assertEqual(
            classify_book_sequence(None, -1, 10, "snapshot"),
            ("SNAPSHOT_RESET", 10),
        )
        self.assertEqual(
            classify_book_sequence(10, 10, 12, "update"),
            ("SEQUENCE_OK", 12),
        )

    def test_book_sequence_gap_is_distinguished(self):
        self.assertEqual(
            classify_book_sequence(10, 9, 12, "update"),
            ("SEQUENCE_GAP", 12),
        )

    def test_documented_sequence_reset_is_distinguished(self):
        self.assertEqual(
            classify_book_sequence(15, 15, 3, "update"),
            ("SEQUENCE_RESET", 3),
        )

    def test_missing_sequence_is_not_assumed_valid(self):
        self.assertEqual(
            classify_book_sequence(None, None, None, "update"),
            ("SEQUENCE_UNAVAILABLE", None),
        )

    def test_unknown_book_action_is_not_assumed_valid(self):
        self.assertEqual(
            classify_book_sequence(10, 10, 11, "unknown"),
            ("UNCLASSIFIED_ACTION", 10),
        )

    def test_jsonl_writer_enforces_hard_byte_limit_and_preserves_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            writer = JsonlWriter(path, 1000)
            writer.write({"record_type": "test", "value": 1})
            writer.close()
            raw = path.read_bytes()
            self.assertEqual(sha256_hex(raw), sha256_hex(path.read_bytes()))
            self.assertEqual(json.loads(raw.decode("utf-8"))["value"], 1)

            limited = Path(temp) / "limited.jsonl"
            writer = JsonlWriter(limited, 1)
            with self.assertRaises(CaptureStop):
                writer.write({"too": "large"})
            writer.close()
            self.assertEqual(limited.read_text(encoding="utf-8"), "")


    def test_writer_disk_guard_stops_before_write_at_hard_limit(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "disk_limited.jsonl"
            writer = JsonlWriter(path, 1000, min_free_bytes=100, hard_free_bytes=20)
            disk = type("Disk", (), {"free": 20, "total": 1000})()
            with patch("okx_public_market_observation_collector.shutil.disk_usage", return_value=disk):
                with self.assertRaisesRegex(CaptureStop, "disk-space safe stop"):
                    writer.write({"record_type": "must_not_write"})
            writer.close()
            self.assertEqual(path.read_text(encoding="utf-8"), "")

    def test_writer_disk_guard_allows_write_above_hard_limit(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "disk_ok.jsonl"
            writer = JsonlWriter(path, 1000, min_free_bytes=100, hard_free_bytes=20)
            disk = type("Disk", (), {"free": 101, "total": 1000})()
            with patch("okx_public_market_observation_collector.shutil.disk_usage", return_value=disk):
                writer.write({"record_type": "allowed"})
            writer.close()
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["record_type"], "allowed")

    def test_capture_requires_both_disk_thresholds(self):
        from okx_public_market_observation_collector import capture
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "supplied together"):
                capture(30, temp, min_free_bytes=100)

    def test_capture_rejects_invalid_byte_and_reconnect_limits(self):
        from okx_public_market_observation_collector import capture
        with tempfile.TemporaryDirectory() as temp:
            for value in (0, -1, True):
                with self.assertRaisesRegex(ValueError, "max_bytes"):
                    capture(30, temp, max_bytes=value)
            for value in (-1, True, 1.5):
                with self.assertRaisesRegex(ValueError, "max_reconnects"):
                    capture(30, temp, max_reconnects=value)

    def test_cli_fails_when_capture_stops_before_requested_duration(self):
        from okx_public_market_observation_collector import main
        stopped = {
            "stop_reason": "raw segment reached configured byte limit",
            "raw_segment_bytes": 0,
            "raw_segment_sha256": "a" * 64,
            "raw_record_count": 0,
            "counts": {"book_sequence_anomalies": 0},
            "errors": [],
        }
        with patch("okx_public_market_observation_collector.capture", return_value=stopped):
            with self.assertRaises(SystemExit) as raised:
                main(["--duration-seconds", "30", "--output-dir", "unused"])
        self.assertEqual(raised.exception.code, 1)


    def test_manifest_write_failure_leaves_incomplete_marker(self):
        from okx_public_market_observation_collector import capture
        from paper_observation_segment_lifecycle import marker_path_for

        with tempfile.TemporaryDirectory() as temp:
            original_open = Path.open

            def fail_manifest_open(path, *args, **kwargs):
                if Path(path).name.startswith("manifest_"):
                    raise OSError("injected manifest write failure")
                return original_open(path, *args, **kwargs)

            with patch("okx_public_market_observation_collector.websocket.create_connection",
                       side_effect=OSError("injected connection failure")), \
                 patch("okx_public_market_observation_collector.time.monotonic", return_value=0), \
                 patch.object(Path, "open", fail_manifest_open):
                with self.assertRaisesRegex(OSError, "injected manifest write failure"):
                    capture(30, temp, max_reconnects=0)

            raw_files = list(Path(temp).glob("market_events_*.jsonl"))
            self.assertEqual(len(raw_files), 1)
            self.assertTrue(marker_path_for(raw_files[0]).exists())


    def test_sigterm_gracefully_finalizes_capture(self):
        from okx_public_market_observation_collector import capture
        from paper_observation_segment_lifecycle import marker_path_for

        class FakeWebSocket:
            def settimeout(self, value):
                pass

            def send(self, value):
                pass

            def close(self):
                pass

        previous_term_handler = signal.getsignal(signal.SIGTERM)
        previous_hup_handler = signal.getsignal(signal.SIGHUP)

        def connect_and_request_shutdown(*args, **kwargs):
            signal.raise_signal(signal.SIGTERM)
            return FakeWebSocket()

        with tempfile.TemporaryDirectory() as temp:
            with patch(
                "okx_public_market_observation_collector.websocket.create_connection",
                side_effect=connect_and_request_shutdown,
            ):
                report = capture(30, temp, max_reconnects=0)

            raw_files = list(Path(temp).glob("market_events_*.jsonl"))
            manifests = list(Path(temp).glob("manifest_*.json"))
            self.assertEqual(len(raw_files), 1)
            self.assertEqual(len(manifests), 1)
            self.assertEqual(report["stop_reason"], "graceful_shutdown_SIGTERM")

            manifest = json.loads(manifests[0].read_text())
            self.assertEqual(manifest["stop_reason"], "graceful_shutdown_SIGTERM")
            self.assertFalse(marker_path_for(raw_files[0]).exists())
            self.assertTrue(list(Path(temp).glob("manifest_chain_*.jsonl")))

        self.assertEqual(signal.getsignal(signal.SIGTERM), previous_term_handler)
        self.assertEqual(signal.getsignal(signal.SIGHUP), previous_hup_handler)

    def test_manifest_chain_failure_keeps_segment_incomplete(self):
        from okx_public_market_observation_collector import capture
        from paper_observation_segment_lifecycle import marker_path_for

        with tempfile.TemporaryDirectory() as temp:
            with patch("okx_public_market_observation_collector.websocket.create_connection",
                       side_effect=OSError("injected connection failure")), \
                 patch("okx_public_market_observation_collector.time.monotonic", return_value=0), \
                 patch("okx_public_market_observation_collector.append_daily_chain_record",
                       side_effect=OSError("injected chain append failure")):
                with self.assertRaisesRegex(OSError, "injected chain append failure"):
                    capture(30, temp, max_reconnects=0)

            raw_files = list(Path(temp).glob("market_events_*.jsonl"))
            manifests = list(Path(temp).glob("manifest_*.json"))
            self.assertEqual(len(raw_files), 1)
            self.assertEqual(len(manifests), 1)
            self.assertTrue(marker_path_for(raw_files[0]).exists())

    def test_interrupted_capture_leaves_incomplete_marker(self):
        from okx_public_market_observation_collector import capture
        from paper_observation_segment_lifecycle import marker_path_for

        with tempfile.TemporaryDirectory() as temp:
            with patch("okx_public_market_observation_collector.websocket.create_connection",
                       side_effect=KeyboardInterrupt("injected interruption")), \
                 patch("okx_public_market_observation_collector.time.monotonic", return_value=0):
                with self.assertRaisesRegex(KeyboardInterrupt, "injected interruption"):
                    capture(30, temp, max_reconnects=0)

            raw_files = list(Path(temp).glob("market_events_*.jsonl"))
            self.assertEqual(len(raw_files), 1)
            self.assertTrue(marker_path_for(raw_files[0]).exists())
            self.assertFalse(list(Path(temp).glob("manifest_*.json")))

if __name__ == "__main__":
    unittest.main()
