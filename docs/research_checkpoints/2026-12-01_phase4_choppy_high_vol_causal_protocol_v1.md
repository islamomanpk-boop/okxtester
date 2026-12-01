# Phase 4 Choppy / High-Volatility — Causal Descriptive Protocol V1

**Protocol freeze date:** 2026-12-01  
**Status:** FROZEN BEFORE PHASE 4 OUTCOME ANALYSIS  
**Branch:** `price-action-v1`  
**Scope:** descriptive market-regime research only

## 1. Authorization and roadmap context

Phase 2 is closed at restricted descriptive scope under `docs/research_checkpoints/2026-12-01_phase2_downtrend_research_only_closeout_v1.md`. Phase 4 is next in the agreed research sequence. Phase 3 remains closed only at restricted descriptive/OHLC scenario scope; its full execution-validated trading-system programme is deferred. Gate 0 remains CONDITIONAL HOLD / NOT PASSED.

This protocol authorizes only the descriptive work defined here. It does not authorize strategy entries, trade simulation, stop/target design, optimization, PnL or profitability claims.

## 2. Research question

What are the observable price-structure and volatility characteristics of choppy/high-volatility environments across BTC, ETH, SOL, DOGE and AVAX, and how do price paths behave after a causally available choppy/high-volatility regime label?

The objective is to isolate non-directional, high-volatility periods rather than equate every non-trending bar with a choppy market. The regime definition is fixed below before outcome inspection.

## 3. Frozen source population

Reuse the five canonical 1-minute files already preflighted for Phases 1 and 2:

- `data/market_1m/BTC_USDT_USDT_1m.csv`
- `data/market_1m/ETH_USDT_USDT_1m.csv`
- `data/market_1m/SOL_USDT_USDT_1m.csv`
- `data/market_1m/DOGE_USDT_USDT_1m.csv`
- `data/market_1m/AVAX_USDT_USDT_1m.csv`

Reuse the frozen SHA-256 values, row counts and coverage in `reports/phase1_uptrend_research_v1/data_preflight_v1/run_metadata_v1.json`. Verify hashes before the Phase 4 run. Do not repeat source or 1M-to-15M/4H aggregation audits unless a source hash changes or a concrete contradiction is found.

Build complete epoch-aligned 4H and 1D bars from exactly 240 and 1,440 1M rows respectively. Never forward-fill, fabricate or bridge missing bars. Preserve UTC timestamps.

## 4. Causal directional-structure context

Use the frozen strict five-candle swing-pivot convention: two completed 4H candles on each side; strict high/low comparisons; ties do not qualify; pivot becomes usable only after the second right-hand candle closes.

At each completed 4H close, use only confirmed pivots and compare the two latest swing highs and two latest swing lows, ordered by pivot-candle time:

- **BULLISH_STRUCTURE:** latest high is higher AND latest low is higher.
- **BEARISH_STRUCTURE:** latest high is lower AND latest low is lower.
- **NEUTRAL_STRUCTURE:** at least two confirmed highs and lows exist, but neither the bullish nor bearish pair of conditions is simultaneously true.
- **INSUFFICIENT_STRUCTURE:** fewer than two confirmed highs or fewer than two confirmed lows exist.

This four-state classification is descriptive context. It does not by itself define the Phase 4 regime.

## 5. Frozen choppiness and high-volatility definition

Calculate the following from completed 4H candles only:

### 5.1 24-bar directional efficiency ratio

Use the latest 25 completed 4H closes, giving 24 close-to-close changes:

[
ER_t = \frac{|C_t-C_{t-24}|}{\sum_{i=t-23}^{t}|C_i-C_{i-1}|}
]

If the denominator is zero, define (ER_t=0). Lower values indicate less net directional displacement relative to total absolute movement.

The fixed choppiness threshold is **ER <= 0.25**. Do not tune this threshold after inspecting forward outcomes.

### 5.2 24-return realized volatility

Calculate the population standard deviation (ddof=0) of the latest 24 completed 4H log returns:

[
r_i = \ln(C_i/C_{i-1}), \qquad RV_t = std_{ddof=0}(r_{t-23},\ldots,r_t)
]

For each current (RV_t), calculate the 75th percentile using linear interpolation from the **previous 540 completed RV observations only**, excluding the current observation. These 540 prior 4H observations represent a 90-day reference history. The current high-volatility condition is:

[
RV_t \ge Q_{0.75}(RV_{t-540},\ldots,RV_{t-1})
]

If 540 prior RV observations are unavailable, label the volatility condition as INSUFFICIENT_HISTORY; do not shorten the lookback or backfill the threshold.

