"""Offline integration coverage for the complete paper-account lifecycle.

No exchange clients, sockets, credentials, or live-order paths are used.
"""

import sqlite3
import tempfile
import unittest
from pathlib import Path

from paper_account_risk import account_snapshot, evaluate_entry
from paper_account_store import PaperAccountStore


class PaperAccountLifecycleIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "paper-lifecycle.sqlite"
        self.store = PaperAccountStore(self.db)
        self.store.create_account(
            initial_equity=1000,
            taker_fee_rate=0.0005,
            slippage_bps=2,
            risk_fraction=0.005,
            max_gross_leverage=1.0,
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_approved_entry_to_closed_trade_reconciles_after_restart(self):
        asset = "BTC-USDT-SWAP"
        entry_price = 50000.0
        stop_price = 49000.0
        exit_price = 51000.0
        funding_pnl = -0.10

        # Approval is deliberately read-only: it must not create an order.
        decision = evaluate_entry(
            self.store, asset, "BUY", entry_price, stop_price, {}
        )
        self.assertTrue(decision["approved"], decision["reasons"])
        quantity = decision["quantity"]
        self.assertGreater(quantity, 0)
        self.assertEqual(self.store.list_orders(), [])
        self.assertEqual(self.store.list_positions(), [])

        # Persist a synthetic paper order, then record an explicit full fill.
        self.store.create_order(
            "integration-entry-order",
            "integration-entry-client",
            asset,
            "BUY",
            "MARKET",
            quantity,
            {"risk_approval": decision},
        )
        entry = self.store.record_entry_fill(
            "integration-entry-order",
            "integration-entry-fill",
            entry_price,
            quantity,
            filled_at="2026-12-07T00:00:00+00:00",
            stop_price=stop_price,
            target_price=52000.0,
        )
        self.assertTrue(entry["applied"])
        entry_fee = entry["entry_fee"]
        self.assertAlmostEqual(
            self.store.get_account()["cash_balance"],
            1000.0 - entry_fee,
        )
        self.assertEqual(
            self.store.get_order("integration-entry-order")["status"],
            "FILLED",
        )

        # Simulate process restart: durable state and fill retry must survive.
        self.store = PaperAccountStore(self.db)
        repeated_entry = self.store.record_entry_fill(
            "integration-entry-order",
            "integration-entry-fill",
            entry_price,
            quantity,
            filled_at="2026-12-07T00:00:00+00:00",
            stop_price=stop_price,
            target_price=52000.0,
        )
        self.assertFalse(repeated_entry["applied"])
        self.assertEqual(
            repeated_entry["position"]["position_id"],
            entry["position"]["position_id"],
        )

        marked = account_snapshot(self.store, {asset: entry_price})
        self.assertAlmostEqual(marked["gross_exposure"], quantity * entry_price)
        self.assertEqual(marked["open_position_count"], 1)

        # Synthetic exit settlement includes both-side fees and funding PnL.
        exit_result = self.store.record_exit_fill(
            entry["position"]["position_id"],
            "integration-exit-fill",
            exit_price,
            quantity,
            "integration_test_target",
            funding_pnl=funding_pnl,
            closed_at="2026-12-07T00:10:00+00:00",
        )
        self.assertTrue(exit_result["applied"])
        trade = exit_result["trade"]
        gross_pnl = (exit_price - entry_price) * quantity
        exit_fee = exit_price * quantity * 0.0005
        total_fees = entry_fee + exit_fee
        expected_net = gross_pnl - total_fees + funding_pnl
        expected_cash = 1000.0 + expected_net

        self.assertAlmostEqual(trade["gross_pnl"], gross_pnl)
        self.assertAlmostEqual(trade["fees"], total_fees)
        self.assertAlmostEqual(trade["funding_pnl"], funding_pnl)
        self.assertAlmostEqual(trade["net_pnl"], expected_net)
        self.assertAlmostEqual(exit_result["cash_balance"], expected_cash)
        self.assertEqual(self.store.list_positions(), [])
        self.assertEqual(len(self.store.list_trades()), 1)

        # Exit retry after close is idempotent; reopening preserves reconciliation.
        repeated_exit = self.store.record_exit_fill(
            entry["position"]["position_id"],
            "integration-exit-fill",
            exit_price,
            quantity,
            "integration_test_target",
            funding_pnl=funding_pnl,
            closed_at="2026-12-07T00:10:00+00:00",
        )
        self.assertFalse(repeated_exit["applied"])
        self.assertEqual(repeated_exit["trade"]["trade_id"], trade["trade_id"])

        self.store = PaperAccountStore(self.db)
        account = self.store.get_account()
        self.assertAlmostEqual(account["cash_balance"], expected_cash)
        self.assertEqual(self.store.list_positions(), [])
        self.assertEqual(len(self.store.list_trades()), 1)

        with sqlite3.connect(self.db) as conn:
            ledger = conn.execute(
                "SELECT COALESCE(SUM(amount_delta), 0), COUNT(*) "
                "FROM balance_ledger WHERE account_id='paper-main'"
            ).fetchone()
            event_count = conn.execute(
                "SELECT COUNT(*) FROM paper_events"
            ).fetchone()[0]

        self.assertEqual(ledger[1], 2)
        self.assertAlmostEqual(ledger[0], expected_cash - 1000.0)
        self.assertEqual(event_count, 2)
        self.assertAlmostEqual(
            account["initial_equity"] + ledger[0],
            account["cash_balance"],
        )


if __name__ == "__main__":
    unittest.main()
