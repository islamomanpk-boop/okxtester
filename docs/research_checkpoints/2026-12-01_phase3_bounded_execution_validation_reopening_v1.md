# Phase 3 Bounded Execution-Validation Reopening — V1

**Date:** 2026-12-01  
**Branch:** `phase3-execution-validation-v1`  
**Authorization:** Explicit user authorization received 2026-12-01 in conversation.  
**Status:** AUTHORIZED SCOPE — IMPLEMENTATION NOT YET RUN

## 1. Decision

Reopen Phase 3 under a bounded execution-validation programme. This does not erase or amend the 2026-12-01 research-only closeout. It authorizes a new, separately versioned workstream that reuses the frozen evidence and tests explicitly labelled execution scenarios.

The existing research-only findings remain valid for their stated scope. Gate 0 remains CONDITIONAL HOLD until a separate evidence/acceptance decision is recorded. No gate is silently promoted to passed by this authorization.

## 2. Frozen scope

- Assets: BTC, ETH, SOL, DOGE, AVAX. Do not add or remove assets.
- Candidate population: exact G0-05 frozen eligible cohort of 2,856 candidates and the existing source dispositions. Do not regenerate, re-filter by outcomes, or optimize the population.
- Families: breakout continuation, failed-breakout reversal, resistance rejection, support rejection. Keep family identities and denominators separate.
- Primary observation resolution: 1-minute OHLCV. Completed 3-minute and 5-minute confirmations remain distinct entry references.
- Reuse existing checksummed artifacts and contracts wherever possible, especially the entry opportunity, E0/E3 path, E1/E2 conditional path, target-unfilled follow-up, execution-state ledger, and family/asset/side/cluster review.
- Preserve source expiry, missing-minute censoring, overlap clusters, repeated-signal groups, and candidate IDs.

## 3. Explicit exclusions / time protection

Do not repeat:
- G0-04/G0-05 accepted reconstruction or candidate-ledger work.
- Five-asset demo fee snapshot or broad fee/instrument metadata probes.
- Funding coverage/integration audits.
- Broad historical L2 archive searches or multi-gigabyte downloads.
- Entry-price variants, stop/target grids, or parameter optimization.
- New descriptive phase work or cross-phase summaries.

Only reopen an excluded item if a specific, documented defect is found that could materially change an execution result. Any such work requires a narrowly scoped proposal before implementation.

## 4. Execution scenario contract

Use the already predeclared 2026-12-01 execution-aware simulation protocol and the 16/16-passing synthetic primitives. Do not silently alter its semantics.

- E0: first 1m open at or after signal availability.
- E3: first 1m open at or after completed 3m/5m confirmation availability; no confirmation remains no entry.
- E1/E2: keep unfilled lower-bound, clean-touch upper-bound, and strict-penetration proxy as separate scenarios. Touch/penetration are not verified passive fills.
- Preserve open-through-limit and same-bar entry/invalidation ambiguity as unresolved states.
- Preserve stop gap, exact stop-open, ordinary stop touch, target touch, target open-through, same-bar stop/target ambiguity, expiry, and data-gap censoring as distinct states.
- Use only frozen stop/target geometries. No outcome-driven repair of invalid geometry.
- Maximum post-entry observation horizon: 240 minutes, capped by source expiry. Never forward-fill missing minutes.
- Keep target-touch-as-filled and target-unfilled counterfactuals separate. Neither is an observed exchange fill.

## 5. Work sequence and acceptance checks

### Stage A — implementation audit
1. Inspect the current repository implementation and existing workflow inputs/outputs.
2. Reconcile the simulation runner to the predeclared protocol without changing frozen source artifacts.
3. Add deterministic tests for row identity, scenario separation, timing, cancellation, gap/censor handling, barrier ambiguity, and cluster preservation.
4. Run the synthetic test workflow. A failure blocks market-data execution.

### Stage B — frozen-cohort scenario accounting
1. Run the scenario runner against the existing frozen 2,856-candidate cohort.
2. Produce candidate-level rows and summary tables with explicit scenario labels and denominators.
3. Retain all four families, five assets, sides, overlap clusters, repeated-signal groups, and invalid/unfilled/censored states.
4. Verify output counts against frozen source candidate IDs and artifact checksums.
5. Run an independent deterministic reconciliation of the generated output. It must reproduce counts and key state fields from the same frozen inputs; label this as implementation reproducibility, not independent market-data validation.

### Stage C — decision report
Report scenario coverage, entry availability, modelled stop/target states, ambiguous/unfilled/censored counts, cluster dependence, and data-quality exceptions. Do not produce a single preferred fill model or rank strategies.

## 6. Hard interpretation limits

This work is assumption-labelled scenario simulation, not exchange execution replay. OHLC does not establish queue position, partial fills, actual stop trigger source, intrabar event order, market impact, or executable prices. Existing funding and fee assumptions are not a fresh historical verification.

Do not claim PnL, win rate, expectancy, realized R, drawdown, profitability, robustness, statistical significance, strategy selection, or live readiness from these outputs. If any price accounting is later added, show gross and net assumptions separately and disclose that costs are modelled, not historically verified.

## 7. Stop conditions

Stop and report rather than silently repair if:
- frozen source hashes or candidate identities do not match;
- an input artifact is missing or schema-incompatible;
- the runner changes scenario definitions or denominators;
- a missing minute is bridged;
- an ambiguous event is assigned an invented order;
- invalid geometry is modified to force a result;
- output rows lose candidate/family/asset/side/cluster identity;
- a material source defect appears that requires reopening excluded audits.

## 8. Formal gate status

This authorization does not technically pass Gate 0, Gate 2, Gate 3, Gate 4, Gate 5, Gate 6, or Gate 7. Gate 0 remains CONDITIONAL HOLD; Gate 1 remains complete; later gates remain unclosed unless a separate, evidence-backed acceptance record says otherwise.

G0-07 and G0-09 remain bounded research limitations as previously authorized. G0-03 exact funding assessment mark/time and G0-08 historical effective-dated metadata remain unresolved; no repeat coverage/fee probes are authorized by this document.

## 9. Immediate next action

Begin Stage A only: inspect the existing code and workflow, identify whether a scenario runner already exists, and implement only the missing integration. Do not start a broad new research search or run the full cohort until the implementation and synthetic contract tests pass.
