"""Strategy-neutral valuation and entry-risk approval for paper accounts."""

import json
import math

from execution_engine import ExecutionConfig, size_position


def _positive(name, value):
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive")
    return value


def _side(value):
    value = str(value).upper()
    if value in ("BUY", "LONG", "1"):
        return 1
    if value in ("SELL", "SHORT", "-1"):
        return -1
    raise ValueError("side must be BUY/LONG or SELL/SHORT")


def account_snapshot(store, mark_prices, account_id="paper-main"):
    """Calculate marked equity and gross exposure; never changes the account."""
    if not isinstance(mark_prices, dict):
        raise ValueError("mark_prices must be a dictionary")

    account = store.get_account(account_id)
    if account is None:
        raise ValueError("Paper account does not exist")

    config = json.loads(account["config_json"])
    fee_rate = float(config["taker_fee_rate"])
    if not math.isfinite(fee_rate) or fee_rate < 0:
        raise ValueError("Invalid taker fee in account configuration")

    cash = float(account["cash_balance"])
    if not math.isfinite(cash):
        raise ValueError("Account cash balance is not finite")

    unrealized = 0.0
    estimated_exit_fees = 0.0
    gross_exposure = 0.0
    marked_positions = []

    for position in store.list_positions():
        asset = position["asset"]
        if asset not in mark_prices:
            raise ValueError(f"Missing mark price for open position: {asset}")

        mark = _positive(f"{asset} mark price", mark_prices[asset])
        entry = _positive("entry_price", position["entry_price"])
        quantity = _positive("quantity", position["quantity"])
        direction = 1 if position["side"] == "LONG" else -1

        pnl = direction * quantity * (mark - entry)
        exit_fee = mark * quantity * fee_rate
        exposure = mark * quantity

        unrealized += pnl
        estimated_exit_fees += exit_fee
        gross_exposure += exposure
        marked_positions.append({
            "asset": asset,
            "side": position["side"],
            "quantity": quantity,
            "mark_price": mark,
            "unrealized_pnl": pnl,
            "estimated_exit_fee": exit_fee,
            "gross_exposure": exposure,
        })

    equity = cash + unrealized - estimated_exit_fees
    if not math.isfinite(equity):
        raise ValueError("Calculated equity is not finite")

    leverage = float(config["max_gross_leverage"])
    max_exposure = max(0.0, equity) * leverage

    return {
        "account_id": account_id,
        "cash_balance": cash,
        "unrealized_pnl": unrealized,
        "estimated_exit_fees": estimated_exit_fees,
        "equity": equity,
        "gross_exposure": gross_exposure,
        "max_gross_exposure": max_exposure,
        "remaining_exposure": max(0.0, max_exposure - gross_exposure),
        "gross_leverage": gross_exposure / equity if equity > 0 else None,
        "open_position_count": len(marked_positions),
        "positions": marked_positions,
    }


def evaluate_entry(
    store,
    asset,
    side,
    entry_price,
    stop_price,
    mark_prices,
    account_id="paper-main",
):
    """Return a sizing/approval decision. Does not create orders or fills."""
    if not isinstance(asset, str) or not asset.strip():
        raise ValueError("asset is required")

    direction = _side(side)
    entry = _positive("entry_price", entry_price)
    stop = _positive("stop_price", stop_price)

    if direction == 1 and stop >= entry:
        raise ValueError("Long stop must be below entry")
    if direction == -1 and stop <= entry:
        raise ValueError("Short stop must be above entry")

    snapshot = account_snapshot(store, mark_prices, account_id)
    account = store.get_account(account_id)
    config = json.loads(account["config_json"])

    decision = {
        "approved": False,
        "asset": asset,
        "side": "LONG" if direction == 1 else "SHORT",
        "entry_price": entry,
        "stop_price": stop,
        "account_snapshot": snapshot,
        "quantity": 0.0,
        "reasons": [],
    }

    if snapshot["equity"] <= 0:
        decision["reasons"].append("non_positive_equity")
        return decision

    if store.get_position(asset) is not None:
        decision["reasons"].append("asset_already_has_open_position")
        return decision

    if snapshot["gross_exposure"] > snapshot["max_gross_exposure"] + 1e-9:
        decision["reasons"].append("existing_exposure_above_limit")
        return decision

    remaining = snapshot["remaining_exposure"]
    if remaining <= 0:
        decision["reasons"].append("portfolio_exposure_limit_reached")
        return decision

    sizing_config = ExecutionConfig(
        risk_fraction=float(config["risk_fraction"]),
        max_gross_leverage=float(config["max_gross_leverage"]),
        taker_fee_rate=float(config["taker_fee_rate"]),
        slippage_bps=float(config["slippage_bps"]),
    )

    sizing = size_position(
        snapshot["equity"], entry, stop, direction, sizing_config
    )

    quantity = min(
        sizing["quantity"],
        remaining / entry,
    )
    if not math.isfinite(quantity) or quantity <= 0:
        decision["reasons"].append("no_available_exposure")
        return decision

    notional = quantity * entry
    decision.update({
        "approved": True,
        "quantity": quantity,
        "gross_exposure": notional,
        "risk_budget": sizing["risk_budget"],
        "risk_per_unit": sizing["risk_per_unit"],
        "planned_stop_risk": quantity * abs(entry - stop),
        "planned_cost_adjusted_risk": quantity * sizing["risk_per_unit"],
        "remaining_exposure_after_entry": max(0.0, remaining - notional),
        "reasons": [],
    })
    return decision
