# Phase 3 Stop/Target 1m Path Feasibility V1

**Date:** 2026-11-30  
**Status:** Successful conservative OHLC path-feasibility audit only. No execution prices, fills, PnL, win rate, expectancy, profitability or strategy selection.

## 1. Reproducibility

- GitHub Actions [run 46489797496](https://github.com/islamomanpk-boop/okxtester/actions/runs/46489797496) — SUCCESS.
- Synthetic contract tests: **12/12 passed**, including same-bar ambiguity when the candle opens exactly at a barrier.
- Output artifact ID: 15412151006; ZIP SHA-256: 8dc592fab14c1510fa178ee102d9441c4a1109d7f95b539f04c751735ee0939a.
- Final script blob: 9d6f... (fetch current branch blob SHA for exact value; see GitHub source).
- Frozen geometry input artifact ID 15409823711; frozen G0-05 candidate artifact ID 15265023491. Both input ZIP checksums were verified by the workflow before processing.
- Exactly 4,947 ledger dispositions were read; 2,856 eligible candidate IDs retained. No candidate regeneration or promotion.
- 46,698 candidate × entry-reference × stop × target rows; 600 summary groups.
- Five assets: BTC, ETH, SOL, DOGE and AVAX. Maximum observation horizon: 240 minutes from entry reference.

## 2. Path rules

- The first 1m bar is the bar whose open timestamp equals the entry reference timestamp.
- Strict gaps through a stop are labelled separately; an opening price exactly on a stop is an opening touch, not a gap.
- Strict gaps beyond a target are labelled separately; an opening price exactly on a target is an opening touch, not a guaranteed fill.
- If both stop and target are touched in the same 1m candle, label SAME_BAR_STOP_TARGET_AMBIGUOUS; do not infer intrabar order.
- A stop touch is not an assumed execution price. A target touch is not a guaranteed limit fill.
- The path ends at 240 minutes or the source candidate expiry, whichever occurs first. All source expiry timestamps in the canonical ledger are minute-aligned (932 observed expiry fields; 0 non-minute-aligned).
- Missing minute bars censor the path rather than being forward-filled.

## 3. Full-cohort status accounting

Across all 46,698 geometry rows:

| Status | Rows |
|---|---:|
| Geometry invalid / not evaluated | 9,244 |
| Stop touched during path | 22,128 |
| Opening exactly at stop | 59 |
| Target touched during path | 3,049 |
| No touch by observation-window end | 12,077 |
| Expired without touch | 141 |
| Same-bar stop/target ambiguity | 0 |
| Strict gap through stop or target | 0 |
| Missing-minute/data-end censoring | 0 |

The 37,454 evaluated rows therefore split into 22,187 first-stop events, 3,049 first-target touches, and 12,218 no-touch/expiry outcomes. These are **geometry-variant rows**, not independent trades; one candidate can appear in several entry/stop/target combinations.

## 4. Outer-of-both structural stop: first-event results

The table below uses only valid geometry rows and keeps target families separate. Rates are conditional on that geometry row having a valid entry, stop and target reference.

| Entry reference | Target | Valid rows | First stop event* | First target touch* | No touch / expiry |
|---|---|---:|---:|---:|---:|
| E0 immediate 1m | Range midpoint | 1,816 | 55.8% | 15.3% | 29.0% |
| E0 immediate 1m | Opposite boundary (rejections) | 1,818 | 57.4% | 1.4% | 41.3% |
| E0 immediate 1m | One-width measured move (breakouts) | 1,037 | 63.4% | 4.7% | 31.9% |
| E3 completed 3m | Range midpoint | 1,552 | 47.5% | 18.8% | 33.7% |
| E3 completed 3m | Opposite boundary (rejections) | 1,556 | 49.5% | 1.9% | 48.7% |
| E3 completed 3m | One-width measured move (breakouts) | 871 | 56.7% | 5.5% | 37.8% |
| E3 completed 5m | Range midpoint | 1,510 | 46.8% | 19.3% | 33.9% |
| E3 completed 5m | Opposite boundary (rejections) | 1,518 | 48.7% | 2.0% | 49.3% |
| E3 completed 5m | One-width measured move (breakouts) | 823 | 55.0% | 5.7% | 39.2% |

*First stop event includes both ordinary stop touches and exact opening touches at the stop. A stop touch does not mean the actual stop order would fill at that level. A target touch is not a verified fill. Percentages may not sum to 100 due to rounding.

## 5. Interpretation — not a strategy ranking

1. The first barrier encountered is much more often the structural stop than the distant target for the measured-move and opposite-boundary definitions in this 4-hour window.
2. Midpoint targets are touched more often than the opposite boundary or measured-move targets, but this is a first-touch feasibility observation only. It does not establish favourable realised trades.
3. The 3m/5m confirmation populations are conditional subsets; they are not matched trades against E0. No entry method is selected.
4. Zero same-bar ambiguities and zero detected data gaps are observations for this frozen cohort and window, not proof that 1m OHLC always resolves intrabar execution.
5. No stop/target fill prices, slippage, queue position, post-target path, post-stop path, realised R, PnL, fees/funding, win rate, expectancy, drawdown or profitability was calculated.
6. No target or stop was optimised from these results. Gate 0 remains **CONDITIONAL HOLD**; this does not close Gate 2 or Gate 3.

## 6. Next bounded step

Before any performance simulation, review the family × asset × side × cluster path distributions and define one conservative execution-state accounting contract: stop-first, target-first-but-fill-unverified, ambiguous, gap, expiry/no-touch and censored. Keep the same frozen candidate cohort and avoid tuning geometry. Only after that can a separate execution-aware trade simulation be considered.
