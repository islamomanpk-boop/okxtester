# OKX Paper Market Data Adapter V1

## Scope

`src/okx_paper_market_data_adapter.py` contains strict, read-only parsers for
OKX public WebSocket messages. It does not open a socket, persist data, create
orders, infer fills, or activate a strategy.

## Confirmed 1m candles

- Accepts only messages whose `arg.channel` is exactly `candle1m`.
- Reads the instrument from `arg.instId`.
- Uses OKX candle row fields: `ts, o, h, l, c, vol, volCcy, volCcyQuote,
  confirm`.
- Returns only rows with `confirm=1`; `confirm=0` partial updates are ignored.
- Candle timestamps remain Unix milliseconds at candle-open time, matching
  `execution_engine`.
- Validates minute alignment, positive finite OHLC, OHLC consistency, and
  non-negative finite volumes.
- Does not forward-fill, synthesize, or repair missing candles.

`ConfirmedCandle1mStream` additionally requires exactly 60,000 ms between
successive confirmed candles for each instrument. Duplicate, out-of-order,
and missing-minute messages raise an error and do not advance stream state.
After a gap, callers must reconcile/backfill from an authoritative source
before starting a new stream instance. No execution decision should consume
a discontinuous series.

## Mark-price quotes

`parse_mark_price_message` accepts only `mark-price` messages and returns
quotes keyed by OKX instrument ID in the gateway shape:

```python
{
    "BTC-USDT-SWAP": {
        "price": 65000.0,
        "timestamp": 1800000000.123,
    }
}
```

OKX millisecond exchange timestamps are converted to Unix epoch seconds.
The gateway remains responsible for applying its configured freshness and
future-timestamp limits. This parser does not substitute local receive time
for exchange time.

## Deliberate V1 boundaries

- No WebSocket client or automatic reconnect.
- No REST backfill, gap repair, or durable candle store.
- Builds UTC-aligned 15m/4h/1d candles from contiguous confirmed 1m input.
- Each aggregate includes `ts` (bucket open) and `available_at` (bucket close); it is emitted only after all source minutes are accepted.
- No strategy signals, order submission, or fill inference.
- No claim that a parsed candle stream is complete beyond the continuity
  observed by one in-memory stream instance.

## Validation

The adapter tests are offline and deterministic. They cover confirmed versus
partial candles, message/channel shape, OHLC and volume validation, timestamp
normalization, mark-price normalization, and duplicate/out-of-order/gap
rejection including atomic batch failure.
