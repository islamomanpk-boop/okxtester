# Phase 3 Entry-Method / Fill-Scenario Path Comparison — 2026-12-01

**Status:** DESCRIPTIVE CROSS-AUDIT. This compares already-produced frozen path outputs; it does not create a common verified-fill sample and does not rank entry methods.

## 1. Inputs and denominator discipline

- E0/E3 market-reference path artifact: 15412151006 (46,698 geometry rows; 2,856 frozen candidate IDs).
- E1/E2 conditional path artifact: 15448839765 (102,816 geometry/scenario rows; same 2,856 candidates).
- E1/E2 entry fill scenario artifact: 15449541051.
- All five assets and four Phase 3 families are retained.
- Each candidate contributes multiple stop/target geometry variants. Counts below are geometry rows, not trades or independent observations.
- E0/E3 scan from the reference-entry 1m bar; E1/E2 scans strictly after the touch candle because the passive limit's intraminute fill time is unknown. Therefore the path windows are not identical and the percentages must not be interpreted as a method ranking.

## 2. Conditional first-event mix among valid geometry rows

| Method / fill scenario | Entry/reference candidates | Valid geometry rows | Stop event rows | Target event rows | No barrier / expiry |
|---|---:|---:|---:|---:|---:|
| E0 immediate 1m reference | 2,856 | 13,964 | 9,000 (64.45%) | 963 (6.90%) | 4,001 (28.65%) |
| E3 completed 3m confirmation | 2,428 | 11,937 | 6,780 (56.80%) | 1,039 (8.70%) | 4,118 (34.50%) |
| E3 completed 5m confirmation | 2,342 | 11,553 | 6,407 (55.46%) | 1,047 (9.06%) | 4,099 (35.48%) |
| E1 midpoint — touch upper bound | 1,070 | 5,295 | 3,784 (71.46%) | 236 (4.46%) | 1,275 (24.08%) |
| E1 midpoint — penetration proxy | 1,003 | 4,970 | 3,536 (71.15%) | 230 (4.63%) | 1,204 (24.23%) |
| E2 boundary — touch upper bound | 701 | 1,724 | 1,290 (74.83%) | 64 (3.71%) | 370 (21.46%) |
| E2 boundary — penetration proxy | 549 | 1,298 | 942 (72.57%) | 56 (4.31%) | 300 (23.11%) |
| E1/E2 — unfilled lower bound | 0 | 0 | Not applicable | Not applicable | Not applicable |

Stop event combines ordinary stop touch, exact stop-open touch and stop gap. Target event is target touch; target fills remain unverified. No-barrier/expiry combines a complete no-touch window and source expiry. Invalid geometry rows are excluded from the valid-geometry denominator and remain accounted separately in the source artifacts.

## 3. Invalid geometry is not silently repaired

| Method / scenario | Invalid geometry rows |
|---|---:|
| E0 immediate 1m | 3,172 |
| E3 completed 3m | 3,059 (includes 428 no-confirmation candidates) |
| E3 completed 5m | 3,013 (includes 514 no-confirmation candidates) |
| E1 touch upper / penetration | 1,125 / 1,048 |
| E2 touch upper / penetration | 2,482 / 1,996 |

E2 has a specific structural incompatibility: its FAMILY_INVALIDATION_BOUNDARY stop is the same frozen range boundary used as the entry reference, so all 1,402 stop/target geometry rows under the 701-candidate touch-upper-bound scenario have STOP_NOT_BEYOND_ENTRY and none is valid. This is recorded as invalid geometry, not fixed by inventing a wider stop.

## 4. What this comparison can and cannot say

- The touch-upper-bound assumption always yields more proxy entries than the strict-penetration assumption; neither is verified execution.
- E1 and E2 have more stop-event rows as a share of their valid geometry variants in this comparison, but the conditional entry cohort, geometry validity and path start time differ from E0/E3. This is not evidence that they are worse or better.
- E2's large same-bar entry ambiguity and invalid family-invalidation geometry materially limit what can be concluded from boundary retests.
- E1 retains a larger clean-entry and valid-geometry subset than E2, but that is a research-coverage observation, not a strategy recommendation.
- Overlap-cluster mixed outcomes remain substantial; candidate geometry variants must not be counted as independent trades.
- No PnL, win rate, expectancy, drawdown, profitability, strategy selection or live-trading authorization.

## 5. Recommended disposition

The entry/path feasibility work is now broad enough to stop adding more entry-price variants. Preserve all scenarios and limitations. The next useful work is a cluster-aware family × asset × side comparison of these existing path states, looking for whether any conclusions are concentrated in one asset or one repeated-event cluster. Only material inconsistencies should trigger another execution audit. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 are not formally closed.