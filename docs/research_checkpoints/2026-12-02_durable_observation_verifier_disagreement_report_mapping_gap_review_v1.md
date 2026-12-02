# Durable-observation verifier disagreement-to-report mapping gap review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only review  
Status: traceability gap analysis; no report schema or reconciliation policy selected

## Purpose and boundary

This review maps the source-disagreement reporting requirements to the existing verifier check-to-report field inventory. It identifies where the candidate mapping appears sufficient, where disagreement-specific fields are missing or implicit, and where policy or source-contract decisions are prerequisites.

This is not a schema freeze, implementation plan, or acceptance decision. All B1–B7 remain OPEN. No tests, fixtures, workflows, collector, VPS/runtime operation, paper observation, exchange/trading action, merge, or canonical `price-action-v1` change is authorized or performed.

## Mapping to existing checks

| Existing check family / IDs | Existing candidate fields that help | Disagreement-specific gap to make explicit |
|---|---|---|
| IV-LED-001…006 | Input inventory, digests, schemas, row/hash results, duplicate IDs, computed head | Preserve multiple source-native identities and raw evidence references even when normalized rows match; distinguish byte duplicate, semantic duplicate, revision, and conflicting values. Bind each finding to the same captured input snapshot. |
| IV-LED-007 | Genesis/head anchor references and match status | Missing evidence, missing source, and empty-store genesis must be separate dispositions; disagreement report cannot infer valid genesis from absence. |
| IV-SRC-001 | Reference results, expected identity tuple, resolver/version, candidate count | Record each source's native identity/provenance and whether the tuple is comparable across source modes. A zero/one/multiple match count alone does not describe conflicting candidates. |
| IV-SRC-002…006 | Manifest constituents, temporal rules, context refs/digests | Preserve constituent-level disagreements, interval/granularity mismatch, one-sided gaps, and source mapping failures. Aggregate manifest mismatch needs a field path and evidence references, not only a recomputed digest. |
| IV-ENV-001…003 | Schema/canonicalization IDs, event-family coverage, missing/extra/duplicate/conflict counts | Separate exact-byte equality, logical identity, normalized semantic equality, and conflicting content. Identify comparison contract/version and avoid merging distinct identities. |
| IV-CKP-001…006 | Structural results, ancestry, cursor matches, reconstruction ranges, projection mismatch paths | Report disagreement between reconstructed and stored projections with both values/references, component path, comparable/not-comparable reason, and affected downstream state. Do not label a mismatch corruption without supported cause. |
| IV-JRN-001…003 | Journal digest results, stream reconciliation rows, manifest bindings | Add source-mode-aware row-level relation: agreement, value conflict, missing side, duplicate/replay, revision, or unclassifiable; preserve ordering/time-domain distinctions. |
| IV-DUR-001…003 | Recovery classification, artifact inventory, capacity and failure evidence | Distinguish source disagreement from durability ambiguity, missing/truncated artifacts, and verifier/input mutation. Report incomplete evidence and affected coverage separately. |
| IV-NON-001 and report lifecycle checks | Before/after inventory, deltas, inspection completeness, report completion | Bind disagreement findings and counts to the captured snapshot and completed report. A changed input, incomplete inventory, or interrupted run must not be folded into a source-conflict conclusion or completed PASS. |

The table is a gap map against the existing candidate field inventory, not a claim that any listed check is implemented or passed.

## Candidate common finding record

The existing common envelope can host check-level results, but a source-disagreement finding needs a nested detail record or equivalent structure. Candidate semantic fields:

- finding ID and classification version;
- source-side records, source modes, native IDs, and evidence references/digests;
- source/projection contract IDs and versions;
- asset/instrument, interval, field path, units, and named time domains;
- comparison relation: exact bytes, semantic equality, value mismatch, one-sided absence, incompatible/not-comparable, or unknown;
- observed values or stable references to them;
- scope and coverage: compared interval/population, missing side, excluded/unresolved portion;
- comparability status and reason;
- cause attribution status, separate from classification;
- resolution status and policy reference, unresolved absent authorization;
- downstream checks/projections/claims affected.

Do not infer a resolution field from the check result enum. A check can detect a conflict while its policy disposition remains unresolved.

## Report-level consistency obligations

A later report design should be able to demonstrate that:

1. Every finding refers to evidence in the same declared input snapshot/run.
2. Every comparison names the contract/version that makes its fields comparable; otherwise it says not comparable.
3. Finding counts reconcile with detailed finding rows and source/scope breakdowns.
4. Native evidence remains separately addressable when projections agree.
5. Missing, incomplete, or truncated evidence affects coverage explicitly and is not encoded as a zero-valued record.
6. Cause attribution is not stronger than the evidence; disagreement alone does not prove corruption or source untrustworthiness.
7. Unresolved required reconciliation blocks overall PASS; partial or interrupted reporting cannot look complete.
8. The report distinguishes conflict detection, causal diagnosis, and policy-authorized resolution.
9. Duplicate/replay classification does not silently deduplicate evidence or change event counts.
10. Any downstream reconstructed state affected by a disagreement is identified, without claiming a particular source winner.

## Unresolved dependencies

- Source admission/authority and allowed source modes.
- Canonical comparability and normalization contracts, including time domains, granularity, units, and revisions.
- Whether a source-mode mapping is permitted and how its evidence is retained.
- Required conflict categories, scope denominators, and which checks/claims they block.
- Report schema, identifiers, retention/access rules, and completion lifecycle.
- Independent verifier trust anchors and common-mode controls.

These remain decisions for the appropriate owner; this review selects none.

## B1–B7 status

- **B1 — OPEN:** native identities, digest domains, and projection versions must remain distinct.
- **B2 — OPEN:** absence cannot stand in for verified genesis or complete source coverage.
- **B3 — OPEN:** ambiguous durability must not be reported as a resolved source conflict.
- **B4 — OPEN:** truncation/retention loss must be explicit in findings and coverage.
- **B5 — OPEN:** filesystem/path consistency does not establish source authority or resolve conflicts.
- **B6 — OPEN:** independent verifier/report must preserve comparability, finding evidence, scope, and unresolved disposition.
- **B7 — OPEN:** eventual reconciliation/crash acceptance must cover finding preservation and interrupted reports; no tests authorized here.

## Disposition

The existing check mapping supplies useful check-level evidence fields, but it does not yet explicitly define a source-disagreement finding model, comparability reason, separate cause/resolution status, or downstream impact linkage. Those are report-design gaps, not a reason to select a source or reconciliation rule.

Documentation-only review on `detector-warmstart-v1`; canonical `price-action-v1` remains untouched. No implementation or execution occurred.
