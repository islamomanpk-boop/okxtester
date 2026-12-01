import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from paper_evidence_ledger_v1 import PaperEvidenceLedger, verify_ledger
from okx_confirmed_candle_collector_v1 import (
    ASSETS,
    BUSINESS_WS_URL,
    CHANNEL,
    INST_IDS,
    CandleLedgerTracker,
    CaptureSafetyError,
    check_storage_preflight,
    event_identity,
    exclusive_capture_lock,
    parse_candle_message,
    timestamp_ms_to_utc,
    validate_candle_row,
    capture,
)

BASE_TS = "1796112000000"
ROW = [BASE_TS, "100", "102", "99", "101", "12", "12", "1212", "1"]
UNCONFIRMED = [str(int(BASE_TS) + 60_000), "101", "103", "100", "102", "8", "8", "816", "0"]


class CandleParsingTests(unittest.TestCase):
    def test_project_scope_is_exactly_five_swaps(self):
        self.assertEqual(ASSETS, ("BTC", "ETH", "SOL", "DOGE", "AVAX"))
        self.assertEqual(INST_IDS, tuple(f"{asset}-USDT-SWAP" for asset in ASSETS))

    def test_stale_or_future_confirmed_candle_receipt_is_rejected(self):
        from okx_confirmed_candle_collector_v1 import validate_candle_receipt
        with self.assertRaises(CaptureSafetyError):
            validate_candle_receipt(BASE_TS, "2026-12-01T08:04:00Z")
        with self.assertRaises(CaptureSafetyError):
            validate_candle_receipt(BASE_TS, "2026-12-01T07:59:59Z")

    def test_timestamp_requires_minute_boundary(self):
        self.assertEqual(timestamp_ms_to_utc(BASE_TS), "2026-12-01T08:00:00.000Z")
        with self.assertRaises(ValueError):
            timestamp_ms_to_utc(str(int(BASE_TS) + 1))

    def test_confirmed_row_requires_nine_fields_and_finite_numbers(self):
        self.assertEqual(validate_candle_row(ROW), ROW)
        with self.assertRaises(ValueError):
            validate_candle_row(ROW[:8])
        invalid = ROW.copy()
        invalid[2] = "NaN"
        with self.assertRaises(ValueError):
            validate_candle_row(invalid)

    def test_unconfirmed_current_bar_is_not_eligible_for_recording(self):
        message = {
            "arg": {"channel": CHANNEL, "instId": INST_IDS[0]},
            "data": [ROW, UNCONFIRMED],
        }
        parsed = parse_candle_message(message)
        self.assertEqual(len(parsed), 2)
        self.assertEqual(parsed[0][1][8], "1")
        self.assertEqual(parsed[1][1][8], "0")
        with self.assertRaises(ValueError):
            validate_candle_row(parsed[1][1])

    def test_other_channels_and_unapproved_instruments_are_ignored(self):
        self.assertEqual(parse_candle_message({
            "arg": {"channel": "trades", "instId": INST_IDS[0]},
            "data": [ROW],
        }), [])
        self.assertEqual(parse_candle_message({
            "arg": {"channel": CHANNEL, "instId": "XRP-USDT-SWAP"},
            "data": [ROW],
        }), [])

    def test_malformed_target_message_fails_closed(self):
        with self.assertRaises(ValueError):
            parse_candle_message({
                "arg": {"channel": CHANNEL, "instId": INST_IDS[0]},
                "data": "not-a-list",
            })

    def test_event_identity_is_deterministic_and_instrument_specific(self):
        self.assertEqual(event_identity(INST_IDS[0], BASE_TS),
                         event_identity(INST_IDS[0], BASE_TS))
        self.assertNotEqual(event_identity(INST_IDS[0], BASE_TS),
                            event_identity(INST_IDS[1], BASE_TS))


class CandleLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "confirmed_candles.jsonl"
        self.ledger = PaperEvidenceLedger(self.path)
        self.tracker = CandleLedgerTracker(self.ledger)

    def tearDown(self):
        self.temp.cleanup()

    def test_first_confirmed_candle_is_recorded_and_hash_chain_verifies(self):
        result = self.tracker.add(
            INST_IDS[0], ROW, json.dumps({"arg": {"channel": CHANNEL}}),
            "2026-12-01T08:01:02Z",
        )
        self.assertEqual(result, "recorded")
        audit = verify_ledger(self.path)
        self.assertTrue(audit["valid"])
        self.assertEqual(audit["rows"], 1)
        record = json.loads(self.path.read_text().strip())
        self.assertEqual(record["event_type"], "market_candle")
        self.assertTrue(record["payload"]["confirmed"])
        self.assertEqual(record["instrument"], INST_IDS[0])

    def test_exact_replay_is_ignored_without_duplicate_ledger_row(self):
        raw = '{"channel":"candle1m"}'
        self.assertEqual(self.tracker.add(
            INST_IDS[0], ROW, raw, "2026-12-01T08:01:02Z"
        ), "recorded")
        self.assertEqual(self.tracker.add(
            INST_IDS[0], ROW, raw, "2026-12-01T08:01:03Z"
        ), "duplicate")
        self.assertEqual(verify_ledger(self.path)["rows"], 1)

    def test_same_identity_with_changed_ohlc_is_a_hard_conflict(self):
        self.tracker.add(INST_IDS[0], ROW, "raw", "2026-12-01T08:01:02Z")
        changed = ROW.copy()
        changed[4] = "100.9"
        with self.assertRaises(CaptureSafetyError):
            self.tracker.add(INST_IDS[0], changed, "raw2", "2026-12-01T08:01:03Z")

    def test_new_older_candle_is_rejected(self):
        self.tracker.add(INST_IDS[0], ROW, "raw", "2026-12-01T08:01:02Z")
        older = ROW.copy()
        older[0] = str(int(BASE_TS) - 60_000)
        with self.assertRaises(CaptureSafetyError):
            self.tracker.add(INST_IDS[0], older, "raw-old", "2026-12-01T08:01:03Z")

    def test_restart_rebuilds_seen_candle_identities(self):
        self.tracker.add(INST_IDS[0], ROW, "raw", "2026-12-01T08:01:02Z")
        resumed = CandleLedgerTracker(PaperEvidenceLedger(self.path))
        self.assertEqual(resumed.add(
            INST_IDS[0], ROW, "replayed-raw", "2026-12-01T08:02:00Z"
        ), "duplicate")


