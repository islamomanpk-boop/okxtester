# Phase 3 Strategy Discovery Results V1

**Date:** 2026-12-01  
**Status:** BOUNDED EXPLORATORY SCREEN COMPLETE — one follow-up candidate; no strategy selected  
**Branch:** `price-action-v1`

## 1. Reproducibility and frozen inputs

- GitHub Actions run [46575499076](https://github.com/islamomanpk-boop/okxtester/actions/runs/46575499076) — **SUCCESS**.
- Contract tests: **7/7 passed**.
- Output artifact [phase3-strategy-discovery-synthesis-46575499076](https://github.com/islamomanpk-boop/okxtester/actions/runs/46575499076/artifacts/15452582200), artifact ID `15452582200`, ZIP SHA-256 `1ef46a1d48de3c35e18d90ed761f2c3156cd71a4d4118f621639e0d3048c1cad`.
- The workflow independently downloaded and SHA-256-verified all four frozen source artifacts before analysis:
  - Entry opportunity: artifact `15408643862`, SHA-256 `ddc0c789fbc56f7d9343b7a22aa9ea996f42215abb61c1ece348c25df66a00e7`.
  - E0/E3 stop-target paths: artifact `15412151006`, SHA-256 `8dc592fab14c1510fa178ee102d9441c4a1109d7f95b539f04c751735ee0939a`.
  - E1/E2 conditional paths: artifact `15448839765`, SHA-256 `c68fab548571cd9ce544b8caac003c25a4f715d01df91e99d15b1a179a942a82`.
  - Family/asset/side/cluster review: artifact `15449861660`, SHA-256 `eeda3df0352ec983cedf1928913d14ff677b2f6148277d4239d18997a876f748`.
- Canonical G0-05 population: 4,947 ledger rows; 2,856 eligible candidate IDs and source events; 855 overlap clusters; BTC, ETH, SOL, DOGE, AVAX.
- Input row counts validated: 14,280 entry rows; 46,698 E0/E3 path rows; 102,816 E1/E2 conditional path rows; 208 family/asset/side/cluster review cells.

The automated implementation is `research/phase3_strategy_discovery_synthesis_v1.py`; tests are `tests/test_phase3_strategy_discovery_synthesis_v1.py`; workflow is `.github/workflows/phase3-strategy-discovery-synthesis.yml`.

## 2. Entry-opportunity availability

Counts below are candidate-level OHLC/reference opportunities, not verified fills. Denominators are each family's frozen eligible candidate count.

| Family | Eligible | E1 midpoint touch | E2 boundary touch | E3 3m confirmed | E3 5m confirmed |
|---|---:|---:|---:|---:|---:|
| Breakout continuation | 1,038 | 594 (57.2%) | 762 (73.4%) | 872 (84.0%) | 824 (79.4%) |
| Failed-breakout reversal | 735 | 398 (54.1%) | 537 (73.1%) | 626 (85.2%) | 612 (83.3%) |
| Resistance rejection | 563 | 461 (81.9%) | 159 (28.2%) | 491 (87.2%) | 482 (85.6%) |
| Support rejection | 520 | 430 (82.7%) | 161 (31.0%) | 439 (84.4%) | 424 (81.5%) |

E1/E2 are touch opportunities with unknown intraminute touch timing; they do not establish fills. E3 denotes a completed confirmation reference, not a verified exchange execution. E2 boundary touch/valid-geometry support is especially sparse for the rejection families; their E2 conditional-path sample must not be used as a broad rejection-family estimate.

## 3. Primary fixed-scenario screen

For a consistent first screen, family dispositions use the existing E3 3-minute confirmation reference and each family's already-defined target geometry, with the fixed `OUTER_OF_BOTH` stop. This stop is a comparison scenario, not a selected strategy stop. Only valid-geometry candidate paths are counted.

| Family | Target model | Valid candidates | Stop first | Target first | No barrier / expiry | Overlap-cluster groups: stop / target / no-barrier / mixed |
|---|---|---:|---:|---:|---:|---:|
| Breakout continuation | One range-width measured move | 871 | 494 (56.7%) | 48 (5.5%) | 329 (37.8%) | 176 / 33 / 160 / 109 |
| Failed-breakout reversal | Range midpoint | 625 | 338 (54.1%) | 99 (15.8%) | 188 (30.1%) | 108 / 51 / 82 / 89 |
| Resistance rejection | Range midpoint | 490 | 200 (40.8%) | 118 (24.1%) | 172 (35.1%) | 55 / 34 / 42 / 88 |
| Support rejection | Range midpoint | 437 | 199 (45.5%) | 75 (17.2%) | 163 (37.3%) | 60 / 23 / 47 / 80 |

Cluster groups retain the family, asset, side, target model and overlap-cluster key. A mixed group contains candidate outcomes that disagree within that cluster. Cluster groups are dependence-aware descriptive units, not independent statistical samples. Candidate path rows and target-model variants are not independent trades.

## 4. Resistance rejection — follow-up candidate only

Under the fixed E3-3m / midpoint / OUTER_OF_BOTH scenario, resistance rejection has target-first paths in all five assets. Candidate-level asset breakdown:

| Asset | Valid candidates | Stop first | Target first | Target-first cluster groups |
|---|---:|---:|---:|---:|
| BTC | 97 | 42.3% | 25.8% | 8 |
| ETH | 95 | 48.4% | 24.2% | 7 |
| SOL | 93 | 35.5% | 26.9% | 7 |
| DOGE | 94 | 36.2% | 22.3% | 5 |
| AVAX | 111 | 41.4% | 21.6% | 7 |

This is the clearest cross-asset gross path pattern in this fixed comparison and justifies **one bounded follow-up robustness question**. It does not establish positive expectancy: stop-first remains more common than target-first, 35.1% have no barrier within the scan, and 88/219 (40.2%) cluster groups are mixed. No actual fills, costs or PnL are represented.

## 5. Family dispositions

- **Breakout continuation — WEAKENED / DO NOT PROMOTE.** Under its existing measured-move target, target-first is sparse (5.5%) while stop-first dominates (56.7%) in the fixed scenario across all five assets. This is not a universal rejection of breakout ideas; it is a decision not to promote this frozen setup from this screen.
- **Failed-breakout reversal — UNRESOLVED.** Midpoint target-first paths exist across all five assets (12.7–17.3% by asset), but stop-first remains more common (50.4–57.7%) and mixed cluster outcomes remain material.
- **Resistance rejection — FOLLOW-UP CANDIDATE.** The fixed midpoint scenario has target-first paths in all five assets (21.6–26.9% by asset) and multiple target-first overlap clusters per asset. The 40.2% mixed-cluster share and stop-first majority remain explicit cautions.
- **Support rejection — UNRESOLVED.** Midpoint target-first paths exist across assets, but vary materially (10.6–23.1% by asset), with SOL weaker; stop-first remains more common (41.9–50.0%).

These are qualitative research dispositions, not statistical significance tests, profitability rankings or strategy selection.

## 6. Next bounded task

Only `RESISTANCE_REJECTION` advances to a follow-up question: does the already-observed E3 confirmation / midpoint-target gross path pattern remain interpretable across predeclared time segments and overlap-cluster groupings, without changing the frozen candidates, entry definition, stop geometry or target geometry?

Before inspecting those subgroup outcomes, commit a separate short protocol defining the time segments, cluster treatment, minimum coverage and stopping rules. Do not inspect or tune a reserved final OOS set. Do not add a parameter grid or re-run fee/funding/L2 audits.

## 7. Limitations and formal project status

- E0/E3 scans start at their reference-entry bar; E1/E2 conditional scans start strictly after the touch candle. Their denominators and timing bases are not interchangeable.
- E1/E2 touch/penetration are unverified fill proxies; the unfilled lower bound is not a position and has no exit path.
- OHLC barrier touches do not prove intrabar ordering, execution price, queue position, partial fill or exchange fill.
- `OUTER_OF_BOTH` is one fixed geometry scenario; it is not a strategy stop selection. No stop/target optimization was performed.
- No PnL, win rate, expectancy, realized R, drawdown, profitability or live-readiness claim is made.
- G0-03 and G0-08 remain unresolved. G0-07 and G0-09 remain accepted only as research limitations. Gate 0 remains CONDITIONAL HOLD; Gate 1 complete; Gates 2+ are not thereby closed.
- No Phase 1 handoff or Phase 3 formal closeout is authorized by this exploratory screen.
