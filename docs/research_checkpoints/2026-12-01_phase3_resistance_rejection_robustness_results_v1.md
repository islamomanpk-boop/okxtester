# Phase 3 Resistance Rejection Robustness Results V1

**Date:** 2026-12-01  
**Status:** PREDECLARED ROBUSTNESS DESCRIPTION COMPLETE — descriptive consistency observed in four eligible UTC quarters  
**Branch:** `price-action-v1`

## 1. Reproducibility

- Frozen protocol: `docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_robustness_protocol_v1.md`, committed before subgroup outcome inspection.
- Workflow [46578428895](https://github.com/islamomanpk-boop/okxtester/actions/runs/46578428895): **SUCCESS**.
- Protocol contract tests: **5/5 passed**.
- Output artifact [phase3-resistance-rejection-robustness-46578428895](https://github.com/islamomanpk-boop/okxtester/actions/runs/46578428895/artifacts/15453671647), artifact ID `15453671647`, GitHub artifact digest `sha256:e1f04c458d8785298600449e39c96354ca84a3d186f8e94c0bff64864c70e025`.
- Workflow verified both frozen source archives before analysis:
  - Canonical G0-05 ledger artifact `15265023491`, SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`.
  - E0/E3 path artifact `15412151006`, SHA-256 `8dc592fab14c1510fa178ee102d9441c4a1109d7f95b539f04c751735ee0939a`.
- The frozen eligible resistance-rejection population remains **563 candidate IDs / 243 overlap clusters / five assets**. Candidate IDs were unchanged.
- Two candidates belonged to overlap clusters whose member signal timestamps crossed a calendar-quarter boundary. As predeclared, each entire cluster was assigned to the quarter containing its earliest eligible signal timestamp.

## 2. Fixed scenario and outcome totals

Only `RESISTANCE_REJECTION`, `E3_3M_CONFIRM`, `RANGE_MIDPOINT`, `OUTER_OF_BOTH`, and `VALID_GEOMETRY_ONLY` were included.

- Valid candidate paths: **490 / 563** eligible candidates.
- STOP_FIRST: **200 (40.8%)**.
- TARGET_FIRST: **118 (24.1%)**.
- NO_BARRIER: **172 (35.1%)**.
- No additional geometry, entry or target variants were run.

These are OHLC first-bar path labels, not verified fills or trade outcomes.

## 3. Predeclared UTC quarter review

| Quarter | Eligible cohort candidates | Cohort overlap clusters | Valid geometry candidates | Valid path clusters | Target first | Stop first | No barrier | Protocol interpretation |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 2025-Q4 | 51 | 19 | 46 | 17 | 9 (19.6%) | 15 (32.6%) | 22 (47.8%) | COVERAGE ONLY |
| 2026-Q1 | 62 | 35 | 56 | 31 | 16 (28.6%) | 28 (50.0%) | 12 (21.4%) | DIRECTIONALLY CONSISTENT DESCRIPTIVELY |
| 2026-Q2 | 195 | 76 | 172 | 69 | 42 (24.4%) | 56 (32.6%) | 74 (43.0%) | DIRECTIONALLY CONSISTENT DESCRIPTIVELY |
| 2026-Q3 | 192 | 86 | 160 | 77 | 33 (20.6%) | 68 (42.5%) | 59 (36.9%) | DIRECTIONALLY CONSISTENT DESCRIPTIVELY |
| 2026-Q4* | 63 | 27 | 56 | 25 | 13 (23.2%) | 25 (44.6%) | 18 (32.1%) | DIRECTIONALLY CONSISTENT DESCRIPTIVELY |

*2026-Q4 is partial observed data only, through the last frozen eligible event; it is not a complete calendar quarter.*

The 2025-Q4 cohort segment failed the predeclared minimum of 20 overlap clusters (19) and only three assets met the valid-outcome coverage minimum. It is retained as coverage-only and is not used to claim temporal consistency.

The four other segments met the pooled cohort coverage rule. Under the predeclared per-asset outcome coverage rule:
- 2026-Q1: four assets met coverage; four had target-first candidates and four had target-first clusters.
- 2026-Q2: all five assets met coverage; all five had target-first candidates and target-first clusters.
- 2026-Q3: all five assets met coverage; all five had target-first candidates and target-first clusters.
- 2026-Q4 partial: all five assets met coverage; all five had target-first candidates and target-first clusters.

Thus the protocol's descriptive consistency rule was met in **4 eligible periods**. The result is labelled **DESCRIPTIVELY SUPPORTED** only within this frozen sample and scenario. It is not statistical validation or evidence of positive expectancy.

## 4. Dependence-aware cluster outcomes

Across the 219 valid-path overlap-cluster groups:
- STOP_FIRST: 55
- TARGET_FIRST: 34
- NO_BARRIER: 42
- MIXED: 88 (**40.2%**)

Quarterly cluster states:
- 2025-Q4: 5 stop-first, 2 target-first, 2 no-barrier, 8 mixed (coverage-only).
- 2026-Q1: 14 stop-first, 7 target-first, 4 no-barrier, 6 mixed.
- 2026-Q2: 9 stop-first, 9 target-first, 18 no-barrier, 33 mixed.
- 2026-Q3: 19 stop-first, 13 target-first, 16 no-barrier, 29 mixed.
- 2026-Q4 partial: 8 stop-first, 3 target-first, 2 no-barrier, 12 mixed.

The high mixed-cluster share is a material caution: multiple candidates inside the same overlap cluster can produce different first-event outcomes. Cluster groups are dependence-aware descriptive units, not independent samples. Candidate and cluster views must both remain visible.

## 5. Interpretation

The initial resistance-rejection pattern was not confined to a single quarter: the predeclared direction rule was met in 2026-Q1, Q2, Q3 and the partial Q4 sample. That is a useful robustness observation for the research lead.

However:
- Stop-first remained more frequent than target-first in every eligible quarter.
- No-barrier outcomes remained material, especially Q2.
- The 40.2% mixed-cluster share prevents a simple reading of candidate-level percentages as independent evidence.
- The partial Q4 period is not a full-quarter replication.
- The review has no verified fills, costs, PnL, expectancy, drawdown or live execution evidence.

**Disposition:** RESISTANCE_REJECTION remains a **FOLLOW-UP RESEARCH CANDIDATE ONLY**. Do not promote it to a selected strategy. The predeclared robustness branch is now complete; stop adding more variations.

## 6. Next decision

The next useful step is not another parameter or subgroup search. It is a formal Phase 3 scope decision: whether to accept the remaining G0-03 and G0-08 evidence gaps as documented limitations and close Phase 3 at the explicitly restricted research-only level, or keep Phase 3 open for those gaps.

The user has already accepted G0-07 and G0-09 as limitations for research-only work. G0-03 exact funding assessment mark/time provenance and G0-08 historical effective-dated fee/instrument metadata remain unresolved. Gate 0 remains CONDITIONAL HOLD; this report does not pass Gate 0, close Gate 2–7, establish profitability, or authorize Phase 1.

## 7. Output files

- `phase3_resistance_rejection_quarter_coverage_v1.csv`
- `phase3_resistance_rejection_candidate_outcomes_v1.csv`
- `phase3_resistance_rejection_cluster_outcomes_v1.csv`
- `phase3_resistance_rejection_quarter_asset_side_v1.csv`
- `phase3_resistance_rejection_quarter_summary_v1.csv`
- `phase3_resistance_rejection_robustness_summary_v1.json`

Implementation: `research/phase3_resistance_rejection_robustness_v1.py`; tests: `tests/test_phase3_resistance_rejection_robustness_v1.py`; workflow: `.github/workflows/phase3-resistance-rejection-robustness.yml`.
