# Phase 5 Transition / Expansion — Causal Descriptive Protocol V1

**Protocol freeze date:** 2026-12-01  
**Status:** FROZEN BEFORE PHASE 5 OUTCOME ANALYSIS  
**Branch:** `price-action-v1`  
**Scope:** descriptive market-regime research only

## 1. Authorization and roadmap context

Phases 1, 2 and 4 are closed at restricted descriptive price-structure/regime scope. Phase 3 is closed only at restricted descriptive/OHLC scenario scope; its full execution-validated trading-system programme remains deferred. Gate 0 remains CONDITIONAL HOLD / NOT PASSED.

Phase 5 is the final descriptive regime phase in the agreed roadmap. This protocol authorizes only the work defined below. It does not authorize strategy entries, order simulation, stop/target design, optimization, PnL or profitability claims.

## 2. Research question

How often do the five frozen OKX swap markets transition from lower-efficiency price behaviour into sustained high-efficiency, high-volatility directional expansion, and what are the descriptive price paths after those transitions?

The purpose is to identify directional expansion episodes using fixed price-derived measures, without assuming that the detected direction is an executable trade signal.

## 3. Frozen source population

Reuse the five canonical 1-minute files and exact SHA-256 values, row counts and coverage in `reports/phase1_uptrend_research_v1/data_preflight_v1/run_metadata_v1.json`:

- BTC, ETH, SOL, DOGE and AVAX.
- Build complete epoch-aligned 4H and 1D candles from exactly 240 and 1,440 1M rows.
- No forward-fill, fabricated bars or gap bridging; preserve UTC.
- Verify the frozen hashes. Do not repeat source or 1M-to-15M/4H audits unless a hash changes or a concrete contradiction appears.

## 4. Causal structure context

Use strict five-candle pivots on completed 4H candles: two candles on each side; strict high/low comparisons; ties excluded; a pivot becomes usable only after the second right-hand candle closes.

At each completed 4H close, classify the latest two confirmed highs and lows as:

- **BULLISH_STRUCTURE:** latest high higher AND latest low higher.
- **BEARISH_STRUCTURE:** latest high lower AND latest low lower.
- **NEUTRAL_STRUCTURE:** at least two confirmed highs and lows exist but neither directional pair is jointly true.
- **INSUFFICIENT_STRUCTURE:** fewer than two confirmed highs or fewer than two confirmed lows exist.

The 4H structure state is descriptive context only. It does not filter or define the Phase 5 expansion label. Apply the same confirmed-pivot method independently to complete 1D candles and attach the latest available daily state at each episode start as context only.

## 5. Frozen expansion measurements

Calculate from completed 4H closes only.

### 5.1 Efficiency ratio

Use 25 latest completed 4H closes / 24 close-to-close changes:

[
ER_t = rac{|C_t-C_{t-24}|}{sum_{i=t-23}^{t}|C_i-C_{i-1}|}
]

If the denominator is zero, set ER to zero.

The fixed expansion threshold is **ER >= 0.50**. This separates a high net-displacement share from the Phase 4 choppiness band (ER <= 0.25). The intermediate 0.25–0.50 region is not an expansion label. Do not tune this threshold after outcome inspection.

### 5.2 Realized volatility

Calculate the population standard deviation (ddof=0) of the latest 24 completed 4H log returns:

[
r_i=ln(C_i/C_{i-1}), qquad RV_t=std_{ddof=0}(r_{t-23},ldots,r_t)
]

For current RV, calculate the linear-interpolated 75th percentile of the **previous 540 completed RV observations only**, excluding current. If 540 prior RV observations are unavailable, label the volatility condition INSUFFICIENT_HISTORY; do not shorten the window or backfill.

### 5.3 Direction and primary regime label

A completed 4H bar is an expansion bar only when both conditions hold:

1. (ER_t ge 0.50)
2. (RV_t ge Q_{0.75}(RV_{t-540},ldots,RV_{t-1}))

Direction is determined only by the sign of the 24-bar close displacement:

- **UPWARD_EXPANSION:** (C_t > C_{t-24})
- **DOWNWARD_EXPANSION:** (C_t < C_{t-24})

