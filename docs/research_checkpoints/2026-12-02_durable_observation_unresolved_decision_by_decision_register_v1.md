# Durable observation unresolved decision-by-decision register v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation/inventory only  
Status: unresolved policy and contract questions remain; recorded D0 owner decisions are carried forward; all seven blockers OPEN

## 1. Purpose and boundary

This register consolidates the policy and contract questions that remain unresolved after the D0 owner decisions were recorded. Read it together with `2026-12-02_durable_observation_verifier_d0_owner_decision_register_v1.md`: that register is the record of decisions already made; this document tracks remaining questions and dependencies. A documentation recommendation must not be mistaken for a new owner decision.

This is not a questionnaire and does not request an immediate decision. The recorded initial source-mode decision is ledger-only; historical-file and REST modes are deferred, not rejected. Remaining details in this register are not approved by that scope decision. The instruction “continue” authorizes documentation-only review, not further policy selection, contract freeze, implementation, acceptance, or runtime activity.

## 2. Decision status vocabulary

- **RECORDED OWNER DECISION** — an authorized policy direction is recorded in the D0 owner decision register; dependent details may still be unresolved.
- **UNDECIDED** — multiple policy options remain; no authorized selection recorded.
- **BLOCKED BY DEPENDENCY** — cannot be finalized until an earlier decision is made.
- **SPECIFICATION GAP** — policy direction may be known later, but exact schema/bytes/semantics are not defined.
- **EMPIRICAL PROOF REQUIRED** — documentation alone cannot establish the property.
- **NOT AUTHORIZED** — implementation, test, deployment or runtime work requires a separate explicit authorization.

## 3. Source authority and event scope — first decision package

| ID | Decision | Options / question requiring resolution | Dependency | Current status |
|---|---|---|---|---|
| SA-01 | Authoritative durable-observation source mode | Initial verifier scope: verified append-only evidence ledger only. Historical-file and REST modes are deferred, not rejected. Their future admission requires separate review. | Recorded in D0 owner decision register; detailed identity, provenance and comparison contracts remain open. | RECORDED OWNER DECISION; dependent details OPEN |
| SA-02 | Historical-source admissibility | If historical CSV or REST-history bridge modes are considered for a later verifier scope, decide whether they are first-class evidence, seed-only inputs, or excluded; define immutable file/manifest anchor and row identity before admission. | Future source-mode review; not part of the initial ledger-only scope. | DEFERRED; NOT ADMITTED IN INITIAL SCOPE |
| SA-03 | Trusted source root/head | What independently controlled value anchors the source history: signed head, externally stored digest, controlled release manifest, or another explicit authority? Who controls and rotates it? | SA-01/SA-02. | UNDECIDED |
| SA-04 | Phase 3 lifecycle family scope | Should `candidate_cluster_finalized` be excluded explicitly, represented as a fourth envelope family, or stored as a separate versioned auxiliary record? Define retained-ledger and reconciliation behavior. | SA-01. | UNDECIDED |
| SA-05 | Event family/version evolution | How are unknown event families, schema upgrades and backward compatibility handled without silently accepting or dropping records? | SA-01/SA-04. | SPECIFICATION GAP |

### Decision implications

- Ledger-only authority simplifies row resolution but does not automatically prove that the upstream candle source is authentic.
- Hash-pinned historical inputs add source artifacts and separate row-resolution rules; their Git/path references must be anchored to exact bytes.
- Separate source-mode contracts preserve different identity/cursor semantics, but increase verifier and acceptance scope.
- Cluster-finalized exclusion must be visible in the report and reconciliation contract; inclusion requires deterministic cluster/member identity and ordering.

The initial ledger-only scope is already recorded in the D0 owner decision register. No further source mode, trust-anchor design, event-family scope or historical-source admission is selected by this unresolved register.

## 4. Identity, canonicalization and source projections — depends on package 1

