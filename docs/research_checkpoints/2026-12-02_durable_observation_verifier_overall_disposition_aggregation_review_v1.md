# Durable observation verifier overall-disposition and aggregation review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only contract review  
Status: candidate aggregation model; precedence and mandatory scope not selected

## 1. Purpose and boundary

This review examines how the eventual independent verifier should derive its overall disposition from individual proof checks and the three separate evidence dimensions already identified:
- input snapshot consistency/completeness;
- non-mutation evidence;
- transaction durability/recovery classification.

The central safety property is that an overall PASS must never hide a required check that failed, was blocked, was not run, or lacks required evidence. Equally, one generic overall status must not erase the reason and evidence for each individual dimension.

This document proposes an explicit derivation model for owner review. It does not select mandatory scope, optional-scope policy, precedence for mixed outcomes, reason-code enumerations, schema, or implementation. No code, tests, fixtures, workflows, collector, VPS, runtime, paper observation, exchange or trading actions are authorized or performed.

## 2. Source basis

Reviewed current branch documents:
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_report_outline_v1.md` — blob `29b2b618f991370262b40f51c02aab9cf1998f54`
- `docs/research_checkpoints/2026-12-02_durable_observation_verifier_failure_classification_review_v1.md` — blob `072ede5e368df40f6078f1cbbde09b49043c4a9d`
- `docs/research_checkpoints/2026-12-02_durable_observation_verifier_check_to_report_field_mapping_v1.md` — blob `f835b44a3eed9842482111a2824ccbf6cb0f19fe`
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md` — blob `89cd72cc0819954e46e90e268482bbe34a693b4c`
- `docs/research_checkpoints/2026-12-02_durable_observation_input_snapshot_nonmutation_contract_review_v1.md` — blob `88a76a794e7b68af829d04a3f46b5242473f6f8f`

The report outline already defines PASS, FAIL, BLOCKED, NOT_RUN and policy-authorized NOT_APPLICABLE, and states that overall PASS is impossible when a mandatory check is BLOCKED, NOT_RUN or FAIL. The failure-classification review separates snapshot, non-mutation and durability dimensions. The mapping requires one row per stable check ID and says overall disposition must be deterministically derived from per-check results and a frozen mandatory-scope policy.

## 3. Keep three layers distinct

### 3.1 Individual check result

Each check ID has one primary execution result:
- `PASS`: it ran against identified inputs and met its versioned contract;
- `FAIL`: it ran and found a contradiction or violation;
- `BLOCKED`: required authority, input, snapshot or prerequisite was unavailable;
- `NOT_RUN`: it was not attempted;
- `NOT_APPLICABLE`: a frozen policy explicitly excludes it from this run's declared scope.

The result row must also retain reason codes, evidence references, dependencies, limitations and the input snapshot identity. A status alone is insufficient.

### 3.2 Evidence-dimension state

Separately retain the state of:
- `input_snapshot`;
- `non_mutation`;
- `durability`.

These are not interchangeable with check statuses. For example:
- a stable complete snapshot may coexist with `DURABILITY_UNKNOWN`;
- a changed file may yield `CHANGE_OBSERVED_ATTRIBUTION_UNKNOWN` without proving `VERIFIER_MUTATION_CONFIRMED`;
- an incomplete snapshot may make non-mutation unproven without proving a mutation occurred.

The dimension state and supporting evidence must remain visible even when an overall disposition is derived.

### 3.3 Overall run disposition

The overall disposition is a derived summary for the declared scope and policy version. It is not an independently authored boolean and cannot override a failed or incomplete required check.

## 4. Candidate mandatory-check aggregation

The following is a conservative candidate algorithm, not a selected policy:

1. Resolve the run's declared scope against an approved, versioned mandatory-check policy.
2. Require every inventory check ID to have exactly one top-level result row. Missing or duplicate rows make report integrity/coverage incomplete.
3. For each mandatory check, accept only PASS or policy-valid NOT_APPLICABLE as satisfying the obligation.
4. If any mandatory check is FAIL, the overall result must not be PASS.
5. If any mandatory check is BLOCKED, the overall result must not be PASS.
6. If any mandatory check is NOT_RUN, the overall result must not be PASS.
7. If mandatory scope cannot be resolved because policy is absent, conflicting or untrusted, overall disposition is BLOCKED/POLICY_BLOCKED—not PASS.
8. A NOT_APPLICABLE result is valid only with a policy ID/version, exact scope rule and rationale. Missing data, unsupported source, absent artifact or inconvenient result must never be used to infer NOT_APPLICABLE.
9. An optional check's failure or omission must remain visible. Whether it changes overall disposition depends on a frozen policy; it must not silently disappear from the report.
10. The report must not permit a caller to supply an overall PASS independently of these derived rows.

