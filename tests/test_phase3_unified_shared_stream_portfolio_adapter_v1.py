import hashlib
import json
import unittest
from datetime import datetime, timezone

from src.expanding_prior_threshold_v1 import ExpandingPriorThresholdState
from src.okx_confirmed_candle_collector_v1 import (
    BUSINESS_WS_URL, CHANNEL, event_identity, timestamp_ms_to_utc,
)
from src.paper_evidence_ledger_v1 import canonical_bytes
from src.phase3_prospective_candidate_engine_v1 import Phase3ProspectiveCandidateEngine
from src.phase3_range_context_v1 import ASSETS, G0_05_SOURCE_MANIFEST_ID
from src.phase3_unified_shared_stream_portfolio_adapter_v1 import (
    Phase3UnifiedSharedStreamPortfolioAdapter,
)

BASE_TS = 1_767_225_600_000
MINUTE_MS = 60_000
SOURCE_PATHS = ["synthetic-phase3-feature-source.csv"]


def make_engine(asset):
    return Phase3ProspectiveCandidateEngine(
        asset, ExpandingPriorThresholdState(asset),
        G0_05_SOURCE_MANIFEST_ID, SOURCE_PATHS,
    )


def make_record(ts, asset):
    instrument = f"{asset}-USDT-SWAP"
    index = (ts - BASE_TS) // MINUTE_MS
    open_price = 100.0 + index / 100_000
    row = [
        str(ts), str(open_price), str(open_price + 0.25),
        str(open_price - 0.20), str(open_price + 0.05),
        "1.25", "2.5", "125.0", "1",
    ]
    raw = json.dumps({
        "arg": {"channel": CHANNEL, "instId": instrument},
        "data": [row],
    }, separators=(",", ":"))
    event_id = event_identity(instrument, str(ts))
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
    return {
        "sequence": index + 1,
        "event_type": "market_candle",
        "event_id": event_id,
        "instrument": instrument,
        "event_time_utc": timestamp_ms_to_utc(ts),
        "received_at_utc": datetime.fromtimestamp(
            (ts + 61_000) / 1000, tz=timezone.utc
        ).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "payload": payload,
        "event_hash": hashlib.sha256(canonical_bytes({
            "event_id": event_id, "payload": payload,
        })).hexdigest(),
    }


class Phase3SharedStreamPortfolioAdapterTests(unittest.TestCase):
    def make_portfolio(self):
        return Phase3UnifiedSharedStreamPortfolioAdapter({
            asset: make_engine(asset) for asset in ASSETS
        })

    def test_five_asset_dispatch_and_mid_bucket_checkpoint_restore(self):
        uninterrupted = self.make_portfolio()
        interrupted = self.make_portfolio()

        for asset in ASSETS:
            record = make_record(BASE_TS, asset)
            self.assertEqual(uninterrupted.process_record(record), [])
            self.assertEqual(interrupted.process_record(record), [])

        checkpoint = interrupted.checkpoint()
        restored = Phase3UnifiedSharedStreamPortfolioAdapter.restore(checkpoint)
        self.assertEqual(restored.checkpoint(), checkpoint)
        for asset in ASSETS:
            adapter = restored.adapters[asset]
            self.assertEqual(adapter.last_ledger_sequence, 1)
            self.assertEqual(adapter.last_ledger_event_id, make_record(BASE_TS, asset)["event_id"])
            self.assertEqual(adapter.last_ledger_event_hash, make_record(BASE_TS, asset)["event_hash"])

        for asset in ASSETS:
            record = make_record(BASE_TS + MINUTE_MS, asset)
            expected = uninterrupted.process_record(record)
            actual = restored.process_record(record)
            self.assertEqual(actual, expected)
            self.assertEqual(
                restored.adapters[asset].aggregator.last_minute_open_ms,
                BASE_TS + MINUTE_MS,
            )

        self.assertEqual(restored.checkpoint(), uninterrupted.checkpoint())
        self.assertEqual(restored.pending_candidate_count, 0)

    def test_invalid_ledger_sequence_does_not_advance_aggregator(self):
        portfolio = self.make_portfolio()
        first = make_record(BASE_TS, "BTC")
        first["sequence"] = 10
        portfolio.process_record(first)
        invalid = make_record(BASE_TS + MINUTE_MS, "BTC")
        invalid["sequence"] = 10
        with self.assertRaises(Exception):
            portfolio.process_record(invalid)
        adapter = portfolio.adapters["BTC"]
        self.assertEqual(adapter.aggregator.last_minute_open_ms, BASE_TS)
        self.assertEqual(adapter.last_ledger_sequence, 10)

    def test_checkpoint_tampering_and_unknown_instrument_fail_closed(self):
        portfolio = self.make_portfolio()
        checkpoint = portfolio.checkpoint()
        checkpoint["source_manifest_id"] = "0" * 64
        with self.assertRaises(ValueError):
            Phase3UnifiedSharedStreamPortfolioAdapter.restore(checkpoint)

        with self.assertRaises(Exception):
            portfolio.process_record(make_record(BASE_TS, "XRP"))


if __name__ == "__main__":
    unittest.main()
