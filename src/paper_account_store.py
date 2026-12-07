"""Persistent, strategy-neutral paper account foundation."""

import json
import math
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path


SCHEMA_VERSION = 2


def _utc_now():
    return datetime.now(timezone.utc).isoformat()


def _validated_utc_timestamp(name, value):
    """Require timezone-aware ISO-8601 and normalize it to UTC."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a timezone-aware ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(
            f"{name} must be a valid timezone-aware ISO-8601 string"
        ) from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{name} must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat()


def _finite_positive(name, value):
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive")
    return value


class PaperAccountStore:
    def __init__(self, db_path):
        self.db_path = str(Path(db_path).expanduser())
        if self.db_path == ":memory:":
            raise ValueError("Use a file-backed database for persistent accounts")
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize_schema()

    @contextmanager
    def _connection(self):
        conn = self._connect()
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _connect(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA busy_timeout = 10000")
        return conn

    def _initialize_schema(self):
        with self._connection() as conn:
            conn.execute("PRAGMA journal_mode = WAL")
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS schema_meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS accounts (
                    account_id TEXT PRIMARY KEY,
                    initial_equity REAL NOT NULL CHECK(initial_equity > 0),
                    cash_balance REAL NOT NULL,
                    config_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS paper_events (
                    event_id TEXT PRIMARY KEY,
                    event_type TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS balance_ledger (
                    ledger_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL UNIQUE,
                    account_id TEXT NOT NULL,
                    amount_delta REAL NOT NULL,
                    balance_after REAL NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(event_id) REFERENCES paper_events(event_id),
                    FOREIGN KEY(account_id) REFERENCES accounts(account_id)
                );

                CREATE TABLE IF NOT EXISTS paper_orders (
                    order_id TEXT PRIMARY KEY,
                    client_order_id TEXT NOT NULL UNIQUE,
                    asset TEXT NOT NULL,
                    side TEXT NOT NULL CHECK(side IN ('BUY','SELL')),
                    order_type TEXT NOT NULL,
                    quantity REAL NOT NULL CHECK(quantity > 0),
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    details_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS paper_positions (
                    position_id TEXT PRIMARY KEY,
                    asset TEXT NOT NULL UNIQUE,
                    side TEXT NOT NULL CHECK(side IN ('LONG','SHORT')),
                    quantity REAL NOT NULL CHECK(quantity > 0),
                    entry_price REAL NOT NULL CHECK(entry_price > 0),
                    stop_price REAL,
                    target_price REAL,
                    opened_at TEXT NOT NULL,
                    details_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS paper_trades (
                    trade_id TEXT PRIMARY KEY,
                    position_id TEXT NOT NULL,
                    asset TEXT NOT NULL,
                    side TEXT NOT NULL CHECK(side IN ('LONG','SHORT')),
                    quantity REAL NOT NULL CHECK(quantity > 0),
                    entry_price REAL NOT NULL CHECK(entry_price > 0),
                    exit_price REAL NOT NULL CHECK(exit_price > 0),
                    opened_at TEXT NOT NULL,
                    closed_at TEXT NOT NULL,
                    gross_pnl REAL NOT NULL,
                    fees REAL NOT NULL,
                    funding_pnl REAL NOT NULL,
                    net_pnl REAL NOT NULL,
                    exit_reason TEXT NOT NULL,
                    details_json TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_events_created
                    ON paper_events(created_at);
                CREATE INDEX IF NOT EXISTS idx_orders_status
                    ON paper_orders(status);
                CREATE INDEX IF NOT EXISTS idx_trades_closed
                    ON paper_trades(closed_at);
            """)

            row = conn.execute(
                "SELECT value FROM schema_meta WHERE key='schema_version'"
            ).fetchone()

            if row is None:
                conn.execute(
                    "INSERT INTO schema_meta(key,value) VALUES(?,?)",
                    ("schema_version", str(SCHEMA_VERSION)),
                )
            elif int(row["value"]) == 1:
                self._migrate_v1_to_v2(conn)
            elif int(row["value"]) != SCHEMA_VERSION:
                raise RuntimeError("Unsupported paper account database schema")

    @staticmethod
    def _migrate_v1_to_v2(conn):
        """Rebuild balance tables without positive-balance CHECK constraints."""
        conn.execute("PRAGMA foreign_keys=OFF")
        try:
            conn.execute("BEGIN IMMEDIATE")
            conn.execute("""
                CREATE TABLE accounts_v2 (
                    account_id TEXT PRIMARY KEY,
                    initial_equity REAL NOT NULL CHECK(initial_equity > 0),
                    cash_balance REAL NOT NULL,
                    config_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE balance_ledger_v2 (
                    ledger_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL UNIQUE,
                    account_id TEXT NOT NULL,
                    amount_delta REAL NOT NULL,
                    balance_after REAL NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(event_id) REFERENCES paper_events(event_id),
                    FOREIGN KEY(account_id) REFERENCES accounts_v2(account_id)
                )
            """)
            conn.execute("""
                INSERT INTO accounts_v2
                SELECT account_id,initial_equity,cash_balance,
                       config_json,created_at
                FROM accounts
            """)
            conn.execute("""
                INSERT INTO balance_ledger_v2
                SELECT ledger_id,event_id,account_id,amount_delta,
                       balance_after,created_at
                FROM balance_ledger
            """)
            conn.execute("DROP TABLE balance_ledger")
            conn.execute("DROP TABLE accounts")
            conn.execute("ALTER TABLE accounts_v2 RENAME TO accounts")
            conn.execute(
                "ALTER TABLE balance_ledger_v2 RENAME TO balance_ledger"
            )
            conn.execute(
                "UPDATE schema_meta SET value='2' WHERE key='schema_version'"
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.execute("PRAGMA foreign_keys=ON")

        violations = conn.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(
                f"Foreign-key violations after V1 migration: {violations}"
            )

    def create_account(
        self,
        initial_equity,
        taker_fee_rate,
        slippage_bps,
        risk_fraction,
        max_gross_leverage,
        account_id="paper-main",
    ):
        initial_equity = _finite_positive("initial_equity", initial_equity)
        taker_fee_rate = float(taker_fee_rate)
        slippage_bps = float(slippage_bps)
        risk_fraction = float(risk_fraction)
        max_gross_leverage = _finite_positive(
            "max_gross_leverage", max_gross_leverage
        )

        if not math.isfinite(taker_fee_rate) or taker_fee_rate < 0:
            raise ValueError("taker_fee_rate must be finite and non-negative")
        if not math.isfinite(slippage_bps) or slippage_bps < 0:
            raise ValueError("slippage_bps must be finite and non-negative")
        if not math.isfinite(risk_fraction) or not 0 < risk_fraction < 1:
            raise ValueError("risk_fraction must be between 0 and 1")
        if not str(account_id).strip():
            raise ValueError("account_id cannot be empty")

        config = {
            "taker_fee_rate": taker_fee_rate,
            "slippage_bps": slippage_bps,
            "risk_fraction": risk_fraction,
            "max_gross_leverage": max_gross_leverage,
        }
        config_json = json.dumps(config, sort_keys=True, allow_nan=False)

        with self._connection() as conn:
            existing = conn.execute(
                "SELECT * FROM accounts WHERE account_id=?",
                (account_id,),
            ).fetchone()

            if existing:
                if (
                    existing["initial_equity"] != initial_equity
                    or existing["config_json"] != config_json
                ):
                    raise ValueError(
                        "Account already exists with different settings; "
                        "explicit migration is required"
                    )
                return dict(existing)

            conn.execute(
                """INSERT INTO accounts
                   (account_id, initial_equity, cash_balance,
                    config_json, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    account_id, initial_equity, initial_equity,
                    config_json, _utc_now(),
                ),
            )

        return self.get_account(account_id)

    def get_account(self, account_id="paper-main"):
        with self._connection() as conn:
            row = conn.execute(
                "SELECT * FROM accounts WHERE account_id=?",
                (account_id,),
            ).fetchone()
        return dict(row) if row else None

    def record_event(self, event_id, event_type, payload):
        """Insert once; reject reuse of an ID with different event content."""
        if not str(event_id).strip() or not str(event_type).strip():
            raise ValueError("event_id and event_type are required")
        if not isinstance(payload, dict):
            raise ValueError("payload must be a dictionary")

        payload_json = json.dumps(
            payload, sort_keys=True, separators=(",", ":"), allow_nan=False
        )

        with self._connection() as conn:
            existing = conn.execute(
                "SELECT event_type,payload_json FROM paper_events "
                "WHERE event_id=?",
                (event_id,),
            ).fetchone()

            if existing:
                if (
                    existing["event_type"] != event_type
                    or existing["payload_json"] != payload_json
                ):
                    raise ValueError(
                        "Duplicate event_id has different content"
                    )
                return False

            conn.execute(
                """INSERT INTO paper_events
                   (event_id,event_type,payload_json,created_at)
                   VALUES (?,?,?,?)""",
                (event_id, event_type, payload_json, _utc_now()),
            )
        return True

    def apply_balance_event(
        self, event_id, event_type, amount_delta, payload,
        account_id="paper-main",
    ):
        """Atomically record one cash adjustment and update account balance."""
        if not str(event_id).strip() or not str(event_type).strip():
            raise ValueError("event_id and event_type are required")
        if not isinstance(payload, dict):
            raise ValueError("payload must be a dictionary")

        amount_delta = float(amount_delta)
        if not math.isfinite(amount_delta) or amount_delta == 0:
            raise ValueError("amount_delta must be finite and non-zero")

        event_payload = dict(payload)
        event_payload["_account_id"] = account_id
        event_payload["_amount_delta"] = amount_delta
        payload_json = json.dumps(
            event_payload, sort_keys=True, separators=(",", ":"),
            allow_nan=False,
        )

        with self._connection() as conn:
            conn.execute("BEGIN IMMEDIATE")

            existing = conn.execute(
                """SELECT event_type,payload_json
                   FROM paper_events WHERE event_id=?""",
                (event_id,),
            ).fetchone()

            if existing:
                if (
                    existing["event_type"] != event_type
                    or existing["payload_json"] != payload_json
                ):
                    raise ValueError(
                        "Duplicate event_id has different content"
                    )

                ledger = conn.execute(
                    """SELECT balance_after FROM balance_ledger
                       WHERE event_id=?""",
                    (event_id,),
                ).fetchone()

                if ledger is None:
                    raise ValueError(
                        "Event ID already used outside balance ledger"
                    )

                return {
                    "applied": False,
                    "balance": ledger["balance_after"],
                }

            account = conn.execute(
                "SELECT cash_balance FROM accounts WHERE account_id=?",
                (account_id,),
            ).fetchone()

            if account is None:
                raise ValueError("Paper account does not exist")

            new_balance = float(account["cash_balance"]) + amount_delta
            if not math.isfinite(new_balance):
                raise ValueError("Balance adjustment produced a non-finite value")

            now = _utc_now()
            conn.execute(
                """INSERT INTO paper_events
                   (event_id,event_type,payload_json,created_at)
                   VALUES (?,?,?,?)""",
                (event_id, event_type, payload_json, now),
            )
            conn.execute(
                "UPDATE accounts SET cash_balance=? WHERE account_id=?",
                (new_balance, account_id),
            )
            conn.execute(
                """INSERT INTO balance_ledger
                   (event_id,account_id,amount_delta,balance_after,created_at)
                   VALUES (?,?,?,?,?)""",
                (event_id, account_id, amount_delta, new_balance, now),
            )

        return {"applied": True, "balance": new_balance}

    def create_order(
        self, order_id, client_order_id, asset, side, order_type,
        quantity, details=None,
    ):
        """Persist a NEW paper order; this does not simulate a fill."""
        for name, value in (
            ("order_id", order_id),
            ("client_order_id", client_order_id),
            ("asset", asset),
            ("side", side),
            ("order_type", order_type),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")

        side = side.upper()
        if side not in ("BUY", "SELL"):
            raise ValueError("side must be BUY or SELL")

        quantity = _finite_positive("quantity", quantity)
        if details is None:
            details = {}
        if not isinstance(details, dict):
            raise ValueError("details must be a dictionary")

        details_json = json.dumps(
            details, sort_keys=True, separators=(",", ":"), allow_nan=False
        )
        now = _utc_now()

        with self._connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            existing = conn.execute(
                "SELECT * FROM paper_orders WHERE client_order_id=?",
                (client_order_id,),
            ).fetchone()

            if existing:
                same = (
                    existing["order_id"] == order_id
                    and existing["asset"] == asset
                    and existing["side"] == side
                    and existing["order_type"] == order_type
                    and existing["quantity"] == quantity
                    and existing["details_json"] == details_json
                )
                if not same:
                    raise ValueError(
                        "client_order_id already exists with different order"
                    )
                return dict(existing)

            conn.execute(
                """INSERT INTO paper_orders
                   (order_id,client_order_id,asset,side,order_type,quantity,
                    status,created_at,updated_at,details_json)
                   VALUES (?,?,?,?,?,?,'NEW',?,?,?)""",
                (
                    order_id, client_order_id, asset, side, order_type,
                    quantity, now, now, details_json,
                ),
            )
            row = conn.execute(
                "SELECT * FROM paper_orders WHERE order_id=?", (order_id,)
            ).fetchone()
        return dict(row)

    def cancel_order(self, order_id):
        """Cancel only a NEW order; repeated cancellation is idempotent."""
        with self._connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT * FROM paper_orders WHERE order_id=?", (order_id,)
            ).fetchone()
            if row is None:
                raise ValueError("Order does not exist")
            if row["status"] == "CANCELLED":
                return False
            if row["status"] != "NEW":
                raise ValueError("Only NEW orders can be cancelled")

            conn.execute(
                """UPDATE paper_orders SET status='CANCELLED',updated_at=?
                   WHERE order_id=? AND status='NEW'""",
                (_utc_now(), order_id),
            )
        return True

    def get_order(self, order_id):
        with self._connection() as conn:
            row = conn.execute(
                "SELECT * FROM paper_orders WHERE order_id=?", (order_id,)
            ).fetchone()
        return dict(row) if row else None

    def get_order_by_client_order_id(self, client_order_id):
        """Look up an order by its caller-supplied idempotency key."""
        with self._connection() as conn:
            row = conn.execute(
                "SELECT * FROM paper_orders WHERE client_order_id=?",
                (client_order_id,),
            ).fetchone()
        return dict(row) if row else None

    def list_orders(self, status=None):
        """List persisted orders, optionally filtered by status."""
        with self._connection() as conn:
            if status is None:
                rows = conn.execute(
                    "SELECT * FROM paper_orders ORDER BY created_at,order_id"
                ).fetchall()
            else:
                rows = conn.execute(
                    """SELECT * FROM paper_orders
                       WHERE status=? ORDER BY created_at,order_id""",
                    (str(status).upper(),),
                ).fetchall()
        return [dict(row) for row in rows]

    def record_entry_fill(
        self, order_id, fill_id, fill_price, fill_quantity, filled_at=None,
        stop_price=None, target_price=None,
    ):
        """Record an explicit full entry fill; never infers fills from candles."""
        for name, value in (("order_id", order_id), ("fill_id", fill_id)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")

        fill_price = _finite_positive("fill_price", fill_price)
        fill_quantity = _finite_positive("fill_quantity", fill_quantity)
        if filled_at is not None:
            filled_at = _validated_utc_timestamp("filled_at", filled_at)
        with self._connection() as conn:
            conn.execute("BEGIN IMMEDIATE")

            order = conn.execute(
                "SELECT * FROM paper_orders WHERE order_id=?", (order_id,)
            ).fetchone()
            if order is None:
                raise ValueError("Order does not exist")

            if stop_price is not None:
                stop_price = _finite_positive("stop_price", stop_price)
                if order["side"] == "BUY" and stop_price >= fill_price:
                    raise ValueError("Long stop must be below fill price")
                if order["side"] == "SELL" and stop_price <= fill_price:
                    raise ValueError("Short stop must be above fill price")

            if target_price is not None:
                target_price = _finite_positive("target_price", target_price)
                if order["side"] == "BUY" and target_price <= fill_price:
                    raise ValueError("Long target must be above fill price")
                if order["side"] == "SELL" and target_price >= fill_price:
                    raise ValueError("Short target must be below fill price")

            prior = conn.execute(
                "SELECT event_type,payload_json FROM paper_events WHERE event_id=?",
                (fill_id,),
            ).fetchone()
            if prior:
                prior_payload = json.loads(prior["payload_json"])
                same = (
                    prior["event_type"] == "ENTRY_FILL"
                    and prior_payload.get("order_id") == order_id
                    and prior_payload.get("asset") == order["asset"]
                    and prior_payload.get("side") == order["side"]
                    and prior_payload.get("fill_price") == fill_price
                    and prior_payload.get("fill_quantity") == fill_quantity
                    and prior_payload.get("stop_price") == stop_price
                    and prior_payload.get("target_price") == target_price
                    and (
                        filled_at is None
                        or prior_payload.get("filled_at") == filled_at
                    )
                )
                if not same:
                    raise ValueError("Fill ID already used with different content")
                position = conn.execute(
                    "SELECT * FROM paper_positions WHERE position_id=?",
                    ("pos-" + fill_id,),
                ).fetchone()
                if position is None:
                    raise ValueError("Previously recorded fill has no position")
                return {"applied": False, "position": dict(position)}

            filled_at = filled_at or _utc_now()
            payload = {
                "order_id": order_id,
                "asset": order["asset"],
                "side": order["side"],
                "fill_price": fill_price,
                "fill_quantity": fill_quantity,
                "filled_at": filled_at,
                "stop_price": stop_price,
                "target_price": target_price,
            }
            payload_json = json.dumps(
                payload, sort_keys=True, separators=(",", ":"), allow_nan=False
            )

            if order["status"] != "NEW":
                raise ValueError("Only NEW orders can receive an entry fill")

            tolerance = max(1e-12, float(order["quantity"]) * 1e-9)
            if abs(fill_quantity - float(order["quantity"])) > tolerance:
                raise ValueError("Only full order fills are supported in V1")

            existing_position = conn.execute(
                "SELECT position_id FROM paper_positions WHERE asset=?",
                (order["asset"],),
            ).fetchone()
            if existing_position:
                raise ValueError("Asset already has an open paper position")

            account = conn.execute(
                "SELECT * FROM accounts WHERE account_id='paper-main'"
            ).fetchone()
            if account is None:
                raise ValueError("Paper account does not exist")

            config = json.loads(account["config_json"])
            fee_rate = float(config["taker_fee_rate"])
            fee = fill_price * fill_quantity * fee_rate
            new_balance = float(account["cash_balance"]) - fee
            if not math.isfinite(new_balance):
                raise ValueError("Entry fee produced a non-finite balance")

            position_id = "pos-" + fill_id
            position_side = "LONG" if order["side"] == "BUY" else "SHORT"
            now = _utc_now()
            order_details = json.loads(order["details_json"])
            order_details["_entry_fill"] = {
                **payload,
                "fee": fee,
                "fee_rate": fee_rate,
                "fill_id": fill_id,
            }

            conn.execute(
                """INSERT INTO paper_events
                   (event_id,event_type,payload_json,created_at)
                   VALUES (?,?,?,?)""",
                (fill_id, "ENTRY_FILL", payload_json, now),
            )
            conn.execute(
                """INSERT INTO paper_positions
                   (position_id,asset,side,quantity,entry_price,stop_price,
                    target_price,opened_at,details_json)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (
                    position_id, order["asset"], position_side,
                    fill_quantity, fill_price, stop_price, target_price,
                    filled_at,
                    json.dumps(order_details["_entry_fill"], sort_keys=True),
                ),
            )
            conn.execute(
                """UPDATE paper_orders
                   SET status='FILLED',updated_at=?,details_json=?
                   WHERE order_id=? AND status='NEW'""",
                (
                    now,
                    json.dumps(order_details, sort_keys=True, allow_nan=False),
                    order_id,
                ),
            )
            conn.execute(
                "UPDATE accounts SET cash_balance=? WHERE account_id='paper-main'",
                (new_balance,),
            )
            conn.execute(
                """INSERT INTO balance_ledger
                   (event_id,account_id,amount_delta,balance_after,created_at)
                   VALUES (?,?,?,?,?)""",
                (fill_id, "paper-main", -fee, new_balance, now),
            )

        return {
            "applied": True,
            "position": {
                "position_id": position_id,
                "asset": order["asset"],
                "side": position_side,
                "quantity": fill_quantity,
                "entry_price": fill_price,
            },
            "entry_fee": fee,
            "cash_balance": new_balance,
        }


    def get_position(self, asset):
        with self._connection() as conn:
            row = conn.execute(
                "SELECT * FROM paper_positions WHERE asset=?", (asset,)
            ).fetchone()
        return dict(row) if row else None

    def list_positions(self):
        with self._connection() as conn:
            rows = conn.execute(
                "SELECT * FROM paper_positions ORDER BY opened_at,asset"
            ).fetchall()
        return [dict(row) for row in rows]

    def get_trade(self, trade_id):
        with self._connection() as conn:
            row = conn.execute(
                "SELECT * FROM paper_trades WHERE trade_id=?", (trade_id,)
            ).fetchone()
        return dict(row) if row else None

    def list_trades(self, limit=100):
        if not isinstance(limit, int) or not 1 <= limit <= 10000:
            raise ValueError("limit must be an integer from 1 to 10000")
        with self._connection() as conn:
            rows = conn.execute(
                """SELECT * FROM paper_trades
                   ORDER BY closed_at DESC,trade_id LIMIT ?""",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def record_exit_fill(
        self, position_id, fill_id, exit_price, exit_quantity,
        exit_reason, funding_pnl=0.0, closed_at=None,
    ):
        """Record an explicit full position close; never infers candle fills."""
        for name, value in (
            ("position_id", position_id),
            ("fill_id", fill_id),
            ("exit_reason", exit_reason),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")

        exit_price = _finite_positive("exit_price", exit_price)
        exit_quantity = _finite_positive("exit_quantity", exit_quantity)
        funding_pnl = float(funding_pnl)
        if not math.isfinite(funding_pnl):
            raise ValueError("funding_pnl must be finite")
        if closed_at is not None:
            closed_at = _validated_utc_timestamp("closed_at", closed_at)

        with self._connection() as conn:
            conn.execute("BEGIN IMMEDIATE")

            prior = conn.execute(
                """SELECT event_type,payload_json FROM paper_events
                   WHERE event_id=?""",
                (fill_id,),
            ).fetchone()

            if prior:
                old = json.loads(prior["payload_json"])
                same = (
                    prior["event_type"] == "EXIT_FILL"
                    and old.get("position_id") == position_id
                    and old.get("exit_price") == exit_price
                    and old.get("exit_quantity") == exit_quantity
                    and old.get("exit_reason") == exit_reason
                    and old.get("funding_pnl") == funding_pnl
                    and (closed_at is None or old.get("closed_at") == closed_at)
                )
                if not same:
                    raise ValueError("Fill ID already used with different content")

                trade = conn.execute(
                    "SELECT * FROM paper_trades WHERE trade_id=?",
                    ("trade-" + fill_id,),
                ).fetchone()
                if trade is None:
                    raise ValueError("Previously recorded exit has no trade")
                return {"applied": False, "trade": dict(trade)}

            position = conn.execute(
                "SELECT * FROM paper_positions WHERE position_id=?",
                (position_id,),
            ).fetchone()
            if position is None:
                raise ValueError("Open position does not exist")

            opened_at = _validated_utc_timestamp(
                "stored opened_at", position["opened_at"]
            )
            closed_at = _validated_utc_timestamp(
                "closed_at", closed_at if closed_at is not None else _utc_now()
            )
            if datetime.fromisoformat(closed_at) < datetime.fromisoformat(opened_at):
                raise ValueError("closed_at cannot be earlier than opened_at")

            tolerance = max(1e-12, float(position["quantity"]) * 1e-9)
            if abs(exit_quantity - float(position["quantity"])) > tolerance:
                raise ValueError("Only full position exits are supported in V1")

            account = conn.execute(
                "SELECT * FROM accounts WHERE account_id='paper-main'"
            ).fetchone()
            if account is None:
                raise ValueError("Paper account does not exist")

            config = json.loads(account["config_json"])
            fee_rate = float(config["taker_fee_rate"])
            entry_details = json.loads(position["details_json"])
            entry_fee = float(entry_details.get("fee", 0.0))
            if not math.isfinite(entry_fee) or entry_fee < 0:
                raise ValueError("Stored entry fee is invalid")

            quantity = float(position["quantity"])
            entry_price = float(position["entry_price"])
            if position["side"] == "LONG":
                gross_pnl = (exit_price - entry_price) * quantity
            else:
                gross_pnl = (entry_price - exit_price) * quantity

            exit_fee = exit_price * quantity * fee_rate
            total_fees = entry_fee + exit_fee
            net_pnl = gross_pnl - total_fees + funding_pnl
            cash_delta = gross_pnl - exit_fee + funding_pnl
            new_balance = float(account["cash_balance"]) + cash_delta

            if not all(math.isfinite(v) for v in (
                gross_pnl, exit_fee, total_fees, net_pnl,
                cash_delta, new_balance,
            )):
                raise ValueError("Exit accounting produced a non-finite value")

            payload = {
                "position_id": position_id,
                "asset": position["asset"],
                "side": position["side"],
                "exit_price": exit_price,
                "exit_quantity": exit_quantity,
                "exit_reason": exit_reason,
                "funding_pnl": funding_pnl,
                "closed_at": closed_at,
            }
            payload_json = json.dumps(
                payload, sort_keys=True, separators=(",", ":"), allow_nan=False
            )
            now = _utc_now()
            trade_id = "trade-" + fill_id
            details = {
                "entry_fill": entry_details,
                "exit_fill": payload,
                "entry_fee": entry_fee,
                "exit_fee": exit_fee,
                "fee_rate": fee_rate,
            }

            conn.execute(
                """INSERT INTO paper_events
                   (event_id,event_type,payload_json,created_at)
                   VALUES (?,?,?,?)""",
                (fill_id, "EXIT_FILL", payload_json, now),
            )
            conn.execute(
                """UPDATE accounts SET cash_balance=?
                   WHERE account_id='paper-main'""",
                (new_balance,),
            )
            conn.execute(
                """INSERT INTO balance_ledger
                   (event_id,account_id,amount_delta,balance_after,created_at)
                   VALUES (?,?,?,?,?)""",
                (fill_id, "paper-main", cash_delta, new_balance, now),
            )
            conn.execute(
                """INSERT INTO paper_trades
                   (trade_id,position_id,asset,side,quantity,entry_price,
                    exit_price,opened_at,closed_at,gross_pnl,fees,
                    funding_pnl,net_pnl,exit_reason,details_json)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    trade_id, position_id, position["asset"], position["side"],
                    quantity, entry_price, exit_price, position["opened_at"],
                    closed_at, gross_pnl, total_fees, funding_pnl, net_pnl,
                    exit_reason,
                    json.dumps(details, sort_keys=True, allow_nan=False),
                ),
            )
            conn.execute(
                "DELETE FROM paper_positions WHERE position_id=?",
                (position_id,),
            )

            trade = conn.execute(
                "SELECT * FROM paper_trades WHERE trade_id=?",
                (trade_id,),
            ).fetchone()

        return {
            "applied": True,
            "trade": dict(trade),
            "cash_balance": new_balance,
        }

    def list_events(self, limit=100):
        if not isinstance(limit, int) or not 1 <= limit <= 10000:
            raise ValueError("limit must be an integer from 1 to 10000")
        with self._connection() as conn:
            rows = conn.execute(
                """SELECT event_id,event_type,payload_json,created_at
                   FROM paper_events ORDER BY created_at,event_id LIMIT ?""",
                (limit,),
            ).fetchall()
        return [
            {
                "event_id": row["event_id"],
                "event_type": row["event_type"],
                "payload": json.loads(row["payload_json"]),
                "created_at": row["created_at"],
            }
            for row in rows
        ]
