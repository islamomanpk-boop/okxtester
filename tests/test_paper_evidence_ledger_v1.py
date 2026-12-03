import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from paper_evidence_ledger_v1 import (
    GENESIS_HASH,
    PaperEvidenceLedger,
    verify_ledger,
)


class PaperEvidenceLedgerTests(unittest.TestCase):
    def test_empty_ledger_is_valid(self):
        with tempfile.TemporaryDirectory() as temp:
            summary = verify_ledger(Path(temp) / "events.jsonl")
        self.assertTrue(summary["valid"])
        self.assertEqual(summary["rows"], 0)
        self.assertEqual(summary["head_hash"], GENESIS_HASH)

    def test_append_and_reopen_preserves_sequence_and_chain(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            first = ledger.append(
                "market_candle",
                {"open": "100.0", "close": "101.0", "confirm": True},
                event_time_utc="2026-12-01T08:00:00Z",
                received_at_utc="2026-12-01T08:00:01Z",
                instrument="BTC-USDT-SWAP",
                event_id="candle-1",
            )
            reopened = PaperEvidenceLedger(path)
            second = reopened.append(
                "signal",
                {"signal_available_at_utc": "2026-12-01T08:15:00Z",
                 "signal_type": "support_rejection"},
                event_time_utc="2026-12-01T08:15:00Z",
                received_at_utc="2026-12-01T08:15:01Z",
                instrument="BTC-USDT-SWAP",
                event_id="signal-1",
            )
            summary = verify_ledger(path)

        self.assertEqual(first["sequence"], 1)
        self.assertEqual(second["sequence"], 2)
        self.assertEqual(second["previous_hash"], first["event_hash"])
        self.assertEqual(summary["rows"], 2)
        self.assertTrue(summary["valid"])
        self.assertEqual(summary["event_types"], {
            "market_candle": 1, "signal": 1
        })

    def test_paper_order_intent_must_be_explicitly_paper(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "events.jsonl")
            with self.assertRaisesRegex(ValueError, "execution_mode=PAPER"):
                ledger.append("order_intent", {"execution_mode": "LIVE"})

    def test_paper_fill_must_disclose_fill_basis(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "events.jsonl")
            with self.assertRaisesRegex(ValueError, "fill_basis"):
                ledger.append("paper_fill", {"execution_mode": "PAPER"})

    def test_paper_fill_cannot_carry_live_exchange_order_id(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "events.jsonl")
            with self.assertRaisesRegex(ValueError, "identifiers are forbidden"):
                ledger.append("paper_fill", {
                    "execution_mode": "PAPER",
                    "fill_basis": "MODELLED",
                    "exchange_order_id": "must-not-appear",
                })

    def test_unknown_live_event_types_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "events.jsonl")
            with self.assertRaisesRegex(ValueError, "Unsupported event_type"):
                ledger.append("live_order", {"symbol": "BTC-USDT-SWAP"})

    def test_idempotent_append_returns_existing_record_for_exact_replay(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            first = ledger.append_idempotent(
                "market_snapshot", {"bucket": 1, "value": "10"},
                event_time_utc="2026-12-01T08:00:00Z",
                received_at_utc="2026-12-01T08:00:01Z",
                instrument="BTC-USDT-SWAP", event_id="batch-event-1",
            )
            replay = ledger.append_idempotent(
                "market_snapshot", {"bucket": 1, "value": "10"},
                event_time_utc="2026-12-01T08:00:00Z",
                received_at_utc="2026-12-01T08:00:01Z",
                instrument="BTC-USDT-SWAP", event_id="batch-event-1",
            )
            self.assertEqual(replay, first)
            self.assertEqual(verify_ledger(path)["rows"], 1)

    def test_idempotent_append_rejects_same_key_with_changed_content(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            ledger.append_idempotent(
                "market_snapshot", {"value": "10"},
                event_time_utc="2026-12-01T08:00:00Z",
                received_at_utc="2026-12-01T08:00:01Z",
                instrument="BTC-USDT-SWAP", event_id="batch-event-2",
            )
            before = path.read_bytes()
            with self.assertRaisesRegex(ValueError, "Idempotency key conflict"):
                ledger.append_idempotent(
                    "market_snapshot", {"value": "11"},
                    event_time_utc="2026-12-01T08:00:00Z",
                    received_at_utc="2026-12-01T08:00:01Z",
                    instrument="BTC-USDT-SWAP", event_id="batch-event-2",
                )
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(verify_ledger(path)["rows"], 1)

    def test_idempotent_append_recognises_record_after_reopen(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            first = PaperEvidenceLedger(path)
            original = first.append_idempotent(
                "market_snapshot", {"value": "12"},
                event_time_utc="2026-12-01T08:00:00Z",
                received_at_utc="2026-12-01T08:00:01Z",
                instrument="ETH-USDT-SWAP", event_id="batch-event-3",
            )
            reopened = PaperEvidenceLedger(path)
            replay = reopened.append_idempotent(
                "market_snapshot", {"value": "12"},
                event_time_utc="2026-12-01T08:00:00Z",
                received_at_utc="2026-12-01T08:00:01Z",
                instrument="ETH-USDT-SWAP", event_id="batch-event-3",
            )
            self.assertEqual(replay, original)
            self.assertEqual(verify_ledger(path)["rows"], 1)

    def test_append_rejects_explicit_empty_event_id_without_mutating_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            with self.assertRaisesRegex(ValueError, "event_id must be a non-empty string"):
                ledger.append("heartbeat", {"status": "ok"}, event_id="")
            self.assertFalse(path.exists())
            self.assertEqual(ledger.sequence, 1)
            self.assertEqual(ledger.previous_hash, GENESIS_HASH)

    def test_duplicate_event_id_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            ledger.append("heartbeat", {"status": "ok"}, event_id="same-id")
            with self.assertRaisesRegex(ValueError, "Duplicate event_id"):
                ledger.append("heartbeat", {"status": "ok"}, event_id="same-id")

    def test_timestamps_must_include_timezone(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "events.jsonl")
            with self.assertRaisesRegex(ValueError, "include a timezone"):
                ledger.append(
                    "heartbeat", {"status": "ok"},
                    event_time_utc="2026-12-01T08:00:00",
                )

    def test_non_finite_json_values_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "events.jsonl")
            with self.assertRaisesRegex(ValueError, "finite JSON"):
                ledger.append("market_snapshot", {"price": float("nan")})

    def test_append_respects_exact_file_byte_limit_without_mutating_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            # Measure the exact deterministic encoded size of the next record
            # by creating the equivalent event in a separate temporary ledger.
            with tempfile.TemporaryDirectory() as other:
                probe_path = Path(other) / "probe.jsonl"
                probe = PaperEvidenceLedger(probe_path)
                probe.append(
                    "heartbeat", {"status": "ok"},
                    event_time_utc="2026-12-01T08:00:00Z",
                    received_at_utc="2026-12-01T08:00:01Z",
                    event_id="fixed-event-id",
                )
                exact_size = probe_path.stat().st_size

            ledger.append(
                "heartbeat", {"status": "ok"},
                event_time_utc="2026-12-01T08:00:00Z",
                received_at_utc="2026-12-01T08:00:01Z",
                event_id="fixed-event-id",
                max_file_bytes=exact_size,
            )
            self.assertEqual(path.stat().st_size, exact_size)
            self.assertTrue(verify_ledger(path)["valid"])

    def test_oversized_append_is_rejected_before_file_mutation(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            with self.assertRaisesRegex(ValueError, "exceed the configured"):
                ledger.append(
                    "heartbeat", {"status": "ok"},
                    event_time_utc="2026-12-01T08:00:00Z",
                    received_at_utc="2026-12-01T08:00:01Z",
                    event_id="fixed-event-id",
                    max_file_bytes=1,
                )
            self.assertFalse(path.exists())
            self.assertEqual(ledger.sequence, 1)
            self.assertEqual(ledger.previous_hash, GENESIS_HASH)

    def test_invalid_file_byte_limit_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = PaperEvidenceLedger(Path(temp) / "events.jsonl")
            for invalid in (-1, True, 1.5):
                with self.subTest(invalid=invalid):
                    with self.assertRaisesRegex(ValueError, "non-negative integer"):
                        ledger.append("heartbeat", {"status": "ok"}, max_file_bytes=invalid)

    def test_short_os_write_is_completed_before_append_returns(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            real_write = __import__("os").write
            calls = {"count": 0}

            def short_once(fd, data):
                calls["count"] += 1
                if calls["count"] == 1:
                    return real_write(fd, data[: max(1, len(data) // 2)])
                return real_write(fd, data)

            with patch("paper_evidence_ledger_v1.os.write", side_effect=short_once):
                ledger.append(
                    "heartbeat", {"status": "short-write-tested"},
                    event_time_utc="2026-12-01T08:00:00Z",
                    received_at_utc="2026-12-01T08:00:01Z",
                    event_id="short-write-1",
                )
            self.assertGreaterEqual(calls["count"], 2)
            self.assertTrue(verify_ledger(path)["valid"])
            self.assertEqual(verify_ledger(path)["rows"], 1)

    def test_failed_write_after_partial_bytes_leaves_detectable_torn_tail(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            real_write = __import__("os").write
            calls = {"count": 0}

            def partial_then_fail(fd, data):
                calls["count"] += 1
                if calls["count"] == 1:
                    return real_write(fd, data[: max(1, len(data) // 2)])
                raise OSError("injected process/write failure")

            with patch("paper_evidence_ledger_v1.os.write", side_effect=partial_then_fail):
                with self.assertRaisesRegex(OSError, "injected process/write failure"):
                    ledger.append(
                        "heartbeat", {"status": "partial-write"},
                        event_time_utc="2026-12-01T08:00:00Z",
                        received_at_utc="2026-12-01T08:00:01Z",
                        event_id="partial-write-1",
                    )
            damaged_bytes = path.read_bytes()
            with self.assertRaisesRegex(ValueError, "incomplete"):
                verify_ledger(path)
            self.assertEqual(path.read_bytes(), damaged_bytes)
            with self.assertRaisesRegex(RuntimeError, "disabled after an append/fsync failure"):
                ledger.append(
                    "heartbeat", {"status": "must-not-append-after-failure"},
                    event_time_utc="2026-12-01T08:00:02Z",
                    received_at_utc="2026-12-01T08:00:03Z",
                    event_id="partial-write-2",
                )
            self.assertEqual(path.read_bytes(), damaged_bytes)


    def test_verifier_rejects_malformed_field_types_even_with_valid_hash(self):
        import hashlib

        invalid_cases = [
            ("sequence", True, "Invalid sequence"),
            ("event_id", 123, "Invalid event_id"),
            ("event_id", [], "Invalid event_id"),
            ("event_id", "", "Invalid event_id"),
            ("event_type", [], "Invalid event_type"),
            ("event_type", 123, "Invalid event_type"),
            ("event_type", "", "Invalid event_type"),
            ("instrument", 123, "Invalid instrument"),
            ("instrument", [], "Invalid instrument"),
            ("instrument", "", "Invalid instrument"),
        ]

        for field, invalid_value, expected_error in invalid_cases:
            with self.subTest(field=field, value=invalid_value):
                with tempfile.TemporaryDirectory() as temp:
                    path = Path(temp) / "events.jsonl"
                    ledger = PaperEvidenceLedger(path)
                    ledger.append(
                        "heartbeat",
                        {"status": "ok"},
                        event_time_utc="2026-12-01T08:00:00Z",
                        received_at_utc="2026-12-01T08:00:01Z",
                        instrument="BTC-USDT-SWAP",
                        event_id="valid-event-1",
                    )
                    record = json.loads(path.read_text(encoding="utf-8"))
                    record[field] = invalid_value
                    unhashed = {
                        key: value for key, value in record.items()
                        if key != "event_hash"
                    }
                    canonical = json.dumps(
                        unhashed,
                        sort_keys=True,
                        separators=(",", ":"),
                        ensure_ascii=False,
                        allow_nan=False,
                    ).encode("utf-8")
                    record["event_hash"] = hashlib.sha256(canonical).hexdigest()
                    path.write_text(
                        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n",
                        encoding="utf-8",
                    )
                    with self.assertRaisesRegex(ValueError, expected_error):
                        verify_ledger(path)

    def test_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            ledger.append("heartbeat", {"status": "ok"})
            record = json.loads(path.read_text(encoding="utf-8"))
            record["payload"]["status"] = "tampered"
            path.write_text(json.dumps(record) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Event hash mismatch"):
                verify_ledger(path)

    def test_incomplete_trailing_record_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            path.write_bytes(b'{"partial":true}')
            with self.assertRaisesRegex(ValueError, "incomplete"):
                verify_ledger(path)


    def test_enospc_write_disables_writer_without_creating_record(self):
        import errno
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            with patch("paper_evidence_ledger_v1.os.write",
                       side_effect=OSError(errno.ENOSPC, "injected disk full")):
                with self.assertRaises(OSError) as caught:
                    ledger.append("heartbeat", {"status": "disk-full"},
                                 event_id="enospc-write")
            self.assertEqual(caught.exception.errno, errno.ENOSPC)
            self.assertEqual(path.read_bytes(), b"")
            with self.assertRaisesRegex(RuntimeError, "disabled after an append/fsync failure"):
                ledger.append("heartbeat", {"status": "must-not-write"},
                             event_id="after-enospc")
            self.assertEqual(path.read_bytes(), b"")

    def test_enospc_fsync_keeps_complete_record_but_disables_writer(self):
        import errno
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            with patch("paper_evidence_ledger_v1.os.fsync",
                       side_effect=OSError(errno.ENOSPC, "injected fsync disk full")):
                with self.assertRaises(OSError) as caught:
                    ledger.append("heartbeat", {"status": "fsync-disk-full"},
                                 event_id="enospc-fsync")
            self.assertEqual(caught.exception.errno, errno.ENOSPC)
            self.assertTrue(verify_ledger(path)["valid"])
            self.assertEqual(verify_ledger(path)["rows"], 1)
            with self.assertRaisesRegex(RuntimeError, "disabled after an append/fsync failure"):
                ledger.append("heartbeat", {"status": "must-not-write"},
                             event_id="after-enospc-fsync")
            self.assertEqual(verify_ledger(path)["rows"], 1)


    def test_close_failure_disables_writer_and_preserves_written_record(self):
        import os

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ledger = PaperEvidenceLedger(path)
            real_close = os.close

            def close_then_fail(fd):
                real_close(fd)
                raise OSError("injected close failure")

            with patch("paper_evidence_ledger_v1.os.close", side_effect=close_then_fail):
                with self.assertRaisesRegex(OSError, "injected close failure"):
                    ledger.append(
                        "heartbeat", {"status": "close-failure"},
                        event_time_utc="2026-12-01T08:00:00Z",
                        received_at_utc="2026-12-01T08:00:01Z",
                        event_id="close-failure-1",
                    )

            self.assertTrue(verify_ledger(path)["valid"])
            self.assertEqual(verify_ledger(path)["rows"], 1)
            with self.assertRaisesRegex(RuntimeError, "disabled after an append/fsync failure"):
                ledger.append(
                    "heartbeat", {"status": "must-not-append-after-close-failure"},
                    event_id="close-failure-2",
                )
            self.assertEqual(verify_ledger(path)["rows"], 1)


if __name__ == "__main__":
    unittest.main()
