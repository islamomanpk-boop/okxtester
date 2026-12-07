import tempfile
import unittest
from pathlib import Path

from paper_account_store import PaperAccountStore
from paper_account_risk import account_snapshot, evaluate_entry


class PaperAccountRiskTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = PaperAccountStore(
            str(Path(self.tmp.name) / "paper-test.sqlite")
        )
        self.store.create_account(
            initial_equity=1000,
            taker_fee_rate=0.0005,
            slippage_bps=2,
            risk_fraction=0.005,
            max_gross_leverage=1.0,
        )

    def tearDown(self):
        self.tmp.cleanup()

    def add_position(self, asset="BTC-USDT-SWAP", side="BUY",
                     quantity=0.01, price=50000):
        self.store.create_order(
            "order-" + asset, "client-" + asset,
            asset, side, "MARKET", quantity,
        )
        self.store.record_entry_fill(
            "order-" + asset, "fill-" + asset, price, quantity
        )

    def test_empty_snapshot(self):
        result = account_snapshot(self.store, {})
        self.assertAlmostEqual(result["equity"], 1000)
        self.assertEqual(result["gross_exposure"], 0)

    def test_missing_mark_rejected(self):
        self.add_position()
        with self.assertRaisesRegex(ValueError, "Missing mark price"):
            account_snapshot(self.store, {})

    def test_long_mark_to_market(self):
        self.add_position()
        result = account_snapshot(self.store, {"BTC-USDT-SWAP": 51000})
        self.assertAlmostEqual(result["unrealized_pnl"], 10)
        self.assertAlmostEqual(result["estimated_exit_fees"], 0.255)
        self.assertAlmostEqual(result["equity"], 1009.495)
        self.assertAlmostEqual(result["gross_exposure"], 510)

    def test_entry_approval_respects_limits(self):
        result = evaluate_entry(
            self.store, "ETH-USDT-SWAP", "BUY", 2000, 1900, {}
        )
        self.assertTrue(result["approved"])
        self.assertGreater(result["quantity"], 0)
        self.assertLessEqual(result["gross_exposure"], 1000)
        self.assertLessEqual(
            result["planned_cost_adjusted_risk"],
            result["risk_budget"] + 1e-9,
        )

    def test_existing_position_consumes_exposure(self):
        self.add_position()
        result = evaluate_entry(
            self.store, "ETH-USDT-SWAP", "BUY",
            2000, 1900, {"BTC-USDT-SWAP": 50000},
        )
        self.assertTrue(result["approved"])
        self.assertLessEqual(
            result["gross_exposure"] + 500, 1000 + 1e-9
        )

    def test_same_asset_rejected(self):
        self.add_position()
        result = evaluate_entry(
            self.store, "BTC-USDT-SWAP", "BUY",
            50000, 49000, {"BTC-USDT-SWAP": 50000},
        )
        self.assertFalse(result["approved"])
        self.assertIn(
            "asset_already_has_open_position", result["reasons"]
        )

    def test_approval_does_not_create_order(self):
        result = evaluate_entry(
            self.store, "ETH-USDT-SWAP", "BUY", 2000, 1900, {}
        )
        self.assertTrue(result["approved"])
        self.assertIsNone(self.store.get_order("order-ETH-USDT-SWAP"))
        self.assertEqual(self.store.list_positions(), [])

    def test_invalid_long_stop_rejected(self):
        with self.assertRaisesRegex(ValueError, "Long stop"):
            evaluate_entry(
                self.store, "ETH-USDT-SWAP", "BUY", 2000, 2100, {}
            )


if __name__ == "__main__":
    unittest.main()