class CaptureIntegrationTests(unittest.TestCase):
    def test_mocked_websocket_capture_records_only_confirmed_candles(self):
        class FakeTimeout(Exception):
            pass

        class FakeSocket:
            def __init__(self):
                minute_open = (int(datetime.now(timezone.utc).timestamp()) // 60 - 1) * 60_000
                confirmed = [str(minute_open), "100", "102", "99", "101", "12", "12", "1212", "1"]
                unfinished = [str(minute_open + 60_000), "101", "103", "100", "102", "8", "8", "816", "0"]
                self.messages = [
                    json.dumps({"event": "subscribe", "arg": {"channel": CHANNEL, "instId": inst}})
                    for inst in INST_IDS
                ]
                self.messages.append(json.dumps({
                    "arg": {"channel": CHANNEL, "instId": INST_IDS[0]},
                    "data": [confirmed, unfinished],
                }))
                self.sent = []
                self.pending_pong = False
                self.closed = False

            def settimeout(self, _timeout):
                pass

            def send(self, value):
                self.sent.append(value)
                if value == "ping":
                    self.pending_pong = True

            def recv(self):
                if self.messages:
                    return self.messages.pop(0)
                if self.pending_pong:
                    self.pending_pong = False
                    return "pong"
                raise FakeTimeout()

            def close(self):
                self.closed = True

        class FakeWebSocketModule:
            WebSocketTimeoutException = FakeTimeout

            def __init__(self):
                self.socket = FakeSocket()
                self.endpoint = None

            def create_connection(self, endpoint, timeout):
                self.endpoint = endpoint
                return self.socket

        class AdvancingClock:
            def __init__(self):
                self.value = 0

            def __call__(self):
                self.value += 1
                return float(self.value)

        with tempfile.TemporaryDirectory() as temp:
            fake = FakeWebSocketModule()
            with mock.patch("okx_confirmed_candle_collector_v1.time.monotonic",
                            side_effect=AdvancingClock()):
                summary = capture(
                    30, Path(temp), max_bytes=1_048_576,
                    min_free_bytes=0, websocket_module=fake,
                )
            self.assertEqual(fake.endpoint, BUSINESS_WS_URL)
            self.assertTrue(fake.socket.closed)
            self.assertEqual(summary["status"], "CAPTURE_COMPLETED")
            self.assertEqual(summary["counts"]["confirmed_candles_recorded"], 1)
            self.assertEqual(summary["counts"]["unconfirmed_candles_ignored"], 1)
            self.assertTrue(summary["ledger_integrity"]["valid"])
            self.assertEqual(summary["ledger_integrity"]["event_types"]["market_candle"], 1)
            subscribe = json.loads(fake.socket.sent[0])
            self.assertEqual(subscribe["op"], "subscribe")
            self.assertEqual({arg["channel"] for arg in subscribe["args"]}, {CHANNEL})
            self.assertEqual({arg["instId"] for arg in subscribe["args"]}, set(INST_IDS))


class SafetyBoundaryTests(unittest.TestCase):
    def test_storage_ceiling_is_bounded(self):
        with tempfile.TemporaryDirectory() as temp:
            with mock.patch("okx_confirmed_candle_collector_v1.shutil.disk_usage") as usage:
                usage.return_value = mock.Mock(free=10_000_000)
                check_storage_preflight(Path(temp), 1_048_576, 1)
                with self.assertRaises(ValueError):
                    check_storage_preflight(Path(temp), 128 * 1024 * 1024, 1)

    def test_low_free_disk_stops_before_capture(self):
        with tempfile.TemporaryDirectory() as temp:
            with mock.patch("okx_confirmed_candle_collector_v1.shutil.disk_usage") as usage:
                usage.return_value = mock.Mock(free=10)
                with self.assertRaises(CaptureSafetyError):
                    check_storage_preflight(Path(temp), 1_048_576, 100)

    def test_second_writer_cannot_acquire_capture_lock(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            with exclusive_capture_lock(output):
                with self.assertRaises(CaptureSafetyError):
                    with exclusive_capture_lock(output):
                        self.fail("second collector unexpectedly acquired the lock")

    def test_corrupted_ledger_is_not_accepted_for_resume(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "corrupted.jsonl"
            path.write_text('{"not":"a valid ledger"}\\n')
            with self.assertRaises(ValueError):
                verify_ledger(path)

if __name__ == "__main__":
    unittest.main()
