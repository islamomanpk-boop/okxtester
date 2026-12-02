# Durable observation verifier D0 owner decision register v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only register  
Status: unresolved questions consolidated; B1–B3, B6 sequencing and B7 acceptance-evidence decisions, B4 preliminary failure policy, and B5 owner decisions recorded

## 1. Purpose and boundary

This register consolidates recurring owner decisions across the D0 verifier reviews so they can be reviewed once without losing their original dependencies. It is an index of unresolved questions, not a decision proposal or schema.

No implementation, tests, fixtures, workflows, collector, VPS/runtime inspection or writes, paper observation, exchange activity, gate promotion, merge, or canonical project-control changes are authorized or performed. All B1–B7 remain OPEN. The branch remains isolated; canonical `price-action-v1` is untouched.

## 2. Decision clusters

### D1 — Source authority, identity and comparison contract
**Owner decision recorded: approved — initial verifier is ledger-only**
- Historical-file and REST source modes are deferred from the initial verifier; this does not declare them invalid.
- Their identity, provenance, and comparison contracts must be settled before they can be admitted.

**Remaining questions still open**
- Which source mode(s), if any, are admissible?
- What is the identity tuple for each admitted mode?
- Which identity, content-digest, manifest, checkpoint, journal and report digest domains remain distinct, and what are their canonicalization contracts?
- What provenance/authority evidence is required, including historical CSV and REST-derived material?
- When are two observations eligible for comparison, and how are source conflicts represented separately from reconciliation decisions?

**Dependencies:** B1; also B6 for independent verifier contract and B7 for reconciliation acceptance.  
**Do not infer:** source authenticity from a matching hash or successful comparison; do not select reconciliation authority here.

### D2 — Genesis, trusted ancestry and replay proof
**Owner decision recorded: approved**
- An empty store is valid only when explicitly initialized with a recorded genesis marker.
- A missing or damaged store is BLOCKED, never treated as empty.
- Require a trusted, independently preserved anchor for genesis/current head.
- Replay must reconstruct the complete history before PASS.
- Do not automatically repair or recover ambiguous history.

**Remaining questions still open**
- How is an intentionally initialized empty store distinguished from an absent or damaged store?
- What establishes trusted genesis and current head, and who/what controls those anchors?
- What ancestry evidence is required beyond self-hashes and immediate parent links?
- What is the required full-prefix reconstruction scope, including all assets, Phase 3 pending lifecycle state and incremental contexts?

**Dependencies:** B2; B1 for identity/source projections; B6 for verifier proof contract.  
**Do not infer:** a supplied checkpoint or internally consistent chain proves authentic complete history.

### D3 — Durability ambiguity and recovery authority
**Owner decision recorded: approved**
- Uncertain write/rename/fsync outcomes are classified as durability-unknown and BLOCKED.
- Preserve all evidence; do not infer commit status from filenames or visible artifacts.
- No automatic repair or recovery is authorized.

**Remaining questions still open**
- Which evidence distinguishes confirmed old commit, confirmed new commit, orphan/uncommitted material, referenced corruption and durability-unknown?
- What recovery classifications and actions are authorized for each state?
- What evidence is required after ambiguous write/rename/fsync outcomes?
- How are recovery decisions recorded without inferring authority from filenames or visible artifacts?

**Dependencies:** B3; B5 for target filesystem evidence; B7 for crash/recovery acceptance.  
**Do not infer:** ambiguous durability is a confirmed commit or authorize repair.

### D4 — Capacity, bounds and retention
**Owner decision recorded: preliminary failure policy approved**
- On short write or ENOSPC, stop accepting new evidence; preserve existing files and report the run as INCOMPLETE/BLOCKED.
- Do not automatically prune or rotate.
- Final capacity limits, resource reserves and retention remain open pending measured workload and settled verification scope.

**Remaining questions still open**
- What workload rates, record sizes, input/report bounds and resource reserves are measured and accepted?
- What capacity limits and failure behavior apply, including short writes and ENOSPC?
- What retention, rotation, archival or pruning policy—if any—is authorized?
- What evidence supports any growth/horizon estimate?

**Dependencies:** B4; B7 for fault/acceptance evidence; B6 for report bounds.  
**Do not infer:** retention/pruning permission or a safe horizon without measurements and owner policy.

### D5 — Target filesystem, locking and non-mutation boundary
**Owner decision recorded: approved**
- Exact target root and filesystem/mount identity must be supplied; do not infer them from a path.
- Verification is read-only: no repair, cleanup, rotation, pruning or writes.
- Capture a bounded before/after inventory of relevant file identities and hashes.
- Ambiguous mount, target change, or incomplete inventory means BLOCKED/INCOMPLETE, never PASS.
- Report target change separately from attribution; observed change alone does not prove verifier-caused mutation.

