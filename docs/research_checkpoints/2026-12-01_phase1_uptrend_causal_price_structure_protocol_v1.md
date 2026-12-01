# Phase 1 Uptrend / Bullish — Causal Price-Structure Protocol V1

**Decision date:** 2026-12-01  
**Status:** PRE-REGISTERED DESCRIPTIVE PROTOCOL — frozen before Phase 1 label/outcome generation  
**Canonical repository/ref:** `islamomanpk-boop/okxtester@price-action-v1`  
**Assets:** BTC, ETH, SOL, DOGE, AVAX OKX swaps  
**Scope:** Price-structure regime description only; no strategy or profitability testing

## 1. Handoff and authority

The 2026-12-01 Phase 3 restricted research-only closeout is the controlling handoff decision. It closes the bounded descriptive/OHLC scenario scope while explicitly deferring the full Phase 3 execution-validated trading-system programme. Gate 0 remains CONDITIONAL HOLD, not passed; Gates 2–7 remain incomplete as documented. This is not a claim that a Phase 3 trading system is complete.

Phase 1 is now the next research phase under the agreed sequence. This protocol authorizes only the descriptive Phase 1 work defined below. It does not reopen Phase 3, select a Phase 3 strategy, or authorize live trading.

This dated protocol supersedes older project-control wording that still describes Phase 3 as the active descriptive research task or says Phase 1 must remain paused. Historical records remain preserved.

## 2. Research question

What are the observable price-structure characteristics of bullish/uptrend environments across BTC, ETH, SOL, DOGE and AVAX, and how often do meaningful favourable and adverse price excursions occur after a causally available bullish regime label?

The primary objective is to describe regime structure and forward price paths. It is not to find an entry rule or optimize a trading system.

## 3. Frozen source population

Use the five existing canonical 1-minute files:

- `data/market_1m/BTC_USDT_USDT_1m.csv`
- `data/market_1m/ETH_USDT_USDT_1m.csv`
- `data/market_1m/SOL_USDT_USDT_1m.csv`
- `data/market_1m/DOGE_USDT_USDT_1m.csv`
- `data/market_1m/AVAX_USDT_USDT_1m.csv`

The archived Phase 1 preflight passed all five files: BTC 569,125 rows; ETH 569,125; SOL 569,126; DOGE 569,126; AVAX 569,127. It recorded zero duplicate timestamps, zero unexpected 1-minute intervals, valid OHLCV, 569,125 common timestamps and 569,127 union timestamps. Source SHA-256 values are frozen in `reports/phase1_uptrend_research_v1/data_preflight_v1/run_metadata_v1.json` and `phase1_source_input_audit_v1.csv`.

The independent 1M-to-15M/4H aggregation audit passed all ten asset/timeframe comparisons. Reuse those established source/aggregation results; do not repeat the same audit absent a material source change or contradiction.

Build 4H and 1D candles only from complete, epoch-aligned 1-minute intervals. For 4H, require all 240 source candles; for 1D, require all 1,440. Never forward-fill, fabricate, or bridge missing bars. Preserve UTC timestamps and source hashes in run metadata.

## 4. Primary bullish regime definition — 4H price structure

Use a confirmed five-candle swing pivot, defined with two completed 4H candles on each side of the candidate pivot:

- A swing high is confirmed only when its high is strictly greater than the highs of the two preceding and two following complete 4H candles.
- A swing low is confirmed only when its low is strictly less than the lows of the two preceding and two following complete 4H candles.
- Ties do not create a pivot. Do not use a pivot until the second following 4H candle has fully closed.
- Store both the pivot candle timestamp and the later confirmation/availability timestamp. The pivot's historical location must never be mistaken for the time it became knowable.

At each completed 4H candle close, use only pivots whose confirmation timestamps are at or before that close. Compare the two most recent confirmed swing highs and the two most recent confirmed swing lows, ordered by pivot-candle time.

The 4H structure label is:

- **BULLISH_STRUCTURE:** the latest confirmed swing high is strictly higher than the preceding confirmed swing high AND the latest confirmed swing low is strictly higher than the preceding confirmed swing low.
- **NOT_BULLISH_STRUCTURE:** there are at least two confirmed pivots of each type, but both rising conditions are not simultaneously true.
- **INSUFFICIENT_STRUCTURE:** fewer than two confirmed swing highs or fewer than two confirmed swing lows are available.

This is a descriptive structural label, not a buy signal. Do not add EMA, RSI, MACD, volume, funding, volatility, or other indicator filters to the primary definition. Do not tune the two-left/two-right pivot convention after viewing outcome results.