| ID | Decision | Exact issue to resolve | Dependency | Current status |
|---|---|---|---|---|
| ID-01 | Preserve existing envelope-v1 bytes | Keep current envelope `event_id` projection and complete `event_sha256` canonicalization byte-for-byte compatible; publish golden vectors. | Existing-format compatibility; SA package. | REQUIRED COMPATIBILITY CONSTRAINT; vectors NOT PRODUCED |
| ID-02 | Logical identity and conflict rules | Define same logical ID/same digest, same ID/different digest, same content/different source provenance, and duplicate source binding outcomes. | SA-01/04. | UNDECIDED |
| ID-03 | Source-binding tuple per mode | Define exact lookup key/cardinality and cross-check dimensions for ledger-backed WS, historical CSV, REST bridge and any other admitted source. Avoid pretending all modes have ledger sequence/event_hash. | SA-01/02/03. | BLOCKED BY DEPENDENCY |
| ID-04 | Journal digest/chain | Decide whether a separate journal event digest or journal chain head is required. If yes, freeze schema, canonical projection, byte encoding and version. If no, document why manifest/range integrity is sufficient. | ID-02/03. | UNDECIDED |
| ID-05 | Raw JSON strictness | Define duplicate-key rejection before dictionary conversion, UTF-8 policy, unknown-key policy, finite-number policy, strict integer/bool distinction and schema evolution. | ID-01/02/04. | SPECIFICATION GAP |
| ID-06 | Timestamp and ordering semantics | Freeze timestamp precision, timezone normalization, rounding/truncation, receipt-vs-event time, equal-time deterministic tie-breaker and causal availability ordering. | SA-01; ID-03. | SPECIFICATION GAP |
| ID-07 | Manifest projection registry | Freeze separate schemas for 15m, 4H, 1D, 13-bar context, candidate source and any source-mode-specific manifests. | SA-01/02; ID-03. | SPECIFICATION GAP |
| ID-08 | Phase 3 13-bar context proof | Either persist versioned per-bar constituent references, or use a separate immutable context artifact with trusted identity and exact row resolution. | SA-01/02; ID-03/07. | UNDECIDED |
| ID-09 | Candidate source resolver registry | Specify versioned resolvers for rejection, breakout and failed-breakout identities, including physical-vs-derived row IDs and exact source artifact anchors. | SA-01/02/03; ID-03. | SPECIFICATION GAP |
| ID-10 | First-minute and gap semantics | Define the authoritative source interval, expected minute, receipt/availability boundary, earliest later observed minute, source-end/censoring and behavior for delayed/out-of-order arrivals. | SA-01/02; ID-06. | SPECIFICATION GAP |

### Identity constraints already observed

The following domains must remain distinct unless an explicit future contract proves equivalence:
- ledger `event_id` and `event_hash`;
- candle `source_event_id` and `source_event_hash`;
- candidate payload `source_event_id` and `source_event_row_ids`;
- envelope `event_id` and `event_sha256`;
- source-manifest digests;
- checkpoint cursors;
- any future journal digest/head.

Existing helpers use different canonicalization conventions: envelope-v1 defaults to `ensure_ascii=True`; ledger and the reviewed Phase 3 manifest helper use UTF-8 with `ensure_ascii=False`. Existing bytes must not be silently rewritten to unify these conventions.

## 5. Genesis and trusted checkpoint ancestry — depends on packages 1–2

| ID | Decision | Exact issue to resolve | Dependency | Current status |
|---|---|---|---|---|
| GE-01 | Absent vs initialized-empty | Distinguish missing store, explicitly initialized empty store and populated store. Missing ledger path must not implicitly prove an authorized genesis. | SA and ID packages. | UNDECIDED |
| GE-02 | Genesis representation | Exact initial ledger/journal/checkpoint/manifest bytes, schema versions, initial generation and atomic installation sequence. | GE-01; ID package. | SPECIFICATION GAP |
| GE-03 | Trusted head anchor | How the committed ledger and checkpoint head are independently conveyed and verified; define anchor update/rotation and authority. | SA-03; GE-02. | UNDECIDED |
| GE-04 | Complete ancestry | Retention and verification of every parent edge; detect missing generations, forks, rollback, substitution, generation gaps and cursor regression. | GE-02/03. | SPECIFICATION GAP |
| GE-05 | Checkpoint semantic correctness | Required independent full-prefix rebuild and canonical state projection for five aggregators, Phase 3 pending lifecycle state and five incremental contexts. | ID and source resolver package; GE-02/04. | SPECIFICATION GAP |

A checkpoint self-hash and immediate parent pointer are integrity/linkage checks only. They do not prove trusted genesis, full ancestry or semantic correctness of stored state.

## 6. Transaction and durability-unknown recovery — depends on package 3

