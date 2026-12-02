# Durable observation store authoritative implementation contract — proposal v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: docs-only proposal; implementation remains blocked

## Purpose and authority

This document consolidates the current candidate decisions for the durable observation store. It is the single proposed implementation-contract entry point and supersedes the earlier transaction ordering in `2026-12-02_durable_observation_store_transaction_layout_proposal_v1.md`. It does not silently resolve items explicitly marked BLOCKED.

No source/runtime implementation, collector operation, paper observation, order/fill/PnL activity, or gate promotion is authorized by this document.

## Candidate transaction sequence

Under the single-writer lock, process one bounded batch:

1. Parse inputs with duplicate-object-key rejection; validate schema, source provenance, identity, ordering, and size limits. Reject non-finite numbers. Preserve existing envelope-v1 canonicalization and hashes.
2. Resolve idempotency against the committed manifest/journal prefix. An exact replay is a no-op; a conflicting reuse of an identity fails closed.
3. Construct the journal records and next checkpoint/manifest entirely from validated inputs. Keep journal canonicalization distinct from envelope-v1 canonicalization.
4. Append complete LF-framed journal records and fsync the journal. A short write or fsync error is a failed, uncommitted attempt; do not advance the manifest.
5. Write a generation-specific immutable checkpoint to a temporary file; fsync it; atomically rename it to its final generation path; fsync the containing directory.
6. Write the next manifest to a same-directory temporary file; fsync it; atomically replace the current manifest; fsync the containing directory.
7. Re-open and revalidate the committed manifest, its journal prefix, checkpoint bytes/hash, and cursor consistency. Acknowledge success only after this succeeds.
8. Release the lock.

The manifest is the logical commit pointer. A journal append or checkpoint existing without a manifest that references it is not committed. No operation may rewrite a previously committed journal prefix or checkpoint.

## Ambiguous manifest replacement / directory-fsync failure

If manifest replacement reports success but the following directory fsync fails, or the process loses power before durability is confirmed:

- Do not acknowledge the batch; return an explicit durability-unknown failure.
- Do not automatically roll the manifest back, truncate the journal, or delete checkpoints.
- On restart, enter **recovery hold**: validate and report the visible manifest, referenced journal prefix, and checkpoint, but do not accept new writes or claim durable commit status until an explicit reconciliation procedure is defined and approved.
- Preserve all bytes and artifacts for diagnosis. The last previously confirmed manifest is not necessarily recoverable unless a separately durable copy/versioning mechanism is specified.

**BLOCKED:** choose and test a recovery mechanism that can distinguish the last confirmed generation from a replacement whose directory durability is unknown. This proposal intentionally does not claim that validating the currently visible files resolves power-loss ambiguity.

## Digest and provenance vocabulary

Use distinct names and byte projections; do not use an unqualified “event digest.”

- **`event_id`**: existing envelope-v1 deterministic identity. Preserve its current definition.
- **`event_sha256`**: existing envelope-v1 SHA-256, computed and verified using the exact v1 canonicalization contract. Do not change it.
- **`journal_event_digest`**: proposed journal-level digest, only if needed. Its canonical byte projection and covered provenance fields are **BLOCKED** and must be frozen with golden vectors before implementation.
- **Source binding**: source ledger/event identity, sequence/cursor, source manifest/hash, and any other provenance fields required by the chosen record kind. Exact required fields by phase and their inclusion in the journal digest are **BLOCKED**.

Do not assume that `event_sha256` and `journal_event_digest` are interchangeable. Journal serialization must not alter source-ledger schemas or their existing hash-chain contract.

## Canonicalization and parsing

- Preserve envelope-v1 canonicalization and all existing v1 hashes byte-for-byte.
- Define journal-record canonicalization separately, using the approved source-ledger canonicalization helper only where its contract is explicitly applicable.
- Reject duplicate JSON object keys at the parser boundary, before data is normalized or hashed.
- Reject NaN/Infinity; represent timestamps as integer milliseconds and decimal quantities as strings where the schema requires them.
- Freeze UTF-8, key ordering, separators, escaping, newline framing, and hash projections with golden vectors, including non-ASCII strings.

**BLOCKED:** publish the complete canonical byte projections and expected vectors for envelope, journal record, source binding, and digest.

## Genesis and recovery

Genesis/empty-store initialization is **BLOCKED**. Before implementation, specify:
- exact initial manifest and checkpoint contents and hashes;
- whether genesis is installed through the same temp/fsync/rename/directory-fsync discipline;
- behavior if only some genesis artifacts exist after a crash;
- how recovery distinguishes a genuinely empty store from incomplete initialization.

Recovery must validate the manifest-referenced journal byte range/count/terminal hash and checkpoint path/hash. It must fail closed on corruption or mismatch. Unreferenced journal tail bytes and orphan checkpoints are reported as uncommitted artifacts; v1 recovery does not truncate, overwrite, or delete them.

## Capacity, writes, and retention

- V1 proposal: one append-only journal, no rotation or compaction.
- Enforce a configured hard store ceiling, free-space reserve, record maximum (proposed 1 MiB), and batch bound. Values must be measured and approved, not guessed.
- Preflight before append, but treat short write, ENOSPC, and fsync errors as possible after preflight. Preserve the prior committed manifest/prefix; report the appended remainder as uncommitted tail.
- Define a supported archive/maintenance process before reaching the ceiling. No automatic deletion or truncation.

**BLOCKED:** measured event/batch growth, ceiling, reserve, and maintenance procedure.

## Filesystem and locking

Candidate deployment boundary: one host, local POSIX filesystem with same-directory atomic rename, file and directory fsync semantics, and advisory `flock` on a stable lock file. Lock ownership is kernel-managed; no stale-lock takeover logic.

**BLOCKED:** verify the actual VPS path, filesystem and mount options, rename/fsync behavior, and lock exclusion/release under process termination and reboot. Until verified, make no power-loss durability claim and do not deploy.

## Required acceptance tests before implementation approval

1. Golden-vector tests for all identity/hash byte projections, including Unicode and duplicate keys.
2. Crash injection after every transaction step, including partial journal write, journal fsync error, checkpoint write/rename/fsync, manifest temp fsync, manifest replace, directory fsync, and post-commit revalidation.
3. Explicit test of manifest-replace-success + directory-fsync-failure recovery hold.
4. Restart parity: replay produces byte-identical committed state and cursor/checkpoint parity.
5. Idempotent exact replay and conflicting identity rejection.
6. Corrupt/truncated journal, manifest, checkpoint, and orphan/tail handling; no mutation of committed prefix.
7. Capacity preflight and post-preflight ENOSPC/short-write behavior.
8. VPS filesystem and lock tests on the intended deployment path.
9. Reconciliation acceptance criteria, including byte-for-byte preservation and operator-visible recovery reports.

## Current disposition

**Design only. Implementation remains blocked** by the unresolved digest/source projection, genesis protocol, ambiguous durability recovery mechanism, measured capacity limits, VPS filesystem/lock verification, and completed acceptance criteria. Resolve these explicitly and review this contract before any source changes.