A bullish episode begins at the first 4H close where the label changes into BULLISH_STRUCTURE from either other state. If it remains bullish at consecutive 4H closes, those bars belong to the same episode. A later loss of the label ends the episode. Do not impose an arbitrary minimum episode duration.

## 5. Daily context — separate, not a hidden filter

Calculate the same two-left/two-right confirmed-pivot structure independently on complete 1D candles. Label daily structure using the same higher-high AND higher-low rule.

At each 4H bullish-episode start, attach the latest 1D label that was fully available at or before that timestamp. Daily context is descriptive metadata only; it must not silently remove 4H episodes from the primary population. Report 4H bullish episodes with aligned, non-aligned and insufficient daily context separately.

## 6. Causality and measurement timestamps

The 4H candle is left-labelled, so its close/availability time is its open timestamp plus four hours. The 1D candle close/availability time is its open timestamp plus 24 hours.

For every bullish episode, record:
- the first 4H evaluation close that establishes BULLISH_STRUCTURE;
- the exact confirmation timestamps of the four pivots used in that label;
- the next 1-minute candle open at or after the regime label's availability time, used as the forward-measurement reference;
- any delay to that reference and any missing/incomplete horizon.

No outcome measurement may start at the historical pivot candle if that pivot was not yet confirmed. Do not use future bars to backdate a label.

## 7. Predeclared forward-path descriptions

From the first causally available 1-minute reference price of each bullish episode, describe forward price paths over these fixed horizons:

- 4 hours
- 12 hours
- 24 hours
- 72 hours
- 168 hours (7 days)

For each asset and horizon, report:
- directional close-to-close return;
- maximum favourable excursion (MFE);
- maximum adverse excursion (MAE);
- time to maximum favourable/adverse excursion where available;
- completeness/censoring and data-end coverage.

For the 168-hour path, also report first-passage occurrence and time-to-first-passage for favourable moves of +1%, +2%, +5%, +7% and +10%, and adverse moves of -1%, -2%, -5% and -10%. These are descriptive price-path thresholds, not take-profit/stop-loss proposals. A threshold touch is not a fill or realized return.

Keep every asset separate. Report episode counts and distributions by asset and available chronological segment. Report overlapping episodes and common-calendar clustering explicitly; episode rows and threshold observations are not independent trades. Do not infer statistical significance from raw percentages.

## 8. Required reporting and checks

The study must preserve:
- event-level episode ledger with asset, start/end availability, pivot IDs/timestamps, daily context and completeness flags;
- per-asset and pooled descriptive summaries, with pooled results clearly secondary;
- monthly or quarterly coverage, including partial periods;
- number of insufficient-structure bars and episodes;
- all incomplete/censored forward horizons;
- overlap/dependence counts and concentration by asset/time segment;
- exact source hashes, code revision, protocol revision and workflow provenance.

Synthetic tests must cover strict pivot comparisons, ties, left/right confirmation timing, no-look-ahead, label transitions, incomplete source bars, data-end censoring and first-passage calculations. Reproducibility checks must confirm that labels are unchanged when future data after a given evaluation timestamp is withheld.

If any asset has too few episodes for stable descriptive summaries, report the small sample; do not loosen the pivot rule or add assets to obtain a preferred count.

## 9. Explicit exclusions

This protocol does NOT authorize:
- strategy entries, order simulation, stop/target optimization or parameter sweeps;
- claims of win rate, expectancy, realized R, PnL, profitability, drawdown or live readiness;
- treating MFE, MAE or first-passage threshold touches as executable outcomes;
- fee/funding/L2/account-provenance re-audits already covered by the Phase 3 closeout;
- use of LINK or any asset outside the frozen five-asset universe;
- inspecting or tuning against a reserved out-of-sample set.

Fees and funding are not re-investigated here because this is a gross descriptive price-path study, not a net-performance test.

## 10. Stopping rule and next decision

Stop after the predeclared episode ledger, required summaries, synthetic tests and independent causal checks are complete. Do not add pivot widths, thresholds, or indicator variants to improve the results.

The Phase 1 closeout must state what bullish structure looks like in each asset, how frequently episodes occur, the observed forward-path distributions and limitations, and whether the evidence is adequate to proceed to Phase 2 descriptive research. It must not select a strategy.

**Protocol freeze:** This document is the pre-analysis contract. Any material deviation requires a dated amendment committed before the affected outcome analysis.
