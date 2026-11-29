# G0-08 OKX Instruments WebSocket Capture Protocol V1 — 2026-11-29

## Purpose

Begin collecting future effective-dated public instrument-parameter evidence for the five Phase 3 SWAP instruments. This is a forward-looking capture protocol, not a recovery of historical changes before capture.

## Official API contract reviewed

The official OKX V5 documentation describes the public `instruments` WebSocket channel at `/ws/v5/public`, subscribed with:

```json
{
  "op": "subscribe",
  "args": [{"channel": "instruments", "instType": "SWAP"}]
}
```

The channel sends incremental data when instrument state changes, when trading parameters change, and when listing/expiry times change. The documented parameter-change triggers are `tickSz`, `minSz`, and `maxMktSz`. For SWAP/FUTURES, `lotSz` changes synchronously with `minSz`. The public instruments REST endpoint exposes `upcChg` for upcoming changes, with `param`, `newValue`, and effective time `effTime`.

The channel subscription is instrument-type scoped, not a per-instrument subscription in the documented request. The collector therefore subscribes to SWAP and filters data rows to:
- BTC-USDT-SWAP
- ETH-USDT-SWAP
- SOL-USDT-SWAP
- DOGE-USDT-SWAP
- AVAX-USDT-SWAP

Official reference: https://www.okx.com/docs-v5/en/#websocket-public-channel-instruments-channel

## Capture implementation

- `src/okx_instrument_ws_monitor.py` uses the public, unauthenticated Instruments channel and public REST instruments endpoint only.
- `src/test_okx_instrument_ws_monitor.py` tests payload validation, target filtering, control-event retention, instrument scope and stable raw hashing.
- `.github/workflows/g0-08-instrument-ws-capture.yml` runs offline tests on matching pushes and supports a manually dispatched bounded 30–600 second capture on a GitHub-hosted runner.
- No API keys, account endpoints, order endpoints, VPS modifications or trading actions are involved.
- Each raw WebSocket payload is preserved verbatim inside JSONL with a SHA-256 hash and local UTC receipt timestamp. Subscription/control events and connection lifecycle events are recorded. A fresh per-instrument REST baseline is recorded after each successful subscription/reconnection.
- Connection failures are explicit coverage gaps. Reconnection does not silently bridge missing intervals; a new REST baseline marks the resynchronization point.
- Raw payloads are uploaded as a workflow artifact with 90-day retention when a capture is manually run.

## Interpretation limits

1. No pre-subscription event recovery is claimed.
2. No history is claimed for periods when the WebSocket was disconnected.
3. Local receipt time is not an exchange event timestamp. Preserve any exchange-provided `effTime` in the raw payload and interpret it as the scheduled effective time only where OKX defines it that way.
4. This channel documents changes for `tickSz`, `minSz` and `maxMktSz`; it does not establish historical `ctVal`, `ctMult`, `maxStopSz` or `maxTriggerSz`.
5. A REST baseline is a point-in-time state, not a historical change log. Do not apply it retroactively.
6. A successful test or capture does not close G0-08, G0-07 or Gate 0 by itself.

## Gate disposition

G0-08 remains OPEN. Historical effective-dated instrument metadata and verified fee assumptions remain unresolved. G0-07 contract rounding remains blocked on historical metadata. Gate 0 remains CONDITIONAL HOLD. No Gate 2 execution-resolution comparison, strategy PnL backtest, execution simulation, orders, fills or live trading is authorized.

## First capture procedure

Use the GitHub Actions workflow `G0-08 OKX Instruments WebSocket Capture` and dispatch a bounded five-minute capture. Review the subscription acknowledgement, all five REST baselines, raw message hashes, connection gaps, and the exact instrument IDs before accepting any captured parameter event into the dated evidence ledger.
