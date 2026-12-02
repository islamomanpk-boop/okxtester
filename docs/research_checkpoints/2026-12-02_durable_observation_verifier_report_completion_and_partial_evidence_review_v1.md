# Durable observation verifier report completion and partial-evidence review v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Stage: D0 — documentation-only review
Status: report lifecycle and completeness requirements; no schema or policy selected

## 1. Purpose and boundary

This review cross-checks report completion behavior against the existing aggregation and stable-input reviews. It focuses on whether an interrupted, stale, truncated, incomplete, or internally inconsistent report could be mistaken for a completed successful verification.

This is a documentation-only review on `detector-warmstart-v1`. It does not authorize implementation, tests, fixtures, workflows, collector start, VPS/runtime access or writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup, merge, policy selection, or changes to canonical `price-action-v1`.

## 2. Required separation of report lifecycle and result

A report needs two distinct concepts:

- **Lifecycle/completeness:** whether the verifier finished producing and persisting the complete report for its declared run.
- **Verification disposition:** the derived PASS / FAIL / BLOCKED / NOT_RUN result for the declared scope and policy.

A completed report may correctly conclude FAIL or BLOCKED. Conversely, a report containing only passing rows is not a completed PASS unless its required inventory, evidence references, dependencies, and finalization conditions are satisfied.

Do not infer completion from file existence, valid JSON/serialization, a populated overall field, a successful process exit alone, or the presence of some check rows.

## 3. Inventory and coverage contract

Before execution, the run should bind to a versioned check inventory and an approved scope policy. The eventual report contract should define:

- exact inventory and policy identifiers/versions;
- mandatory, optional, conditional, and policy-authorized not-applicable obligations;
- deterministic check identifiers and uniqueness rules;
- expected per-check evidence and dependency references;
- how a check becomes applicable or excluded, with the governing rule recorded;
- how inventory changes between verifier build and run are detected.

Every expected check must have exactly one terminal result or an explicit incomplete/unresolved state. Missing rows, duplicate IDs, unknown IDs, null statuses, malformed results, or unresolved conditional applicability must not silently disappear or count as success.

Empty collections are not proof of vacuous success: the report must show that the expected inventory was resolved and that the required denominator is nonzero or that an approved policy explicitly permits an empty scope.

## 4. Candidate report lifecycle

A future contract should distinguish at least:

1. **Started / incomplete:** run identity and declared scope recorded; checks may be absent or partial.
2. **Evidence collection in progress:** check results and evidence references may be appended, but no final disposition is authoritative.
3. **Finalization pending:** all expected checks have terminal results, evidence references are persisted, and consistency/aggregation validation is underway.
4. **Finalized:** completion conditions are satisfied and the final report bytes are durably persisted and bound to the run identity.
5. **Interrupted / invalidated:** completion could not be established, inputs changed, report consistency failed, or finalization was interrupted.

These labels are illustrative, not a selected enum. The contract must prevent an incomplete state from being interpreted as finalized. If a crash occurs after checks but before finalization, the result remains incomplete. If finalization is interrupted, no success may be inferred from a partially written final artifact.

The precise atomicity, durability, and recovery mechanism remains unresolved and belongs with B3/B5/B7 acceptance.

## 5. PASS eligibility and aggregation cross-check

Candidate no-PASS conditions include:

- required inventory or scope policy unresolved;
- any required check missing, duplicated, null, malformed, BLOCKED, NOT_RUN, or FAIL;
- required evidence reference absent, unreadable, truncated, or not bound to the run snapshot;
- dependency graph incomplete or a required dependency not PASS / validly policy-authorized NOT_APPLICABLE;
- snapshot identity, verifier build/configuration, policy version, or source inventory mismatch;
- report not finalized or final bytes not durably established;
- report integrity or required evidence coverage not validated.

PASS should be derived only after these conditions are checked against a frozen policy. FAIL, BLOCKED, NOT_RUN, and approved NOT_APPLICABLE remain distinct; a report lifecycle state must not overwrite an individual check result or conceal simultaneous findings.

