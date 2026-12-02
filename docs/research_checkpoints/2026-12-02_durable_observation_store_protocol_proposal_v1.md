# Durable observation store protocol — proposed v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: **protocol proposal; not implementation authorization**
Related:
- `docs/research_checkpoints/2026-12-02_durable_observation_event_reconciliation_spec_v1.md`
- `docs/research_checkpoints/2026-12-02_durable_observation_store_transaction_layout_proposal_v1.md`

## 1. Scope and invariants

This protocol covers durable, read-only observation-event persistence and reconciliation with a source ledger and atomic checkpoint. It does not authorize a collector, paper runtime, order intent, modeled fill/PnL, or gate promotion.

Required invariants:

1. A committed observation is immutable and append-only.
2. The commit manifest is the sole authority for the committed journal boundary.
3. Acknowledgment occurs only after the manifest commit is durable.
4. Repeating an event ID with the same canonical digest is idempotent; the same ID with a different digest fails closed.
5. A checkpoint and the observation batch it represents become committed as one logical generation.
6. Source ledger bytes are read-only. Any source/checkpoint/store mismatch stops reconciliation without repair or advancement.
7. Exactly one writer may hold the store lock. No lock, stale lock, or uncertain lock ownership means fail closed.

## 2. Canonical encoding and journal framing

Protocol v1 uses UTF-8 canonical JSON:
- object keys sorted lexicographically;
- no insignificant whitespace;
- non-ASCII characters emitted as UTF-8;
- duplicate object keys rejected;
- NaN and Infinity rejected;
- timestamps represented as integer Unix milliseconds;
- decimal-valued measurements represented as canonical decimal strings, not binary floats;
- canonical bytes are the exact bytes hashed and persisted.

Each journal record is one line: canonical JSON bytes followed by a single LF byte. CRLF, blank lines, missing final LF within a committed range, oversized records, invalid UTF-8, or non-canonical JSON are invalid. Record maximum size is 1 MiB; the implementation must enforce the limit before parsing.

Each record contains:
- `protocol_version`: integer 1;
- `record_type`: `observation`;
- `event_id`: stable deterministic identifier;
- `event_digest`: lowercase SHA-256 hex of canonical event content excluding `event_digest` and chain fields;
- `previous_record_hash`: prior committed/appended record hash, or 64 zeroes for the first record;
- `record_hash`: lowercase SHA-256 hex over canonical record content excluding `record_hash`;
- `batch_id`, `generation`, and `schema_version`;
- source binding: source ledger ID, source sequence/cursor, source event ID and source event hash;
- observation payload, including instrument, observation type, event time, and the complete normalized content required for deterministic comparison.

The exact event-ID derivation and observation payload schema must be fixed by the implementation’s schema document before code is written. IDs must not depend on process-local counters, wall-clock creation time, or unordered serialization.

## 3. Commit manifest

The manifest is canonical JSON and is replaced atomically. Required fields:
- `protocol_version`, `manifest_schema_version`;
- `generation`, `parent_manifest_hash` (null only for genesis);
- `batch_id`;
- `journal_path`, `committed_byte_end` (exclusive), `committed_record_count`;
- `first_record_hash`, `terminal_record_hash` (both null only for an empty genesis);
- `checkpoint_path`, `checkpoint_sha256`;
- exact global source-ledger cursor and per-asset cursors;
- `created_at_unix_ms` for audit only, not identity;
- `manifest_hash`, computed over canonical manifest content excluding that field.

Manifest generation must increase by exactly one and parent hash must equal the currently accepted manifest hash. The committed journal boundary must be monotonic and end on a record LF boundary. The checkpoint must identify the same generation, batch, and source cursors. Paths must be confined to the configured store directory; symlinks and path traversal are rejected.

## 4. Transaction and recovery rules

Under the exclusive writer lock:

