# Phase 3 Post-Reference Adverse-Path Descriptives V1

**Date:** 2026-11-30  
**Status:** Descriptive only. No actual fills, trades, PnL, profitability or entry winner selected.

## 1. Reproducibility

- GitHub Actions [run 46485273539](https://github.com/islamomanpk-boop/okxtester/actions/runs/46485273539) — SUCCESS.
- Synthetic contract tests: **9/9 passed**.
- Output artifact [phase3-entry-opportunity-audit-46485273539](https://github.com/islamomanpk-boop/okxtester/actions/runs/46485273539/artifacts/15408093290), artifact ID `15408093290`, ZIP SHA-256 `84218440ac2f80582c24991a550572a86f45c96ae45df8cd5f8cbef28978532d`.
- Script Git blob: `b97800fc18bd2f76fb26ebf5f7fe49efd9c2e84e`.
- Same canonical candidate artifact ID `15265023491`, ZIP SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`.
- Same 2,856 eligible candidates; 14,280 candidate/method rows; all original dispositions retained.
- JSON contains 292 price-path groups split by method, family, asset, side, boundary side and disposition, plus 150 overlap-cluster adverse-path groups.

## 2. Adverse excursion after reference time

Values are side-adjusted adverse excursion in bps. Candidate-level columns show P50/P90; cluster columns first take the median within each overlap cluster, then show P50/P90 across clusters.

| Method | Horizon | Candidate P50 | Candidate P90 | Cluster P50 | Cluster P90 |
|---|---:|---:|---:|---:|---:|
| E0 immediate 1m | 15m | 16.10 | 51.13 | 17.00 | 39.36 |
| E0 immediate 1m | 60m | 32.80 | 107.80 | 33.24 | 86.22 |
| E0 immediate 1m | 240m | 64.13 | 205.19 | 64.82 | 175.56 |
| E1 midpoint touch | 15m | 18.96 | 62.68 | 19.56 | 54.38 |
| E1 midpoint touch | 60m | 35.69 | 121.75 | 36.64 | 111.29 |
| E1 midpoint touch | 240m | 68.22 | 210.10 | 78.01 | 204.85 |
| E2 boundary touch | 15m | 17.97 | 63.85 | 20.18 | 68.98 |
| E2 boundary touch | 60m | 35.67 | 118.53 | 38.66 | 125.96 |
| E2 boundary touch | 240m | 67.07 | 209.94 | 78.63 | 218.39 |
| E3 completed 3m | 15m | 16.04 | 51.07 | 16.59 | 45.13 |
| E3 completed 3m | 60m | 33.98 | 109.04 | 33.43 | 89.25 |
| E3 completed 3m | 240m | 63.81 | 199.87 | 61.04 | 172.00 |
| E3 completed 5m | 15m | 16.37 | 51.80 | 16.98 | 43.38 |
| E3 completed 5m | 60m | 33.14 | 104.14 | 32.89 | 89.08 |
| E3 completed 5m | 240m | 62.32 | 193.99 | 60.81 | 174.64 |

## 3. Denominators and measurement bases

| Method | Candidates with adverse path | Clusters represented | Measurement basis |
|---|---:|---:|---|
| E0 immediate 1m | 2,856 | 855 | From first eligible 1m open reference |
| E1 midpoint | 1,883 | 709 | From the minute after the first touch candle; not a fill |
| E2 boundary | 1,619 | 591 | From the minute after the first touch candle; not a fill |
| E3 3m | 2,428 | 823 | From next 1m open after completed 3m confirmation |
| E3 5m | 2,342 | 815 | From next 1m open after completed 5m confirmation |

E1/E2 do not include the touch candle in post-touch adverse measurement because intraminute touch timing is unknown. These paths are not post-fill adverse selection. E0/E3 start from a bar-open reference, but their candidate denominators differ (E3 requires confirmation). Do not rank methods using these conditional samples as though they were matched trades.

The complete JSON and CSV retain asset, family, side, boundary side, candidate ID, overlap cluster and repeated-signal group. This permits inspection of each subgroup without treating overlapping signals as independent observations.

## 4. Interpretation

- Cluster aggregation materially lowers the upper-tail P90 versus candidate-level P90 for E0 and E3, showing why the 855 overlap clusters must remain visible.
- E1/E2 adverse excursions are conditional on a touch opportunity and start after the touch candle. They cannot be compared directly with E0/E3 as post-fill outcomes.
- E3 3m and 5m show broadly similar adverse-path distributions in this descriptive cohort. A small difference in P50/P90 is not a selection criterion.
- No result here establishes that an entry method reduces stop-outs, improves net expectancy, or is profitable.

## 5. Next step

The remaining useful entry work is a concise review of the family/asset/side/cluster tables and any material outliers, followed by a decision on whether the entry research is sufficient to move to a separately predeclared stop/target hypothesis study. Avoid expanding into a large parameter grid.

No stop/target simulation, sizing, fees/funding rerun, actual fills, order-book model, trade PnL or profitability claim. Gate 0 remains CONDITIONAL HOLD; this is not a formal Gate 2/3 closeout.


## 6. Cluster-level tail watchlist (not exclusions)

The detailed side/family/asset cluster tables identify several higher-tail cells at 60m. Values below are P90 of the per-cluster median adverse excursion (bps), with the number of represented clusters in parentheses:

| Method | Family / asset / side | 60m cluster-median P90 | 240m cluster-median P90 |
|---|---|---:|---:|
| E0 | Breakout continuation / DOGE / LONG | 185.0 (47) | 229.9 |
| E0 | Resistance rejection / SOL / SHORT | 150.6 (45) | 227.6 |
| E0 | Support rejection / AVAX / LONG | 136.4 (50) | 349.6 |
| E1 | Support rejection / AVAX / LONG | 214.2 (45) | 343.9 |
| E1 | Resistance rejection / SOL / SHORT | 193.1 (42) | 272.4 |
| E1 | Breakout continuation / DOGE / LONG | 185.7 (36) | 245.3 |
| E2 | Support rejection / SOL / LONG | 230.1 (22) | 287.3 |
| E2 | Resistance rejection / SOL / SHORT | 229.6 (21) | 386.9 |
| E2 | Support rejection / AVAX / LONG | 221.2 (26) | 381.0 |
| E3 3m | Breakout continuation / DOGE / LONG | 152.5 (42) | 229.0 |
| E3 3m | Support rejection / AVAX / LONG | 128.7 (47) | 294.8 |
| E3 3m | Breakout continuation / SOL / LONG | 128.0 (51) | 200.8 |
| E3 5m | Breakout continuation / DOGE / LONG | 165.4 (41) | 235.0 |
| E3 5m | Breakout continuation / AVAX / SHORT | 147.5 (43) | 268.7 |
| E3 5m | Resistance rejection / AVAX / SHORT | 131.0 (43) | 234.4 |

These cells are an outlier-review list only. The counts are clusters, not independent trades. E1/E2 remain conditional touch samples with post-touch-candle measurements; do not compare their tails as post-fill risk. Keep these asset/family/side cells visible when designing any later structural-stop hypotheses rather than removing them or tuning them away.