**Remaining questions still open**
- What exact target filesystem/mount and lock semantics must be evidenced?
- What root inventory defines the protected store, including symlinks, inaccessible paths and metadata scope?
- What snapshot method establishes stable inputs?
- What before/after evidence is sufficient to support non-mutation, and how is external/concurrent change attribution represented?

**Dependencies:** B5; B3 for durability; B6 for verifier evidence contract; B7 for race/crash acceptance.  
**Do not infer:** local POSIX/flock notes prove VPS behavior, or observed change proves verifier-caused mutation.

### D6 — Mandatory scope, coverage and exclusions
**Owner decision recorded: approved — keep B6 open pending joint resolution**
- Resolve mandatory checks, coverage rules, status vocabulary, aggregation, and report requirements together.
- Do not freeze a schema or begin implementation while these contracts remain unresolved.

**Remaining questions still open**
- Which checks and evidence dimensions are mandatory for each declared verification scope?
- How are expected denominators and raw observed counts constructed?
- Who/what can authorize exclusions or NOT_APPLICABLE, with what exact scope rule and version?
- Can limited-scope acceptance exist, and what label prevents it being represented as full-store/durable-store acceptance?

**Dependencies:** B6; B4 for resource-limited completeness; B1 for source/event-family coverage; B7 for acceptance suite.  
**Do not infer:** omitted or inaccessible scope is N/A, or raw coverage alone satisfies policy.

### D7 — Status vocabulary and field ownership
**Questions still open**
- Is POLICY_BLOCKED a distinct status or a reason subtype of BLOCKED?
- Where does NOT_ASSESSED belong relative to NOT_RUN?
- Is NOT_COMPARABLE a comparison outcome, finding, or check status?
- What proof distinguishes ABSENT from UNAVAILABLE?
- How are FAIL and unresolved cause/attribution represented?
- How are comparison findings separated from reconciliation resolution?

**Dependencies:** B6; B1 for comparison/source semantics; B2/B3/B5 for evidence states.  
**Do not infer:** candidate labels in prior reviews are approved enum values.

### D8 — Aggregation and dependency propagation
**Questions still open**
- What is the mandatory-check aggregation rule and mixed FAIL/BLOCKED/NOT_RUN precedence?
- What no-PASS invariants apply to snapshot, non-mutation, durability, genesis, reconciliation and report completeness?
- How are dependent checks represented when prerequisites fail, are blocked, or were not attempted?
- How do optional checks affect the summary while remaining visible?
- Can scoped PASS exist, and how is it distinguished from full acceptance?

**Dependencies:** B6; B1–B5 as relevant to upstream evidence; B7 for validating the accepted rules.  
**Do not infer:** the illustrative precedence in the aggregation review is normative.

### D9 — Report lifecycle, integrity, trust and schema
**Questions still open**
- What makes a report partial, finalized, internally valid, evidence-sufficient or externally attested?
- What completion marker/protocol prevents interrupted output from appearing complete?
- What report/policy/inventory/verifier version and provenance fields are required?
- What attestation or external trust anchor, if any, is required?
- What schema types, requiredness, cardinalities, enum values, versioning and canonical serialization are approved, and at what point?

**Dependencies:** B6; B1 for digest/canonicalization domains; B4 for size bounds; B7 for acceptance.  
**Do not infer:** report checksum equals signature, finalized equals verified, or schema drafting resolves policy.

## 2A. Supplemental traceability questions (from completeness audit)

These questions extend the existing clusters; they do not create new decisions, statuses or blocker closures.

### D1 / D6 / D9 — Verifier independence and common-mode risk
- Which verifier components, parsers, canonicalizers and source adapters are independent of the producer?
- What shared code/configuration creates common-mode risk, and what independent evidence is required?
- What does the verifier establish versus what remains an upstream source-authenticity claim?
**Dependencies:** B6; B1; B7.

### D1 / D3 — Source transition and temporal provenance
- Which timestamps represent source event, receipt, collection/response, durable-store and verification time?
- What prevents historical/backfilled data being represented as live-observed?
- How are source-mode transitions, gaps, overlaps and late arrivals represented without rewriting prior evidence?
**Dependencies:** B1; B3; B7.

### D1 / D6 / D7 — Producer lifecycle and event-family completeness
- Which lifecycle event types are in scope, including `candidate_cluster_finalized`?
- Must each produced event type have a validated envelope and replay/verification rule?
- How are unknown, future-version and unsupported event types represented?
**Dependencies:** B1; B6; B7.

### D1 / D2 / D6 — Cross-context source constituent completeness
- Which source constituents must be retained to independently rebuild each 15m/4H/daily context and each asset/phase?
- How are aggregation boundaries, missing constituents and partial intervals represented?
- What proves a derived context is reproducible from declared raw inputs?
**Dependencies:** B1; B2; B6; B7.

### D1 / D9 — Canonicalization and golden-vector authority
- Which canonicalization contract applies to each artifact type?
- Which approved golden vectors establish byte-for-byte behavior and version changes?
- How are Unicode, ordering, numeric representation, omitted/null fields and schema upgrades handled?
**Dependencies:** B1; B6; B7.