### 4.1 Candidate summary precedence for mixed mandatory results

A simple candidate summary order for mandatory checks is:
- **FAIL** if at least one mandatory check ran and established a contract violation;
- otherwise **BLOCKED** if any mandatory check is blocked or the policy/scope needed to judge it is unresolved;
- otherwise **NOT_RUN** if any mandatory check was not attempted;
- otherwise **PASS** if every mandatory check passed or has a valid policy-authorized NOT_APPLICABLE result.

This order is proposed for review only. It deliberately preserves all per-check results because a summary precedence can otherwise hide simultaneous conditions. Owner approval is required, especially for mixed FAIL + BLOCKED + NOT_RUN and for optional-scope handling. Irrespective of the chosen precedence, none of those mixed states may produce PASS.

## 5. Cross-dimensional no-PASS invariants

The final aggregation contract should explicitly state whether the following are mandatory run-level invariants. Candidate invariants:

| Condition | Required protection |
|---|---|
| Input snapshot is `INCOMPLETE`, `UNSTABLE` or `NOT_ESTABLISHED` | No full-store verification PASS. Dependent checks must be BLOCKED or otherwise explicitly scoped to the immutable subset they actually verified. |
| Non-mutation is `CHANGE_OBSERVED_ATTRIBUTION_UNKNOWN` or `VERIFIER_MUTATION_CONFIRMED` | No claim that the protected evidence store remained unchanged. If non-mutation is mandatory, overall PASS is prohibited. |
| Non-mutation is `UNPROVEN_INCOMPLETE_COVERAGE` or `NOT_ASSESSED` | No non-mutation PASS; overall PASS prohibited if that proof is mandatory. |
| Durability is `DURABILITY_UNKNOWN` or `NOT_CLASSIFIED` | No confirmed-commit or recovery PASS. Overall durable-store acceptance PASS prohibited if commit classification is mandatory. |
| Durability is `REFERENCED_ARTIFACT_CORRUPTION` | Relevant integrity/recovery check must FAIL; no overall PASS when mandatory. |
| Required trusted genesis/head is absent | Source-authority and ancestry checks cannot PASS; no overall PASS. |
| Persisted journal reconciliation is `NOT_PERFORMED` | IV-JRN-002 is NOT_RUN or BLOCKED, not PASS; overall PASS prohibited if journal reconciliation is mandatory. |
| Report input rows are missing, duplicated or refer to inconsistent snapshot IDs | Report completeness/integrity fails or is blocked; no overall PASS. |

A limited-scope PASS, if ever permitted, must be explicitly named and must not be represented as full-store, durable-store, or complete independent-verifier acceptance.

## 6. Dependency propagation

The report should expose a dependency graph, not just a flat list:
- If an upstream check is BLOCKED, dependent checks that require its evidence cannot PASS.
- If an upstream input is unstable, downstream checks must identify whether they consumed the same captured bytes; reopening the original mutable path cannot inherit a prior PASS.
- Independent checks that do not depend on a blocked input may still run and report valid partial results.
- A dependent check that was skipped because a prerequisite failed should be BLOCKED or NOT_RUN according to whether the verifier attempted it; do not label it PASS.
- Dependency propagation must retain the original cause and the immediate dependency reason, so a cascade does not obscure the first failing evidence.

The exact graph and whether a dependent check is BLOCKED versus NOT_RUN need to be fixed in the formal schema and verifier execution contract.

## 7. Report consistency and anti-misrepresentation rules

