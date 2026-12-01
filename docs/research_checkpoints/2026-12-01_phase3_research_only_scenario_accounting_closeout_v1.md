# Phase 3 Research-Only Scenario Accounting Closeout V1

**Date:** 2026-12-01  
**Scope:** Frozen Phase 3 five-asset cohort; descriptive / assumption-labelled scenario accounting only  
**Decision basis:** User-approved research-only route recorded in `2026-12-01_phase3_research_only_acceptance_decision_v1.md`

## 1. Purpose and decision

This note consolidates the already completed entry-reference, conditional limit-entry, stop/target OHLC path, target-unfilled follow-up and dependence-aware cluster work. It does not create a new fill model, regenerate candidates, or claim execution-grade validation.

**Disposition:** the current frozen-cohort research-only scenario accounting is sufficient to stop expanding entry/path variants. Preserve the outputs and move to a Phase 3 evidence synthesis / remaining-scope decision. Do not describe this as Gate 2, Gate 3, Gate 4, Gate 5, Gate 6, Gate 7 or Gate 0 acceptance.

## 2. Frozen population and evidence chain

- Five assets: BTC, ETH, SOL, DOGE, AVAX.
- Canonical G0-05 eligible candidate cohort: 2,856 candidates; no regeneration.
- Four families: breakout continuation, failed-breakout reversal, resistance rejection, support rejection.
- Existing frozen artifacts reused:
  - Entry opportunity artifact 15408643862.
  - 1m stop/target path artifact 15412151006.
  - Target-unfilled later-stop follow-up artifact 15447814118.
  - E1/E2 conditional exit-path artifact 15448839765.
  - Combined execution-state ledger artifact 15449003004.
  - Family/asset/side cluster review artifact 15449861660.
- The artifacts and source hashes remain recorded in their individual checkpoint documents and workflow records. This synthesis does not replace them.

## 3. Entry opportunity states

The five methods remain separate:
- E0 immediate 1m reference: 2,856 reference rows.
- E1 signal midpoint: 1,883 touch opportunities, 559 expired without touch, 414 invalidated without touch.
- E2 range boundary: 1,619 touch opportunities, 1,237 expired without touch.
- E3 completed 3m confirmation: 2,428 confirmations, 428 no-confirmation cases.
- E3 completed 5m confirmation: 2,342 confirmations, 514 no-confirmation cases.

E1/E2 touch opportunities are not verified passive fills. Open-through and same-candle touch/invalidation states remain distinct and unresolved. E3 references activate only after completed confirmation.

## 4. Stop/target path scenario accounting

For valid OUTER_OF_BOTH geometry rows, the combined comparison retained distinct denominators:
- E0: 13,964 valid geometry rows; 9,000 stop events (64.45%), 963 target events (6.90%), 4,001 no-barrier/expiry (28.65%).
- E3 3m: 11,937; 6,780 stop (56.80%), 1,039 target (8.70%), 4,118 no-barrier/expiry (34.50%).
- E3 5m: 11,553; 6,407 stop (55.46%), 1,047 target (9.06%), 4,099 no-barrier/expiry (35.48%).
- E1 touch-upper-bound: 5,295; 3,784 stop (71.46%), 236 target (4.46%), 1,275 no-barrier/expiry (24.08%).
- E1 penetration proxy: 4,970; 3,536 stop (71.15%), 230 target (4.63%), 1,204 no-barrier/expiry (24.23%).
- E2 touch-upper-bound: 1,724; 1,290 stop (74.83%), 64 target (3.71%), 370 no-barrier/expiry (21.46%).
- E2 penetration proxy: 1,298; 942 stop (72.57%), 56 target (4.31%), 300 no-barrier/expiry (23.11%).

**Critical denominator warning:** E0/E3 paths start at the reference-entry bar; E1/E2 paths start strictly after the touch candle and are conditional on explicitly optimistic touch/penetration fill proxies. These are not directly comparable method performance rates. Multiple stop/target geometries per candidate are dependent variants, not independent trades.

## 5. Target-unfilled counterfactual

Among 1,089 E0/E3 target-first geometry rows, the conditional scan after the target-touch candle found:
- 989 no later stop touch by the observation-window end (90.82%).
- 99 later stop touches if the target is assumed unfilled (9.09%).
- 1 row with no follow-up window (0.09%).

This is a counterfactual path sensitivity only. It does not assert target non-fill or post-fill stop outcomes.

## 6. Dependence and concentration

The family × asset × side cluster review found mixed-within-cluster outcome proportions:
- E0: 739/2,174 (34.0%).
- E3 3m: 603/1,999 (30.2%).
- E3 5m: 581/1,967 (29.5%).
- E1 touch upper: 201/1,207 (16.7%).
- E1 penetration: 183/1,161 (15.8%).
- E2 touch upper: 50/664 (7.5%).
- E2 penetration: 30/535 (5.6%).

The units are method/scenario × family × asset × side × target-model × overlap-cluster combinations, not unique independent market events. High-mix cells are investigation descriptors, not coin exclusions or strategy rankings. No asset is removed from the five-asset universe.

## 7. What this work establishes — and does not

It establishes reproducible descriptive OHLC opportunity and path-state accounting on the frozen cohort, under explicitly named conditional assumptions. It helps identify where candidate geometry is invalid, where entry is unavailable or ambiguous, and how often path states disagree inside overlap clusters.

It does **not** establish:
- Historical order fills, passive queue position, executable stop/target prices, or exchange trigger behaviour.
- Complete historical order-book replay, latency, market impact, or execution-grade slippage.
- Actual realized PnL, win rate, expectancy, drawdown, profitability, or a preferred strategy.
- Exact historical funding assessment mark/time or account-specific stop-trigger settings.
- Live readiness.

No strategy or entry method is selected. No coin is excluded.

## 8. Remaining limitations and gate status

- G0-07 and G0-09 are accepted as research limitations under the user's explicit approval; they are not technically passed.
- G0-03 exact funding assessment mark/time remains unresolved; existing coverage/integration work is not repeated and candle-close values remain proxies.
- G0-08 historical effective-dated fee/instrument metadata remains incomplete; existing demo snapshot and frozen baseline assumptions are retained without repeating probes.
- Gate 0 remains CONDITIONAL HOLD / not technically passed.
- Gate 1 remains COMPLETE.
- Gates 2+ are not formally closed. This note is not a formal gate closeout.

## 9. Stopping rule and next step

Stop further entry-price, stop/target geometry, broad L2, fee, funding-coverage and trigger-provenance expansion absent a concrete material defect or genuinely new source. The next bounded task is a Phase 3 evidence synthesis and completion-scope decision: list each required research family, what is complete, what remains only because of the accepted research limitations, and whether any additional research-only question could materially change the decision. Do not move to Phases 1, 2, 4 or 5 before Phase 3 is formally closed.

