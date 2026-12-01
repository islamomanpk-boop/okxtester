# Phase 2 Downtrend — Causal Price-Structure Descriptive Protocol V1

**Protocol freeze date:** 2026-12-01  
**Status:** FROZEN BEFORE PHASE 2 OUTCOME ANALYSIS  
**Branch:** `price-action-v1`  
**Scope:** descriptive market-structure research only

## 1. Authorization and relationship to prior phases

Phase 1 is closed at restricted descriptive price-structure scope under `docs/research_checkpoints/2026-12-01_phase1_uptrend_research_only_closeout_v1.md`. Phase 2 is the next phase in the agreed sequence.

Phase 3 remains closed only at restricted descriptive/OHLC scenario scope; its full execution-validated trading-system programme is deferred. Gate 0 remains CONDITIONAL HOLD / NOT PASSED.

This protocol authorizes only the Phase 2 descriptive work defined here. It does not authorize strategy entries, stops, targets, optimization, PnL or profitability claims.

## 2. Research question

What are the observable price-structure characteristics of bearish/downtrend environments across BTC, ETH, SOL, DOGE and AVAX, and how often do meaningful favourable downward and adverse upward price excursions occur after a causally available bearish regime label?

The primary objective is to describe bearish structure and subsequent price paths, not to find or validate a short-selling strategy.

## 3. Frozen source population

Reuse the five canonical 1-minute files already preflighted for Phase 1:

- `data/market_1m/BTC_USDT_USDT_1m.csv`
- `data/market_1m/ETH_USDT_USDT_1m.csv`
- `data/market_1m/SOL_USDT_USDT_1m.csv`
- `data/market_1m/DOGE_USDT_USDT_1m.csv`
- `data/market_1m/AVAX_USDT_USDT_1m.csv`

Reuse the frozen SHA-256 values, row counts and coverage recorded in `reports/phase1_uptrend_research_v1/data_preflight_v1/run_metadata_v1.json`. Do not repeat the source preflight or 1M-to-15M/4H aggregation audit unless a source hash changes or a concrete contradiction is found. Verify the source hashes before the Phase 2 run and record them in Phase 2 run metadata.

Build 4H and 1D candles only from complete, epoch-aligned 1-minute intervals: 240 source minutes for 4H and 1,440 for 1D. Never forward-fill, fabricate or bridge missing bars. Preserve UTC timestamps.

## 4. Primary bearish regime definition — 4H price structure

Use the same confirmed five-candle pivot convention as Phase 1, with two completed 4H candles on each side of a candidate pivot:

- A swing high is confirmed only when its high is strictly greater than the highs of the two preceding and two following complete 4H candles.
- A swing low is confirmed only when its low is strictly less than the lows of the two preceding and two following complete 4H candles.
- Ties do not create pivots.
- Do not use a pivot until the second following 4H candle has fully closed.
- Store both the pivot candle timestamp and the later confirmation/availability timestamp.

At each completed 4H candle close, use only pivots whose confirmation timestamps are at or before that close. Compare the two most recent confirmed swing highs and the two most recent confirmed swing lows, ordered by pivot-candle time.

The 4H structure label is:

- **BEARISH_STRUCTURE:** the latest confirmed swing high is strictly lower than the preceding confirmed swing high AND the latest confirmed swing low is strictly lower than the preceding confirmed swing low.
- **NOT_BEARISH_STRUCTURE:** at least two confirmed pivots of each type are available, but both falling conditions are not simultaneously true.
- **INSUFFICIENT_STRUCTURE:** fewer than two confirmed swing highs or fewer than two confirmed swing lows are available.

This is a descriptive structural label, not a short signal. Do not add EMA, RSI, MACD, volume, funding, volatility or other indicator filters. Do not tune the two-left/two-right pivot convention after viewing Phase 2 outcome results.

A bearish episode begins at the first 4H close where the label changes into BEARISH_STRUCTURE from either other state. Consecutive bearish bars belong to the same episode. A later loss of the label ends the episode. Do not impose an arbitrary minimum duration.

## 5. Daily context — separate, not a hidden filter

Calculate the same strict two-left/two-right confirmed-pivot structure independently on complete 1D candles. Daily structure is **BEARISH_STRUCTURE**, **NOT_BEARISH_STRUCTURE**, or **INSUFFICIENT_STRUCTURE** using the same lower-high AND lower-low rule.

