"""Offline end-to-end gateway/account lifecycle regression.

Uses only synthetic marks and a temporary SQLite database. No network or
exchange client is imported or started.
"""

import tempfile
import unittest
from pathlib import Path

from paper_account_store import PaperAccountStore
from paper_execution_gateway import PaperExecutionGateway


NOW = 1_800_000_000.0
OPENED_AT = "2026-12-07T00:00:00+00:00"
CLOSED_AT = "2026-12-07T00:10:00+00:00"


class GatewayAccountLifecycleIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = str(Path(self.temp.name) / "gateway-lifecycle.sqlite")
        self.store = PaperAccountStore(self.db)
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
        self.asset = "BTC-USDT-SWAP"
        self.marks = {
            self.asset: {"price": 100.0, "timestamp": NOW}
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_gateway_submit_fill_exit_and_restart_reconcile(self):
        submitted = self.gateway.submit_order(
            "lifecycle-order", "lifecycle-client", self.asset, "BUY",
            100.0, 90.0, 120.0, self.marks,
        )
        self.assertTrue(submitted["approved"], submitted["reasons"])
        self.assertEqual(submitted["order"]["status"], "NEW")
        self.assertEqual(self.store.list_positions(), [])

        quantity = submitted["quantity"]
        entry_args = (
            "lifecycle-order", "lifecycle-entry-fill",
            100.0, quantity,
        )
        entry = self.gateway.record_fill(
            *entry_args, self.marks, filled_at=OPENED_AT,
        )
        self.assertTrue(entry["applied"])
        entry_fee = entry["entry_fee"]
        self.assertEqual(self.store.get_order("lifecycle-order")["status"], "FILLED")
        self.assertAlmostEqual(
            self.store.get_account()["cash_balance"], 1000.0 - entry_fee,
        )

        # Simulate restart and verify a duplicate fill cannot debit twice.
        self.store = PaperAccountStore(self.db)
        self.gateway = PaperExecutionGateway(
            self.store, clock=lambda: NOW, mark_max_age_seconds=5,
        )
        retry_entry = self.gateway.record_fill(
            *entry_args, {}, filled_at=OPENED_AT,
        )
        self.assertFalse(retry_entry["applied"])
        self.assertEqual(
            retry_entry["position"]["position_id"],
            entry["position"]["position_id"],
        )
        self.assertAlmostEqual(
            self.store.get_account()["cash_balance"], 1000.0 - entry_fee,
        )

        position = self.store.get_position(self.asset)
        self.assertIsNotNone(position)
        exit_price = 105.0
        funding_pnl = 0.25
        exit_marks = {
            self.asset: {"price": exit_price, "timestamp": NOW}
        }
        exit_args = (
            position["position_id"], "lifecycle-exit-fill",
            exit_price, quantity, "integration_test_exit", funding_pnl,
        )
        closed = self.gateway.record_exit_fill(
            *exit_args, exit_marks, closed_at=CLOSED_AT,
        )
        self.assertTrue(closed["applied"])

        gross_pnl = (exit_price - 100.0) * quantity
        exit_fee = exit_price * quantity * 0.0005
        total_fees = entry_fee + exit_fee
        expected_net = gross_pnl - total_fees + funding_pnl
        expected_cash = 1000.0 + expected_net
        trade = closed["trade"]
        self.assertAlmostEqual(trade["gross_pnl"], gross_pnl)
        self.assertAlmostEqual(trade["fees"], total_fees)
        self.assertAlmostEqual(trade["funding_pnl"], funding_pnl)
        self.assertAlmostEqual(trade["net_pnl"], expected_net)
        self.assertAlmostEqual(closed["cash_balance"], expected_cash)
        self.assertEqual(self.store.list_positions(), [])
        self.assertEqual(len(self.store.list_trades()), 1)

        # Retry the same exit after close and after another store reopen.
        self.store = PaperAccountStore(self.db)
        self.gateway = PaperExecutionGateway(
            self.store, clock=lambda: NOW, mark_max_age_seconds=5,
        )
        retry_exit = self.gateway.record_exit_fill(
            *exit_args, {}, closed_at=CLOSED_AT,
        )
        self.assertFalse(retry_exit["applied"])
        self.assertEqual(retry_exit["trade"]["trade_id"], trade["trade_id"])
        account = self.store.get_account()
        self.assertAlmostEqual(account["cash_balance"], expected_cash)
        self.assertEqual(self.store.list_positions(), [])
        self.assertEqual(len(self.store.list_trades()), 1)


if __name__ == "__main__":
    unittest.main()
