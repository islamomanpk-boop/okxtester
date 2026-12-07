import json
import multiprocessing
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from paper_account_store import PaperAccountStore
from paper_execution_gateway import PaperExecutionGateway
from okx_paper_market_data_adapter import (
    ConfirmedCandle1mStream,
    ConfirmedHigherTimeframeBuilder,
    parse_mark_price_message,
)


NOW = 1_800_000_000.0


def _process_submit_worker(db_path, barrier, result_queue, order_id, client_id, asset, price):
    store = PaperAccountStore(db_path)
    gateway = PaperExecutionGateway(
        store, clock=lambda: NOW, mark_max_age_seconds=5,
    )
    barrier.wait(timeout=10)
    result = gateway.submit_order(
        order_id, client_id, asset, "BUY", price, price * 0.9, price * 1.2,
        {asset: {"price": price, "timestamp": NOW}},
    )
    result_queue.put(bool(result["approved"]))




class PaperExecutionGatewayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.temp.name) / "paper-test.sqlite")
        self.store = PaperAccountStore(self.db_path)
        self.store.create_account(
            initial_equity=1000,
            taker_fee_rate=0.0005,
            slippage_bps=2,
            risk_fraction=0.005,
            max_gross_leverage=1.0,
        )
        self.gateway = PaperExecutionGateway(
            self.store, clock=lambda: NOW, mark_max_age_seconds=5,
        )

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def marks(**assets):
        return {
            asset: {"price": price, "timestamp": NOW}
            for asset, price in assets.items()
        }

    def submit_long(self):
        return self.gateway.submit_order(
            "order-1", "client-1", "BTC-USDT-SWAP", "BUY",
            100, 90, 120, self.marks(**{"BTC-USDT-SWAP": 100}),
        )

    def test_okx_mark_adapter_output_feeds_gateway_directly(self):
        payload = {
            "arg": {"channel": "mark-price", "instId": "BTC-USDT-SWAP"},
            "data": [{"markPx": "100", "ts": str(int(NOW * 1000))}],
        }
        marks = parse_mark_price_message(payload)
        result = self.gateway.submit_order(
            "adapter-order", "adapter-client", "BTC-USDT-SWAP", "BUY",
            100, 90, 120, marks,
        )
        self.assertTrue(result["approved"])
        self.assertEqual(result["order"]["status"], "NEW")
        self.assertEqual(marks["BTC-USDT-SWAP"]["timestamp"], NOW)

    def test_stale_okx_mark_adapter_output_blocks_gateway_order(self):
        payload = {
            "arg": {"channel": "mark-price", "instId": "BTC-USDT-SWAP"},
            "data": [{"markPx": "100", "ts": str(int((NOW - 10) * 1000))}],
        }
        marks = parse_mark_price_message(payload)
        with self.assertRaisesRegex(ValueError, "Stale mark price"):
            self.gateway.submit_order(
                "stale-adapter-order", "stale-adapter-client",
                "BTC-USDT-SWAP", "BUY", 100, 90, 120, marks,
            )
        self.assertIsNone(self.store.get_order("stale-adapter-order"))
    def test_confirmed_market_data_pipeline_reaches_gateway_without_auto_fill(self):
        start_ms = int(NOW * 1000)
        candle_rows = [
            [
                str(start_ms + minute * 60_000),
                "100", "102", "99", "101", "2.5", "250", "252.5", "1",
            ]
            for minute in range(15)
        ]
        candle_message = {
            "arg": {"channel": "candle1m", "instId": "BTC-USDT-SWAP"},
            "data": candle_rows,
        }
        stream = ConfirmedCandle1mStream()
        builder = ConfirmedHigherTimeframeBuilder(["15m"])
        confirmed = stream.ingest(candle_message)
        higher_timeframes = builder.ingest(confirmed)
        self.assertEqual(len(confirmed), 15)
        self.assertEqual(len(higher_timeframes), 1)
        self.assertEqual(higher_timeframes[0]["available_at"], start_ms + 900_000)

        mark_message = {
            "arg": {"channel": "mark-price", "instId": "BTC-USDT-SWAP"},
            "data": [{"markPx": "100", "ts": str(start_ms)}],
        }
        marks = parse_mark_price_message(mark_message)
        result = self.gateway.submit_order(
            "pipeline-order", "pipeline-client", "BTC-USDT-SWAP", "BUY",
            100, 90, 120, marks,
        )
        self.assertTrue(result["approved"])
        self.assertEqual(result["order"]["status"], "NEW")
        self.assertEqual(self.store.list_positions(), [])
        self.assertEqual(self.store.list_orders(status="FILLED"), [])
    def test_submit_creates_risk_approved_new_order(self):
        result = self.submit_long()
        self.assertTrue(result["approved"])
        self.assertGreater(result["quantity"], 0)
        self.assertEqual(result["order"]["status"], "NEW")
        self.assertEqual(self.store.list_positions(), [])

    def test_repeated_submission_returns_original_order(self):
        first = self.submit_long()
        retry = self.submit_long()
        self.assertTrue(first["approved"])
        self.assertTrue(retry["approved"])
        self.assertTrue(retry["replayed"])
        self.assertEqual(retry["order"]["order_id"], "order-1")
        self.assertEqual(len(self.store.list_orders()), 1)

    def test_reused_client_order_id_with_changed_request_is_rejected(self):
        self.submit_long()
        with self.assertRaisesRegex(ValueError, "different order"):
            self.gateway.submit_order(
                "different-order", "client-1", "BTC-USDT-SWAP", "BUY",
                101, 90, 120, self.marks(**{"BTC-USDT-SWAP": 100}),
            )
        self.assertEqual(len(self.store.list_orders()), 1)

    def test_order_persists_stop_target_and_risk_gate(self):
        result = self.submit_long()
        details = json.loads(result["order"]["details_json"])
        self.assertEqual(details["stop_price"], 90)
        self.assertEqual(details["target_price"], 120)
        self.assertTrue(details["risk_gate"]["approved"])

    def test_second_pending_order_is_blocked(self):
        self.submit_long()
        result = self.gateway.submit_order(
            "order-2", "client-2", "ETH-USDT-SWAP", "BUY",
            10, 9, 12, self.marks(**{"ETH-USDT-SWAP": 10}),
        )
        self.assertFalse(result["approved"])
        self.assertIn("another_new_order_is_pending", result["reasons"])
        self.assertIsNone(self.store.get_order("order-2"))

    def test_rejected_risk_decision_creates_no_order(self):
        self.store.create_order(
            "existing-order", "existing-client", "BTC-USDT-SWAP",
            "BUY", "MARKET", 0.001,
        )
        self.store.record_entry_fill(
            "existing-order", "existing-fill", 100, 0.001,
            stop_price=90, target_price=120,
        )
        result = self.gateway.submit_order(
            "order-1", "client-1", "BTC-USDT-SWAP", "BUY",
            100, 90, 120, self.marks(**{"BTC-USDT-SWAP": 100}),
        )
        self.assertFalse(result["approved"])
        self.assertIn(
            "asset_already_has_open_position", result["reasons"]
        )
        self.assertIsNone(self.store.get_order("order-1"))

    def test_explicit_fill_persists_position_stop_and_target(self):
        submitted = self.submit_long()
        result = self.gateway.record_fill(
            "order-1", "fill-1", 100, submitted["quantity"],
            self.marks(**{"BTC-USDT-SWAP": 100}),
        )
        self.assertTrue(result["applied"])
        position = self.store.get_position("BTC-USDT-SWAP")
        self.assertEqual(position["stop_price"], 90)
        self.assertEqual(position["target_price"], 120)

    def test_entry_fill_retry_is_idempotent_after_order_filled(self):
        submitted = self.submit_long()
        args = (
            "order-1", "fill-retry-1", 100, submitted["quantity"],
        )
        first = self.gateway.record_fill(
            *args, self.marks(**{"BTC-USDT-SWAP": 100}),
        )
        balance_after_first = self.store.get_account()["cash_balance"]
        second = self.gateway.record_fill(
            *args, {},
        )
        self.assertTrue(first["applied"])
        self.assertFalse(second["applied"])
        self.assertEqual(
            first["position"]["position_id"],
            second["position"]["position_id"],
        )
        self.assertEqual(
            self.store.get_account()["cash_balance"], balance_after_first,
        )
        self.assertEqual(len(self.store.list_positions()), 1)
        with self.assertRaisesRegex(ValueError, "different content"):
            self.gateway.record_fill(
                "order-1", "fill-retry-1", 101, submitted["quantity"], {},
            )
        self.assertEqual(
            self.store.get_account()["cash_balance"], balance_after_first,
        )
    def test_better_fill_price_allows_original_smaller_order_quantity(self):
        submitted = self.submit_long()
        result = self.gateway.record_fill(
            "order-1", "fill-better-price", 95, submitted["quantity"],
            self.marks(**{"BTC-USDT-SWAP": 100}),
        )
        self.assertTrue(result["applied"])
        position = self.store.get_position("BTC-USDT-SWAP")
        self.assertAlmostEqual(position["quantity"], submitted["quantity"])

    def test_fill_rechecks_actual_fill_price(self):
        submitted = self.submit_long()
        with self.assertRaisesRegex(ValueError, "risk-approved quantity"):
            self.gateway.record_fill(
                "order-1", "fill-2", 110, submitted["quantity"],
                self.marks(**{"BTC-USDT-SWAP": 100}),
            )
        self.assertEqual(self.store.get_order("order-1")["status"], "NEW")
        self.assertIsNone(self.store.get_position("BTC-USDT-SWAP"))

    def test_wrong_fill_quantity_is_rejected_without_mutation(self):
        submitted = self.submit_long()
        with self.assertRaisesRegex(ValueError, "risk-approved quantity"):
            self.gateway.record_fill(
                "order-1", "fill-3", 100,
                submitted["quantity"] * 1.01,
                self.marks(**{"BTC-USDT-SWAP": 100}),
            )
        self.assertEqual(self.store.get_order("order-1")["status"], "NEW")
        self.assertIsNone(self.store.get_position("BTC-USDT-SWAP"))

    def test_partial_fill_is_rejected_without_mutation(self):
        submitted = self.submit_long()
        with self.assertRaisesRegex(ValueError, "Only full order fills"):
            self.gateway.record_fill(
                "order-1", "partial-fill", 100,
                submitted["quantity"] * 0.99,
                self.marks(**{"BTC-USDT-SWAP": 100}),
            )
        self.assertEqual(self.store.get_order("order-1")["status"], "NEW")
        self.assertIsNone(self.store.get_position("BTC-USDT-SWAP"))
        self.assertEqual(self.store.list_fills(), [])

    def test_short_order_persists_short_bracket(self):
        result = self.gateway.submit_order(
            "short-1", "short-client-1", "ETH-USDT-SWAP", "SELL",
            100, 110, 80, self.marks(**{"ETH-USDT-SWAP": 100}),
        )
        self.assertTrue(result["approved"])
        fill = self.gateway.record_fill(
            "short-1", "short-fill-1", 100, result["quantity"],
            self.marks(**{"ETH-USDT-SWAP": 100}),
        )
        self.assertTrue(fill["applied"])
        position = self.store.get_position("ETH-USDT-SWAP")
        self.assertEqual(position["side"], "SHORT")
        self.assertEqual(position["stop_price"], 110)
        self.assertEqual(position["target_price"], 80)

    def test_gateway_refuses_to_fill_unmanaged_order(self):
        self.store.create_order(
            "manual-1", "manual-client-1", "BTC-USDT-SWAP",
            "BUY", "MARKET", 0.01,
        )
        with self.assertRaisesRegex(ValueError, "not created by this gateway"):
            self.gateway.record_fill(
                "manual-1", "manual-fill-1", 100, 0.01, {},
            )

    def test_gateway_cancels_only_its_own_pending_orders(self):
        self.submit_long()
        self.assertTrue(self.gateway.cancel_order("order-1"))
        self.assertFalse(self.gateway.cancel_order("order-1"))
        self.assertEqual(self.store.get_order("order-1")["status"], "CANCELLED")

    def test_gateway_refuses_to_cancel_unmanaged_order(self):
        self.store.create_order(
            "manual-cancel-1", "manual-cancel-client-1",
            "BTC-USDT-SWAP", "BUY", "MARKET", 0.01,
        )
        with self.assertRaisesRegex(ValueError, "not created by this gateway"):
            self.gateway.cancel_order("manual-cancel-1")
        self.assertEqual(
            self.store.get_order("manual-cancel-1")["status"], "NEW"
        )

    def test_recovery_snapshot_reports_pending_order_without_mutating_it(self):
        self.submit_long()
        snapshot = self.gateway.recovery_snapshot()
        self.assertTrue(snapshot["manual_reconciliation_required"])
        self.assertEqual(snapshot["pending_order_count"], 1)
        self.assertTrue(snapshot["pending_orders"][0]["gateway_owned"])
        self.assertFalse(snapshot["automatic_cancellation_performed"])
        self.assertEqual(self.store.get_order("order-1")["status"], "NEW")

    def test_explicit_exit_records_trade_and_requires_funding_input(self):
        submitted = self.submit_long()
        self.gateway.record_fill(
            "order-1", "entry-for-exit", 100, submitted["quantity"],
            self.marks(**{"BTC-USDT-SWAP": 100}),
        )
        position = self.store.get_position("BTC-USDT-SWAP")
        result = self.gateway.record_exit_fill(
            position["position_id"], "exit-through-gateway",
            105, position["quantity"], "manual_close", 0.25,
            self.marks(**{"BTC-USDT-SWAP": 105}),
        )
        self.assertTrue(result["applied"])
        self.assertAlmostEqual(result["trade"]["funding_pnl"], 0.25)
        self.assertIsNone(self.store.get_position("BTC-USDT-SWAP"))

    def test_exit_retry_is_idempotent_after_position_closed(self):
        submitted = self.submit_long()
        self.gateway.record_fill(
            "order-1", "entry-for-exit-retry", 100, submitted["quantity"],
            self.marks(**{"BTC-USDT-SWAP": 100}),
        )
        position = self.store.get_position("BTC-USDT-SWAP")
        args = (
            position["position_id"], "exit-retry-through-gateway",
            105, position["quantity"], "manual_close", 0.0,
        )
        first = self.gateway.record_exit_fill(
            *args, self.marks(**{"BTC-USDT-SWAP": 105}),
        )
        second = self.gateway.record_exit_fill(*args, {})
        self.assertTrue(first["applied"])
        self.assertFalse(second["applied"])
        self.assertEqual(len(self.store.list_trades()), 1)

    def test_stale_mark_blocks_exit_without_mutating_position(self):
        submitted = self.submit_long()
        self.gateway.record_fill(
            "order-1", "entry-for-stale-exit", 100, submitted["quantity"],
            self.marks(**{"BTC-USDT-SWAP": 100}),
        )
        position = self.store.get_position("BTC-USDT-SWAP")
        stale = {"BTC-USDT-SWAP": {"price": 105, "timestamp": NOW - 6}}
        with self.assertRaisesRegex(ValueError, "Stale mark price"):
            self.gateway.record_exit_fill(
                position["position_id"], "stale-exit-fill",
                105, position["quantity"], "manual_close", 0.0, stale,
            )
        self.assertIsNotNone(self.store.get_position("BTC-USDT-SWAP"))
        self.assertEqual(self.store.list_trades(), [])

    def test_stale_mark_is_rejected(self):
        stale = {"BTC-USDT-SWAP": {"price": 100, "timestamp": NOW - 6}}
        with self.assertRaisesRegex(ValueError, "Stale mark price"):
            self.gateway.submit_order(
                "stale-1", "stale-client-1", "BTC-USDT-SWAP", "BUY",
                100, 90, 120, stale,
            )
        self.assertIsNone(self.store.get_order("stale-1"))

    def test_missing_timestamp_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Missing timestamped mark"):
            self.gateway.submit_order(
                "missing-1", "missing-client-1", "BTC-USDT-SWAP", "BUY",
                100, 90, 120, {"BTC-USDT-SWAP": 100},
            )
        self.assertIsNone(self.store.get_order("missing-1"))

    def test_future_dated_mark_is_rejected(self):
        future = {"BTC-USDT-SWAP": {"price": 100, "timestamp": NOW + 2}}
        with self.assertRaisesRegex(ValueError, "Future-dated mark"):
            self.gateway.submit_order(
                "future-1", "future-client-1", "BTC-USDT-SWAP", "BUY",
                100, 90, 120, future,
            )
        self.assertIsNone(self.store.get_order("future-1"))

    def test_separate_processes_serialize_concurrent_submissions(self):
        context = multiprocessing.get_context("spawn")
        barrier = context.Barrier(2)
        result_queue = context.Queue()
        processes = [
            context.Process(
                target=_process_submit_worker,
                args=(
                    self.db_path, barrier, result_queue,
                    "process-order-1", "process-client-1",
                    "BTC-USDT-SWAP", 100,
                ),
            ),
            context.Process(
                target=_process_submit_worker,
                args=(
                    self.db_path, barrier, result_queue,
                    "process-order-2", "process-client-2",
                    "ETH-USDT-SWAP", 10,
                ),
            ),
        ]
        try:
            for process in processes:
                process.start()
            for process in processes:
                process.join(timeout=15)
            self.assertTrue(
                all(not process.is_alive() for process in processes),
                "Gateway subprocess did not finish",
            )
            self.assertEqual(
                [process.exitcode for process in processes], [0, 0]
            )
            approvals = [result_queue.get(timeout=3) for _ in processes]
            self.assertEqual(sum(approvals), 1)
            self.assertEqual(len(self.store.list_orders(status="NEW")), 1)
        finally:
            for process in processes:
                if process.is_alive():
                    process.terminate()
                    process.join(timeout=3)
            result_queue.close()
            result_queue.join_thread()

    def test_separate_gateway_instances_serialize_concurrent_submissions(self):
        second_store = PaperAccountStore(self.db_path)
        second_gateway = PaperExecutionGateway(
            second_store, clock=lambda: NOW, mark_max_age_seconds=5,
        )
        barrier = threading.Barrier(2)

        def submit(gateway, order_id, client_id, asset, price):
            barrier.wait()
            return gateway.submit_order(
                order_id, client_id, asset, "BUY",
                price, price * 0.9, price * 1.2,
                self.marks(**{asset: price}),
            )

        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(
                submit, self.gateway, "concurrent-1", "concurrent-client-1",
                "BTC-USDT-SWAP", 100,
            )
            second = pool.submit(
                submit, second_gateway, "concurrent-2", "concurrent-client-2",
                "ETH-USDT-SWAP", 10,
            )
            results = [first.result(timeout=10), second.result(timeout=10)]

        self.assertEqual(sum(result["approved"] for result in results), 1)
        self.assertEqual(len(self.store.list_orders(status="NEW")), 1)


    def test_restart_recovery_preserves_pending_order_and_fails_closed(self):
        self.submit_long()
        before = self.store.get_order("order-1")
        restarted_store = PaperAccountStore(self.db_path)
        restarted_gateway = PaperExecutionGateway(
            restarted_store, clock=lambda: NOW, mark_max_age_seconds=5,
        )

        snapshot = restarted_gateway.recovery_snapshot()
        after = restarted_store.get_order("order-1")

        self.assertEqual(snapshot["pending_order_count"], 1)
        self.assertTrue(snapshot["manual_reconciliation_required"])
        self.assertFalse(snapshot["automatic_cancellation_performed"])
        self.assertEqual(after["status"], "NEW")
        self.assertEqual(after["order_id"], before["order_id"])
        self.assertEqual(restarted_store.list_positions(), [])

        blocked = restarted_gateway.submit_order(
            "after-restart-order", "after-restart-client",
            "ETH-USDT-SWAP", "BUY", 10, 9, 12,
            {"ETH-USDT-SWAP": {"price": 10, "timestamp": NOW}},
        )
        self.assertFalse(blocked["approved"])
        self.assertIn("another_new_order_is_pending", blocked["reasons"])
        self.assertIsNone(restarted_store.get_order("after-restart-order"))
        self.assertEqual(restarted_store.get_order("order-1")["status"], "NEW")


if __name__ == "__main__":
    unittest.main()
