"""Strategy-neutral paper order gateway.

This V1 gateway requires a single writer process. Its in-process lock
serializes calls made through one gateway instance; do not run multiple
gateway processes against the same account database yet.
"""

import json
import math
import threading

from paper_account_risk import evaluate_entry


class PaperExecutionGateway:
    """Risk-gated explicit-fill gateway; never connects to an exchange."""

    def __init__(self, store):
        self.store = store
        self._lock = threading.RLock()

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
        """Create a NEW order only after risk approval; no fill is implied."""
        with self._lock:
            side = self._validate_bracket(
                side, entry_price, stop_price, target_price
            )
            pending = self.store.list_orders(status="NEW")
            if pending:
                return {
                    "approved": False,
                    "reasons": ["another_new_order_is_pending"],
                    "order": None,
                }

            decision = evaluate_entry(
                self.store, asset, side, entry_price, stop_price, mark_prices
            )
            if not decision["approved"]:
                return {**decision, "order": None}

            details = {
                "gateway": "paper-execution-gateway-v1",
                "risk_gate": decision,
                "stop_price": float(stop_price),
                "target_price": float(target_price),
                "fill_policy": "explicit_full_fill_only",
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

    def record_fill(
        self, order_id, fill_id, fill_price, fill_quantity,
        mark_prices, filled_at=None,
    ):
        """Recheck risk at actual fill price, then persist one full fill."""
        with self._lock:
            order = self.store.get_order(order_id)
            if order is None:
                raise ValueError("Order does not exist")
            if order["status"] != "NEW":
                raise ValueError("Only NEW orders can be filled")

            details = json.loads(order["details_json"])
            if details.get("gateway") != "paper-execution-gateway-v1":
                raise ValueError("Order was not created by this gateway")
            stop = details.get("stop_price")
            target = details.get("target_price")
            self._validate_bracket(
                order["side"], fill_price, stop, target
            )

            decision = evaluate_entry(
                self.store, order["asset"], order["side"],
                fill_price, stop, mark_prices,
            )
            if not decision["approved"]:
                raise ValueError(
                    "Fill rejected by current risk gate: "
                    + ",".join(decision["reasons"])
                )

            approved_quantity = float(decision["quantity"])
            tolerance = max(1e-12, approved_quantity * 1e-9)
            if abs(float(fill_quantity) - approved_quantity) > tolerance:
                raise ValueError(
                    "Fill quantity exceeds current risk-approved quantity"
                )

            return self.store.record_entry_fill(
                order_id=order_id,
                fill_id=fill_id,
                fill_price=fill_price,
                fill_quantity=fill_quantity,
                filled_at=filled_at,
                stop_price=stop,
                target_price=target,
            )
