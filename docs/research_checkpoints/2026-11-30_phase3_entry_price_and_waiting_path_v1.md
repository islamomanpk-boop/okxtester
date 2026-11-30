# Phase 3 Entry Price and Waiting-Path Descriptives V1

**Date:** 2026-11-30  
**Status:** Descriptive follow-up to the frozen entry-opportunity protocol. No fills, trade simulation, PnL or profitability claim.

## 1. Reproducibility

- GitHub Actions run [46484843862](https://github.com/islamomanpk-boop/okxtester/actions/runs/46484843862) — SUCCESS; synthetic tests passed and the full audit completed.
- Artifact [phase3-entry-opportunity-audit-46484843862](https://github.com/islamomanpk-boop/okxtester/actions/runs/46484843862/artifacts/15408304876), ID `15408304876`, ZIP SHA-256 `b1a8171b396bd6040f236ef081d44eb0ab894110d72181862b83f55cfc6b0250`.
- Script Git blob: `ab30f6d8b6087bccbd1d8ac1063d4b5c68d2221e`.
- Same frozen canonical artifact and cohort: candidate artifact ID `15265023491`, ZIP SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`; 2,856 eligible candidate rows; 14,280 candidate/method rows.
- All 4,947 dispositions remain accounted for: 2,856 eligible, 1,884 rejected, 207 expired. No candidates were regenerated or promoted.

The JSON artifact now contains 192 method/family/asset/status price-path summary groups, and the CSV contains signed reference-price distances, wait-path excursions and post-reference adverse movement for every candidate/method row where measurable.

## 2. Signed price-distance convention

All distances are side-adjusted basis points:
- Positive = adverse reference price versus the comparison level (LONG entry reference above the level; SHORT entry reference below the level).
- Negative = favourable reference price versus the comparison level.
- E0/E3 use the relevant 1m open reference. E1/E2 use the frozen midpoint/boundary level only when a touch opportunity is observed; those values are not fills.

## 3. Entry reference versus signal close

| Method | N with reference | Median bps | P75 bps | P90 bps |
|---|---:|---:|---:|---:|
| E0 immediate 1m open | 2,856 | 0.00 | 0.00 | 1.05 |
| E1 midpoint touch | 1,883 | -7.23 | 1.01 | 10.12 |
| E2 boundary touch | 1,619 | -14.08 | -5.36 | -2.20 |
| E3 completed 3m confirmation | 2,428 | 7.36 | 14.94 | 27.95 |
| E3 completed 5m confirmation | 2,342 | 9.22 | 18.63 | 34.15 |

The E2 median is exactly zero versus its selected frozen boundary, as expected by construction. Median E2 distance versus signal close is -14.08 bps among touch opportunities. These are reference-level comparisons, not realized execution prices.

## 4. Family-specific median distance versus signal close

| Family | E1 midpoint | E2 boundary | E3 3m | E3 5m |
|---|---:|---:|---:|---:|
| Breakout continuation | -10.15 | -10.61 | 8.96 | 11.49 |
| Failed-breakout reversal | -9.37 | -8.53 | 6.62 | 7.80 |
| Resistance rejection | -3.33 | -45.84 | 6.50 | 8.57 |
| Support rejection | -2.87 | -46.19 | 7.43 | 8.71 |

All values are side-adjusted bps. E1/E2 are conditional on touch opportunity; E3 values are conditional on completed confirmation. Denominators therefore differ by method and family. Do not compare these as matched fills or rank them by profitability.

## 5. Waiting-path movement from signal close

| Method | N with complete wait-path metric | Median favourable bps | Median adverse bps |
|---|---:|---:|---:|
| E1 midpoint | 2,061 | 17.96 | 9.40 |
| E2 boundary | 2,502 | 24.41 | 15.58 |
| E3 3m confirmation | 2,856 | 11.86 | 9.92 |
| E3 5m confirmation | 2,856 | 14.55 | 12.64 |

For E1/E2, the touch candle is excluded from the waiting path because OHLC cannot determine the intraminute touch time. For completed confirmation, the full confirmation bar(s) are included up to the next 1m reference open. No-entry cases are measured through their fixed expiry/invalidation endpoint. These are descriptive price excursions, not PnL.

## 6. Interpretation

- E1 midpoint references were a median 7.23 bps favourable to signal close among touch opportunities, but 25% of the reference distances were already adverse by more than 1 bp and the P90 adverse distance was 10.12 bps.
- E2 boundary references were a median 14.08 bps favourable to signal close among touch opportunities. However, only 56.7% of candidates had a touch opportunity and 899 of those touches shared a 1m candle with invalidation.
- E3 confirmation references were later and a median 7.36 bps (3m) or 9.22 bps (5m) adverse to signal close. This is the measurable delay-price trade-off; it does not show whether confirmation improves subsequent outcomes.
- The four families remain different. In particular, E2 support/resistance rejection references are farther from signal close than E2 breakout/failed-breakout references, consistent with their different frozen range-boundary geometry.

## 7. Next step and limits

Next, summarize post-reference adverse movement and common-horizon path outcomes by family, asset, side and overlap cluster, with explicit conditional denominators. Keep this descriptive and do not select an entry winner. Stop/target hypotheses remain separate future work.

No actual fills, queue position, order-book depth, partial fills, spread, market impact, fees/funding re-audit, stops/targets, sizing, trade PnL, expectancy, drawdown or profitability claims. Gate 0 remains CONDITIONAL HOLD; this is not a formal Gate 2/3 closeout.
