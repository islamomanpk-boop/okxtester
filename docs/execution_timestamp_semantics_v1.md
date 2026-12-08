# Execution Timestamp Semantics V1

## Current historical simulator contract

`execution_engine.simulate_trade` consumes 1-minute candles whose `ts`
is the candle-open timestamp in Unix milliseconds.

- `entry_time` is the selected entry candle's open timestamp. The simulator
  models entry at that candle's open, with configured adverse slippage.
- For stop/target exits, the simulator evaluates the candle OHLC and records
  `exit_time` as that candle's open timestamp. This is a modeled event-time
  convention, not proof of the exact intrabar execution instant.
- For end-of-data exits, `exit_time` is the final candle's open timestamp,
  while the modeled close fill uses that candle's close.
- Funding currently uses the interval `(entry_time, exit_time]`. Therefore,
  funding inclusion follows these existing timestamp conventions.

## Paper-engine implication

Do not interpret the historical simulator's `exit_time` as the time an
exit became observable to a live/paper process. A confirmed 1-minute candle
is only available after its close; the exact intrabar stop/target hit time
cannot be recovered from OHLC alone.

Any future paper integration should represent execution/event time and
observation/availability time separately, and explicitly define funding
settlement treatment at candle boundaries. It must not silently change
`exit_time`, the funding interval, or historical results. This document
does not authorize strategy activation, automatic fills, or live trading.
