# Phase 3 E1/E2 Conditional Exit-Path Scenarios — 2026-12-01

**Status:** SUCCESS — conditional OHLC path scenarios only. E1/E2 entry fills remain hypothetical. The touch candle is excluded from exit scanning.

## 1. Reproducibility

- GitHub Actions [run 46569572159](https://github.com/islamomanpk-boop/okxtester/actions/runs/46569572159) — SUCCESS; 10/10 synthetic path tests passed.
- Frozen entry opportunity artifact: 15408643862 (ZIP SHA-256 ddc0c789fbc56f7d9343b7a22aa9ea996f42215abb61c1ece348c25df66a00e7).
- Frozen G0-05 candidate ledger artifact: 15265023491 (ZIP SHA-256 0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935).
- Candidate cohort: 2,856 eligible candidates; 5,712 E1/E2 source rows.
- Output: 102,816 geometry/path rows (two methods × three fill scenarios × 2,856 candidates × six stop/target variants).
- Output artifact: 15448839765, ZIP SHA-256 c68fab548571cd9ce544b8caac003c25a4f715d01df91e99d15b1a179a942a82.
- Script: research/phase3_e1_e2_conditional_path_scenarios_v1.py; tests: tests/test_phase3_e1_e2_conditional_path_scenarios_v1.py; workflow: .github/workflows/phase3-e1-e2-conditional-path-scenarios.yml.

## 2. Entry scenarios and valid geometry

| Method / scenario | Proxy entry candidates | Valid geometry rows | Invalid geometry rows |
|---|---:|---:|---:|
| E1 midpoint — touch upper bound | 1,070 | 5,295 | 1,125 |
| E1 midpoint — penetration proxy | 1,003 | 4,970 | 1,048 |
| E1 midpoint — unfilled lower bound | 0 | 0 | 0 |
| E2 boundary — touch upper bound | 701 | 1,724 | 2,482 |
| E2 boundary — penetration proxy | 549 | 1,298 | 1,996 |
| E2 boundary — unfilled lower bound | 0 | 0 | 0 |

Unfilled lower-bound rows are deliberately not assigned an exit path. Open-through and same-candle touch/invalidation cases remain unresolved and are not counted as proxy entries.

## 3. Conditional path outcomes

All counts below are geometry-variant rows with valid geometry, not independent trades.

| Method / scenario | Stop gap | Exact stop-open touch | Other stop touch | Target touch | No barrier by 240m | Expired no barrier |
|---|---:|---:|---:|---:|---:|---:|
| E1 touch upper bound | 6 | 25 | 3,753 | 236 | 1,269 | 6 |
| E1 penetration proxy | 6 | 25 | 3,505 | 230 | 1,198 | 6 |
| E2 touch upper bound | 0 | 4 | 1,286 | 64 | 366 | 4 |
| E2 penetration proxy | 0 | 4 | 938 | 56 | 296 | 4 |

No same-bar stop/target ambiguity, target-gap-open, missing-minute gap or data-end censor was observed in these valid post-touch paths. This is only an observation for this frozen cohort and these conditional scenarios.

## 4. Important geometry finding for E2

For the E2 range-boundary entry under the touch-upper-bound scenario, the FAMILY_INVALIDATION_BOUNDARY stop produced **1,402 STOP_NOT_BEYOND_ENTRY rows and zero valid geometries**. The entry reference is the frozen range boundary, so the family invalidation reference is not beyond the entry in the adverse direction. Under SIGNAL_EXTREME and OUTER_OF_BOTH, each had 862 valid geometry rows, 228 stop-not-beyond-entry rows and 312 target-not-favourable rows.

This is a structural incompatibility between that specific E2 entry reference and that specific family-invalidation stop definition; it is not evidence that E2 as a whole is untradeable. The invalid geometry must remain invalid rather than forcing an artificial stop distance.

## 5. Interpretation and limits

- Under the optimistic touch-upper-bound assumption, E1 produced more valid geometry/path rows than E2. The strict-penetration proxy reduced both methods' eligible entry counts and subsequent valid geometry rows.
- E1/E2 path scanning starts at the first 1m candle strictly after the touch candle. This avoids inferring the unknown intraminute fill time or stop/target order inside the touch candle.
- The entry price is the frozen limit reference, not a verified fill price. All stop/target touches remain execution-unverified.
- Six stop/target variants per candidate mean path rows are dependent. Overlap-cluster rollups preserve mixed outcomes; they are not independent trades or confidence intervals.
- No PnL, win rate, expectancy, drawdown, profitability, strategy ranking or strategy selection.
- Gate 0 remains CONDITIONAL HOLD; Gate 2/3 are not formally closed.

**Next:** consolidate E0/E3 market-reference paths and E1/E2 conditional limit paths into one method-by-fill-scenario comparison, keeping each denominator and fill assumption separate. Then assess whether the execution uncertainty changes the descriptive conclusions enough to justify any further simulation. Do not select a fill model or strategy.