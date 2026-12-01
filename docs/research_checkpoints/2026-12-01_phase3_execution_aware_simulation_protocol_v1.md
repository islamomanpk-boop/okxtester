# Phase 3 Execution-Aware Simulation Protocol — V1 (Predeclared)

**Protocol status:** PREDECLARED / NOT YET EXECUTED. This freezes the next bounded test contract. It is not a strategy selection, performance report or Gate 0 acceptance.

## 1. Scope and frozen cohort

- Reuse the exact G0-05 eligible cohort: 2,856 candidate IDs, five assets (BTC, ETH, SOL, DOGE, AVAX), four Phase 3 families.
- Do not regenerate, filter away, or optimize candidates using observed path outcomes.
- Preserve rejected/expired candidate dispositions in cohort accounting; only eligible candidates enter execution scenarios.
- Primary path resolution remains 1m. The 3m/5m methods are completed-bar confirmation references.
- Maximum observation horizon is 240 minutes from simulated entry, capped by source expiry. Missing minutes censor the path; never forward-fill.
- No fees/funding re-audit. Use already documented baseline assumptions only if net-cost arithmetic is later needed; this protocol stage does not calculate PnL.

## 2. Entry activation and order classes

### E0 — immediate 1m reference
- Market-entry proxy is the first 1m open at or after signal availability.
- Apply the existing 2 bps/side slippage assumption only as an explicit model assumption in later price accounting; it is not a measured historical fill.
- Never enter before signal availability.

### E3 — completed 3m / 5m confirmation
- Confirmation must be complete and available before order activation.
- Market-entry proxy is the first 1m open at or after confirmation availability.
- Candidates without confirmation remain NO_CONFIRMATION_WITHIN_60M; do not backfill or substitute another timeframe.

### E1 — signal-candle midpoint; E2 — frozen range-boundary retest
- Treat the reference level as a resting limit-order hypothesis, active only after signal availability.
- Cancel at the earliest of 60 minutes, source expiry, or already-defined family-aware invalidation.
- Run three separately labelled limit-fill scenarios:
  1. UNFILLED_LOWER_BOUND: no passive limit touch is assumed filled.
  2. TOUCH_UPPER_BOUND: a clean OHLC touch is assumed filled at the limit price; explicitly optimistic and not execution evidence.
  3. PENETRATION_PROXY: require price to trade strictly through the limit during an eligible 1m candle; assume fill at the limit price for sensitivity only. This is still not queue/liquidity evidence.
- The touch/penetration scenarios exclude OPEN_THROUGH_LIMIT and TOUCH_AND_INVALIDATION_SAME_BAR; those remain separate unresolved states.
- OPEN_THROUGH_LIMIT remains a separate state; do not silently count it as a passive fill. Report as marketable-at-open / execution-unknown.
- TOUCH_AND_INVALIDATION_SAME_BAR is AMBIGUOUS_ENTRY and excluded from baseline fill count; do not infer which occurred first.
- Preserve exact NONE, OPEN_THROUGH_LIMIT and TOUCH_AND_INVALIDATION_SAME_BAR counts from the source opportunity artifact.

## 3. Stop and target treatment

- Use only predeclared stop/target geometries in the frozen path artifact. No outcome-driven parameter changes.
- Stop trigger is an OHLC proxy, not a claim about OKX trigger-price source. If the 1m open is already beyond the stop, classify STOP_GAP and use the adverse open as modelled trigger reference before the existing slippage assumption. Otherwise use the stop level as trigger reference.
- Exact stop-open touch remains distinct from strict gap-through and ordinary intrabar touch.
- Target limit touch is not a confirmed fill. Preserve TARGET_TOUCH_UNVERIFIED and TARGET_OPEN_THROUGH_UNVERIFIED. For sensitivity, keep two target scenarios separate: TARGET_TOUCH_UPPER_BOUND assumes a clean first touch fills at the limit (optimistic); TARGET_UNFILLED_COUNTERFACTUAL leaves the order unfilled and continues scanning strictly after the target-touch candle. Open-through target events remain unresolved and are not silently filled.
- If stop and target are both touched in one 1m candle, classify SAME_BAR_BARRIER_AMBIGUITY. Do not infer intrabar order. If needed, report stop-first and target-first as separate bounds; neither is the observed sequence.
- Do not assume a stop touch executes at stop price, or a target touch fills at target price, outside explicitly named proxy scenarios.