| ID | Decision | Exact issue to resolve | Dependency | Current status |
|---|---|---|---|---|
| TX-01 | Commit order | Freeze journal append, fsync, checkpoint write/fsync/rename/directory-fsync, manifest replace/directory-fsync and acknowledgement ordering. | GE package. | SPECIFICATION GAP |
| TX-02 | Ambiguous commit boundary | Define behavior when manifest replacement may have occurred but directory fsync result is unknown; no visibility-based winner inference. | TX-01. | UNDECIDED |
| TX-03 | Recovery authority | Who may classify/resolve a durability-unknown hold, what independent evidence is required and what actions are permitted? | TX-02; GE-03. | UNDECIDED |
| TX-04 | Artifact classification | Exact states for committed, uncommitted, orphan, referenced-corrupt, partial-tail and unknown artifacts; no automatic repair. | TX-01/02; store inventory contract. | SPECIFICATION GAP |
| TX-05 | Restart behavior | Define no-write startup checks, idempotent retry conditions, recovery-hold persistence and prohibition on rollback/truncation/deletion. | TX-01–04. | SPECIFICATION GAP |

No recovery action is authorized by the current documentation.

## 7. Target filesystem and lock boundary — depends on transaction proposal

| ID | Decision | Exact issue to resolve | Dependency | Current status |
|---|---|---|---|---|
| FS-01 | Store root and inventory | Exact deployment path, required files/directories, unexpected-file policy, symlink/path-escape and path-race behavior. | TX package. | UNDECIDED |
| FS-02 | Supported filesystem/mount | Filesystem types, mount options, local-vs-network storage, same-directory rename and file/directory fsync assumptions. | TX package; FS-01. | UNDECIDED |
| FS-03 | Lock semantics | Single-host/process boundary, lock file identity, ownership, stale lock handling, process death and concurrent reader/writer semantics. | FS-01/02. | UNDECIDED |
| FS-04 | Quotas and failure model | Filesystem quota, inode limits, permissions, ENOSPC, short writes, I/O errors and reboot behavior. | FS-01/02. | SPECIFICATION GAP |
| FS-05 | Target evidence | Exact target-environment test plan and authorized inspection boundary. | FS-01–04. | EMPIRICAL PROOF REQUIRED; NOT AUTHORIZED |

No VPS inspection or write is performed in this D0 workstream.

## 8. Capacity, retention and observation horizon

| ID | Decision | Exact issue to resolve | Dependency | Current status |
|---|---|---|---|---|
| CP-01 | Workload envelope | Expected event rate, burst rate, record size distribution, batch size, checkpoint frequency and retained artifact count. | ID package; source mode. | SPECIFICATION GAP |
| CP-02 | Hard ceiling and reserve | Maximum journal/store bytes, inode reserve, free-byte reserve and preflight margin, including temporary/orphan/report artifacts. | CP-01; target filesystem. | UNDECIDED |
| CP-03 | Maximum observation horizon | Supported duration under measured workload and selected capacity ceiling. | CP-01/02. | UNDECIDED |
| CP-04 | Retention/archive | Whether archive/rotation/compaction is allowed; independent verification, restore and provenance requirements. No pruning/deletion assumed. | CP-02/03; GE-04. | UNDECIDED |
| CP-05 | Exhaustion semantics | Stop-before-write thresholds, ENOSPC/short-write handling, hold state and no-delete/no-truncate behavior. | TX package; CP-01/02. | SPECIFICATION GAP |

The proposed 1 MiB record ceiling is not frozen or tested. Current evidence does not support a safe maximum observation duration.

## 9. Independent verifier and report

| ID | Decision | Exact issue to resolve | Dependency | Current status |
|---|---|---|---|---|
| IV-01 | Verifier trust model | Required source/head anchors, verifier source/build identity, independent reviewer and report provenance. | SA, ID, GE, TX, FS and CP packages. | UNDECIDED |
| IV-02 | Stable input snapshot | How a complete store-root snapshot is captured read-only and how moving inputs, symlinks, missing/unexpected files and separate-read races are detected. | FS package; TX-04. | SPECIFICATION GAP |
| IV-03 | Full-prefix independent reconstruction | Independent rebuild from trusted genesis; define permitted pure-code reuse and prevent saved checkpoint from serving as the proof starting point. | GE-05; source resolvers. | SPECIFICATION GAP |
| IV-04 | Persisted journal reconciliation | Derive expected envelope sequence from source prefix and compare exact committed range, including missing/extra/duplicate/conflicting/reordered rows. | ID-04/07; TX-01; SA-04. | SPECIFICATION GAP |
| IV-05 | Report schema/status | Versioned check IDs, input inventory, source references, expected/observed values, PASS/FAIL/BLOCKED/NOT_RUN, limitations and overall disposition. | IV-01–04. | SPECIFICATION GAP |
| IV-06 | Report attestation | Decide whether report self-hash is sufficient for accidental corruption only, or an external signed/anchored report head is required for trust. | SA-03; IV-01. | UNDECIDED |
| IV-07 | Non-mutation proof | Exact before/after byte and directory inventory; stable snapshot; define what is covered and how incomplete observation is reported. | FS-01/02; IV-02. | SPECIFICATION GAP |

