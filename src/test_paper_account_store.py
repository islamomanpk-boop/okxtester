import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from paper_account_store import PaperAccountStore


class PaperAccountStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "paper_test.sqlite"
        self.store = PaperAccountStore(self.db)

    def tearDown(self):
        self.temp.cleanup()

    def create(self):
        return self.store.create_account(
            initial_equity=1000,
            taker_fee_rate=0.0005,
            slippage_bps=2,
            risk_fraction=0.005,
            max_gross_leverage=1.0,
        )

    def test_account_requires_explicit_valid_settings(self):
        with self.assertRaises(ValueError):
            self.store.create_account(
                1000, 0.0005, 2, 1.5, 1.0
            )

    def test_account_initializes_once_and_persists(self):
        account = self.create()
        self.assertEqual(account["cash_balance"], 1000)
        reopened = PaperAccountStore(self.db)
        self.assertEqual(reopened.get_account()["initial_equity"], 1000)

    def test_existing_account_rejects_changed_configuration(self):
        self.create()
        with self.assertRaisesRegex(ValueError, "different settings"):
            self.store.create_account(2000, 0.0005, 2, 0.005, 1.0)

    def test_event_is_idempotent(self):
        self.assertTrue(
            self.store.record_event("evt-1", "test", {"price": 100})
        )
        self.assertFalse(
            self.store.record_event("evt-1", "test", {"price": 100})
        )
        self.assertEqual(len(self.store.list_events()), 1)

    def test_event_id_cannot_be_reused_with_different_content(self):
        self.store.record_event("evt-1", "test", {"price": 100})
        with self.assertRaisesRegex(ValueError, "different content"):
            self.store.record_event("evt-1", "test", {"price": 101})

    def test_non_finite_event_payload_rejected(self):
        with self.assertRaises(ValueError):
            self.store.record_event("evt-2", "test", {"price": float("nan")})

    def test_balance_event_updates_account_atomically(self):
        self.create()
        result = self.store.apply_balance_event(
            "fee-1", "fee", -2.5, {"trade_id": "trade-1"}
        )
        self.assertTrue(result["applied"])
        self.assertAlmostEqual(result["balance"], 997.5)
        self.assertAlmostEqual(
            self.store.get_account()["cash_balance"], 997.5
        )

    def test_balance_event_is_idempotent(self):
        self.create()
        first = self.store.apply_balance_event(
            "pnl-1", "realized_pnl", 10, {"trade_id": "trade-1"}
        )
        second = self.store.apply_balance_event(
            "pnl-1", "realized_pnl", 10, {"trade_id": "trade-1"}
        )
        self.assertTrue(first["applied"])
        self.assertFalse(second["applied"])
        self.assertAlmostEqual(
            self.store.get_account()["cash_balance"], 1010
        )

    def test_balance_event_rejects_changed_duplicate(self):
        self.create()
        self.store.apply_balance_event(
            "fee-1", "fee", -2, {"trade_id": "trade-1"}
        )
        with self.assertRaisesRegex(ValueError, "different content"):
            self.store.apply_balance_event(
                "fee-1", "fee", -3, {"trade_id": "trade-1"}
            )

    def test_balance_event_allows_zero_and_negative_cash(self):
        self.create()
        first = self.store.apply_balance_event(
            "loss-1", "loss", -1000, {"trade_id": "trade-1"}
        )
        second = self.store.apply_balance_event(
            "loss-2", "loss", -5, {"trade_id": "trade-2"}
        )
        self.assertEqual(first["balance"], 0)
        self.assertEqual(second["balance"], -5)
        self.assertEqual(self.store.get_account()["cash_balance"], -5)

    def test_v1_database_migrates_and_preserves_ledger(self):
        legacy_db = Path(self.temp.name) / "legacy_v1.sqlite"
        conn = sqlite3.connect(legacy_db)
        conn.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE schema_meta (
                key TEXT PRIMARY KEY, value TEXT NOT NULL
            );
            INSERT INTO schema_meta VALUES ('schema_version','1');
            CREATE TABLE accounts (
                account_id TEXT PRIMARY KEY,
                initial_equity REAL NOT NULL CHECK(initial_equity > 0),
                cash_balance REAL NOT NULL CHECK(cash_balance > 0),
                config_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE paper_events (
                event_id TEXT PRIMARY KEY,
                event_type TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE balance_ledger (
                ledger_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL UNIQUE,
                account_id TEXT NOT NULL,
                amount_delta REAL NOT NULL,
                balance_after REAL NOT NULL CHECK(balance_after > 0),
                created_at TEXT NOT NULL,
                FOREIGN KEY(event_id) REFERENCES paper_events(event_id),
                FOREIGN KEY(account_id) REFERENCES accounts(account_id)
            );
            INSERT INTO accounts VALUES (
                'paper-main',1000,997.5,'{}','2026-12-01T00:00:00+00:00'
            );
            INSERT INTO paper_events VALUES (
                'legacy-fee','fee','{}','2026-12-01T00:00:00+00:00'
            );
            INSERT INTO balance_ledger
                (event_id,account_id,amount_delta,balance_after,created_at)
            VALUES (
                'legacy-fee','paper-main',-2.5,997.5,
                '2026-12-01T00:00:00+00:00'
            );
        """)
        conn.close()

        migrated = PaperAccountStore(legacy_db)
        self.assertEqual(migrated.get_account()["cash_balance"], 997.5)

        with sqlite3.connect(legacy_db) as check:
            version = check.execute(
                "SELECT value FROM schema_meta WHERE key='schema_version'"
            ).fetchone()[0]
            ledger = check.execute(
                "SELECT event_id,balance_after FROM balance_ledger"
            ).fetchone()
            violations = check.execute("PRAGMA foreign_key_check").fetchall()

        self.assertEqual(version, "2")
        self.assertEqual(ledger, ("legacy-fee", 997.5))
        self.assertEqual(violations, [])

        result = migrated.apply_balance_event(
            "bankrupt-1", "loss", -1000, {"source": "migration-test"}
        )
        self.assertEqual(result["balance"], -2.5)

    def test_balance_event_survives_restart(self):
        self.create()
        self.store.apply_balance_event(
            "pnl-1", "realized_pnl", 25, {"trade_id": "trade-1"}
        )
        reopened = PaperAccountStore(self.db)
        self.assertEqual(
            reopened.get_account()["cash_balance"], 1025
        )
        retry = reopened.apply_balance_event(
            "pnl-1", "realized_pnl", 25, {"trade_id": "trade-1"}
        )
        self.assertFalse(retry["applied"])
        self.assertEqual(
            reopened.get_account()["cash_balance"], 1025
        )

    def test_order_persists_as_new_without_fill(self):
        self.create()
        order = self.store.create_order(
            "ord-1", "client-1", "BTC-USDT-SWAP", "buy",
            "market", 0.01, {"source": "test"},
        )
        self.assertEqual(order["status"], "NEW")
        self.assertEqual(self.store.get_order("ord-1")["status"], "NEW")

    def test_duplicate_client_order_id_is_idempotent(self):
        self.create()
        args = ("ord-1", "client-1", "BTC-USDT-SWAP", "BUY", "market", 0.01)
        first = self.store.create_order(*args)
        second = self.store.create_order(*args)
        self.assertEqual(first["order_id"], second["order_id"])
        self.assertEqual(second["status"], "NEW")

    def test_duplicate_client_order_id_with_changed_order_rejected(self):
        self.create()
        self.store.create_order(
            "ord-1", "client-1", "BTC-USDT-SWAP", "BUY", "market", 0.01
        )
        with self.assertRaisesRegex(ValueError, "different order"):
            self.store.create_order(
                "ord-2", "client-1", "BTC-USDT-SWAP", "BUY", "market", 0.02
            )

    def test_cancel_order_is_idempotent(self):
        self.create()
        self.store.create_order(
            "ord-1", "client-1", "BTC-USDT-SWAP", "BUY", "market", 0.01
        )
        self.assertTrue(self.store.cancel_order("ord-1"))
        self.assertFalse(self.store.cancel_order("ord-1"))
        self.assertEqual(self.store.get_order("ord-1")["status"], "CANCELLED")

    def test_entry_fill_creates_position_and_deducts_fee(self):
        self.create()
        self.store.create_order(
            "ord-fill-1", "client-fill-1", "BTC-USDT-SWAP",
            "BUY", "market", 0.01,
        )
        result = self.store.record_entry_fill(
            "ord-fill-1", "fill-1", 50000, 0.01
        )
        self.assertTrue(result["applied"])
        self.assertEqual(result["position"]["side"], "LONG")
        self.assertAlmostEqual(result["entry_fee"], 0.25)
        self.assertAlmostEqual(
            self.store.get_account()["cash_balance"], 999.75
        )
        self.assertEqual(
            self.store.get_order("ord-fill-1")["status"], "FILLED"
        )

    def test_entry_fill_rejects_naive_timestamp_without_mutation(self):
        self.create()
        self.store.create_order(
            "ord-time-1", "client-time-1", "BTC-USDT-SWAP",
            "BUY", "market", 0.01,
        )
        with self.assertRaisesRegex(ValueError, "include a timezone"):
            self.store.record_entry_fill(
                "ord-time-1", "fill-time-1", 50000, 0.01,
                filled_at="2026-12-07T10:00:00",
            )
        self.assertEqual(self.store.get_order("ord-time-1")["status"], "NEW")
        self.assertIsNone(self.store.get_position("BTC-USDT-SWAP"))
        self.assertEqual(self.store.get_account()["cash_balance"], 1000)

    def test_entry_fill_normalizes_timestamp_to_utc(self):
        self.create()
        self.store.create_order(
            "ord-time-2", "client-time-2", "BTC-USDT-SWAP",
            "BUY", "market", 0.01,
        )
        result = self.store.record_entry_fill(
            "ord-time-2", "fill-time-2", 50000, 0.01,
            filled_at="2026-12-07T13:00:00+03:00",
        )
        self.assertEqual(
            self.store.get_position("BTC-USDT-SWAP")["opened_at"],
            "2026-12-07T10:00:00+00:00"
        )

    def test_entry_fill_is_idempotent(self):
        self.create()
        self.store.create_order(
            "ord-fill-1", "client-fill-1", "BTC-USDT-SWAP",
            "BUY", "market", 0.01,
        )
        first = self.store.record_entry_fill(
            "ord-fill-1", "fill-1", 50000, 0.01
        )
        second = self.store.record_entry_fill(
            "ord-fill-1", "fill-1", 50000, 0.01
        )
        self.assertTrue(first["applied"])
        self.assertFalse(second["applied"])
        self.assertAlmostEqual(
            self.store.get_account()["cash_balance"], 999.75
        )

    def test_entry_fill_rejects_partial_quantity(self):
        self.create()
        self.store.create_order(
            "ord-fill-1", "client-fill-1", "BTC-USDT-SWAP",
            "BUY", "market", 0.01,
        )
        with self.assertRaisesRegex(ValueError, "full order fills"):
            self.store.record_entry_fill(
                "ord-fill-1", "fill-partial", 50000, 0.005
            )
        self.assertEqual(
            self.store.get_order("ord-fill-1")["status"], "NEW"
        )
        self.assertEqual(self.store.get_account()["cash_balance"], 1000)

    def test_entry_fill_rejects_second_open_position_for_asset(self):
        self.create()
        self.store.create_order(
            "ord-fill-1", "client-fill-1", "BTC-USDT-SWAP",
            "BUY", "market", 0.01,
        )
        self.store.record_entry_fill(
            "ord-fill-1", "fill-1", 50000, 0.01
        )
        self.store.create_order(
            "ord-fill-2", "client-fill-2", "BTC-USDT-SWAP",
            "SELL", "market", 0.01,
        )
        with self.assertRaisesRegex(ValueError, "already has an open"):
            self.store.record_entry_fill(
                "ord-fill-2", "fill-2", 49000, 0.01
            )
        self.assertEqual(
            self.store.get_order("ord-fill-2")["status"], "NEW"
        )


    def _open_test_position(self, side="BUY"):
        self.create()
        self.store.create_order(
            "exit-entry-order", "exit-entry-client", "BTC-USDT-SWAP",
            side, "market", 0.01,
        )
        return self.store.record_entry_fill(
            "exit-entry-order", "exit-entry-fill", 50000, 0.01
        )["position"]

    def test_long_exit_accounts_for_fees_and_funding(self):
        position = self._open_test_position("BUY")
        result = self.store.record_exit_fill(
            position["position_id"], "exit-long-1",
            40000, 0.01, "stop_loss", funding_pnl=-2,
        )
        trade = result["trade"]
        self.assertTrue(result["applied"])
        self.assertAlmostEqual(trade["gross_pnl"], -100)
        self.assertAlmostEqual(trade["fees"], 0.45)
        self.assertAlmostEqual(trade["net_pnl"], -102.45)
        self.assertAlmostEqual(result["cash_balance"], 897.55)
        self.assertEqual(self.store.list_positions(), [])
        self.assertEqual(len(self.store.list_trades()), 1)

    def test_short_exit_accounts_for_fees_and_funding(self):
        position = self._open_test_position("SELL")
        result = self.store.record_exit_fill(
            position["position_id"], "exit-short-1",
            45000, 0.01, "take_profit", funding_pnl=1,
        )
        trade = result["trade"]
        self.assertEqual(trade["side"], "SHORT")
        self.assertAlmostEqual(trade["gross_pnl"], 50)
        self.assertAlmostEqual(trade["fees"], 0.475)
        self.assertAlmostEqual(trade["net_pnl"], 50.525)
        self.assertAlmostEqual(result["cash_balance"], 1050.525)

    def test_exit_rejects_naive_timestamp_without_mutation(self):
        position = self._open_test_position("BUY")
        before = self.store.get_account()["cash_balance"]
        with self.assertRaisesRegex(ValueError, "include a timezone"):
            self.store.record_exit_fill(
                position["position_id"], "exit-time-naive",
                51000, 0.01, "manual",
                closed_at="2026-12-07T11:00:00",
            )
        self.assertIsNotNone(self.store.get_position("BTC-USDT-SWAP"))
        self.assertEqual(self.store.get_account()["cash_balance"], before)
        self.assertEqual(self.store.list_trades(), [])

    def test_exit_rejects_close_before_open_without_mutation(self):
        position = self._open_test_position("BUY")
        before = self.store.get_account()["cash_balance"]
        with self.assertRaisesRegex(ValueError, "earlier than opened_at"):
            self.store.record_exit_fill(
                position["position_id"], "exit-time-before-open",
                51000, 0.01, "manual",
                closed_at="2000-01-01T00:00:00+00:00",
            )
        self.assertIsNotNone(self.store.get_position("BTC-USDT-SWAP"))
        self.assertEqual(self.store.get_account()["cash_balance"], before)
        self.assertEqual(self.store.list_trades(), [])

    def test_exit_retry_normalizes_equivalent_timezone(self):
        position = self._open_test_position("BUY")
        first = self.store.record_exit_fill(
            position["position_id"], "exit-time-retry",
            51000, 0.01, "manual",
            closed_at="2026-12-07T10:00:00+00:00",
        )
        second = self.store.record_exit_fill(
            position["position_id"], "exit-time-retry",
            51000, 0.01, "manual",
            closed_at="2026-12-07T13:00:00+03:00",
        )
        self.assertTrue(first["applied"])
        self.assertFalse(second["applied"])
        self.assertEqual(len(self.store.list_trades()), 1)

    def test_exit_fill_is_idempotent(self):
        position = self._open_test_position("BUY")
        first = self.store.record_exit_fill(
            position["position_id"], "exit-retry-1",
            51000, 0.01, "manual",
        )
        second = self.store.record_exit_fill(
            position["position_id"], "exit-retry-1",
            51000, 0.01, "manual",
        )
        self.assertTrue(first["applied"])
        self.assertFalse(second["applied"])
        self.assertAlmostEqual(
            self.store.get_account()["cash_balance"],
            first["cash_balance"],
        )
        self.assertEqual(len(self.store.list_trades()), 1)

    def test_exit_rejects_partial_quantity_without_changes(self):
        position = self._open_test_position("BUY")
        before = self.store.get_account()["cash_balance"]
        with self.assertRaisesRegex(ValueError, "full position exits"):
            self.store.record_exit_fill(
                position["position_id"], "exit-partial-1",
                51000, 0.005, "partial",
            )
        self.assertIsNotNone(self.store.get_position("BTC-USDT-SWAP"))
        self.assertEqual(self.store.get_account()["cash_balance"], before)
        self.assertEqual(self.store.list_trades(), [])

    def test_event_survives_store_reopen(self):
        self.store.record_event("evt-1", "signal", {"asset": "BTC"})
        reopened = PaperAccountStore(self.db)
        self.assertEqual(reopened.list_events()[0]["payload"]["asset"], "BTC")


if __name__ == "__main__":
    unittest.main()
