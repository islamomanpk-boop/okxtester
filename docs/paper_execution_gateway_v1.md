# Paper Execution Gateway V1

## Purpose

The gateway is a strategy-neutral paper-account boundary. It coordinates
risk approval, persisted NEW orders, explicit entry fills, explicit exit
fills, cancellation, and read-only startup recovery inspection.

It does not connect to OKX, receive market data, generate signals, infer
fills from candles, or activate a strategy.

## Mark quote contract

Every asset required by the decision must have a timestamped quote:

```python
mark_prices = {
    "BTC-USDT-SWAP": {
        "price": 65000.0,
        "timestamp": "2026-12-07T04:00:00+00:00",
    }
}
```

Timestamps may be timezone-aware ISO-8601 strings or Unix epoch seconds.
Naive timestamps, missing timestamps, stale marks, and marks more than one
second in the future are rejected. The default maximum age is five seconds.
The threshold is configurable when constructing the gateway.

## Serialization and database boundary

Gateway methods use an OS advisory lock file beside the SQLite database.
This serializes cooperating gateway instances across threads and separate
processes on the same host and local filesystem.

All account mutations must go through the gateway while it is in use.
Direct calls to lower-level store mutation methods bypass the gateway lock
and its mark/risk checks. Do not share the SQLite file across hosts or
network filesystems. This is not a distributed lock.

## Order lifecycle

- `submit_order` creates a NEW order only after risk approval.
- A NEW order is not a fill and does not create a position.
- `record_fill` requires an explicit full fill and rechecks risk at the
  supplied fill price.
- `cancel_order` cancels only an order created by this gateway.
- `record_exit_fill` requires an explicit full exit and a caller-supplied
  funding PnL value; zero must be passed explicitly when independently
  established as zero.
- The store rejects partial fills and partial exits in V1.

The gateway does not determine whether a stop or target was touched. The
caller must provide a valid, externally determined fill price and exit
reason. Candle-path ambiguity, gap execution, slippage, and exact funding
settlement must be resolved by a separately validated execution layer.

## Restart and recovery

`recovery_snapshot()` is read-only. It reports every persisted NEW order
as requiring manual reconciliation. It never assumes an order did or did
not fill and never cancels an order automatically.

After comparing the local ledger with the authoritative source of the
explicit paper execution event, the caller may use `cancel_order` for a
confirmed unfilled order. An ambiguous order remains pending and blocks
new submissions: this is intentional fail-closed behavior.

## Validation

The dedicated GitHub Actions workflow compiles the paper-account modules
and runs the focused account-store, risk, and gateway test suites. Tests
use temporary SQLite databases; no live account, exchange connection, or
market data is used.