At each 4H bearish-episode start, attach the latest 1D label fully available at or before that timestamp. Daily context is descriptive metadata only; it must not remove episodes from the primary population. Report aligned, non-aligned and insufficient daily context separately.

## 6. Causality and measurement timestamps

4H candles are left-labelled; close/availability is open timestamp plus four hours. 1D close/availability is open timestamp plus 24 hours.

For every bearish episode, record:
- first 4H evaluation close establishing BEARISH_STRUCTURE;
- pivot candle timestamps and confirmation/availability timestamps for the four pivots used;
- next 1-minute candle open at or after the regime label availability time, used as the forward-measurement reference;
- delay to that reference, missing reference and incomplete/censored horizon flags.

Never backdate a label to the historical pivot candle. No outcome measurement may begin before the bearish label was causally available.

## 7. Predeclared directional forward-path descriptions

From the first causally available 1-minute reference open, measure horizons of 4h, 12h, 24h, 72h and 168h (7 days).

Use a consistent short-direction sign convention so **positive values represent favourable downward movement**:

- directional close return = (reference price - horizon close) / reference price;
- favourable excursion (MFE) = (reference price - minimum low in the horizon) / reference price;
- adverse excursion (MAE) = (maximum high in the horizon - reference price) / reference price.

Report the signed convention explicitly. These are gross OHLC path descriptions, not trade returns.

For each asset and horizon report episode count, complete-horizon count, median and distribution summaries for directional close return, MFE and MAE, excursion timing where available, and completeness/censoring.

For the 168-hour path, report first-passage occurrence and time-to-first-passage for favourable downward moves of -1%, -2%, -5%, -7% and -10% from the reference price, and adverse upward moves of +1%, +2%, +5% and +10%. Express the favourable downward thresholds as positive magnitudes in the report while preserving the actual price direction. A touch is not a fill, realized return or stop/target proposal.

Keep each asset separate. Report chronological coverage, partial periods, overlap and common-calendar clustering. Episode rows and threshold observations are not independent trades; do not infer statistical significance from raw percentages.

## 8. Required reporting and checks

Preserve:
- event-level bearish episode ledger with asset, start/end availability, pivot IDs/timestamps, daily context and completeness flags;
- per-asset descriptive summaries, with pooled results clearly secondary;
- monthly, quarterly and ISO-week coverage, including partial periods;
- insufficient-structure bar counts and episode counts;
- incomplete/censored forward horizons;
- cross-asset overlap/dependence and chronological concentration;
- exact source hashes, code/protocol revisions and workflow provenance.

Synthetic tests must cover strict pivot comparisons, ties, left/right confirmation timing, no-look-ahead, bearish label transitions, incomplete source bars, data-end censoring, directional return sign convention and first-passage calculations. Withholding all future data after a given evaluation timestamp must not change any past label.

If any asset has too few episodes for stable descriptive summaries, report the small sample; do not loosen the pivot rule or add assets.

## 9. Explicit exclusions

This protocol does NOT authorize:
- strategy entries, order simulation, stop/target optimization or parameter sweeps;
- claims of win rate, expectancy, realized R, PnL, profitability, drawdown or live readiness;
- treating MFE, MAE or first-passage touches as executable outcomes;
- repeated fee/funding/L2/account-provenance audits already covered by existing project work;
- LINK or assets outside the frozen five-asset universe;
- inspecting or tuning against a reserved out-of-sample set.

Fees and funding are not part of this gross descriptive price-path study.

## 10. Stopping rule and next decision

Stop after the frozen bearish episode ledger, required summaries, synthetic tests, independent detector check and summary arithmetic checks are complete. Do not add pivot widths, thresholds or indicator variants to improve the results.

The Phase 2 closeout must describe bearish structure by asset, episode frequency/duration, directional forward-path distributions, daily context, chronological coverage and dependence, and limitations. It must decide whether the evidence is adequate to proceed to Phase 4 descriptive research. It must not select a strategy.

**Protocol freeze:** This document is the Phase 2 pre-analysis contract. Any material deviation requires a dated amendment committed before the affected outcome analysis.