1. Validate the current manifest, its hash, committed journal range/hash chain, checkpoint hash, and source cursor.
2. Stage the candidate observations and checkpoint without changing the accepted manifest.
3. Validate IDs/digests against committed observations. Same ID + same digest is a no-op; same ID + different digest is a hard conflict.
4. Append only new records in deterministic order; flush and fsync the journal.
5. Write the complete next checkpoint to a generation-specific, immutable path (never overwrite the checkpoint referenced by the current manifest), using a temporary file in that directory; flush and fsync it, atomically rename it to its final generation-specific name, then fsync that directory.
6. Write the complete next manifest to a same-directory temporary file; flush and fsync it, atomically replace the manifest, then fsync the manifest directory.
7. Acknowledge only after step 6 succeeds and the committed state revalidates.

The manifest replacement is the logical commit point. If a crash occurs before it, appended journal bytes and any newly written generation-specific checkpoint not referenced by the accepted manifest are uncommitted. Recovery ignores/quarantines these tails and orphan files; it must not truncate or rewrite bytes inside the committed range. The prior manifest and its checkpoint remain intact. If a crash occurs after manifest replacement but before acknowledgment, recovery recognizes the committed generation and a retry returns the already-committed result without duplicating records.

Recovery must fail closed if the manifest is absent (except explicit initialization), malformed, non-canonical, hash-invalid, references missing or mismatched checkpoint/journal bytes, has an invalid chain, or conflicts with source cursors. Do not select an older manifest automatically or silently roll back. Recovery may quarantine only data strictly beyond the accepted committed boundary; quarantine itself must not mutate committed data.

## 5. Reconciliation semantics

For a requested source-ledger range:
- validate the source ledger’s hash chain and exact cursor continuity;
- restore only a checkpoint whose hash, generation, and source cursors match the accepted manifest;
- replay source records deterministically from the checkpoint cursor;
- compare generated observations to persisted observations by event ID and digest;
- treat exact matches as already persisted, stage missing observations, and reject conflicting matches;
- commit staged observations and the corresponding checkpoint using Section 4;
- report the exact source range, generated/matched/new counts, committed generation, and any fail-closed reason.

The reconciliation operation must not alter source ledger content, create execution artifacts, or claim exactly-once behavior outside this local single-writer store.

## 6. Required test matrix before implementation acceptance

Tests must cover:
- canonicalization determinism, duplicate-key/NaN rejection, UTF-8 and size limits;
- record framing, LF boundaries, digest and chain verification;
- manifest canonicalization/hash, parent/generation monotonicity, path confinement;
- same-ID/same-digest retry and same-ID/different-digest conflict;
- exact source and per-asset cursor matching, missing/duplicate/out-of-order source rows;
- crash/failpoint after each write, flush, fsync, checkpoint replace, manifest replace, and acknowledgment boundary;
- short write, disk full, fsync error, atomic-replace error, and directory-fsync error;
- orphan journal tail and orphan checkpoint before manifest commit;
- retry after commit-before-ack;
- corruption in committed journal, checkpoint, or manifest fails closed without mutation;
- two writers contend: exactly one obtains the lock;
- byte-for-byte proof that source ledger and previously committed journal prefix remain unchanged after success and failure;
- reconciliation parity across restart and replay, with no duplicate persisted event IDs.

Every test must assert both the reported status and relevant on-disk bytes. Test fixtures must be synthetic; no network, exchange credentials, orders, fills, PnL, or paper observation.

## 7. Decisions still required before coding

The following must be explicitly frozen in a reviewed implementation contract:
- deterministic event-ID formula and complete observation schema;
- generation-specific checkpoint naming and orphan-checkpoint quarantine policy;
- exact lock mechanism, stale-lock handling, and supported filesystem assumptions;
- journal rotation policy and behavior at the 1 MiB record / configured store-size limits;
- whether the source ledger uses the same canonicalization rules or requires a separately specified adapter.

Until those decisions and the reconciliation specification’s acceptance criteria are reviewed, this document remains design-only. No persistence implementation or paper/runtime authorization follows from it.
