# Phase 3 Target-Touch-First, Later-Stop Follow-up — 2026-12-01

**Status:** Successful conditional OHLC path-state audit only. This tests what happens after a target touch **if the target order was not filled**. It does not assert an actual target fill, stop fill, trade outcome, or profitability.

## 1. Reproducibility

- GitHub Actions [run 46567367409](https://github.com/islamomanpk-boop/okxtester/actions/runs/46567367409) — SUCCESS.
- Synthetic contract tests: **8/8 passed**. The first run correctly caught a test fixture with a missing minute; the fixture was corrected, and the data-gap censoring rule was retained.
- Frozen source path artifact: ID `15412151006`, ZIP SHA-256 `8dc592fab14c1510fa178ee102d9441c4a1109d7f95b539f04c751735ee0939a`.
- Frozen canonical G0-05 candidate artifact: ID `15265023491`, ZIP SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`.
- Output artifact: ID `15447814118`, ZIP SHA-256 `a66d12b76aef42f7e432e7438a99321e55c2c2c1f969870e4048503a2960232a`.
- Script: `research/phase3_target_touch_unfilled_later_stop_v1.py`; tests: `tests/test_phase3_target_touch_unfilled_later_stop_v1.py`; workflow: `.github/workflows/phase3-target-touch-unfilled-later-stop.yml`.
- Frozen path input had 46,698 rows; canonical cohort retained 2,856 eligible candidate IDs across BTC, ETH, SOL, DOGE and AVAX. No candidate regeneration.

## 2. Follow-up contract

- Included only valid geometry rows using `OUTER_OF_BOTH` stop whose first path event was a target touch/open touch/target gap.
- The target-touch candle is excluded in full. The later-stop scan starts at the **next 1m candle**, because OHLC cannot establish intrabar ordering or whether the target limit filled.
- Scan ends at 240 minutes from entry reference or the candidate's source expiry, whichever comes first.
- A later stop gap, exact stop-open touch, ordinary stop touch, no later stop, missing minute and no-follow-up-window are separate states.
- A later stop touch remains execution-unverified. No stop execution price is assigned.

## 3. Results

The frozen cohort produced **1,089 target-first OUTER_OF_BOTH geometry rows** across 129 method/family/asset/side/target summary groups.

| Conditional follow-up state | Rows | Share |
|---|---:|---:|
| No later stop touch by window end | 989 | 90.82% |
| Later stop touched, target assumed unfilled | 99 | 9.09% |
| No follow-up minute available before window end | 1 | 0.09% |
| Stop gap after target touch | 0 | 0% |
| Data-gap/data-end censor | 0 | 0% |

The 99 later stop touches occurred a median **100 minutes** after the target-touch candle (P90 163 minutes; range 9–221 minutes). This delay is measured from target-touch candle open to the later stop-touch candle open.

### Family breakdown

| Family | Target-first rows | Later stop touches | No later stop touch | No follow-up window |
|---|---:|---:|---:|---:|
| Breakout continuation | 144 | 0 | 144 | 0 |
| Failed-breakout reversal | 330 | 30 | 300 | 0 |
| Resistance rejection | 371 | 39 | 332 | 0 |
| Support rejection | 244 | 30 | 213 | 1 |

### Dependence-aware cluster rollup

The 1,089 rows formed **885 cluster-combination units** using entry method × family × asset × side × target model × overlap cluster:

- 809 units were uniformly NO_LATER_STOP_BY_WINDOW_END.
- 54 units were uniformly STOP_TOUCHED_AFTER_TARGET_UNFILLED.
- 22 units were MIXED_WITHIN_CLUSTER.

These are cluster-combination units, not unique independent market events. Mixed units contain disagreement among the candidate variants inside the same cluster. Thus 99 candidate/geometry rows must not be treated as 99 independent observations.

## 4. Interpretation

In this conditional scenario, most target-first geometry rows did **not** revisit the structural stop within the remaining observation window after the target-touch candle. A smaller portion did revisit the stop later. This matters because a target touch that fails to fill cannot be treated as a completed exit.

However, the result does **not** show that the target order would fail to fill, nor that a target fill would later be reversed into a stop loss. If the target actually filled, the position would ordinarily be closed; this audit deliberately asks the counterfactual question of what the subsequent price path looks like if it did not.

The zero later stop-gap/data-censor counts are observations for this frozen cohort and window only. They are not general guarantees about market execution.

## 5. Limitations and disposition

- OHLC target touch is not a verified limit fill; queue position, available liquidity and order priority are unavailable.
- OHLC stop touch is not a verified stop fill or execution price.
- Target-touch candle is excluded, so this audit does not infer intrabar order.
- Repeated candidates and geometry variants are dependent; cluster counts are retained.
- No PnL, win rate, expectancy, drawdown, profitability, trade selection or parameter tuning.
- The audit does not close G0-03/G0-07/G0-08/G0-09. Gate 0 remains **CONDITIONAL HOLD**; no Gate 2/3 closeout.

**Next:** consolidate the already-completed entry, first-barrier and target-unfilled follow-up states into one frozen execution-state accounting contract. Keep it bounded and descriptive; only then decide whether a separate execution-aware simulation is justified. Do not reopen fees/funding absent a concrete defect.