### D5 / D6 — Inventory and race semantics
- What happens when inventory traversal encounters unreadable paths, symlink changes, mount changes or concurrent writers?
- Is a stable snapshot required, and what is the outcome if snapshot consistency cannot be established?
- Which metadata/content changes are within the protected non-mutation boundary?
**Dependencies:** B5; B3; B6; B7.

### D3 / D6 / D8 — Acceptance evidence and test-suite contract
- Which reconciliation conflicts, crash points, restart cases, races, short writes and capacity failures require coverage?
- What independent expected-result oracles are required, and how are evidence artifacts bound to reviewed code/configuration?
- Which gaps block acceptance versus remain explicitly out of scope?
**Dependencies:** B7; B1–B5 by failure domain; B6.

### D9 / D1 / D4 — Artifact/version binding and report reproducibility
- Which exact code revision, configuration, input snapshot/root inventory, policy version and verifier build are bound to a report?
- Can a report be reproduced and independently checked from retained evidence?
- How are version mismatch or unavailable referenced artifacts reported?
**Dependencies:** B6; B1; B4; B7.

## 3. Decision ordering dependencies

The reviews indicate this dependency order, recorded as non-binding:

1. Resolve source authority/mode, identity domains, and absence/completeness proof boundaries (D1, with D2/D5 dependencies).
2. Resolve genesis/ancestry and target evidence-capture boundaries (D2, D5).
3. Resolve mandatory scope, denominators, exclusions and N/A authority (D6).
4. Resolve status ownership/vocabulary (D7).
5. Resolve aggregation, dependency propagation and scoped-result semantics (D8).
6. Resolve report lifecycle/trust requirements, then draft the field contract and schema (D9).
7. Treat implementation and acceptance as separately gated work; this register does not authorize them.

This order does not close or prioritize blockers and does not choose any option.

## 4. Source review index

- `2026-12-02_durable_observation_verifier_source_authority_mode_comparative_review_v1.md`
- `2026-12-02_durable_observation_verifier_cross_mode_reconciliation_conflict_policy_review_v1.md`
- `2026-12-02_durable_observation_verifier_source_transition_boundary_review_v1.md`
- `2026-12-02_durable_observation_verifier_mixed_source_checkpoint_reconstruction_review_v1.md`
- `2026-12-02_durable_observation_verifier_rehashed_checkpoint_semantic_tamper_review_v1.md`
- `2026-12-02_durable_observation_verifier_common_mode_failure_review_v1.md`
- `2026-12-02_durable_observation_verifier_stable_input_snapshot_review_v1.md`
- `2026-12-02_durable_observation_verifier_report_completion_and_partial_evidence_review_v1.md`
- `2026-12-02_durable_observation_verifier_evidence_reference_coverage_consistency_review_v1.md`
- `2026-12-02_durable_observation_verifier_source_disagreement_reporting_review_v1.md`
- `2026-12-02_durable_observation_verifier_disagreement_report_mapping_gap_review_v1.md`
- `2026-12-02_durable_observation_verifier_disagreement_scope_provenance_coverage_review_v1.md`
- `2026-12-02_durable_observation_verifier_incomplete_evidence_disposition_coverage_review_v1.md`
- `2026-12-02_durable_observation_verifier_review_consistency_terminology_gap_review_v1.md`
- `2026-12-02_durable_observation_verifier_check_to_report_field_mapping_v1.md`
- `2026-12-02_durable_observation_verifier_overall_disposition_aggregation_review_v1.md`
- `2026-12-02_durable_observation_verifier_terminology_to_field_decision_dependencies_review_v1.md`
- `2026-12-02_durable_observation_verifier_d0_decision_dependency_consistency_audit_v1.md`

The index preserves source titles for navigation; it does not claim every item was re-opened during this consolidation pass.

## 5. Blocker status and disposition

- B1 — OPEN (ledger-only initial scope recorded; implementation/evidence acceptance remains open)
- B2 — OPEN (owner policy recorded; implementation/evidence acceptance remains open)
- B3 — OPEN (owner policy recorded; implementation/evidence acceptance remains open)
- B4 — OPEN (preliminary failure policy recorded; measured capacity/retention and acceptance remain open)
- B5 — OPEN (policy decision recorded; implementation/evidence acceptance remains open)
- B6 — OPEN (owner approved continued deferral; contract decisions and acceptance remain open)
- B7 — OPEN (owner approved continued deferral pending acceptance-suite contract and independent expected-result evidence)

D0 register only. B1 ledger-only initial scope, B2 and B3 owner policies, B4 preliminary failure policy, B5 policy decision, and B6/B7 sequencing decisions recorded. No schema frozen, no implementation/tests/workflows/runtime run, and no blocker closed. B7 remains deferred until acceptance cases, independent expected-result oracles, and code/configuration-bound evidence are specified. Canonical `price-action-v1` remains untouched.
