"""Strategy-neutral paper order gateway.

All account mutations must go through this gateway while it is active.
A local SQLite-adjacent advisory lock serializes gateway calls across
threads and processes on the same host. Do not share this SQLite database
across hosts or bypass the gateway with direct store writes.
"""

import fcntl
import json
import math
import os
import stat
import threading
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from paper_account_risk import evaluate_entry


class PaperExecutionGateway:
    """Risk-gated explicit-fill gateway; never connects to an exchange."""

    def __init__(
        self, store, mark_max_age_seconds=5.0, clock=None,
        future_tolerance_seconds=1.0,
    ):
        self.store = store
        self._lock = threading.RLock()
        self.mark_max_age_seconds = self._positive_setting(
            "mark_max_age_seconds", mark_max_age_seconds
        )
        self.future_tolerance_seconds = self._nonnegative_setting(
            "future_tolerance_seconds", future_tolerance_seconds
        )
        self._clock = clock or time.time
        self._lock_path = str(Path(store.db_path).resolve()) + ".gateway.lock"

    @staticmethod
    def _positive_setting(name, value):
        value = float(value)
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive")
        return value

    @staticmethod
    def _nonnegative_setting(name, value):
        value = float(value)
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and non-negative")
        return value

    @contextmanager
    def _account_lock(self):
        flags = os.O_CREAT | os.O_RDWR
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        fd = os.open(self._lock_path, flags, 0o600)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise RuntimeError("Gateway lock path is not a regular file")
            os.fchmod(fd, 0o600)
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)

    @staticmethod
    def _timestamp_seconds(value):
        if isinstance(value, bool):
            raise ValueError("Mark timestamp must be epoch seconds or ISO-8601")
        if isinstance(value, (int, float)):
            timestamp = float(value)
        elif isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError as exc:
                raise ValueError("Mark timestamp must be valid ISO-8601") from exc
            if parsed.tzinfo is None:
                raise ValueError("Mark timestamp must include a timezone")
            timestamp = parsed.timestamp()
        else:
            raise ValueError("Mark timestamp must be epoch seconds or ISO-8601")
        if not math.isfinite(timestamp):
            raise ValueError("Mark timestamp must be finite")
        return timestamp

    def _fresh_prices(self, mark_prices, required_assets):
        if not isinstance(mark_prices, dict):
            raise ValueError("mark_prices must be a dictionary")
        now = float(self._clock())
        if not math.isfinite(now):
            raise ValueError("Gateway clock returned a non-finite timestamp")

        normalized = {}
        for asset in sorted(set(required_assets)):
            quote = mark_prices.get(asset)
            if not isinstance(quote, dict) or "price" not in quote or "timestamp" not in quote:
                raise ValueError(
                    f"Missing timestamped mark quote for {asset}"
                )
            price = float(quote["price"])
            if not math.isfinite(price) or price <= 0:
                raise ValueError(f"Invalid mark price for {asset}")
            timestamp = self._timestamp_seconds(quote["timestamp"])
            age = now - timestamp
            if age > self.mark_max_age_seconds:
                raise ValueError(f"Stale mark price for {asset}")
            if age < -self.future_tolerance_seconds:
                raise ValueError(f"Future-dated mark price for {asset}")
            normalized[asset] = price
        return normalized

    @staticmethod
    def _validate_bracket(side, entry_price, stop_price, target_price):
        side = str(side).upper()
        entry = float(entry_price)
        stop = float(stop_price)
        target = float(target_price)
        if not all(math.isfinite(v) and v > 0 for v in (entry, stop, target)):
            raise ValueError("Entry, stop and target prices must be finite and positive")
        if side == "BUY" and not stop < entry < target:
            raise ValueError("BUY requires stop < entry < target")
        if side == "SELL" and not target < entry < stop:
            raise ValueError("SELL requires target < entry < stop")
        if side not in ("BUY", "SELL"):
            raise ValueError("side must be BUY or SELL")
        return side

    def submit_order(
        self, order_id, client_order_id, asset, side, entry_price,
        stop_price, target_price, mark_prices, order_type="MARKET",
    ):
        """Create a NEW order only after fresh-mark risk approval."""
        with self._lock, self._account_lock():
            side = self._validate_bracket(
                side, entry_price, stop_price, target_price
            )
            existing = self.store.get_order_by_client_order_id(
                client_order_id
            )
            if existing is not None:
                details = json.loads(existing["details_json"])
                prior_gate = details.get("risk_gate")
                same_request = (
                    existing["order_id"] == order_id
                    and existing["asset"] == asset
                    and existing["side"] == side
                    and existing["order_type"] == order_type
                    and details.get("gateway") == "paper-execution-gateway-v1"
                    and float(prior_gate.get("entry_price", float("nan")))
                        == float(entry_price)
                    and float(details.get("stop_price", float("nan")))
                        == float(stop_price)
                    and float(details.get("target_price", float("nan")))
                        == float(target_price)
                ) if isinstance(prior_gate, dict) else False
                if not same_request:
                    raise ValueError(
                        "client_order_id already exists with different order"
                    )
                return {
                    **prior_gate,
                    "order": existing,
                    "replayed": True,
                }

            required_assets = {asset}
            required_assets.update(
                position["asset"] for position in self.store.list_positions()
            )
            fresh_prices = self._fresh_prices(mark_prices, required_assets)

            pending = self.store.list_orders(status="NEW")
            if pending:
                return {
                    "approved": False,
                    "reasons": ["another_new_order_is_pending"],
                    "order": None,
                }

            decision = evaluate_entry(
                self.store, asset, side, entry_price, stop_price, fresh_prices
            )
            if not decision["approved"]:
                return {**decision, "order": None}

            details = {
                "gateway": "paper-execution-gateway-v1",
                "risk_gate": decision,
                "stop_price": float(stop_price),
                "target_price": float(target_price),
                "fill_policy": "explicit_full_fill_only",
                "mark_max_age_seconds": self.mark_max_age_seconds,
            }
            order = self.store.create_order(
                order_id=order_id,
                client_order_id=client_order_id,
                asset=asset,
                side=side,
                order_type=order_type,
                quantity=decision["quantity"],
                details=details,
            )
            return {**decision, "order": order}

    def cancel_order(self, order_id):
        """Cancel a gateway-owned NEW order after caller reconciliation."""
        with self._lock, self._account_lock():
            order = self.store.get_order(order_id)
            if order is None:
                raise ValueError("Order does not exist")
            details = json.loads(order["details_json"])
            if details.get("gateway") != "paper-execution-gateway-v1":
                raise ValueError("Order was not created by this gateway")
            return self.store.cancel_order(order_id)

    def recovery_snapshot(self):
        """Read-only startup view; never guesses whether a pending order filled."""
        with self._lock, self._account_lock():
            pending = []
            for order in self.store.list_orders(status="NEW"):
                details = json.loads(order["details_json"])
                pending.append({
                    "order_id": order["order_id"],
                    "client_order_id": order["client_order_id"],
                    "asset": order["asset"],
                    "side": order["side"],
                    "quantity": order["quantity"],
                    "created_at": order["created_at"],
                    "gateway_owned": (
                        details.get("gateway") == "paper-execution-gateway-v1"
                    ),
                    "status": "REQUIRES_MANUAL_RECONCILIATION",
                })
            return {
                "pending_order_count": len(pending),
                "manual_reconciliation_required": bool(pending),
                "pending_orders": pending,
                "automatic_cancellation_performed": False,
            }

    def record_exit_fill(
        self, position_id, fill_id, exit_price, exit_quantity,
        exit_reason, funding_pnl, mark_prices, closed_at=None,
    ):
        """Persist an explicit full exit; funding outcome must be supplied."""
        with self._lock, self._account_lock():
            positions = self.store.list_positions()
            position = next(
                (item for item in positions
                 if item["position_id"] == position_id),
                None,
            )
            if position is not None:
                self._fresh_prices(mark_prices, {position["asset"]})
            # If the position is already closed, the store permits only an
            # identical event-ID retry; this keeps retries idempotent even
            # when the original mark quote has since become stale.
            return self.store.record_exit_fill(
                position_id=position_id,
                fill_id=fill_id,
                exit_price=exit_price,
                exit_quantity=exit_quantity,
                exit_reason=exit_reason,
                funding_pnl=funding_pnl,
                closed_at=closed_at,
            )

    def record_fill(
        self, order_id, fill_id, fill_price, fill_quantity,
        mark_prices, filled_at=None,
    ):
        """Recheck fresh marks and risk, then persist one full explicit fill."""
        with self._lock, self._account_lock():
            order = self.store.get_order(order_id)
            if order is None:
                raise ValueError("Order does not exist")
            details = json.loads(order["details_json"])
            if details.get("gateway") != "paper-execution-gateway-v1":
                raise ValueError("Order was not created by this gateway")
            stop = details.get("stop_price")
            target = details.get("target_price")

            # A FILLED order may only pass through the store event-ID
            # idempotency check. New or changed fills remain rejected.
            if order["status"] == "FILLED":
                return self.store.record_entry_fill(
                    order_id=order_id,
                    fill_id=fill_id,
                    fill_price=fill_price,
                    fill_quantity=fill_quantity,
                    filled_at=filled_at,
                    stop_price=stop,
                    target_price=target,
                )
            if order["status"] != "NEW":
                raise ValueError("Only NEW orders can be filled")
            self._validate_bracket(order["side"], fill_price, stop, target)

            required_assets = {order["asset"]}
            required_assets.update(
                position["asset"] for position in self.store.list_positions()
            )
            fresh_prices = self._fresh_prices(mark_prices, required_assets)

            decision = evaluate_entry(
                self.store, order["asset"], order["side"],
                fill_price, stop, fresh_prices,
            )
            if not decision["approved"]:
                raise ValueError(
                    "Fill rejected by current risk gate: "
                    + ",".join(decision["reasons"])
                )

            approved_quantity = float(decision["quantity"])
            tolerance = max(1e-12, approved_quantity * 1e-9)
            if float(fill_quantity) > approved_quantity + tolerance:
                raise ValueError(
                    "Fill quantity exceeds current risk-approved quantity"
                )
            order_quantity = float(order["quantity"])
            order_tolerance = max(1e-12, order_quantity * 1e-9)
            if abs(float(fill_quantity) - order_quantity) > order_tolerance:
                raise ValueError("Only full order fills are supported in V1")

            return self.store.record_entry_fill(
                order_id=order_id,
                fill_id=fill_id,
                fill_price=fill_price,
                fill_quantity=fill_quantity,
                filled_at=filled_at,
                stop_price=stop,
                target_price=target,
            )
