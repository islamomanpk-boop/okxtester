import hashlib
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from src.okx_confirmed_candle_collector_v1 import (
    BUSINESS_WS_URL, CHANNEL, event_identity, timestamp_ms_to_utc,
)
from src.paper_evidence_ledger_v1 import PaperEvidenceLedger, canonical_bytes, verify_ledger
from src.phase3_range_context_v1 import build_threshold_seed
from scripts.replay_phase3_prospective_candidate_engine_v1 import main


BASE_TS = 1_796_112_000_000
MINUTE_MS = 60_000
FEATURES_DIR = Path("reports/sideways_detector_original_v1")


def received_time(ts):
    return datetime.fromtimestamp(
        (ts + 65_000) / 1000, tz=timezone.utc
    ).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def create_source_candle_ledger(path, count=15):
    ledger = PaperEvidenceLedger(path)
    instrument = "BTC-USDT-SWAP"
    for index in range(count):
        ts = BASE_TS + index * MINUTE_MS
        row = [
            str(ts), "100", "102", "99", "101",
            "1", "1", "101", "1",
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
            "candle_sha256": hashlib.sha256(
                canonical_bytes({"row": row})
            ).hexdigest(),
            "raw_message_sha256": hashlib.sha256(raw.encode()).hexdigest(),
            "raw_message": raw,
        }
        ledger.append(
            "market_candle", payload,
            event_id=event_identity(instrument, str(ts)),
            event_time_utc=timestamp_ms_to_utc(str(ts)),
            received_at_utc=received_time(ts),
            instrument=instrument,
        )
    return verify_ledger(path)


class ProspectiveCandidateReplayRunnerTests(unittest.TestCase):
    def test_partial_replay_resume_and_idempotent_replay(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source_path = root / "confirmed_candles.jsonl"
            candidate_path = root / "candidate_events.jsonl"
            checkpoint_path = root / "candidate_checkpoint.json"
            seed_path = root / "threshold_seed.json"

            source_summary = create_source_candle_ledger(source_path, count=15)
            self.assertTrue(source_summary["valid"])
            seed = build_threshold_seed(FEATURES_DIR, verify_git_blobs=True)
            seed_path.write_text(
                json.dumps(seed, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )

            base_args = [
                "--threshold-seed", str(seed_path),
                "--features-dir", str(FEATURES_DIR),
                "--candle-ledger", str(source_path),
                "--candidate-ledger", str(candidate_path),
                "--checkpoint", str(checkpoint_path),
                "--checkpoint-every", "3",
            ]

            with patch("sys.argv", ["replay_runner", *base_args, "--max-candles", "7"]):
                self.assertEqual(main(), 0)
            checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
            self.assertEqual(
                checkpoint["portfolio"]["engines"]["BTC"]["candle_aggregator"]["last_minute_open_ms"],
                BASE_TS + 6 * MINUTE_MS,
            )

            with patch("sys.argv", ["replay_runner", *base_args]):
                self.assertEqual(main(), 0)
            checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
            self.assertEqual(
                checkpoint["portfolio"]["engines"]["BTC"]["candle_aggregator"]["last_minute_open_ms"],
                BASE_TS + 14 * MINUTE_MS,
            )

            with patch("sys.argv", ["replay_runner", *base_args]):
                self.assertEqual(main(), 0)
            summary = verify_ledger(candidate_path)
            self.assertTrue(summary["valid"])
            self.assertEqual(summary["rows"], 0)
            self.assertTrue(source_summary["valid"])


if __name__ == "__main__":
    unittest.main()
