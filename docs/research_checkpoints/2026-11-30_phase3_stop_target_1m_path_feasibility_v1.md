# Phase 3 Stop/Target 1m Path Feasibility V1

**Date:** 2026-11-30  
**Status:** Successful conservative OHLC path-feasibility audit only. No execution prices, fills, PnL, win rate, expectancy, profitability or strategy selection.

## 1. Reproducibility

- GitHub Actions [run 46489797496](https://github.com/islamomanpk-boop/okxtester/actions/runs/46489797496) — SUCCESS.
- Synthetic contract tests: **12/12 passed**, including same-bar ambiguity when the candle opens exactly at a barrier.
- Output artifact ID: 15412151006; ZIP SHA-256: 8dc592fab14c1510fa178ee102d9441c4a1109d7f95b539f04c751735ee0939a.
- Final script blob SHA: 4e426c153b34dc223882f4d247c717871d58106b.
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



## 7. Family-level first-event view (OUTER_OF_BOTH stop)

Target definitions remain family-specific: one-range-width measured move for breakout continuation; opposite frozen boundary or range midpoint for rejection families.

| Family | Entry reference | Target | Valid rows | First stop event | First target touch | No touch / expiry |
|---|---|---|---:|---:|---:|---:|
| Breakout continuation | E0 | Measured move | 1,037 | 63.4% | 4.7% | 31.9% |
| Breakout continuation | E3 3m | Measured move | 871 | 56.7% | 5.5% | 37.8% |
| Breakout continuation | E3 5m | Measured move | 823 | 55.0% | 5.7% | 39.2% |
| Failed-breakout reversal | E0 | Opposite boundary | 735 | 63.5% | 1.6% | 34.8% |
| Failed-breakout reversal | E3 3m | Opposite boundary | 626 | 55.6% | 2.1% | 42.3% |
| Failed-breakout reversal | E3 5m | Opposite boundary | 612 | 54.6% | 2.0% | 43.5% |
| Resistance rejection | E0 | Opposite boundary | 563 | 50.4% | 1.4% | 48.1% |
| Resistance rejection | E3 3m | Opposite boundary | 491 | 43.6% | 1.6% | 54.8% |
| Resistance rejection | E3 5m | Opposite boundary | 482 | 43.8% | 2.1% | 54.1% |
| Support rejection | E0 | Opposite boundary | 520 | 56.2% | 1.0% | 42.9% |
| Support rejection | E3 3m | Opposite boundary | 439 | 47.4% | 1.8% | 50.8% |
| Support rejection | E3 5m | Opposite boundary | 424 | 45.8% | 1.9% | 52.4% |

For midpoint targets, first-target-touch rates were higher but still only a feasibility observation: failed-breakout reversal 13.1–16.1%; resistance rejection 19.4–24.6%; support rejection 13.8–18.0% across E0/E3 references. The midpoint was not favourable for breakout-continuation rows under this contract, so those were marked invalid rather than reinterpreted.

## 8. Stop-model sensitivity

Using each family's primary structural target (measured move for breakout continuation; opposite boundary for rejection families), the first-stop-event rates show why the stop definition must remain explicit:

| Family | Entry | Family invalidation boundary | Signal extreme | Outer of both |
|---|---|---:|---:|---:|
| Breakout continuation | E0 | 82.7% | 63.4% | 63.4% |
| Breakout continuation | E3 3m | 76.0% | 56.7% | 56.7% |
| Breakout continuation | E3 5m | 73.4% | 55.0% | 55.0% |
| Failed-breakout reversal | E0 | 85.3% | 63.5% | 63.5% |
| Failed-breakout reversal | E3 3m | 78.6% | 55.6% | 55.6% |
| Failed-breakout reversal | E3 5m | 77.0% | 54.6% | 54.6% |
| Resistance rejection | E0 | 51.5% | 70.0% | 50.4% |
| Resistance rejection | E3 3m | 44.6% | 62.9% | 43.6% |
| Resistance rejection | E3 5m | 44.6% | 61.0% | 43.8% |
| Support rejection | E0 | 56.9% | 69.6% | 56.2% |
| Support rejection | E3 3m | 48.3% | 60.4% | 47.4% |
| Support rejection | E3 5m | 46.7% | 59.0% | 45.8% |

These differences are not evidence that one stop is superior: wider stops can reduce first-stop touches while increasing initial risk distance. The stop-risk geometry and target path must be considered together, with cluster dependence and fill uncertainty preserved.



## 9. Dependence-aware overlap-cluster rollup

A separate GitHub Actions job [run 46490746983](https://github.com/islamomanpk-boop/okxtester/actions/runs/46490746983) successfully processed the frozen 1m path artifact; 4/4 synthetic classification tests passed. Cluster output artifact ID 15412496635, ZIP SHA-256 6044145ca6588c59367773d1b566d569e7e594cc17c65ab07654290ebfaaf6b8.

For the OUTER_OF_BOTH stop only, each cluster-combination is defined by entry method × family × asset × side × target model × overlap_cluster_id. All constituent candidate rows are labelled STOP_FIRST, TARGET_FIRST or NO_TOUCH only if they agree; otherwise the unit is MIXED_WITHIN_CLUSTER.

| Entry reference | Cluster-combination units | STOP_FIRST | TARGET_FIRST | NO_TOUCH | MIXED_WITHIN_CLUSTER |
|---|---:|---:|---:|---:|---:|
| E0 immediate 1m | 2,174 | 794 | 142 | 499 | 739 |
| E3 completed 3m | 1,999 | 634 | 152 | 610 | 603 |
| E3 completed 5m | 1,967 | 613 | 160 | 613 | 581 |

These are not unique overlap clusters across the entire project and not independent samples: the same underlying cluster can appear under different entry references, family/asset/side cells and target definitions. The large mixed counts show why candidate-level outcomes cannot be treated as independent votes. Detailed per-family/target counts and per-cluster rows are in the cluster artifact.