Optional checks may remain non-gating only under an explicit policy. Their omission or failure must still be represented and counted.

## 6. Binding and stale-report protections

The report should bind its run identity to the exact:
- input snapshot manifest and source inventory;
- checkpoint and relevant source-prefix identities;
- verifier build and configuration;
- check inventory, report schema, canonicalization rules, and scope/aggregation policy versions;
- evidence references and their digests;
- final report bytes or an approved immutable report identity.

A report copied from an earlier run, combined with new check rows, or evaluated under a different inventory/policy must be rejected or explicitly classified as stale/mismatched—not accepted by matching only a filename or overall status.

A report checksum establishes byte identity only. It does not independently establish source truth, report completeness, signer authority, or a trusted timestamp. Any signature or attestation policy remains a separate unresolved trust decision.

## 7. Evidence and completion accounting

A finalized report should expose denominators and coverage, not just status totals. Candidate accounting includes:
- expected, applicable, excluded, and unresolved check counts;
- counts for PASS, FAIL, BLOCKED, NOT_RUN, and valid NOT_APPLICABLE;
- required evidence references expected, present, validated, and missing;
- per-source/per-asset/per-phase coverage where required by the approved scope;
- snapshot, non-mutation, and durability dimension states;
- start, end, and finalization timestamps with their clock assumptions;
- completion marker and report identity.

Counts must reconcile to the inventory. A truncated evidence list or missing source/asset/phase cannot be hidden by an aggregate count.

## 8. Adversarial scenarios for later acceptance

The future acceptance contract should specify expected outcomes for:
1. Remove one required check row.
2. Duplicate a required check ID.
3. Replace a result status or evidence list with null/empty.
4. Insert an unknown check ID or omit conditional-applicability resolution.
5. Mark overall PASS while a required row is FAIL, BLOCKED, or NOT_RUN.
6. Mark a dependent check PASS while its prerequisite is blocked or absent.
7. Crash after the last check but before report finalization.
8. Crash during final report persistence, leaving a truncated artifact.
9. Reuse a finalized report with a different snapshot, verifier build, inventory, or policy.
10. Truncate or omit evidence while retaining the original summary counts.
11. Use an unapproved NOT_APPLICABLE reason.
12. Modify report bytes after checksum/signature creation.
13. Present a prior successful report alongside a partial current run.
14. Supply an empty check inventory and claim PASS without explicit approved empty-scope semantics.

These are proposed cases only; no tests or fixtures were created or run.

## 9. Blocker mapping

| Blocker | Report-completion dependency |
|---|---|
| B1 — identity, digest and source projections | Report must preserve distinct identity domains and bind every result to the correct evidence. |
| B2 — genesis/empty-store initialization | Empty evidence must not be confused with an approved empty initialized state. |
| B3 — durability ambiguity recovery | Finalization must not promote ambiguous persistence to durable completion. |
| B4 — capacity and retention | Missing, truncated, or unavailable evidence must be visible in completeness accounting. |
| B5 — VPS filesystem and writer lock | Report persistence and finalization guarantees depend on target filesystem behavior. |
| B6 — independent verifier and report | Inventory coverage, independent evidence validation, and deterministic aggregation are central requirements. |
| B7 — reconciliation and crash acceptance | Interrupted, partial, stale, and crash-window behavior requires later acceptance evidence. |

All B1–B7 remain **OPEN**. This review closes none of them.

## 10. Disposition

The report must not equate “some checks passed” with “verification completed.” Lifecycle completeness, check outcomes, evidence coverage, snapshot identity, non-mutation, durability, and overall aggregation need separate but consistently bound representations.

No lifecycle enum, schema, finalization mechanism, mandatory scope, aggregation precedence, signature policy, or acceptance threshold is selected. No implementation, tests, fixtures, workflows, collector, VPS/runtime action, paper observation, exchange action, order/fill/PnL activity, destructive cleanup, or merge occurred. Canonical `price-action-v1` and its control documents remain untouched.

All B1–B7 remain OPEN.
