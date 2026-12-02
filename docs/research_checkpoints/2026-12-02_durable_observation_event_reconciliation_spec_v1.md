# Durable five-phase observation-event reconciliation — specification v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: **Design only; implementation and runtime are not authorized by this specification.**

## 1. Purpose and scope

Specify how deterministic unified observation envelopes are durably recorded and reconciled with hash-chain-verified market evidence after restart.

This is an offline research-observation component. It must not create or authorize exchange requests, orders, fills, PnL, paper-trading actions, or strategy decisions. It does not change Phase 3 Gate 0–7 status.

Existing contracts:
- Envelope: `UNIFIED_FIVE_PHASE_OBSERVATION_EVENT_V1`.
- Atomic state checkpoint: `UNIFIED_FIVE_PHASE_ATOMIC_CHECKPOINT_V1`.
- Read-only market-ledger replay currently reports `persisted_observation_reconciliation=NOT_PERFORMED`.

## 2. Required invariants

1. **Deterministic identity:** retain envelope `event_id` and `event_sha256`; never derive a new identity from persistence order or wall-clock receipt time.
2. **Append-only evidence:** persisted observation records are immutable. A conflicting payload for an existing ID is a hard integrity error, not an update.
3. **Exactly-once effect, not exactly-once execution:** retries may encounter an already-written event, but must not create a second logical record or advance state twice.
4. **Source binding:** each persisted observation references its source event/manifest identity. Market-ledger integrity and checkpoint cursor validation remain prerequisites.
5. **Atomic commit boundary:** an observation batch and the state checkpoint/cursor that claims it are committed as one recoverable generation, or recovery must unambiguously identify the prior/new complete generation.
6. **Fail closed:** malformed records, unknown schema versions, hash mismatch, missing source references, conflicting duplicate IDs, cursor gaps, or unsupported migration stop reconciliation.
7. **Read-only source:** reconciliation never edits the source market evidence ledger or raw data.
8. **No execution side effects:** order/fill/PnL flags remain false; no order-intent interface is introduced.

## 3. Persistence record contract

Each stored envelope record must include:
- schema version, deterministic event ID, event digest;
- canonical envelope bytes (or canonical JSON representation);
- source event ID(s), source manifest hash, asset, event kind and event time;
- persistence generation and batch identifier;
- integrity linkage to the preceding observation record (sequence/hash) if a hash chain is used.

Canonicalization must be specified and versioned. Hash verification must be performed on canonical content, not pretty-printed file bytes. A repeated event ID with the same digest is an idempotent duplicate; the same ID with a different digest is a fatal conflict.

## 4. Reconciliation algorithm

Given a verified market ledger, validated checkpoint, and committed observation store:

1. Verify the full source-ledger hash chain and exact global and per-asset checkpoint cursors.
2. Verify observation-store integrity, schema versions, record sequence/hash chain, and committed generation metadata.
3. Restore the supervisor from the checkpoint and deterministically replay only source market-candle records after the checkpoint cursor.
4. For each generated envelope:
   - if its event ID is absent, stage it for the next atomic batch;
   - if present with the same digest and canonical content, treat as already committed and do not apply its state effect again;
   - if present with a different digest/content, fail closed and preserve all inputs.
5. Validate that every previously committed observation claimed by the checkpoint generation is accounted for, and that no persisted observation references source evidence beyond the verified ledger head.
6. Commit staged observations and the corresponding new checkpoint/cursor as one recoverable generation. A crash must recover either the complete previous generation or the complete new generation—never a checkpoint that claims uncommitted events or events whose state effect is absent.
7. Emit a reconciliation report with source ledger head, prior/new checkpoint generation and cursor, persisted/new/duplicate counts, conflicts, gaps, hashes, and explicit read-only/no-execution flags.

The system must not silently “repair” conflicting records or skip missing observations. Recovery from a conflict requires a separately reviewed, versioned procedure.

## 5. Crash/restart and idempotency cases to test

- Crash before staging; restart produces the same event IDs and digests.
- Crash after event staging but before commit; staged data is ignored or safely resumed without duplicate logical records.
- Crash during commit; recovery selects exactly one complete generation.
- Crash after commit but before acknowledgment; retry recognizes the committed batch as an identical duplicate.
- Same event ID/same digest is idempotent.
- Same event ID/different digest fails closed.
- Missing or reordered observation-store sequence/hash link fails closed.
- Checkpoint ahead of observation-store commit and observation store ahead of checkpoint are both detected and recover deterministically without mutation.
- Source-ledger cursor missing, mismatched, or beyond verified head fails closed.
- Replaying identical source rows produces byte-identical canonical envelopes.
- Five-asset routing and simultaneous phase-state/candidate events remain deterministic.
- All source ledger, raw data, and prior committed generations remain unchanged.

## 6. Explicitly unresolved design choice

Before implementation, select and document one transaction layout:
- **Single atomic generation bundle** containing checkpoint plus newly committed observation records; or
- **Append-only observation journal plus atomic commit manifest** that names the committed journal range and checkpoint hash.

Do not implement a loose sequence of independent writes. The choice must account for filesystem atomicity, fsync ordering, recovery on the current small VPS, and testability. A concurrent-writer lock is required if more than one writer can ever target the store; otherwise enforce and test a single-writer lease/guard.

## 7. Acceptance criteria

- Frozen protocol and transaction layout before coding.
- Synthetic tests cover all invariants and crash points.
- Independent verifier reproduces event IDs/digests and reconciles store versus checkpoint without mutating either.
- CI passes on the exact commit.
- Evidence record documents tested limits and explicitly leaves live collector, VPS long-duration resilience, paper observation, execution, and Phase 3 gate status unchanged.

## 8. Next step

Review the transaction-layout choice and its resource/atomicity implications. Only after that design review should a separately bounded implementation task be considered. No paper observation or runtime startup is authorized here.
