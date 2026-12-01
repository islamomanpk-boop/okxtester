# Phase 3 Frozen Execution-State Consolidation — 2026-12-01

**Status:** SUCCESS — frozen descriptive accounting contract only. This consolidates existing outputs; it does not rerun market research or infer fills.

## 1. Reproducibility and frozen inputs

GitHub Actions [run 46568143241](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568143241) succeeded; **7/7 contract tests passed**. The workflow checksum-verified and reused three existing artifacts without regenerating the candidate cohort:

| Input layer | Artifact ID | Rows |
|---|---:|---:|
| Entry opportunity by candidate/method | 15408643862 | 14,280 |
| 1m stop/target path by candidate | 15412151006 | 46,698 |
| Target-touch / unfilled-target later-stop follow-up | 15447814118 | 1,089 |

Frozen cohort: **2,856 eligible candidates** across BTC, ETH, SOL, DOGE and AVAX. The output contains **62,067 observation rows** in three separate layers. Consolidation artifact ID 15449003004, ZIP SHA-256 108a51d1aef95017e3d59407283272410eb4e4cd7537df5362247a500f2eb128.

Files:
- Script: research/phase3_execution_state_consolidation_v1.py
- Tests: tests/test_phase3_execution_state_consolidation_v1.py
- Workflow: .github/workflows/phase3-execution-state-consolidation.yml
- Output CSV: phase3_execution_state_ledger_v1.csv
- Output summary: phase3_execution_state_consolidation_summary_v1.json

## 2. Entry-method state accounting — 14,280 rows

Each of the 2,856 candidates has one row for each of five methods:

| Method | Entry/reference state | Count |
|---|---|---:|
| Immediate 1m | Reference open only | 2,856 |
| Signal midpoint | Touch opportunity; fill unverified | 1,883 |
| Signal midpoint | Expired without touch | 559 |
| Signal midpoint | Invalidated without touch | 414 |
| Range boundary | Touch opportunity; fill unverified | 1,619 |
| Range boundary | Expired without touch | 1,237 |
| Completed 3m | Confirmation reference | 2,428 |
| Completed 3m | No confirmation within 60m | 428 |
| Completed 5m | Confirmation reference | 2,342 |
| Completed 5m | No confirmation within 60m | 514 |

The entry layer preserves the original conditional denominators. Midpoint/boundary touches are opportunities, not confirmed limit fills. Confirmation references are not proof of an order fill.

## 3. Barrier path accounting — 46,698 rows

The path layer contains multiple stop/target geometry variants per candidate; rows are not independent trades.

| Entry reference | Stop touches* | Target touches* | No barrier touch / expiry* | Invalid geometry |
|---|---:|---:|---:|---:|
| Immediate 1m | 9,000 | 963 | 4,001 | 3,172 |
| Completed 3m | 6,780 | 1,039 | 4,118 | 3,059 |
| Completed 5m | 6,407 | 1,047 | 4,099 | 3,013 |

*Stop touches combine ordinary and exact stop-open touches. No-barrier combines no-touch window end and expiry. These figures are raw geometry rows across stop/target variants, not unique candidates or trades. Stop execution and target fills remain unverified.

For valid OUTER_OF_BOTH geometry, the dependence-aware cluster rollup classified:
- Immediate 1m: 792 stop-touch, 142 target-touch, 494 no-barrier, 4 expired, 742 mixed cluster-combinations.
- Completed 3m: 632 stop-touch, 152 target-touch, 601 no-barrier, 8 expired, 606 mixed.
- Completed 5m: 611 stop-touch, 160 target-touch, 601 no-barrier, 11 expired, 584 mixed.

Cluster-combination counts are not unique independent market events. Mixed means variants within the same overlap-cluster grouping did not agree on the path state.

## 4. Target-first / later-stop follow-up — 1,089 rows

This layer is conditional on the target having touched first and asks what happens later **if the target order was not filled**:

| Entry reference | Later stop touch under unfilled-target scenario | No later stop | No follow-up window |
|---|---:|---:|---:|
| Immediate 1m | 30 | 321 | 0 |
| Completed 3m | 35 | 334 | 0 |
| Completed 5m | 34 | 334 | 1 |
| **Total** | **99** | **989** | **1** |

The target-touch candle is excluded from the later-stop scan. The 99 later stop touches had a median delay of 100 minutes (P90 163m; range 9–221m) from target-touch candle open to later stop-touch candle open.

## 5. What this consolidated ledger establishes

- We now have one reproducible ledger that keeps entry opportunities, barrier path observations and the target-unfilled follow-up as distinct observation types.
- E1/E2 midpoint and boundary methods remain touch-only and are deliberately not given a barrier-path outcome as if they were filled entries.
- E0/E3 have path rows, but every stop/target touch still has execution uncertainty.
- Overlap-cluster disagreement is preserved instead of treating repeated candidates as independent trades.
- The current evidence is sufficient to define a bounded *assumption-labelled* execution simulation protocol, but not to claim historical execution fidelity or profitability.

## 6. Remaining execution questions and formal disposition

Still unresolved: limit queue position/liquidity/fill, stop trigger source and actual execution price, intrabar ordering, and historical order-book completeness/replay semantics. These limitations are material and should be stated in any next simulation.

No PnL, win rate, expectancy, drawdown, profitability, strategy selection, or live-trading authorization is produced here. G0-03/G0-07/G0-08/G0-09 remain open as previously documented. **Gate 0 remains CONDITIONAL HOLD; Gate 2/3 are not formally closed.**

**Recommended next bounded step:** write a predeclared execution-simulation protocol with explicit order activation, market/limit fill proxies, stop-gap treatment, target-touch fill treatment, cancellation/expiry, same-bar ambiguity and censoring. First test its contract on synthetic cases; only then run it against the frozen cohort. Do not reopen fees/funding absent a concrete material defect.