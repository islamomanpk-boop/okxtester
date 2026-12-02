import unittest
from unittest.mock import patch

from src.incremental_phase_context_v1 import IncrementalPhaseContext
from src.phase3_range_context_v1 import ASSETS
from src.phase3_unified_shared_stream_portfolio_adapter_v1 import (
    Phase3UnifiedSharedStreamPortfolioAdapter,
)
from src.unified_five_phase_observation_supervisor_v1 import (
    UnifiedFivePhaseObservationSupervisor,
)
from test_phase3_unified_shared_stream_portfolio_adapter_v1 import (
    BASE_TS, MINUTE_MS, make_engine, make_record,
)


class UnifiedFivePhaseObservationSupervisorTests(unittest.TestCase):
    def make_supervisor(self):
        portfolio = Phase3UnifiedSharedStreamPortfolioAdapter({
            asset: make_engine(asset) for asset in ASSETS
        })
        contexts = {
            asset: IncrementalPhaseContext(asset) for asset in ASSETS
        }
        return UnifiedFivePhaseObservationSupervisor(portfolio, contexts)

    def process_minute_for_all(self, supervisor, minute_index, sequence):
        output = []
        last = None
        for asset in ASSETS:
            last = make_record(BASE_TS + minute_index * MINUTE_MS, asset)
            last["sequence"] = sequence
            sequence += 1
            output.extend(supervisor.process_record(last))
        return output, sequence, last

    def test_five_asset_dispatch_and_mid_bucket_restore_parity(self):
        uninterrupted = self.make_supervisor()
        interrupted = self.make_supervisor()
        sequence = 1
        cursor_record = None
        for minute in range(62):
            start_sequence = sequence
            expected, sequence, cursor_record = self.process_minute_for_all(
                uninterrupted, minute, start_sequence
            )
            actual, _, _ = self.process_minute_for_all(
                interrupted, minute, start_sequence
            )
            self.assertEqual(actual, expected)

        cursor = {
            "sequence": sequence - 1,
            "event_id": cursor_record["event_id"],
            "event_hash": cursor_record["event_hash"],
            "received_at_utc": cursor_record["received_at_utc"],
        }
        checkpoint = interrupted.checkpoint(
            generation=1, ledger_cursor=cursor
        )
        restored = UnifiedFivePhaseObservationSupervisor.restore(checkpoint)

        expected_all = []
        actual_all = []
        for minute in range(62, 240):
            start_sequence = sequence
            expected, sequence, cursor_record = self.process_minute_for_all(
                uninterrupted, minute, start_sequence
            )
            actual, _, _ = self.process_minute_for_all(
                restored, minute, start_sequence
            )
            expected_all.extend(expected)
            actual_all.extend(actual)
        self.assertEqual(actual_all, expected_all)
        self.assertEqual(len(actual_all), 5)
        self.assertEqual(
            {row["asset"] for row in actual_all}, set(ASSETS)
        )
        for event in actual_all:
            self.assertEqual(event["event_kind"], "PHASE_STATE_SNAPSHOT")
            self.assertEqual(
                set(event["payload"]["phase_labels"]),
                {"PHASE1", "PHASE2", "PHASE4", "PHASE5"},
            )
            self.assertFalse(event["payload"]["orders_created"])
            self.assertFalse(event["payload"]["fills_created"])
            self.assertFalse(event["payload"]["pnl_created"])

        final_cursor = {
            "sequence": sequence - 1,
            "event_id": cursor_record["event_id"],
            "event_hash": cursor_record["event_hash"],
            "received_at_utc": cursor_record["received_at_utc"],
        }
        final_checkpoint = restored.checkpoint(
            generation=2,
            ledger_cursor=final_cursor,
            previous_checkpoint=checkpoint,
        )
        recovered = UnifiedFivePhaseObservationSupervisor.restore(final_checkpoint)
        self.assertEqual(
            recovered.phase3_portfolio.checkpoint(),
            restored.phase3_portfolio.checkpoint(),
        )
        for asset in ASSETS:
            self.assertEqual(
                recovered.phase_contexts[asset].checkpoint(),
                restored.phase_contexts[asset].checkpoint(),
            )

    def test_failed_downstream_envelope_rolls_back_both_routes(self):
        supervisor = self.make_supervisor()
        for minute in range(239):
            record = make_record(BASE_TS + minute * MINUTE_MS, "BTC")
            record["sequence"] = minute + 1
            supervisor.process_record(record)
        adapter = supervisor.phase3_portfolio.adapters["BTC"]
        before_minute = adapter.aggregator.last_minute_open_ms
        before_context = supervisor.phase_contexts["BTC"].checkpoint()
        final_record = make_record(BASE_TS + 239 * MINUTE_MS, "BTC")
        final_record["sequence"] = 240
        with patch(
            "src.unified_five_phase_observation_supervisor_v1.adapt_five_phase_events",
            side_effect=RuntimeError("synthetic downstream failure"),
        ):
            with self.assertRaises(RuntimeError):
                supervisor.process_record(final_record)
        restored_adapter = supervisor.phase3_portfolio.adapters["BTC"]
        self.assertEqual(restored_adapter.aggregator.last_minute_open_ms, before_minute)
        self.assertEqual(
            supervisor.phase_contexts["BTC"].checkpoint(), before_context
        )

    def test_rejects_non_market_event_and_unknown_asset_without_state_change(self):
        supervisor = self.make_supervisor()
        with self.assertRaises(ValueError):
            supervisor.process_record({"event_type": "connection"})
        with self.assertRaises(Exception):
            supervisor.process_record(
                make_record(BASE_TS, "XRP")
            )


if __name__ == "__main__":
    unittest.main()
