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
5. **Atomic commit boundary:** an observation batch and the state checkpoint/cursor that claims it are committed as one recoverable generation. Prior/new generation selection is promised only when durability state is unambiguous.
6. **Fail closed:** malformed records, unknown schema versions, hash mismatch, missing source references, conflicting duplicate IDs, cursor gaps, unsupported migration, or durability ambiguity stop writes and reconciliation.
7. **Read-only source:** reconciliation never edits the source market evidence ledger or raw data.
8. **No execution side effects:** order/fill/PnL flags remain false; no order-intent interface is introduced.

## 3. Persistence record contract

Each stored envelope record must include:
- schema version, deterministic event ID, envelope `event_sha256`;
- canonical envelope bytes (or canonical JSON representation);
- source event ID(s), source manifest hash, asset, event kind and event time;
- persistence generation and batch identifier;
- integrity linkage to the preceding observation record (sequence/hash) if a hash chain is used.

Canonicalization must be specified and versioned. Hash verification must be performed on canonical content, not pretty-printed file bytes. A repeated event ID with the same envelope digest and canonical content is an idempotent duplicate; the same ID with a different digest/content is a fatal conflict.

Do not conflate envelope `event_sha256` with any journal-record digest. The journal digest name, canonical byte projection, and exact source-provenance coverage remain **BLOCKED** pending golden vectors.

## 4. Reconciliation algorithm

Given a verified market ledger, validated checkpoint, and committed observation store:

1. Verify the full source-ledger hash chain and exact global and per-asset checkpoint cursors.
2. Verify observation-store integrity, schema versions, record sequence/hash chain, and committed generation metadata.
3. Restore the supervisor from the checkpoint and deterministically replay only source market-candle records after the checkpoint cursor.
4. For each generated envelope:
   - if its event ID is absent from the committed prefix, stage it for the next atomic batch;
   - if present with the same envelope digest and canonical content, treat as already committed and do not apply its state effect again;
   - if present with a different digest/content, fail closed and preserve all inputs.
5. Validate that every previously committed observation claimed by the checkpoint generation is accounted for, and that no persisted observation references source evidence beyond the verified ledger head.
6. Commit staged observations and the corresponding new checkpoint/cursor as one recoverable generation. A crash may select the prior or new generation only when commit durability is unambiguous. If manifest replacement succeeded but directory fsync failed or its completion is unknown, enter recovery hold; do not infer commit from visible files, roll back, truncate, or accept new writes.
7. Emit a reconciliation report with source ledger head, prior/new checkpoint generation and cursor, persisted/new/duplicate counts, conflicts, gaps, hashes, and explicit read-only/no-execution flags.

The system must not silently “repair” conflicting records or skip missing observations. Recovery from a conflict requires a separately reviewed, versioned procedure.

## 5. Crash/restart and idempotency cases to test

- Crash before staging; restart produces the same event IDs and envelope digests.
- Crash after staging but before commit; staged data is ignored or safely resumed without duplicate logical records.
- Crash during commit at every write/fsync/rename boundary; prior/new generation is selected only if durable state is unambiguous.
- Manifest replacement success followed by directory-fsync failure/unknown completion enters non-writing recovery hold; no automatic rollback or commit claim.
- Crash after a **confirmed durable** commit but before acknowledgment; retry recognizes the committed batch as an identical duplicate.
- Retry after a durability-unknown outcome is prohibited until an approved recovery procedure resolves it.
- Same event ID/same digest and canonical content is idempotent.
- Same event ID/different digest or content fails closed.
- Missing or reordered observation-store sequence/hash link fails closed.
- Unreferenced journal tail bytes and orphan checkpoints are reported as uncommitted artifacts; they are not truncated or deleted.
- Manifest-referenced journal/checkpoint mismatch is corruption or recovery hold, not a repair opportunity.
- Source-ledger cursor missing, mismatched, or beyond verified head fails closed.
- Replaying identical source rows produces byte-identical canonical envelopes.
- Five-asset routing, equal-timestamp ordering, and simultaneous phase-state/candidate events remain deterministic.
- All source ledger, raw data, existing checkpoint, and prior committed journal/checkpoint bytes remain unchanged; verify with pre/post hashes on success and failure paths.

## 6. Transaction layout and writer control

**Current candidate:** append-only observation journal plus atomic commit manifest naming the committed journal range and generation-specific checkpoint hash. This is the candidate described in `2026-12-02_durable_observation_store_authoritative_implementation_contract_proposal_v1.md`; it supersedes the earlier simplified transaction ordering.

Candidate sequence: validate and resolve idempotency; append and fsync journal; write/fsync/rename immutable generation checkpoint and fsync its directory; write/fsync/replace manifest and fsync its directory; revalidate committed references; acknowledge only after successful revalidation.

The manifest is the logical commit pointer. A manifest-replace/directory-fsync ambiguity is durability-unknown and enters recovery hold. The exact recovery mechanism remains **BLOCKED**; no power-loss durability claim is permitted until it is designed and tested.

Candidate writer control is a stable lock file with advisory `flock` on a single host/local POSIX filesystem. This is not frozen: verify the target VPS filesystem/mount and lock exclusion, process-death release, and reboot behavior before selecting it. Do not introduce a separate lease unless its interaction and ownership rules are explicitly specified.

## 7. Acceptance criteria

Before implementation approval:

- Freeze the protocol, canonical byte projections, identity/digest/source-binding golden vectors, genesis behavior, transaction layout, and ambiguous-durability recovery policy.
- Synthetic tests cover all invariants and every crash/write/fsync/rename boundary, including post-preflight short write/ENOSPC.
- Independent verifier is read-only and checks source-ledger chain/head, global/per-asset cursors, envelope IDs/hashes, journal canonical bytes/digest projection, committed journal range/chain, checkpoint hash/cursors, and reconciliation counts. Publish a versioned stable report schema.
- Fixtures cover all five assets, source-head boundaries, equal-timestamp ordering, missing/duplicate source references, and simultaneous phase/candidate records.
- Prove byte-for-byte non-mutation of source ledger, raw data, existing checkpoint, and prior committed journal/checkpoint bytes on success and failure paths.
- CI evidence records exact commit SHA, workflow/run identity, test suite/version, and artifact/report hashes. CI does not replace target-VPS filesystem/lock or power-loss tests.
- Verify configured storage ceiling, free-space reserve, batch/record bounds, and maintenance/archive procedure from measured growth.
- Evidence record explicitly leaves live collector, VPS long-duration resilience, paper observation, execution, and Phase 3 gate status unchanged.

## 8. Current blockers and next step

The journal-plus-manifest layout is a **candidate**, not frozen. Implementation remains blocked by:
- exact journal digest and source-provenance projections with golden vectors;
- genesis/empty-store initialization and partial-genesis recovery;
- approved handling of manifest-replace/directory-fsync ambiguity;
- measured capacity ceiling, reserve, batch bounds, and maintenance procedure;
- target VPS filesystem/mount and writer-lock verification;
- completed acceptance tests and independent-verifier report schema.

Next step: maintain closure evidence in the durable observation-store blocker resolution register, then perform the final cross-document consistency review. Any source changes require a separately scoped implementation authorization after all blockers are closed. No paper observation or runtime startup is authorized here.
