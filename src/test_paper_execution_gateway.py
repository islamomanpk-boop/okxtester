import json
import tempfile
import unittest
from pathlib import Path

from paper_account_store import PaperAccountStore
from paper_execution_gateway import PaperExecutionGateway


class PaperExecutionGatewayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = PaperAccountStore(
            str(Path(self.temp.name) / "paper-test.sqlite")
        )
        self.store.create_account(
            initial_equity=1000,
            taker_fee_rate=0.0005,
            slippage_bps=2,
            risk_fraction=0.005,
            max_gross_leverage=1.0,
        )
        self.gateway = PaperExecutionGateway(self.store)

    def tearDown(self):
        self.temp.cleanup()

    def submit_long(self):
        return self.gateway.submit_order(
            "order-1", "client-1", "BTC-USDT-SWAP", "BUY",
            100, 90, 120, {},
        )

    def test_submit_creates_risk_approved_new_order(self):
        result = self.submit_long()
        self.assertTrue(result["approved"])
        self.assertGreater(result["quantity"], 0)
        self.assertEqual(result["order"]["status"], "NEW")
        self.assertEqual(self.store.list_positions(), [])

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
            10, 9, 12, {},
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
            100, 90, 120, {"BTC-USDT-SWAP": 100},
        )
        self.assertFalse(result["approved"])
        self.assertIn(
            "asset_already_has_open_position", result["reasons"]
        )
        self.assertIsNone(self.store.get_order("order-1"))

    def test_explicit_fill_persists_position_stop_and_target(self):
        submitted = self.submit_long()
        result = self.gateway.record_fill(
            "order-1", "fill-1", 100, submitted["quantity"], {},
        )
        self.assertTrue(result["applied"])
        position = self.store.get_position("BTC-USDT-SWAP")
        self.assertEqual(position["stop_price"], 90)
        self.assertEqual(position["target_price"], 120)

    def test_fill_rechecks_actual_fill_price(self):
        submitted = self.submit_long()
        with self.assertRaisesRegex(ValueError, "risk-approved quantity"):
            self.gateway.record_fill(
                "order-1", "fill-2", 110, submitted["quantity"], {},
            )
        self.assertEqual(self.store.get_order("order-1")["status"], "NEW")
        self.assertIsNone(self.store.get_position("BTC-USDT-SWAP"))

    def test_wrong_fill_quantity_is_rejected_without_mutation(self):
        submitted = self.submit_long()
        with self.assertRaisesRegex(ValueError, "risk-approved quantity"):
            self.gateway.record_fill(
                "order-1", "fill-3", 100,
                submitted["quantity"] * 1.01, {},
            )
        self.assertEqual(self.store.get_order("order-1")["status"], "NEW")
        self.assertIsNone(self.store.get_position("BTC-USDT-SWAP"))

    def test_short_order_persists_short_bracket(self):
        result = self.gateway.submit_order(
            "short-1", "short-client-1", "ETH-USDT-SWAP", "SELL",
            100, 110, 80, {},
        )
        self.assertTrue(result["approved"])
        fill = self.gateway.record_fill(
            "short-1", "short-fill-1", 100, result["quantity"], {},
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


