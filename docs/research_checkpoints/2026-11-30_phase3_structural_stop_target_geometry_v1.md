# Phase 3 Structural Stop/Target Geometry Audit V1

**Date:** 2026-11-30  
**Status:** Successful descriptive geometry audit only. No stop/target hit simulation, actual fills, PnL, win rate, expectancy, profitability, or strategy selection.

## 1. Reproducibility and frozen population

- GitHub Actions [run 46487993105](https://github.com/islamomanpk-boop/okxtester/actions/runs/46487993105) — **SUCCESS**.
- Synthetic contract tests: **10/10 passed**.
- Output artifact: phase3-stop-target-geometry-46487993105, artifact ID 15409823711, ZIP SHA-256 de358e6bfae0bc8ae0bbd18ace94fbef2763a7a58ac8dc4b35072830652e2861.
- Script: research/phase3_stop_target_geometry_audit_v1.py; final script blob b1f327c7a98255791c14129adad99ab342c05a36.
- Same canonical G0-05 artifact ID 15265023491, ZIP SHA-256 0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935.
- Full ledger: 4,947 rows = 2,856 eligible, 1,884 rejected, 207 expired. All dispositions retained.
- Eligible cohort: exactly 2,856 unique candidates; no regeneration or candidate promotion.
- 46,698 geometry rows across E0 immediate 1m, E3 completed 3m, and E3 completed 5m references. E1/E2 are excluded because an OHLC touch is not a verified fill.
- 600 family/asset/side/stop/target summary groups; output CSV and JSON are in the artifact.

## 2. Predeclared structural definitions

### Stops
- SIGNAL_EXTREME: signal-candle low for LONG / high for SHORT.
- FAMILY_INVALIDATION_BOUNDARY: frozen boundary matching the family-aware invalidation contract (support rejection and failed lower breakout LONG below lower; resistance rejection and failed upper breakout SHORT above upper; breakout continuation invalidates at its source-side frozen boundary).
- OUTER_OF_BOTH: farther adverse of the signal extreme and family invalidation boundary.

### Targets
- RANGE_MIDPOINT: midpoint of frozen lower and upper boundaries.
- OPPOSITE_RANGE_BOUNDARY: opposite frozen boundary in trade direction; rejection families only.
- ONE_RANGE_WIDTH_MEASURED_MOVE: one frozen range width beyond the breakout boundary; breakout continuation only.

The audit marks geometry invalid when the proposed stop is not beyond the entry reference or the target is not favourable from that reference. It does not change a rule to make the geometry look better.

## 3. Reference availability

| Entry reference | Candidate count with reference | No-reference / no confirmation |
|---|---:|---:|
| E0 immediate 1m | 2,856 | 0 |
| E3 completed 3m | 2,428 | 428 |
| E3 completed 5m | 2,342 | 514 |

E0/E3 prices are OHLC reference prices, not verified exchange fills. E3 populations are conditional on completed confirmation; do not compare their distributions with E0 as matched trade outcomes.

## 4. Pooled geometry observations using OUTER_OF_BOTH stop

Candidate P50 values, pooled across applicable family/asset/side groups. R is the purely geometric target-distance / stop-distance ratio, not a realised reward/risk or a probability-adjusted return.

| Entry reference | Target definition | Valid geometry rows | Risk P50 (bps) | Target distance P50 (bps) | Geometric R P50 |
|---|---|---:|---:|---:|---:|
| E0 | Range midpoint | 1,816 | 47.15 | 147.63 | 3.01 |
| E0 | Opposite boundary (rejections) | 1,818 | 47.38 | 337.48 | 6.89 |
| E0 | One-width measured move (breakouts) | 1,037 | 46.42 | 373.33 | 7.85 |
| E3 3m | Range midpoint | 1,552 | 57.20 | 137.62 | 2.39 |
| E3 3m | Opposite boundary (rejections) | 1,556 | 56.96 | 329.52 | 5.66 |
| E3 3m | One-width measured move (breakouts) | 871 | 58.31 | 355.58 | 6.10 |
| E3 5m | Range midpoint | 1,510 | 59.09 | 135.27 | 2.26 |
| E3 5m | Opposite boundary (rejections) | 1,518 | 58.72 | 324.21 | 5.42 |
| E3 5m | One-width measured move (breakouts) | 823 | 60.20 | 347.82 | 5.79 |

Dependence-aware cluster summaries for the same OUTER_OF_BOTH stop (median of candidate R values inside each overlap cluster, then P50/P90 across clusters):

| Entry reference | Target | Clusters | Cluster-median R P50 | Cluster-median R P90 |
|---|---|---:|---:|---:|
| E0 | Range midpoint | 697 | 2.99 | 7.43 |
| E0 | Opposite boundary | 697 | 6.85 | 15.26 |
| E0 | One-width measured move | 491 | 7.48 | 17.09 |
| E3 3m | Range midpoint | 648 | 2.39 | 5.51 |
| E3 3m | Opposite boundary | 649 | 5.67 | 11.52 |
| E3 3m | One-width measured move | 453 | 5.59 | 13.38 |
| E3 5m | Range midpoint | 640 | 2.30 | 5.56 |
| E3 5m | Opposite boundary | 641 | 5.47 | 11.68 |
| E3 5m | One-width measured move | 444 | 5.33 | 12.84 |

These are geometric distances conditional on an entry reference and a favourable target direction. Large geometric R values do not establish that the target is reached, that the stop survives, or that a trade can be filled. The cluster P90 tails are descriptive, not independent-trade estimates.

## 5. Invalid and unavailable geometry accounting

- With OUTER_OF_BOTH, E0 had no stop-side failures; 1,040 midpoint targets were behind/not favourable from entry, while the applicable opposite-boundary and breakout measured-move targets had valid geometry for 1,818 and 1,037 rows respectively.
- E3 3m: 428 candidates had no completed confirmation reference. Among the 2,428 with references, 876 midpoint targets were not favourable; 1,552 had valid midpoint geometry. Rejection opposite-boundary: 1,556 valid; breakout measured move: 871 valid.
- E3 5m: 514 candidates had no completed confirmation reference. Among the 2,342 with references, 832 midpoint targets were not favourable; 1,510 had valid midpoint geometry. Rejection opposite-boundary: 1,518 valid; breakout measured move: 823 valid.
- The CSV preserves candidate IDs, source-event IDs, family, asset, side, boundary side, overlap cluster and repeated-signal group, including no-confirmation placeholders.

## 6. Interpretation and strict limits

1. Stop distance changes materially depending on whether the stop is at the signal extreme, family invalidation boundary, or the farther of both. This is the central geometry question to carry into path testing.
2. The opposite boundary and measured-move targets can be far away; their large geometric R ratios are not evidence of attainable targets. They must be tested against the subsequent 1m path.
3. The midpoint is behind the entry reference for a material portion of confirmed candidates; these are explicitly marked not favourable rather than silently removed.
4. E3 confirmation delays change the entry reference and conditional population. No method is ranked.
5. No OHLC stop/target collision, intrabar ordering, stop-market gap handling, take-profit touch, fill, fees/funding, PnL, win rate, expectancy, drawdown or profitability was tested here.
6. Gate 0 remains CONDITIONAL HOLD. This audit does not close Gate 0, Gate 2 or Gate 3 and does not authorize strategy selection or live trading.

## 7. Next bounded step

Run a separately labelled 1m path feasibility audit for these frozen stop/target geometries. Preserve ambiguous same-candle stop/target touches, gaps through stops, missing-minute censoring, expiry and candidate/cluster dependence. Do not optimise stop distances or select a target from these geometric ratios.