Candidate consistency rules:
1. Every inventory ID appears exactly once at check-summary level; per-object results are nested or separately keyed with deterministic identifiers.
2. Every result cites the input snapshot ID or explicitly states why no snapshot could be established.
3. Every PASS contains the expected contract version, actual observed result, evidence references and required match/coverage denominator.
4. Every BLOCKED and NOT_RUN result includes a reason code and relevant dependency or missing-input reference.
5. Every NOT_APPLICABLE result cites the approved scope-policy version and exact exclusion rule.
6. A result cannot be PASS when its mandatory dependency is not PASS or validly NOT_APPLICABLE.
7. The overall disposition is computed from the complete result set and frozen policy; no user-supplied override.
8. The report records policy version, inventory version, report schema version and verifier build/commit.
9. The report's own checksum is not described as a signature, external attestation or trusted timestamp.
10. A partial/interrupted report must carry an explicit incomplete/finalization marker and must never be parsed as a completed PASS.
11. The report preserves all independent dimensions and findings even when one overall status is displayed.
12. Counts include denominators: inventory total, mandatory count, optional count, PASS/FAIL/BLOCKED/NOT_RUN/NOT_APPLICABLE counts, and unresolved policy count.

## 8. Illustrative cases

| Case | Mandatory check results | Dimension states | Candidate overall |
|---|---|---|---|
| A. All required checks run and pass | All PASS or valid policy-authorized NOT_APPLICABLE | Stable complete snapshot; unchanged within declared scope; confirmed new/prior commit as required | PASS, only if policy is frozen and every mandatory obligation is satisfied |
| B. One mandatory source reference resolves to zero rows | At least one FAIL | Snapshot may be complete; no mutation observed; durability may be confirmed | FAIL |
| C. Required historical source is inaccessible | At least one BLOCKED | Snapshot INCOMPLETE; non-mutation unproven | BLOCKED |
| D. Replay reads different ledger bytes on second open | Stable-input check FAIL; dependent replay/reconciliation checks BLOCKED or NOT_RUN | Snapshot UNSTABLE; change attribution may be unknown; durability separately classified | FAIL or BLOCKED per approved precedence, never PASS |
| E. Complete stable snapshot but manifest fsync result ambiguous | Required durability check BLOCKED | Snapshot complete/stable; non-mutation may be unchanged; durability DURABILITY_UNKNOWN | BLOCKED |
| F. Non-mutation inventory has inaccessible subtree | Non-mutation check BLOCKED | Snapshot may be incomplete; non-mutation unproven | BLOCKED if non-mutation is mandatory |
| G. Optional diagnostic check not run | Optional NOT_RUN | Other dimensions may pass | Overall depends on frozen optional-scope policy; omission remains visible |
| H. Report omits one inventory check row | Report completeness check FAIL/BLOCKED | Dimensions may be individually known | No overall PASS |

These are examples of desired semantics, not test outputs or selected policy.

## 9. Decisions still requiring owner approval

1. Exact mandatory check set for full durable-store acceptance.
2. Whether optional checks can be excluded and what labels distinguish scoped acceptance from full acceptance.
3. Precedence for mixed FAIL/BLOCKED/NOT_RUN states.
4. Whether snapshot instability always fails the run or blocks only dependent obligations.
5. Whether observed concurrent external mutation can ever permit a scoped PASS, and under which authority.
6. Whether durability classification is mandatory for every verifier run or only for durable-store acceptance.
7. Exact dependency graph and propagation statuses.
8. Report finalization/partial-output protocol and policy versioning.
9. Treatment of legacy reports without the new dimension fields.

No decision is selected by this review.

## 10. Blocker relationship

- **B1:** only valid identity/source proof checks may count as PASS; digest domains and canonicalization versions remain explicit.
- **B2:** no PASS without approved genesis and trusted ancestry proof.
- **B3:** durability-unknown cannot be promoted to confirmed commit by aggregate logic.
- **B4:** resource-limited/incomplete capture cannot silently count as a passed required check.
- **B5:** target durability evidence cannot be inferred from local or generic design claims.
- **B6:** report schema, mandatory-scope policy and deterministic aggregation must be frozen and independently reviewed.
- **B7:** crash/race/non-mutation acceptance evidence must satisfy the mandatory checks before overall PASS.

All B1–B7 remain OPEN.

## 11. Current disposition

D0 review only. This document adds a candidate derivation model and no-PASS invariants; it does not select mandatory scope, precedence, optional policy or a final schema. No implementation, tests, fixtures, workflows, collector, VPS, runtime, paper observation, exchange or trading actions were performed. Canonical `price-action-v1` remains untouched.

All B1–B7 remain OPEN.