### 5.3 Primary Phase 4 regime label

A completed 4H bar is **CHOPPY_HIGH_VOL** only when all three conditions are true at that close:

1. structure state is NEUTRAL_STRUCTURE;
2. (ER_t \le 0.25);
3. (RV_t) is at or above the trailing prior-540-observation 75th percentile.

All other bars are NOT_CHOPPY_HIGH_VOL, except bars without the required structure or volatility history, which are separately marked INSUFFICIENT_HISTORY for diagnostics and cannot start an episode.

An episode begins at the first available 4H close where CHOPPY_HIGH_VOL becomes true. Consecutive qualifying bars remain one episode; the first non-qualifying or insufficient bar ends it. Do not impose a minimum duration.

Store each episode's structure state, ER, current RV, trailing RV threshold, percentile rank, pivot provenance, 4H label availability and next-1M reference.

## 6. Daily context — separate, not a hidden filter

Calculate the same four-state confirmed-pivot structure independently on complete 1D bars. At each 4H Phase 4 episode start, attach the latest fully available 1D state. Daily context is reporting metadata only and must not filter the primary episode population.

Do not add daily volatility or daily trend filters to the primary Phase 4 label.

## 7. Causality and forward-path descriptions

The 4H bar is left-labelled; availability is open timestamp plus four hours. Start forward measurement from the next 1M open at or after that availability timestamp. Never backdate a label to an earlier pivot or use an unconfirmed pivot.

Use fixed horizons of 4h, 12h, 24h, 72h and 168h (7 days). For each asset and horizon report:
- signed close-to-close return;
- maximum upside excursion from reference;
- maximum downside excursion from reference;
- total observed high-low range as a percentage of reference;
- time to maximum upside/downside excursion;
- complete/incomplete horizon status and observed minutes.

For the 168-hour path, report first-passage occurrence and time for upward +1%, +2%, +5%, +7%, +10% and downward -1%, -2%, -5%, -10% moves. Keep upward and downward thresholds separate; this regime has no assumed trade direction. A 1M candle touching both sides does not reveal intrabar ordering. Threshold touches are not fills or realized returns.

Report ER, RV, trailing RV threshold and RV percentile at each episode start and descriptive distributions by asset. Report daily context separately. Include monthly, quarterly and ISO-week coverage, partial periods, insufficient-structure and insufficient-volatility-history bars/runs, incomplete horizons, and cross-asset overlap/dependence. Per-asset summaries are primary; pooled summaries are secondary and must carry an explicit dependence warning.

## 8. Required tests and independent checks

Synthetic tests must cover:
- strict pivot comparisons, ties and causal confirmation timestamps;
- four-state directional structure classification;
- ER calculation, zero denominator and the exact 0.25 boundary;
- 24-return population standard deviation;
- trailing 540-observation percentile excluding the current observation;
- insufficient-history handling;
- regime transition/episode boundaries;
- withholding future data does not change any past label or threshold;
- next-1M reference timing, incomplete horizons and first-passage boundaries;
- upward/downward excursions and no assumed intrabar ordering.

Before accepting the descriptive outputs, independently reconstruct the Phase 4 episode labels from the frozen raw 1M inputs with a separate implementation and independently reproduce the 168h summary/first-passage roll-ups.

## 9. Explicit exclusions

This protocol does NOT authorize:
- strategy entries, order simulation, stop/target optimization or parameter sweeps;
- claims of win rate, expectancy, realized R, PnL, profitability, drawdown or live readiness;
- interpreting excursion sizes as capturable returns;
- fee/funding/L2/account-provenance re-audits already covered by existing project work;
- LINK or assets outside the frozen five-asset universe;
- inspecting or tuning against a reserved out-of-sample set.

No EMA, RSI, MACD or other indicator filter is added. ER and realized volatility are fixed descriptive price-derived measurements for regime classification, not trade signals.

## 10. Stopping rule and next decision

Stop after the frozen episode ledger, required summaries, synthetic tests, independent detector reconstruction and independent summary checks are complete. Do not add alternative ER thresholds, volatility windows, percentile cutoffs or indicator variants after seeing outcomes.

The Phase 4 closeout must describe regime frequency, duration, price-path distributions, volatility and efficiency characteristics, daily context, chronological coverage, dependence and limitations. It must decide whether the evidence is adequate to proceed to Phase 5 Transition/Expansion descriptive research. It must not select a strategy.

**Protocol freeze:** Any material deviation requires a dated amendment committed before the affected outcome analysis.
