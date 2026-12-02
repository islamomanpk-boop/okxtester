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

## Consistency findings

1. **Transaction ordering:** the transaction-layout proposal is an earlier, incomplete sequence: it does not include the generation-specific immutable checkpoint write before manifest replacement or post-commit revalidation. Treat the more detailed protocol and filesystem/lock contract as the current candidate sequence. Before implementation, revise or explicitly supersede the older layout so it cannot be read as an alternative ordering.
2. **Commit vs durability:** manifest replacement is described as the logical commit point, while acknowledgment waits for manifest-directory fsync and revalidation. The implementation contract must distinguish logical visibility from durability confirmation and specify restart behavior if replacement succeeded but directory fsync failed or power loss occurred before it completed. Never acknowledge that ambiguous outcome.
3. **Event digest vs source binding:** the identity proposal preserves envelope `event_id` and `event_sha256`; the journal protocol separately defines `event_digest` over canonical event content and source-binding fields. Freeze whether the persisted digest is exactly the envelope digest or a separately named journal-content digest, and explicitly state which source provenance fields it covers. Avoid using the same word “digest” for different byte projections.
4. **Canonicalization:** retain the envelope v1 hash behavior unchanged and separately specify journal-record canonicalization, as proposed. Duplicate-key rejection must occur at input parsing; canonical serialization alone cannot detect duplicate keys already collapsed by a permissive parser.
5. **Capacity/recovery:** the no-rotation, hard-ceiling, no-truncation policy is compatible with manifest-bounded recovery. Capacity preflight cannot eliminate a later short-write/disk-full failure; that case must leave the previous manifest authoritative, preserve its committed prefix, report failure, and treat any appended bytes as an uncommitted tail.
6. **Lock/filesystem:** the proposed local POSIX/flock boundary is consistent with single-writer semantics, but remains unverified for the actual VPS path and mount. No deployment durability claim follows until the stated checks pass.

## Blocking decisions before implementation

- Publish one authoritative transaction sequence and define the ambiguous manifest-replace/fsync failure recovery case.
- Freeze exact event identity, envelope digest, journal digest, and source-provenance projections with names and golden vectors.
- Define genesis/empty-store initialization and recovery behavior.
- Measure synthetic event/batch growth and verify a configured storage ceiling and free-space reserve.
- Verify VPS filesystem/mount and lock behavior; define the supported failure model.
- Complete the existing reconciliation spec’s acceptance criteria and tests, including byte-for-byte preservation and restart parity.

## Recommendation

Continue design review only. Resolve the blocking decisions in an implementation contract before source changes. This review does not authorize persistence implementation, collector/runtime work, paper observation, orders, fills, PnL, or gate promotion.
