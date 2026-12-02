# Durable observation store proposal consistency review v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: design review; no implementation authorization

## Reviewed documents

- `2026-12-02_durable_observation_store_transaction_layout_proposal_v1.md`
- `2026-12-02_durable_observation_store_protocol_proposal_v1.md`
- `2026-12-02_durable_observation_store_filesystem_lock_contract_proposal_v1.md`
- `2026-12-02_durable_observation_journal_bounds_tail_recovery_proposal_v1.md`
- `2026-12-02_durable_observation_identity_decision_proposal_v1.md`
- `2026-12-02_durable_observation_store_authoritative_implementation_contract_proposal_v1.md`
- `2026-12-02_durable_observation_store_blocker_resolution_register_v1.md`
- `2026-12-02_durable_observation_event_reconciliation_spec_v1.md`

## Consistency findings

0. **Reconciliation spec alignment:** the reconciliation spec matches the authoritative candidate transaction sequence, treats manifest-replace/directory-fsync ambiguity as recovery hold, preserves the distinction between envelope and journal digests, and points to the blocker register for closure tracking. Its status and acceptance criteria do not imply implementation authorization. All seven register entries remain open.

1. **Transaction ordering:** the transaction-layout proposal is an earlier, incomplete sequence: it does not include the generation-specific immutable checkpoint write before manifest replacement or post-commit revalidation. Treat the more detailed authoritative implementation contract and aligned protocol/filesystem proposals as the current candidate sequence. The older layout is marked superseded and must not be treated as an alternative ordering.
2. **Commit vs durability:** manifest replacement is the logical visibility/commit boundary, while acknowledgment waits for directory-fsync confirmation and revalidation. If replacement succeeds but directory fsync fails or its outcome is uncertain, do not acknowledge or infer durability from visible files; enter recovery hold, preserve bytes, and do not rollback, truncate, or delete. Exact recovery protocol remains blocked.
3. **Digest vocabulary and source binding:** the identity proposal now consistently distinguishes existing envelope `event_id` and `event_sha256` from the optional, not-yet-defined `journal_event_digest`. Preserve and verify the envelope-v1 digest using its existing contract. Compare source-binding provenance independently. The journal digest's exact projection and covered provenance fields remain **BLOCKED**; no journal digest is defined or authorized by this terminology clarification. Source-ledger `event_hash` and journal `record_hash` remain separate integrity domains.
4. **Canonicalization:** retain envelope-v1 hash bytes unchanged and separately specify journal-record canonicalization. The envelope's default `ensure_ascii=True` differs from the ledger helper's `ensure_ascii=False`; do not substitute one for the other. Reject duplicate JSON keys at parsing boundaries before normalization/hashing. Golden vectors and independent reproduction remain required.
5. **Capacity/recovery:** the no-rotation, hard-ceiling, no-truncation policy is compatible with manifest-bounded recovery. Capacity preflight cannot eliminate a later short-write/disk-full failure. Preserve the previously committed prefix and classify appended bytes only after the committed boundary is established; durability-unknown state remains a recovery hold, not an assumed uncommitted tail.
6. **Lock/filesystem:** the proposed local POSIX/`flock` boundary is consistent with single-writer semantics, but remains unverified for the actual VPS path and mount. No deployment durability claim follows until the stated checks pass.
7. **Status discipline:** the blocker register remains authoritative for closure status. All seven blockers remain open; this review and the identity vocabulary clarification close none.

## Blocking decisions before implementation

- Freeze exact event identity, envelope digest, journal-record digest (if retained), and source-provenance projections with names, canonical bytes, and golden vectors.
- Define genesis/empty-store initialization and recovery behavior, including manifest-replacement/directory-fsync ambiguity.
- Measure synthetic event/batch growth and verify a configured storage ceiling and free-space reserve.
- Verify VPS filesystem/mount and lock behavior; define the supported failure model.
- Complete reconciliation acceptance criteria and tests, including byte-for-byte preservation, restart parity, and crash boundaries.
- Complete final cross-document review after the above decisions and evidence are available.

## Recommendation

Continue design review only. Resolve the blocking decisions in an implementation contract before source changes. This review does not authorize persistence implementation, collector/runtime work, paper observation, orders, fills, PnL, or gate promotion.


## Follow-up cross-document check (2026-12-02)

Reviewed the current reconciliation spec, authoritative implementation-contract proposal, blocker register, and acceptance-gap review together. The acceptance-gap review's eight recommendations are reflected in the spec's crash/durability wording, artifact classifications, candidate lock boundary, verifier scope, CI metadata, synthetic fixture coverage, and byte-preservation criteria.

No contradiction was found in the current documentation set on those points. This is a documentation consistency check only—not the final implementation-readiness review, because B1–B7 closure evidence is still absent. The register remains authoritative; all seven blockers remain OPEN. Candidate transaction layout and `flock` are not frozen, and no source/runtime, collector, paper-observation, execution, or gate-promotion authorization is created.