With ER >=0.50 and positive prices, the displacement cannot be zero when the denominator is nonzero. If an invalid/zero displacement is nevertheless encountered, mark the bar INSUFFICIENT_HISTORY and report it.

All other bars are **NOT_EXPANSION**, except bars without the required 24-return/540-prior-RV history, which are **INSUFFICIENT_HISTORY** and cannot start an episode.

### 5.4 Transition and episode boundaries

A transition event occurs at the first completed 4H close where the bar enters either UPWARD_EXPANSION or DOWNWARD_EXPANSION from any different label. Consecutive expansion bars with the same direction form one episode. A non-expansion/insufficient bar or a change in expansion direction ends the prior episode; a new direction begins a new episode immediately if it qualifies.

Do not impose a minimum duration, additional neutral-structure precondition, daily filter or volume filter.

Store ER, RV, trailing RV threshold, RV percentile rank, 24-bar displacement percentage, direction, four-state structure context, pivot provenance, availability timestamp and next-1M reference for every episode.

## 6. Daily context — separate, not a hidden filter

Attach the latest fully available daily four-state confirmed-pivot label at each episode start. It is reporting metadata only. Do not use daily structure or daily volatility as an eligibility filter.

## 7. Causality and forward-path descriptions

A 4H candle is left-labelled; availability is its open timestamp plus four hours. Begin forward measurement at the next 1M open at or after availability.

Use horizons 4h, 12h, 24h, 72h and 168h. Report:
- signed close return;
- maximum upside excursion;
- maximum downside excursion;
- total observed high-low range as a percentage of reference;
- time to each extreme;
- complete/incomplete horizon and observed minutes.

For 168h, report upward first-passage +1%, +2%, +5%, +7%, +10% and downward -1%, -2%, -5%, -10%. Keep both directions separate; do not infer intrabar ordering if one 1M candle touches both sides. Threshold touches are not fills or realized returns.

Report ER, RV, threshold, percentile rank and 24-bar displacement at episode starts; per-asset duration and metric distributions; daily context; monthly/quarterly/ISO-week coverage including source-edge partial periods; insufficient-history bars/runs; incomplete horizons; and cross-asset overlap/dependence. Per-asset summaries are primary; pooled summaries are secondary with an explicit dependence warning.

## 8. Required tests and independent checks

Synthetic tests must cover:
- strict pivot comparisons, ties, causal confirmation and all four structure states;
- ER formula, zero denominator and exact 0.50 boundary;
- 24-return population standard deviation;
- prior-540 RV percentile excludes current, uses linear interpolation and refuses shortened history;
- upward/downward displacement direction;
- transition/episode starts, continuity and direction-change boundaries;
- future withholding does not alter past labels or thresholds;
- next-1M reference, incomplete horizons, excursion/range arithmetic and first-passage boundaries;
- no inferred intrabar ordering.

Before accepting outputs, independently reconstruct Phase 5 episode labels from frozen raw 1M inputs with a separate implementation and independently reproduce the 168h paths and summary/first-passage roll-ups.

## 9. Explicit exclusions

This protocol does NOT authorize:
- strategy entries, orders, fills, trade simulation, stop/target optimization or parameter sweeps;
- win rate, expectancy, realized R, PnL, profitability, drawdown or live-readiness claims;
- interpreting excursions or threshold touches as capturable returns;
- fee/funding/L2/account-provenance re-audits already covered by project work;
- assets outside BTC, ETH, SOL, DOGE and AVAX;
- inspecting or tuning against a reserved out-of-sample set.

No EMA, RSI, MACD, volume, or other indicator filter is added. ER and RV are fixed descriptive price-derived regime measurements, not trade signals.

## 10. Stopping rule and next decision

Stop after the frozen episode ledger, required per-asset/pooled summaries, tests, independent raw-candle reconstruction and independent 168h arithmetic checks are complete. Do not add alternative ER thresholds, volatility windows or percentile cutoffs after outcomes are seen.

The Phase 5 closeout must summarize transition frequency, duration, directional expansion characteristics, price paths, daily context, chronological coverage, dependence and limitations. It must not select a strategy.

**Protocol freeze:** Any material deviation requires a dated amendment committed before affected outcome analysis.
