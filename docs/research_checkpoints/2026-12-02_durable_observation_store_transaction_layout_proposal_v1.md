# Durable observation-store transaction layout decision — proposal v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Related specification: `docs/research_checkpoints/2026-12-02_durable_observation_event_reconciliation_spec_v1.md`

> **Superseded ordering notice (2026-12-02):** This is an early layout proposal and its five-step sequence below is incomplete. Do not use it as an implementation sequence. The current candidate sequence is in `2026-12-02_durable_observation_store_authoritative_implementation_contract_proposal_v1.md`: append/fsync journal; write and durably install generation-specific immutable checkpoint; write/fsync/replace manifest and fsync its directory; revalidate; acknowledge only after confirmation. The updated reconciliation spec and consistency review govern. Manifest replacement followed by directory-fsync failure is durability-unknown and requires recovery hold; this file does not define that recovery.

## Proposed layout

Use an **append-only observation journal plus an atomic commit manifest** as the candidate layout.

The journal stores canonical, digest-verified observation records. A generation is not committed merely because records have been appended. A small manifest is the logical commit pointer and names:
- committed generation and parent manifest hash;
- committed journal byte/record range and terminal journal hash;
- generation-specific checkpoint path/hash and global source-ledger cursor;
- batch ID and schema versions.

The sequence below is retained as historical proposal context only; it is not complete and is superseded by the notice above:
1. Verify current manifest/checkpoint and source-ledger cursor.
2. Append staged canonical records; flush and fsync journal.
3. Write a complete new manifest to a same-directory temporary file; flush and fsync.
4. Atomically replace the manifest and fsync its directory.
5. Only then acknowledge the generation.

## Rationale

- Avoids rewriting an unbounded observation history for each checkpoint.
- Keeps the atomic commit object small and compatible with the existing same-directory atomic-replace pattern.
- Makes ordinary uncommitted journal tails distinguishable from manifest-referenced committed data.
- Supports deterministic duplicate detection using event ID plus digest, subject to the unresolved digest/source-binding contract.

## Required safeguards

- Enforce a single writer with one selected, empirically verified OS-level lock mechanism; second writer fails closed.
- Never truncate or rewrite committed journal bytes during normal operation.
- Define canonical encoding, record framing, hash-chain rules, genesis, and bounded recovery scan before implementation.
- Test disk-full, short-write, fsync/replace failpoints, orphan journal tail, corrupted manifest, corrupted committed range, and retry after confirmed durable commit-before-ack.
- A retry after durability-unknown is prohibited until an approved recovery procedure resolves the outcome.
- Keep compaction out of scope until a separately reviewed protocol preserves auditability and recovery.

## Status and authorization

This is a design proposal, not implementation approval. The authoritative implementation-contract proposal and reconciliation spec remain mandatory. Unresolved digest/source projections, genesis, ambiguous durability recovery, capacity bounds, and VPS filesystem/lock verification remain blockers. No collector/runtime, paper observation, order intent, fill, PnL, or Phase 3 gate promotion is authorized.
