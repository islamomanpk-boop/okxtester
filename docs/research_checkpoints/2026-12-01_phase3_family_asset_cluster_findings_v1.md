# Phase 3 family × asset × side cluster-path findings — V1

**Date:** 2026-12-01  
**Canonical ref:** `islamomanpk-boop/okxtester@price-action-v1`  
**Source workflow:** [46570236987](https://github.com/islamomanpk-boop/okxtester/actions/runs/46570236987) (8/8 tests passed)  
**Source artifact:** 15449861660; ZIP SHA-256 `eeda3df0352ec983cedf1928913d14ff677b2f6148277d4239d18997a876f748`  
**Status:** DESCRIPTIVE_DEPENDENCE_AWARE_REVIEW

## 1. Scope and method

The review combines frozen E0/E3 1m path results and E1/E2 conditional path results, retaining the original 2,856 eligible G0-05 candidate cohort and the five assets BTC, ETH, SOL, DOGE and AVAX. It filters to the fixed `OUTER_OF_BOTH` stop solely to make the dependence review comparable; this is not a selected strategy stop.

The output has 208 family × asset × side × method/scenario cells. The source summary reports 46,698 E0/E3 source rows and 102,816 E1/E2 source rows. Counts in the CSV are geometry/path rows, candidate counts with valid geometry, or overlap-cluster memberships as explicitly labelled. None should be treated as independent trades.

## 2. Main finding: family variation is larger than asset variation in E0/E3

### E0 immediate 1m market-reference proxy

Across assets, stop-first row shares are relatively close:

| Asset | Valid geometry rows | Stop first | Target first | No barrier |
|---|---:|---:|---:|---:|
| AVAX | 1,003 | 57.2% | 7.5% | 35.3% |
| BTC | 958 | 57.7% | 9.2% | 33.1% |
| DOGE | 813 | 55.4% | 7.3% | 37.4% |
| ETH | 868 | 58.3% | 8.8% | 32.9% |
| SOL | 1,029 | 61.2% | 5.2% | 33.6% |

The stop-first spread across assets is 5.8 percentage points. By family, the differences are wider:

| Family | Valid geometry rows | Stop first | Target first | No barrier |
|---|---:|---:|---:|---:|
| Breakout continuation | 1,037 | 63.4% | 4.7% | 31.9% |
| Failed-breakout reversal | 1,469 | 62.9% | 7.4% | 29.7% |
| Resistance rejection | 1,125 | 49.4% | 10.4% | 40.2% |
| Support rejection | 1,040 | 55.4% | 7.4% | 37.2% |

This indicates that, under this particular OHLC reference and fixed stop/target geometry, setup family is a more visible source of variation than coin. It does not establish that any family is better or tradable.

### E3 completed confirmation reference proxies

The same pattern is visible in the 3m and 5m confirmation-reference cohorts. For E3 3m, asset stop-first shares range from 47.6% (DOGE) to 52.0% (ETH), while family shares range from 42.2% (resistance rejection) to 56.7% (breakout continuation). For E3 5m, asset shares range from 45.6% (DOGE) to 50.9% (ETH), while family shares range from 42.4% (resistance rejection) to 55.0% (breakout continuation).

Across E3 3m, family target-first shares range from 5.5% (breakout continuation) to 12.8% (resistance rejection); E3 5m ranges from 5.7% to 13.3%. This is a descriptive first-barrier distribution, not a win rate or expectancy.

## 3. Conditional E1/E2 results: retain stronger caveats

E1 midpoint scenarios are conditional on a touch-upper-bound or strict-penetration proxy; they are not verified passive fills. In E1, family variation is again substantial: failed-breakout reversal stop-first is 78.5% (penetration) / 79.6% (touch upper bound), versus 54.5% / 54.7% for resistance rejection. Asset-level stop-first shares are narrower, roughly 64.0–69.6% for penetration and 63.7–69.6% for touch upper bound.

E2 boundary scenarios have smaller and more selective valid-geometry cohorts. Touch-upper-bound stop-first shares by asset range from 67.8% (BTC) to 79.3% (ETH), but ETH has only 135 valid rows and DOGE has no target-first rows in its 156-row cell. The E2 rejection-family cells are particularly sparse (only 28 resistance-rejection and 20 support-rejection valid rows in the touch-upper-bound scenario). Do not interpret these small groups as stable coin or family effects.

E2 family-invalidation stop geometry remains structurally invalid when entry is at the frozen boundary; no artificial positive stop distance was introduced.

## 4. Dependence / repeated-event finding

Mixed-within-cluster outcomes remain common in E0/E3: E0 739/2,174 cluster-combination units (34.0%); E3 3m 603/1,999 (30.2%); E3 5m 581/1,967 (29.5%). E1/E2 mixed shares are lower but their units are conditional and have smaller denominators: E1 touch 201/1,207 (16.7%); E1 penetration 183/1,161 (15.8%); E2 touch 50/664 (7.5%); E2 penetration 30/535 (5.6%).

These units include method/scenario × family × asset × side × target-model × overlap-cluster combinations. They are not unique independent market events. A mixed cluster means that candidate/target-model members associated with the same overlap cluster did not all share one first-event state. This is evidence against treating every row as an independent observation.

Previously identified high-mixed cells remain review priorities, not exclusions: E0 BTC failed-breakout SHORT 37/77 (48.1%); E3 3m BTC resistance-rejection SHORT 41/91 (45.1%); E0 AVAX support-rejection LONG 45/100 (45.0%); E0 DOGE support-rejection LONG 35/78 (44.9%); E0 ETH support-rejection LONG 39/90 (43.3%).

## 5. Data-quality and interpretation limits

- E0/E3 paths begin at their reference-entry 1m bar; E1/E2 paths begin strictly after the touch candle. Their path windows and fill assumptions differ.
- E1/E2 touch and penetration scenarios are conditional proxies, not actual fills. Unfilled lower-bound cases have no position/path.
- Multiple stop/target geometry variants per candidate are dependent. Cluster memberships also repeat across target models and analysis cells.
- `OUTER_OF_BOTH` is held fixed for this dependence review; it is not a chosen stop model.
- No PnL, win rate, expectancy, drawdown, profitability, strategy ranking, or live-execution conclusion is produced.
- No material single-coin anomaly justifies another broad entry/path variant expansion. Small E2 cells are explicitly too sparse for robust conclusions.

## 6. Decision and next work

**Decision:** Close this descriptive concentration review. Freeze further entry/path variant expansion. The results suggest family-level stratification is more important than broad asset concentration in the larger E0/E3 cohorts, while overlap-cluster mixing remains substantial enough to prohibit naïve independent-row inference.

**Next:** Use the existing evidence/readiness matrix to focus only on material remaining Gate 0 acceptance work: G0-07 historical L2/replay semantics and G0-09 stop/funding trigger provenance. Keep G0-03 to exact settlement mark/time provenance only. G0-08 remains materiality-only; do not repeat fee probes. No strategy PnL backtest until formal G0–G5 acceptance.

**Formal status unchanged:** G0-04/G0-05 accepted/closed; G0-03/G0-07/G0-08/G0-09 open; Gate 0 CONDITIONAL HOLD; Gate 1 complete; Gates 2+ not formally closed.
