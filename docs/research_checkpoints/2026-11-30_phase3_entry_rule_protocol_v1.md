# Phase 3 Entry-Rule Comparison Protocol V1

**Date:** 2026-11-30  
**Status:** Predeclared research protocol only. No fills, trades, PnL, profitability, or strategy selection are claimed.  
**Cohort:** The existing G0-05 canonical ledger; do not regenerate candidates.

## 1. Frozen population and accounting

Use the exact G0-05 canonical artifact already reviewed (4,947 total dispositions; 2,856 eligible candidates). Keep all four families separate:
- SUPPORT_REJECTION
- RESISTANCE_REJECTION
- BREAKOUT_CONTINUATION (both upper and lower directions)
- FAILED_BREAKOUT_REVERSAL (upper and lower source-boundary directions)

Keep the five assets (BTC, ETH, SOL, DOGE, AVAX), side, boundary side, source event ID, overlap cluster ID, repeated signal group ID, and original disposition. Rejected, expired and censored rows remain in denominator/disposition accounting; they are not converted into eligible signals. Never treat overlapping candidates as independent observations.

The signal is available only at `signal_available_at_ts_ms`. The primary path source is the existing 1-minute OHLCV data. No execution may use a candle whose open timestamp precedes signal availability.

## 2. Four deliberately small entry methods

### E0 — Immediate 1-minute reference

- Activation: signal availability.
- Entry reference: first 1-minute candle open with timestamp >= signal availability.
- Interpretation: market-style OHLC reference, not a verified exchange fill.
- The prior alignment preflight found this same first-eligible timestamp aligns across 1m/3m/5m/15m. Do not repeat a redundant immediate-open timeframe comparison.

### E1 — Signal-candle midpoint pullback

- Frozen level: (signal-candle high + signal-candle low) / 2, using the exact completed 15-minute signal candle.
- Activation: signal availability; never earlier.
- Direction: buy-limit touch test for LONG; sell-limit touch test for SHORT.
- Maximum waiting time: 60 minutes after signal availability.
- This is a touch-opportunity study, not a guaranteed fill model. Report first touch time, touch candle OHLC, whether the order was already marketable at that candle open, and whether the level was crossed by a gap. Do not silently count a touch as a fill.

### E2 — Frozen range-boundary retest

- Frozen level: `frozen_upper_boundary` when `boundary_side=UPPER`; otherwise `frozen_lower_boundary`.
- Activation: signal availability; never earlier.
- Direction: buy-limit touch test for LONG; sell-limit touch test for SHORT.
- Maximum waiting time: 60 minutes after signal availability, capped earlier by any candidate/source expiry.
- Report first touch time, touch candle OHLC, open-through/gap status, and post-touch adverse movement separately. OHLC alone cannot establish queue position, available size, or an actual fill.

### E3 — Completed lower-timeframe confirmation

- Use causally aggregated 3-minute and 5-minute bars built from the same 1-minute source. Keep 3m and 5m results as two labelled variants of this one method.
- First eligible confirmation bar must open at or after signal availability and contain only complete consecutive 1-minute components.
- LONG confirmation: completed bar close > the signal-candle close. SHORT confirmation: completed bar close < the signal-candle close.
- Entry reference: first 1-minute open at or after the confirming 3m/5m close timestamp.
- No partial/in-progress bar may confirm. A missing component minute censors that confirmation interval; do not forward-fill.
- Maximum confirmation wait: 60 minutes after signal availability. No 15m confirmation variant is needed because the source signal itself is already confirmed on 15m.

## 3. Shared order lifecycle and conservative classification

For E1/E2, order activation is the first 1m bar whose open timestamp is >= signal availability. The order expires at the earliest of:
1. signal availability + 60 minutes;
2. the candidate's applicable source expiry (notably the linked 12-hour source-breakout horizon for failed-breakout rows); or
3. the first completed 1m close that invalidates the original family/boundary premise.

Invalidation is family-aware and uses only the frozen boundary:
- SUPPORT_REJECTION / FAILED_LOWER_BREAKOUT LONG: close below the frozen lower boundary.
- RESISTANCE_REJECTION / FAILED_UPPER_BREAKOUT SHORT: close above the frozen upper boundary.
- Upper BREAKOUT_CONTINUATION LONG: close back at/inside the frozen upper boundary.
- Lower BREAKOUT_CONTINUATION SHORT: close back at/inside the frozen lower boundary.

For limit levels:
- A bar range spanning the limit is a **touch opportunity**, not proof of fill.
- If the bar opens through the limit, classify it as **open-through / gap-crossed; fill price unresolved**.
- If both the open and range make the level ambiguous, retain an ambiguity flag; do not infer intrabar order.
- If no touch occurs before expiry/invalidation/data end, classify as no-touch, invalidated, expired, or censored as appropriate.
- No partial-fill assumptions are introduced in this OHLC-only stage.

## 4. Measurements (not strategy PnL)

For each entry method and each family, report:
- Eligible denominator, data-complete denominator, first-touch/confirmation count, no-touch/no-confirmation, expiry, invalidation and censoring.
- Entry delay in minutes from signal availability.
- Reference entry price versus signal close and frozen boundary (absolute and percentage distance).
- Favourable/adverse movement while waiting, measured from the signal availability point using the 1m path.
- For touch methods: touch-only opportunity rate, open-through/gap-crossed rate, and ambiguity rate.
- Post-reference-entry adverse movement over common fixed horizons, with incomplete horizons excluded and counted.
- Breakdown by asset, side, boundary side, signal-candle size group (descriptive only), overlap cluster and repeated-signal group.

Report both raw candidate counts and cluster-aware summaries. Do not treat multiple candidates in one overlap cluster as independent. Do not choose a winner from pooled counts alone.

## 5. Explicit exclusions

This protocol does not:
- claim an OHLC touch is an actual exchange fill;
- estimate maker queue priority, order-book depth, partial fills, spread or market impact;
- set stops, targets, position size, or risk allocation;
- calculate trade PnL, win rate, expectancy, drawdown or profitability;
- change any fee/funding assumptions or repeat their completed audits;
- pass Gate 0, close Gate 2/3, or authorize strategy backtesting/live trading.

After the descriptive entry-opportunity results, stop and review the family/asset/cluster tables before defining any stop/target experiment. Existing execution-engine limitations and the formal Gate 0 conditional hold remain in force.

## 6. Reproducibility requirements

The implementation must record:
- canonical candidate artifact ID and SHA-256;
- exact 1m source paths, Git blob IDs and SHA-256 values;
- script/version hash and run timestamp;
- resampling rule and complete-minute/gap policy;
- fixed 60-minute expiry and family-specific invalidation rules;
- all disposition and ambiguity counts.

Use the same 2,856 eligible candidate IDs for every method. Any missing or mismatched candidate/source join is a hard audit failure, not a silently dropped row.