## 4. Lifecycle, expiry and censoring

- Orders cannot activate before signal/confirmation availability.
- Pending E1/E2 limits cancel on timeout, source expiry or family-aware invalidation; record the cancellation reason.
- After modelled entry, stop/target observation ends at 240 minutes or source expiry, whichever comes first.
- Missing-minute gaps, source-end truncation and no-follow-up-window cases are explicit censor states; do not bridge gaps.
- Target-unfilled follow-up starts strictly after the target-touch candle.

## 5. Required output states

Entry: MARKET_REFERENCE_ENTRY_PROXY; CONFIRMATION_ENTRY_PROXY; LIMIT_TOUCH_UPPER_BOUND; LIMIT_PENETRATION_PROXY; UNFILLED_LIMIT; OPEN_THROUGH_LIMIT_UNVERIFIED; AMBIGUOUS_ENTRY; INVALIDATED; EXPIRED; NO_CONFIRMATION.

Exit/path: STOP_TOUCH_UNVERIFIED; STOP_OPEN_TOUCH_UNVERIFIED; STOP_GAP; TARGET_TOUCH_UPPER_BOUND; TARGET_UNFILLED_COUNTERFACTUAL; TARGET_OPEN_THROUGH_UNVERIFIED; SAME_BAR_BARRIER_AMBIGUITY; NO_BARRIER_BY_HORIZON; EXPIRED; DATA_GAP_CENSORED; SOURCE_END_CENSORED.

Every output row must carry candidate ID, source event ID, asset, family, side, entry method, fill scenario, stop model, target model, activation timestamp, reference/trigger price, event timestamp, expiry/censor reason, overlap cluster and repeated-signal group.

## 6. Synthetic acceptance tests before market-data execution

1. No fill/entry before signal availability.
2. E1/E2 order expires at earliest applicable timeout, source expiry or invalidation.
3. Touch-only and strict penetration are separate; exact equality is not penetration.
4. Open-through limit is not silently promoted to passive fill.
5. Same-candle entry touch plus invalidation is ambiguous.
6. Stop open-gap, exact stop-open touch and ordinary stop touch are distinct.
7. Target open-through and ordinary target touch are distinct and remain fill-unverified.
8. Stop and target in same candle produce ambiguity, not inferred order.
9. Missing minute censors rather than forward-fills.
10. Target-unfilled follow-up starts on next minute, not within target-touch candle.
11. Candidate IDs, family, asset and overlap-cluster identity remain unchanged.
12. Duplicate geometry variants do not become independent trade counts.

## 7. Reporting and decision gates

- Report scenario counts and conditional denominators separately by entry method, family, asset, side and overlap cluster.
- Show fill-scenario sensitivity side-by-side; do not choose the most favourable scenario.
- No PnL, win rate, expectancy, drawdown, profitability claim, strategy ranking or strategy selection in the first protocol-validation run.
- A successful synthetic test run validates implementation semantics only. It does not validate historical execution or close G0-07/G0-09.
- Historical L2 completeness, queue position, liquidity, exchange stop trigger source and exact execution semantics remain unresolved. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 remain not formally closed.

**Decision after synthetic validation:** if the contract passes, run bounded scenario accounting on the frozen cohort and inspect whether execution uncertainty materially changes which candidate families can be evaluated. If not, stop expanding the model and record the limitation rather than chasing unavailable historical evidence.


## 8. Synthetic contract validation result — 2026-12-01

The pure execution-contract primitives passed **16/16 synthetic tests** in GitHub Actions [run 46568541366](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568541366). This covers activation timing, earliest expiry, touch versus penetration, open-through limit, same-bar invalidation, stop gap/open touch, target touch/open-through, same-bar barrier ambiguity and missing-minute censoring.

Implementation: research/phase3_execution_contract_primitives_v1.py; tests: tests/test_phase3_execution_contract_primitives_v1.py; workflow: .github/workflows/phase3-execution-contract-synthetic-tests.yml. Full validation note: docs/research_checkpoints/2026-12-01_phase3_execution_contract_synthetic_validation_v1.md.

**Important:** only pure state-classification primitives have been validated. The frozen-cohort execution scenario accounting has not yet been run. No historical fill/execution fidelity or profitability is established.
