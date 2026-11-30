# Gate 2 Immediate-Entry Alignment Preflight V1

**Date:** 2026-11-30  
**Repository:** `islamomanpk-boop/okxtester`  
**Branch:** `price-action-v1`  
**Scope:** Read-only timing/alignment check on the accepted G0-05 canonical candidate artifact.  
**Disposition:** The immediate next-eligible-bar market-entry comparison is structurally equivalent across 1M/3M/5M/15M for this cohort; do not spend a separate broad execution study on this redundant variant. This is a preflight finding, not a Gate 2 closeout or strategy-performance result.

## 1. Frozen input

- Workflow run: [46150045661](https://github.com/islamomanpk-boop/okxtester/actions/runs/46150045661)
- Artifact ID: `15265023491`
- Artifact: `phase3-g0-05-canonical-candidate-ledger-46150045661`
- ZIP SHA-256 verified after download: `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`
- Canonical ledger: `canonical/g0_05_canonical_candidate_ledger.csv`
- Canonical rows: 4,947
- Eligible-for-further-validation rows: 2,856

## 2. Eligible cohort

All 2,856 eligible records have:
- `confirmation_status = CONFIRMED`
- a non-empty `signal_available_at_ts_ms`
- a non-empty `first_eligible_execution_bar_open_ts_ms`
- `first_eligible_execution_bar_open_ts_ms = signal_available_at_ts_ms`

Availability window: 2025-11-23 13:00 UTC through 2026-11-19 04:15 UTC.

| Asset | Eligible records |
|---|---:|
| BTC | 595 |
| ETH | 534 |
| SOL | 631 |
| DOGE | 494 |
| AVAX | 602 |
| **Total** | **2,856** |

| Family | Eligible records |
|---|---:|
| Support rejection | 520 |
| Resistance rejection | 563 |
| Breakout continuation | 1,038 |
| Failed-breakout reversal | 735 |
| **Total** | **2,856** |

These are candidate records, not independent observations. Preserve family, asset, side, overlap-cluster and repeated-signal grouping in subsequent work.

## 3. Timeframe alignment result

For every eligible candidate, the signal availability timestamp is exactly aligned to all tested bar grids:

| Execution resolution | Timestamps aligned |
|---|---:|
| 1 minute | 2,856 / 2,856 |
| 3 minutes | 2,856 / 2,856 |
| 5 minutes | 2,856 / 2,856 |
| 15 minutes | 2,856 / 2,856 |

All 2,856 first-eligible execution timestamps equal the signal availability timestamp; there is no additional bar-wait delay in the immediate next-open rule.

The execution views are to be causally resampled from the same 1M source with epoch-aligned, complete bars. Since each 15M signal availability timestamp is also a 3M, 5M and 15M bar boundary, the open of the first eligible aggregated bar is the open of the same first 1M constituent candle.

## 4. Interpretation

For the simple rule **enter at the open of the first eligible bar**, 1M/3M/5M/15M do not create four distinct entry opportunities on this 15M-confirmed cohort. They share:
- the same eligibility timestamp;
- zero additional bar-wait delay;
- the same first constituent opening price under standard OHLC aggregation.

A full market-entry comparison across these four resolutions would therefore duplicate the same baseline rather than answer a useful research question.

This does **not** establish that all execution methods are equivalent. Meaningful differences can arise from:
1. confirmation only after a completed 3M/5M/15M candle;
2. pullback or limit orders at frozen signal reference levels;
3. boundary/signal-level retest entries;
4. expiry, cancellation, touch/fill and adverse-selection rules;
5. lower-timeframe path resolution for later stop/target collision analysis.

OHLC touches must not be treated as guaranteed limit fills.

## 5. Decision and next action

- Retain 1M as the primary execution/path reference.
- Record immediate next-open entry as the common baseline; do not repeat a broad 1M/3M/5M/15M market-open comparison.
- Focus the next study on a small, predeclared set of entry rules using the same 2,856 eligible candidates, with all four Phase 3 families reported separately.
- Keep the 2,091 rejected/expired canonical records in the denominator and disposition accounting; do not silently discard them when reporting candidate funnel rates.
- This preflight does not run orders, fills, stop/target simulation, PnL or profitability analysis.
- This note does not itself pass Gate 0 or formally close Gate 2. The revised project scope should accept bounded, documented limitations where residual historical fee/funding/metadata uncertainty is immaterial, rather than repeatedly reopening completed checks.

## 6. Reproducibility

The ZIP digest was independently recomputed and matched the final G0-05 acceptance checkpoint. The 4,947-row canonical CSV was parsed directly; eligibility counts, per-asset/per-family counts, timestamp equality and modulo alignment for 1M/3M/5M/15M were recomputed from the artifact.

