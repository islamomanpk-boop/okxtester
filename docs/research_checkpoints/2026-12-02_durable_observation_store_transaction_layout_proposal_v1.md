# Durable observation-store transaction layout decision — proposal v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Related specification: `docs/research_checkpoints/2026-12-02_durable_observation_event_reconciliation_spec_v1.md`

## Proposed layout

Use an **append-only observation journal plus an atomic commit manifest**.

The journal stores canonical, digest-verified observation records. A generation is not committed merely because records have been appended. A small manifest is the single commit point and names:
- committed generation and parent manifest hash;
- committed journal byte/record range and terminal journal hash;
- checkpoint path/hash and global source-ledger cursor;
- batch ID and schema versions.

Write ordering:
1. Verify current manifest/checkpoint and source-ledger cursor.
2. Append staged canonical records; flush and fsync journal.
3. Write a complete new manifest to a same-directory temporary file; flush and fsync.
4. Atomically replace the manifest and fsync its directory.
5. Only then acknowledge the generation.

Recovery trusts only the last valid committed manifest. Journal tail beyond its committed range is uncommitted and must be ignored or quarantined without altering committed bytes. A manifest that references absent, malformed, or hash-mismatched journal content/checkpoint fails closed.

## Rationale

- Avoids rewriting an unbounded observation history for each checkpoint.
- Keeps the atomic commit object small and compatible with the existing same-directory atomic-replace pattern.
- Makes crash-before-manifest-commit distinguishable from crash-after-commit.
- Supports deterministic duplicate detection using event ID plus digest.

## Required safeguards

- Enforce a single writer with an OS-level lock/lease; a second writer must fail closed.
- Never truncate or rewrite committed journal bytes during normal operation.
- Define canonical encoding, record framing, hash-chain rules, and bounded recovery scan before implementation.
- Test disk-full, short-write, fsync/replace failpoints, orphan journal tail, corrupted manifest, corrupted committed range, and retry after commit-before-ack.
- Keep compaction out of scope until a separately reviewed protocol preserves auditability and recovery.

## Status and authorization

This is a design proposal, not implementation approval. The reconciliation specification's acceptance criteria remain mandatory. No collector/runtime, paper observation, order intent, fill, PnL, or Phase 3 gate promotion is authorized.
