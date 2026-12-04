# G0-03 mark-candle-open proxy mode — gated engineering design V1

**Recorded:** 2026-12-04  
**Status:** APPROXIMATE RESEARCH POLICY APPROVED; INITIAL IMPLEMENTATION AND FOCUSED CI PASS RECORDED  
**Scope:** Define the minimum safe contract and test requirements if the research owner later elects to permit an explicitly approximate 4H mark-candle-open funding mode.

## 1. Decision boundary

This document does not approve the proxy, change the engine, authorize historical strategy PnL reruns, or close G0-03/G0-09. The completed local 421-trade audit remains a separate calculation using the 4H `mark_open` candidate. Production currently supports only `exact` and `candle_close_proxy`.

## 2. Proposed mode identity

If approved in a later decision, the new mode name should be exactly:

`mark_candle_open_proxy`

It must remain distinct from:
- `exact`: independently verified exchange settlement mark supplied on each event.
- `candle_close_proxy`: current settlement-minute trade-candle close fallback.

The new mode must never be aliased to either existing mode, and result metadata must preserve the exact mode name.

## 3. Required event input contract

For every funding event, require:
- `funding_time`: integer UTC epoch milliseconds, matching the source candle open timestamp.
- `funding_rate`: finite numeric value within the existing accepted range.
- `mark_price`: finite positive value sourced from the corresponding mark-price candle `open`.
- `mark_price_source`: fixed identifier for the canonical mark-candle dataset.
- `mark_price_interval`: explicit interval, expected `4H` for this candidate.
- `mark_price_field`: exactly `open`.
- `mark_price_timestamp`: integer UTC epoch milliseconds; must equal `funding_time`.
- `mark_price_instrument`: must match the funding instrument.
- `mark_price_source_sha256`: 64-character SHA-256 of the canonical source artifact or manifest.

The loader must fail closed on missing fields, timestamp mismatch, wrong instrument, unsupported interval/field, non-positive price, invalid hash, duplicate event, or non-chronological events. It must not fill, forward-fill, interpolate, or substitute trade OHLC values.

## 4. Output provenance

Every trade/result row using this mode must record:
- `funding_mark_price_mode=mark_candle_open_proxy`
- source identifier and source SHA-256
- candle interval and selected field
- funding event timestamp and matched mark timestamp
- instrument identity
- number of settlements applied

Reports must state that the value is candle-derived and is not proven to be the exchange's exact assessment snapshot.

## 5. Minimum deterministic test matrix

Before any implementation can be considered complete, add tests for:

1. Valid 4H mark-open event is accepted and funding cashflow uses that mark.
2. Missing `mark_price` fails closed.
3. Zero, negative, NaN, and infinite marks fail.
4. Mark timestamp differing by 1 ms fails.
5. Wrong instrument fails.
6. Wrong source hash or malformed hash fails.
7. Wrong interval or field (not 4H/open) fails.
8. Missing mark event in an otherwise complete funding schedule fails.
9. Duplicate and out-of-order funding events fail.
10. Entry-exclusive and exit-inclusive settlement boundary semantics remain unchanged.
11. Standalone execution engine and portfolio backtester produce identical funding cashflows for the same explicit event inputs.
12. Existing `exact` and `candle_close_proxy` tests remain unchanged and continue passing.

Tests must also prove that the new mode cannot silently fall back to the settlement-minute trade-candle close.

## 6. Validation sequence if separately authorized

1. Implement the new mode in the shared validator and execution engine only after explicit policy approval.
2. Add standalone/portfolio parity and negative-path tests.
3. Run focused tests and the existing funding/execution suite.
4. Reconcile the same 421-trade sample against the already recorded local audit using identical trade rows, rate inputs, event boundaries, and source artifact hashes.
5. Report any differences per asset and trade; do not tune strategy parameters.
6. Keep all outputs labelled approximate; no profitability inference.

## 6A. Initial implementation evidence — 2026-12-04

The approved distinct mode has been implemented on branch `g003-account-bill-mark-price-validation-v1`:

- `src/funding_coverage.py`: accepts the new mode only with positive mark, source identifier, 64-character source SHA-256, 4H interval, `open` field, exact timestamp match, and matching instrument.
- `src/execution_engine.py`: consumes the explicitly supplied event mark and returns proxy source/hash/interval/field provenance.
- `src/portfolio_backtester.py`: consumes the same explicit event mark and returns matching provenance.
- `src/test_funding_engine_parity.py`: covers exact mode, legacy candle-close mode, new proxy standalone/portfolio parity, invalid provenance, and missing mark metadata.
- `.github/workflows/g003-mark-candle-open-proxy-tests.yml`: branch/PR-scoped compilation and focused tests.

GitHub Actions run `47390278580` first passed the 5-test focused suite. The expanded regression workflow run `47390586136` then completed successfully on commit `f82a4a2e9ff8ce77d53091018f353920a03cf444`: Python compilation passed and 70 tests passed across funding coverage, standalone execution, portfolio allocation, portfolio backtesting, and funding-engine parity. This is a selected regression suite, not the entire repository suite or the 421-trade reconciliation.

## 7. Current evidence and gate state

- Five user-supplied funding CSV hashes: verified.
- User-side 421-trade funding adjustment audit: `AUDIT_PASS`.
- Definite interior funding events: 137; uncertain exit-boundary events: 2.
- Public 4H mark-open timestamp coverage: 5,940/5,940.
- Exact settlement assessment price: not established.
- Proxy policy: not accepted.
- Engine implementation: not authorized and not changed.
- G0-03/G0-09: OPEN.
- Gate 0: CONDITIONAL HOLD.

## 8. Explicit approval required before code

User approval for a clearly labelled `mark_candle_open_proxy` approximate research input was received on 2026-12-04. Initial implementation and focused CI are recorded above. Broader validation and reconciliation against the already completed 421-trade local audit remain required; the mode must never be represented as the exact OKX settlement assessment price.
