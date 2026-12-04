# G0-03 mark-open proxy versus production engine contract gap V1

**Recorded:** 2026-12-04  
**Status:** GAP CONFIRMED; USER APPROVED DISTINCT APPROXIMATE MODE; INITIAL IMPLEMENTATION AND FOCUSED CI PASS  
**Scope:** Reconcile the already completed user-side 421-trade funding adjustment audit with the current shared production funding engine.

## 1. Existing user-side funding adjustment evidence

The user already supplied the five historical funding-rate CSVs and ran the funding adjustment audit locally in Termux. Do not request those same files again.

- Five source CSV SHA-256 hashes match the committed manifest.
- The trade-level script returned `AUDIT_PASS`.
- Input trade rows: 3,063.
- Selected completed primary trades: 421 (BTC 78, ETH 84, SOL 77, DOGE 78, AVAX 104).
- Definite interior settlement events: 137.
- Entry-boundary events: 0.
- Exit-boundary uncertain events: 2 (BTC).
- Definite funding adjustment: +3.4041261 USDT.
- Net before funding: -136.2524173 USDT.
- Net after definite funding: -132.8482912 USDT.
- Including both uncertain exit-boundary events: funding adjustment +3.4374497 USDT; net -132.8149676 USDT.

This audit applied the 4H `mark_open` candidate proxy to the 421 selected trades. It is a completed local research audit, not a production engine mode acceptance.

## 2. Production engine contract inspected

At the current audited repository base:

- `src/funding_coverage.py` validates `mark_price_mode` against only `exact` and `candle_close_proxy`.
- `src/execution_engine.py` uses an explicit event `mark_price` when supplied. If it is absent, it falls back to the settlement-minute 1M trade-candle `close` only when mode is `candle_close_proxy`.
- `src/test_funding_engine_parity.py` verifies standalone/portfolio parity for `exact` and `candle_close_proxy`; it does not test a `mark_candle_open_proxy` mode.
- The real-input contract integration checkpoint records `mark_price_mode=candle_close_proxy` and `exact_mark_price_available=false`.

Therefore the completed Termux 421-trade `mark_open` adjustment audit and the currently implemented production `candle_close_proxy` fallback are **not the same price-input policy**. Do not conflate them.

## 3. Evidence already available for the mark-open candidate

The full-window public mark-price audit recorded:
- 5,940/5,940 funding timestamps matched 4H mark-candle opening timestamps.
- All returned 4H mark candles were confirmed; no missing rows or gaps.
- On the 60-point cross-resolution sample, 1M mark-candle open equalled 4H mark-candle open at every sampled timestamp.
- Across 5,940 events, 4H mark-open versus trade 1M open had mean absolute difference 0.650 bps; versus trade 1M close it was 7.514 bps.

This supports `mark_open` as the best-supported **public candle-derived proxy candidate** in the audited window. It does not establish exact exchange assessment price or timing.

## 4. Required separation of claims

| Claim | Disposition |
|---|---|
| Five funding-rate source files verified against hashes | PASS |
| 421-trade local funding adjustment using 4H mark-open proxy | PASS |
| Full-window 4H mark-open timestamp coverage | PASS |
| Exact OKX settlement mark proven | NOT ESTABLISHED |
| Production engine supports explicit `mark_candle_open_proxy` mode | NO |
| Production engine parity tested for mark-open mode | NO |
| Funding proxy policy accepted | NOT ACCEPTED |

The positive funding adjustment in this all-SHORT sample is an observed result for these trades and inputs only. It must not be generalized to other sides, periods, or strategies. The sample remains net negative after the definite funding adjustment. No profitability conclusion follows.

## 5. Safe next engineering sequence — gated, not yet authorized

Before implementing any engine change:

1. Obtain explicit research-policy approval for whether `mark_candle_open_proxy` is an acceptable approximate mode, distinct from `exact`.
2. Define the event schema/provenance precisely: source dataset hash, mark candle interval, selected field `mark_open`, exact timestamp key, instrument identity, and proxy label.
3. Add fail-closed contract validation for the new mode; never silently route it through `candle_close_proxy`.
4. Add standalone and portfolio engine parity tests for the new mode, including missing mark, non-positive mark, timestamp mismatch, wrong instrument/source hash, and entry-exclusive/exit-inclusive boundary cases.
5. Run an independently reproducible, read-only reconciliation against the same 421-trade sample only if its input and output artifacts can be supplied safely and their hashes recorded. Do not upload private account data.
6. Keep `exact` reserved for independently verified settlement marks. Keep the public mark-open mode explicitly approximate in every report.

Initial engine support for the separately approved `mark_candle_open_proxy` mode is now implemented on the research branch, with focused parity and fail-closed tests passing in GitHub Actions run `47390278580`. This implementation does not change strategy parameters or alter the previously completed 421-trade historical result. Full-suite validation and independent 421-trade engine reconciliation remain outstanding.

## 6. Gate disposition

- User-supplied five-asset funding source and trade-level audit: **PASS / COMPLETED**.
- Public 4H mark-open candidate coverage: **PASS for timestamp coverage**.
- Production engine mark-open mode: **INITIAL IMPLEMENTATION PRESENT; FOCUSED CI PASS; BROADER VALIDATION OPEN**.
- Exact settlement fidelity: **NOT PROVEN**.
- G0-03 / G0-09: **OPEN**.
- Gate 0: **CONDITIONAL HOLD**.
- No strategy PnL backtest, tuning, Gate 2 completion, or Phase 1 handoff is authorized by this note.