A report checksum is not an external attestation. A verifier result cannot be trusted solely because the verifier writes “PASS” into its own report.

## 10. Empirical acceptance packages (not run)

These are proof obligations, not current tasks or authorizations.

- **AC-01 Identity:** byte-exact vectors for every identity and digest domain; Unicode, duplicate JSON keys, bool-as-int, timestamp precision, equal-time ordering and conflict matrix.
- **AC-02 Source resolution:** zero/one/multiple match; wrong type/asset/instrument; source mode mismatch; reordered/missing/duplicate minute rows; wrong 13-bar context; wrong first-minute/gap row; missing or altered historical artifact.
- **AC-03 Genesis/ancestry:** interrupted genesis at every write/fsync/rename boundary; full parent traversal; missing/forked/substituted/gapped/rolled-back generations; trusted-head mismatch.
- **AC-04 Semantic reconstruction:** all five asset aggregators, 4H/daily contexts, ER/RV state, Phase 3 candidate lifecycle including pending/cluster policy; rehashed semantic tampering; byte-exact canonical comparison.
- **AC-05 Transaction recovery:** every journal/checkpoint/manifest boundary, manifest replace plus directory-fsync ambiguity, process kill/restart/reboot, no-repair behavior.
- **AC-06 Filesystem/lock/capacity:** target mount proof, concurrent lock exclusion, process-death release, rename/fsync, ENOSPC, short writes, quotas/inodes, external disk consumption and measured growth.
- **AC-07 Journal reconciliation/non-mutation:** exact expected-vs-persisted record equality, moving-input race, complete store-root inventory, byte-for-byte non-mutation, exact-commit CI and independent reproduction.

None of these acceptance packages has been executed by this review.

## 11. Current blocker mapping

| Blocker | Status | Primary unresolved packages |
|---|---|---|
| B1 — identity, digest and source projections | OPEN | SA, ID |
| B2 — empty-store genesis | OPEN | GE |
| B3 — durability ambiguity recovery | OPEN | TX |
| B4 — capacity and retention | OPEN | CP |
| B5 — VPS filesystem and lock | OPEN | FS |
| B6 — independent verifier/report | OPEN | SA, ID, GE, FS, IV |
| B7 — reconciliation and crash suite | OPEN | TX, CP, IV, AC |

All seven blockers remain OPEN. This register changes no blocker status.

## 12. Permitted next D0 work

Further safe documentation-only work may:
- cross-reference every decision ID to exact source fields and current implementation blobs;
- add a traceability matrix from each decision to verifier check IDs and acceptance fixtures;
- review whether the proposed report schema covers all failure states;
- inventory remaining source artifacts without running them.

It must not select a source mode, trust anchor, cluster event scope, recovery authority, filesystem, capacity ceiling, retention policy or attestation model. It must not edit source code, run tests/workflows, start a collector, inspect/write the VPS, begin paper observation, interact with an exchange, merge branches or change canonical Price Action control.

## 13. Source basis

This register consolidates the following D0 documents on `detector-warmstart-v1`:
- `2026-12-02_durable_observation_decision_dependency_matrix_v1.md`
- `2026-12-02_durable_observation_decision_acceptance_checklist_v1.md`
- `2026-12-02_durable_observation_decision_sequence_refinement_v1.md`
- `2026-12-02_durable_observation_source_authority_event_scope_review_v1.md`
- `2026-12-02_durable_observation_identity_source_binding_ambiguity_review_v1.md`
- `2026-12-02_durable_observation_source_reference_resolution_requirements_v1.md`
- `2026-12-02_durable_observation_genesis_checkpoint_ancestry_gap_review_v1.md`
- `2026-12-02_durable_observation_capacity_retention_storage_exhaustion_review_v1.md`
- `2026-12-02_durable_observation_independent_verifier_architecture_map_v1.md`

## 14. Disposition

D0 unresolved-question register. The initial ledger-only source scope is carried forward from the owner decision register; this document selects no additional policy, freezes no contract, authorizes no implementation or empirical acceptance, and closes no blocker. All B1–B7 remain OPEN. The work remains isolated on `detector-warmstart-v1`; canonical `price-action-v1` remains untouched.
