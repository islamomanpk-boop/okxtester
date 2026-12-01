# Phase 3 Resistance Rejection Robustness Protocol V1

**Frozen before subgroup outcome inspection:** 2026-12-01  
**Status:** PRE-ANALYSIS PROTOCOL — subgroup outcomes not inspected  
**Parent result:** `docs/research_checkpoints/2026-12-01_phase3_strategy_discovery_results_v1.md`

## 1. Single research question

Does the already observed resistance-rejection gross OHLC path pattern remain descriptively visible across calendar-time segments and dependence-aware overlap clusters, using exactly the frozen E3 3-minute confirmation reference, RANGE_MIDPOINT target and OUTER_OF_BOTH stop scenario?

This is a robustness description, not a strategy test, profitability test, parameter selection or statistical significance exercise.

## 2. Frozen population and definitions

- Use only the 563 eligible `RESISTANCE_REJECTION` candidate IDs from the canonical G0-05 ledger; do not regenerate, add or remove candidates.
- Join candidate IDs to the already archived E0/E3 path artifact.
- Primary outcome subset: `entry_method=E3_3M_CONFIRM`, `target_model=RANGE_MIDPOINT`, `stop_model=OUTER_OF_BOTH`, `geometry_status=VALID_GEOMETRY_ONLY`.
- Keep the existing OHLC status labels: STOP_FIRST, TARGET_FIRST, NO_BARRIER / expiry, ambiguous and censored. Do not reinterpret touch as execution.
- No E0/E1/E2/E3-5m, alternate stop/target geometry, new entry rule, cost model, parameter grid or new market data enters this review.
- The E3 reference bar and existing scan horizon remain unchanged.

## 3. Calendar-time segmentation

Use fixed UTC calendar quarters, based on each candidate's `signal_candle_open_ts_ms`:
- 2025-Q4
- 2026-Q1
- 2026-Q2
- 2026-Q3
- 2026-Q4 (partial observed period only; do not imply a complete quarter).

To avoid splitting overlapping/repeated events, assign each `overlap_cluster_id` wholly to the quarter containing the earliest `signal_candle_open_ts_ms` among its eligible resistance-rejection members. All candidates in that cluster inherit that quarter. Report how many candidates would otherwise have crossed a quarter boundary, if any.

## 4. Coverage rules fixed before outcome review

A quarter is eligible for a pooled subgroup outcome description only if it contains:
- at least 50 frozen eligible candidates;
- at least 20 distinct overlap clusters; and
- at least 4 of 5 assets each with at least 5 eligible candidates and at least 3 distinct overlap clusters.

A quarter failing any criterion remains in the report as a coverage-only segment and is not used to claim temporal robustness or deterioration. Do not merge quarters after seeing results.

For per-asset outcome descriptions, report coverage and all counts. A segment/asset cell with fewer than 5 valid E3 geometry candidates or fewer than 3 represented overlap clusters is labelled LOW COVERAGE; show its counts but do not compare its percentages as if stable.

These minimums are screening safeguards, not a claim of statistical power or independence.

## 5. Dependence-aware reporting

Report separately:
1. Candidate-level first-event counts and percentages by quarter and asset.
2. Overlap-cluster states by quarter and asset. For each cluster, use the set of candidate first-event states within that cluster: one common state if all agree; MIXED if they disagree.
3. Counts of clusters containing at least one TARGET_FIRST candidate and at least one STOP_FIRST candidate, while retaining the cluster's overall state as MIXED where appropriate.
4. Candidate and cluster coverage denominators, including valid-geometry attrition from the 563-candidate frozen cohort.
5. Asset/side concentration and any missing or censored states.

Do not treat candidate rows, geometry variants, or cluster groups as independent statistical observations. Do not calculate p-values, confidence intervals, significance tests or synthetic effective sample sizes.

## 6. Interpretation rules

- A time segment is described as directionally consistent only if at least 4 assets meet the per-asset coverage minimum, at least 4 covered assets have one or more TARGET_FIRST candidates, and at least 3 covered assets have one or more TARGET_FIRST overlap clusters.
- If fewer than 3 quarters meet the pooled segment coverage rule, temporal robustness is **UNRESOLVED** regardless of pooled percentages.
- Even if the directionally consistent description is met, the outcome remains a FOLLOW-UP RESEARCH CANDIDATE only. It does not establish positive expectancy, positive net returns, execution feasibility or generalization.
- A segment with target-first outcomes only in a concentrated asset/side or a small number of clusters must be described as concentrated, not cross-asset robust.
- If candidate and cluster summaries disagree or cluster MIXED share is substantial, foreground that disagreement; do not choose whichever view is more favourable.
- No thresholds may be altered after subgroup results are seen.

## 7. Stop rule and exclusions

Stop after producing the predeclared quarter × asset × side × cluster tables and a plain-language interpretation. Do not extend the time window, alter segment boundaries, add families, change stop/target/entry definitions, optimize thresholds, or launch repeated robustness variations. Any material defect requires a dated protocol amendment committed before affected analysis.

No reserved final OOS set is opened or tuned. No PnL, win rate, expectancy, realized R, drawdown, profitability, verified fills, execution-grade replay or live-readiness claims are permitted.

## 8. Provenance

- Canonical candidate ledger: artifact `15265023491`, SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`.
- E0/E3 path artifact: `15412151006`, SHA-256 `8dc592fab14c1510fa178ee102d9441c4a1109d7f95b539f04c751735ee0939a`.
- Parent family/asset/side/cluster screen: workflow run `46575499076`, artifact `15452582200`, SHA-256 `1ef46a1d48de3c35e18d90ed761f2c3156cd71a4d4118f621639e0d3048c1cad`.

Formal Gate 0 status remains CONDITIONAL HOLD. G0-03/G0-08 remain unresolved; G0-07/G0-09 remain accepted only as research limitations. This protocol does not close Phase 3 or authorize a Phase 1 handoff.
