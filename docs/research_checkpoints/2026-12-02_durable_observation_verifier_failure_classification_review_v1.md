# Durable observation verifier failure-classification review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation and source review only  
Status: candidate classification model; no policy or schema selected

## 1. Purpose and boundary

This review separates three outcomes that must not be collapsed into one generic verifier failure:

1. incomplete or unstable input snapshot;
2. observed mutation / inability to prove non-mutation;
3. durability-unknown transaction state.

They describe different proof obligations. A snapshot can be complete while a transaction's durable commit outcome remains unknown. A verifier can observe changed inputs without proving that the verifier caused the change. An incomplete inventory does not establish that anything was modified.

This document proposes a vocabulary and decision table for owner review. It does not freeze report schema, mandatory scope, status aggregation, recovery authority or implementation. No code, tests, fixtures, workflows, collector, VPS, runtime, paper observation, exchange or trading action is authorized or performed.

## 2. Source basis

Reviewed:
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_report_outline_v1.md` — blob `29b2b618f991370262b40f51c02aab9cf1998f54`
- `docs/research_checkpoints/2026-12-02_durable_observation_verifier_check_to_report_field_mapping_v1.md` — blob `f835b44a3eed9842482111a2824ccbf6cb0f19fe`
- `docs/research_checkpoints/2026-12-02_durable_observation_input_snapshot_nonmutation_contract_review_v1.md` — blob `88a76a794e7b68af829d04a3f46b5242473f6f8f`
- `docs/research_checkpoints/2026-12-02_durable_observation_store_blocker_resolution_register_v1.md` — blob `08214cf89a0e496915e9b2309db55d37feef9b97`

The report outline already distinguishes PASS, FAIL, BLOCKED, NOT_RUN and policy-authorized NOT_APPLICABLE. It requires overall PASS to be impossible when a mandatory check is blocked, not run or failed. The mapping separately asks for snapshot completeness, before/after inventories, entry deltas and recovery classification. This review makes their interaction explicit.

## 3. Three independent classification dimensions

### 3.1 Snapshot/input-set state

| Candidate state | Meaning | Example evidence |
|---|---|---|
| `COMPLETE_STABLE` | Every required input and in-scope namespace entry was captured under the approved method, and the capture contract's consistency checks passed. | Complete inventory; all required reads succeeded; capture identity and generation bindings agree. |
| `INCOMPLETE` | The verifier cannot establish the required input set. | Required file absent or unreadable; directory traversal error; resource cap stopped capture; unknown required artifact; incomplete root listing. |
| `UNSTABLE` | Evidence indicates the captured namespace or one or more input objects changed across the capture/inspection interval, or different stages consumed different versions. | Digest/size/file identity changed; directory entry appeared/disappeared; manifest generation no longer matches captured artifacts; verifier re-opened a mutable path and received different bytes. |
| `NOT_ESTABLISHED` | No approved snapshot method or root contract exists, so completeness/consistency cannot yet be judged. | Root boundary or generation-consistency authority is undecided. |

A snapshot status is about whether the verifier knows exactly which input set it consumed. It is not a conclusion about who changed a file or whether a transaction was durably committed.

### 3.2 Non-mutation state

| Candidate state | Meaning | Example evidence |
|---|---|---|
| `UNCHANGED_WITHIN_DECLARED_SCOPE` | Complete before/after comparison found no in-scope byte or namespace changes under the approved metadata policy. | Equal raw digests/lengths and no in-scope create/delete/rename/type changes; full coverage. |
| `CHANGE_OBSERVED_ATTRIBUTION_UNKNOWN` | A difference was observed, but available evidence does not establish who or what caused it. | Input digest or namespace changed during run; another process may have written concurrently. |
| `VERIFIER_MUTATION_CONFIRMED` | Evidence specifically attributes a prohibited source-root write to the verifier. | Audited write trace or controlled test evidence tied to verifier process and source-root object. |
| `UNPROVEN_INCOMPLETE_COVERAGE` | The verifier cannot prove unchanged state because some entries or metadata could not be inspected, or no approved baseline exists. | Permission failure, traversal gap, unsupported object type, no baseline inventory. |
| `NOT_ASSESSED` | The check was not attempted. | Non-mutation audit not run. |

Do not report `VERIFIER_MUTATION_CONFIRMED` merely because a file changed during the run. Attribute only when evidence supports attribution. Conversely, do not report unchanged merely because the verifier contains no explicit write call: filesystem effects, helper behavior, atime policy and namespace operations must be considered under the approved contract.

### 3.3 Transaction durability state

| Candidate state | Meaning |
|---|---|
| `CONFIRMED_PRIOR_GENERATION` | Evidence under the approved recovery contract establishes that the previous generation remains the committed generation. |
| `CONFIRMED_NEW_GENERATION` | Evidence establishes that the new generation and all required referenced artifacts are durably committed. |
| `UNCOMMITTED_TAIL` | A tail exists beyond the last confirmed commit and is classified as uncommitted under the approved protocol. |
| `ORPHAN_ARTIFACT` | An artifact exists but is not referenced by the confirmed committed manifest/generation. |
| `REFERENCED_ARTIFACT_CORRUPTION` | A confirmed manifest references an artifact whose required content or identity check fails. |
| `DURABILITY_UNKNOWN` | Available evidence cannot establish whether the old or new generation is durably committed. |
| `NOT_CLASSIFIED` | Recovery classification was not attempted or the contract is not frozen. |

Durability is a transaction/recovery conclusion, not a synonym for input-snapshot stability. A read-only verifier must never resolve `DURABILITY_UNKNOWN` by repairing, rewriting, truncating, renaming, rolling back or acknowledging any artifact.

## 4. Mapping to report statuses

The following is a candidate mapping for individual proof checks. The final mapping depends on the approved contract and mandatory-scope policy.

| Observed condition | Relevant check result | Reason |
|---|---|---|
| Required input missing, unreadable or outside approved resource bounds | `BLOCKED` | The check lacks a complete required input set; absence is not evidence of a valid empty store. |
| Root boundary, snapshot method or authority has not been selected | `BLOCKED` or `POLICY_BLOCKED` | The verifier cannot apply a frozen rule. Exact distinction remains to be approved. |
| Input changes between verification and replay reads | `FAIL` for stable-input-consumption check; dependent proof checks `BLOCKED` | The check observed inconsistent input use. Dependent results cannot be represented as validly verified against one snapshot. |
| Before/after digest or namespace differs, attribution unknown | `FAIL` for “unchanged during run” check; attribution remains unknown | A change was observed, but this does not prove verifier-caused mutation. |
| Verifier-caused prohibited source-root write is established | `FAIL` for non-mutation check | Direct violation of read-only contract. |
| Before/after inventory cannot be completed | `BLOCKED` for non-mutation proof | Unchanged state is unproven, not disproven. |
| Transaction commit state cannot be resolved | `BLOCKED` for durability/recovery classification; state `DURABILITY_UNKNOWN` | Neither prior nor new generation may be asserted. |
| Manifest references a corrupt artifact under a frozen committed-generation contract | `FAIL` for artifact integrity/recovery check | This is a contradiction, not merely missing authority. |
| Check was not attempted | `NOT_RUN` | No evidence was collected. |
| A check is genuinely out of scope under an approved policy | `NOT_APPLICABLE` | Must cite the explicit policy/scope decision; never infer from missing data. |

A single run may legitimately contain more than one of these states. For example, the snapshot may be `COMPLETE_STABLE`, non-mutation may be `UNCHANGED_WITHIN_DECLARED_SCOPE`, while transaction durability remains `DURABILITY_UNKNOWN`. The report must preserve all three dimensions rather than forcing one label over the whole run.

## 5. Dependency and propagation rules

1. If snapshot state is `INCOMPLETE`, checks requiring the missing inputs are BLOCKED; checks that can still safely run on captured inputs may report their own limited results, but cannot imply full-store coverage.
2. If snapshot state is `UNSTABLE`, no dependent check may claim that its result applies to one coherent store generation unless the approved capture method proves it consumed a single immutable captured byte set.
3. If non-mutation is `UNPROVEN_INCOMPLETE_COVERAGE`, the verifier must not claim read-only preservation was proven.
4. If a change is observed, record the exact affected path/object, first and last observed digests/metadata, observation interval and whether attribution is known. Do not overwrite the observation with a generic BLOCKED result.
5. If durability is `DURABILITY_UNKNOWN`, recovery-related checks cannot PASS by guessing from current filenames, file visibility, latest timestamp or highest generation number.
6. A durability-unknown condition does not automatically imply that the snapshot is incomplete; it may be possible to capture all currently visible bytes consistently while still lacking proof of which commit survived.
7. A complete stable snapshot does not automatically prove source authenticity, trusted genesis, checkpoint ancestry or upstream exchange provenance.
8. Overall PASS must be impossible if any mandatory proof obligation is FAIL, BLOCKED, NOT_RUN, policy-blocked, or has a required dimension unproven. Exact optional-scope aggregation remains unresolved.
9. Report generation must preserve partial findings if later stages are blocked, while ensuring an interrupted/incomplete report cannot be mistaken for a completed PASS.
10. The verifier remains read-only. A report may recommend that an owner investigate or separately authorize recovery, but it must not perform recovery.

## 6. Candidate report structure additions

The existing common result envelope and report sections could represent the dimensions using explicit nested objects. Illustrative names only:

- `input_snapshot.status`, `method_id`, `root_scope_id`, `capture_interval`, `inventory_complete`, `unstable_inputs[]`, `inaccessible_entries[]`, `capture_manifest_digest`;
- `non_mutation.status`, `comparison_scope_id`, `before_inventory_digest`, `after_inventory_digest`, `content_deltas[]`, `namespace_deltas[]`, `metadata_policy_id`, `attribution_status`, `unobserved_entries[]`;
- `durability.status`, `committed_generation`, `candidate_generation`, `manifest_ref`, `ambiguity_reason`, `supporting_artifact_refs[]`;
- per-check `status`, `reason_code`, `dependencies[]`, `evidence_refs[]`, `limitations[]`.

Do not freeze these labels or enumerate all allowed reason codes until the upstream contracts are approved. A report-level `overall_status` must be derived from per-check results and the mandatory-scope policy, not set independently.

## 7. Example classifications (illustrative)

| Scenario | Snapshot | Non-mutation | Durability |
|---|---|---|---|
| A required checkpoint file cannot be read due to permissions | INCOMPLETE | UNPROVEN_INCOMPLETE_COVERAGE | NOT_CLASSIFIED |
| Ledger bytes differ between separate opens during one verifier run | UNSTABLE | CHANGE_OBSERVED_ATTRIBUTION_UNKNOWN unless attribution is established | NOT_CLASSIFIED unless commit ambiguity is separately evidenced |
| Complete captured generation; before/after bytes and namespace equal; manifest replace/fsync outcome has no trusted resolution | COMPLETE_STABLE | UNCHANGED_WITHIN_DECLARED_SCOPE | DURABILITY_UNKNOWN |
| Verifier is proven to have created a file inside the protected evidence root | Depends on whether the captured view was also invalidated | VERIFIER_MUTATION_CONFIRMED | Independent; classify only if transaction evidence exists |
| A manifest references a checkpoint whose digest mismatches | May be COMPLETE_STABLE | May be UNCHANGED_WITHIN_DECLARED_SCOPE | REFERENCED_ARTIFACT_CORRUPTION |
| All input files captured, but directory traversal skipped an inaccessible subtree | INCOMPLETE | UNPROVEN_INCOMPLETE_COVERAGE | NOT_CLASSIFIED |

These scenarios are not test results.

## 8. Unresolved questions

- Which conditions should be FAIL versus BLOCKED when the root/snapshot contract itself has not yet been selected?
- Is a change between before/after inventories a failed non-mutation assertion even when it is known to be an authorized concurrent writer, or should the run instead be blocked as an invalid observation window? The report should preserve both observed change and attribution regardless.
- What evidence is sufficient to attribute a write specifically to the verifier process?
- Which metadata is in scope, given atime behavior and target filesystem semantics?
- How are multiple independently failed dimensions aggregated without hiding their distinct reason codes?
- Which checks are mandatory, and how are policy-authorized optional checks represented?

No answers are selected here.

## 9. Blocker relationship

- **B1:** raw input identity and digest evidence must remain distinct from parsed and canonicalized content.
- **B2:** absent artifacts must not be mistaken for an approved empty-store genesis.
- **B3:** durability-unknown classification requires an approved commit/recovery contract and fault evidence.
- **B4:** incomplete capture caused by limits must be reported explicitly; limits require measured workload and approval.
- **B5:** file identity, namespace and metadata semantics depend on the target filesystem/mount and deployment boundary.
- **B6:** stable status vocabulary and report schema must preserve the independent dimensions.
- **B7:** acceptance must exercise concurrent changes, verifier writes, crash boundaries and byte-for-byte non-mutation.

All B1–B7 remain OPEN.

## 10. Current disposition

This is a D0 classification review only. It selects no recovery policy, snapshot mechanism, metadata scope, mandatory-check set or overall aggregation rule. No code/tests/fixtures/workflows/collector/VPS/runtime/paper observation were run. No exchange/orders/fills/PnL activity occurred. Canonical `price-action-v1` remains untouched.

All B1–B7 remain OPEN.
