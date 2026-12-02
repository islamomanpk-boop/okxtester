# Durable observation store protocol — proposed v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: **protocol proposal; not implementation authorization**
Related:
- `docs/research_checkpoints/2026-12-02_durable_observation_event_reconciliation_spec_v1.md`
- `docs/research_checkpoints/2026-12-02_durable_observation_store_transaction_layout_proposal_v1.md`
- `docs/research_checkpoints/2026-12-02_durable_observation_store_authoritative_implementation_contract_proposal_v1.md`

> **Status note:** This protocol is an earlier candidate. Where its recovery language conflicts with the authoritative implementation-contract proposal or updated reconciliation spec, those newer documents govern. The protocol remains blocked and is not frozen for implementation.

## 1. Scope and invariants

This protocol covers durable, read-only observation-event persistence and reconciliation with a source ledger and atomic checkpoint. It does not authorize a collector, paper runtime, order intent, modeled fill/PnL, or gate promotion.

Required invariants:

1. A committed observation is immutable and append-only.
2. The commit manifest is the logical authority for the committed journal boundary, subject to the unresolved durability-unknown case.
3. Acknowledgment occurs only after manifest durability confirmation and post-commit revalidation.
4. Repeating an event ID with the same verified envelope identity/content is idempotent; the same ID with different content fails closed.
5. A checkpoint and the observation batch it represents become committed as one logical generation.
6. Source ledger bytes are read-only. Any source/checkpoint/store mismatch stops reconciliation without repair or advancement.
7. Exactly one writer may hold the store lock. No lock, stale/uncertain lock ownership means fail closed.

## 2. Canonical encoding and journal framing

Candidate journal encoding is UTF-8 canonical JSON:
- object keys sorted lexicographically;
- no insignificant whitespace;
- non-ASCII characters emitted as UTF-8;
- duplicate object keys rejected at parsing;
- NaN and Infinity rejected;
- timestamps represented as integer Unix milliseconds;
- decimal-valued measurements represented as canonical decimal strings where schema requires;
- canonical bytes are the exact bytes hashed and persisted.

Each journal record is one line: canonical JSON bytes followed by a single LF byte. CRLF, blank lines, missing final LF within a committed range, oversized records, invalid UTF-8, or non-canonical JSON are invalid. Proposed record maximum is 1 MiB; enforce before parsing.

The proposed record fields include protocol/version, record type, event ID, a journal digest, chain fields, batch/generation/schema metadata, source binding, and normalized observation payload. Exact event-ID formula, payload schema, digest projection, and provenance coverage are **BLOCKED**; do not treat this field list as frozen.

## 3. Commit manifest

The candidate manifest is canonical JSON and is replaced atomically. Proposed fields:
- protocol and manifest schema versions;
- generation and parent manifest hash;
- batch ID;
- journal path, committed byte end (exclusive), record count, first and terminal record hashes;
- generation-specific checkpoint path/hash;
- exact global and per-asset source-ledger cursors;
- audit timestamp (not identity);
- manifest hash over the specified canonical projection.

Generation monotonicity, byte-boundary validation, checkpoint/cursor parity, and path confinement must be specified and tested before implementation. Genesis/empty-store format and partial-genesis recovery are **BLOCKED**.

## 4. Transaction and recovery rules

The current candidate sequence is in the authoritative implementation-contract proposal: validate; resolve idempotency; append and fsync journal; write/fsync/rename immutable generation checkpoint and fsync its directory; write/fsync/replace manifest and fsync its directory; revalidate; acknowledge only after confirmation.

The manifest replacement is the logical commit point, but visible replacement alone does not prove durability. If replacement succeeds and directory fsync fails or completion is unknown:
- do not acknowledge;
- return durability-unknown;
- enter non-writing recovery hold on restart;
- do not infer commit from visible files, automatically select an older manifest, roll back, truncate, or delete evidence.
The mechanism for resolving this state is **BLOCKED** and must be separately approved and fault-tested.

For an unambiguous pre-commit failure, bytes after the committed manifest boundary and unreferenced generation checkpoints are uncommitted artifacts. Report them without mutating committed bytes. A manifest that references missing, malformed, or hash-mismatched content is corruption and fails closed.

A retry may recognize a duplicate only after the relevant generation is confirmed durable. Retry after durability-unknown is prohibited until approved recovery resolves the outcome.

## 5. Reconciliation semantics

For a requested source-ledger range:
- validate the source ledger’s hash chain and exact cursor continuity;
- restore only a checkpoint whose hash, generation, and source cursors match the accepted manifest;
- replay source records deterministically from the checkpoint cursor;
- compare generated observations to persisted observations by event ID and verified envelope content;
- treat exact matches as already persisted, stage missing observations, and reject conflicting matches;
- commit staged observations and corresponding checkpoint using the candidate transaction sequence;
- report exact source range, generated/matched/new counts, committed generation, and fail-closed reason.

The operation must not alter source ledger content, create execution artifacts, or claim exactly-once behavior outside this local single-writer store.

## 6. Required test matrix before implementation acceptance

Tests must cover:
- canonicalization determinism, duplicate-key/NaN rejection, UTF-8 and size limits;
- record framing, LF boundaries, digest and chain verification;
- manifest canonicalization/hash, parent/generation monotonicity, path confinement;
- same-ID/same-content retry and conflicting identity rejection;
- exact source and per-asset cursor matching, missing/duplicate/out-of-order source rows;
- crash/failpoint after each write, fsync, rename, directory-fsync, revalidation, and acknowledgment boundary;
- short write, disk full, fsync error, atomic-replace error, and directory-fsync error;
- explicit manifest-replace-success/directory-fsync-failure recovery hold;
- orphan journal tail and orphan checkpoint before manifest commit;
- retry after confirmed durable commit-before-ack; no retry after durability-unknown before recovery;
- corruption in committed journal, checkpoint, or manifest fails closed without mutation;
- two writers contend: exactly one obtains the lock;
- byte-for-byte proof that source ledger and previously committed journal prefix remain unchanged after success and failure;
- reconciliation parity across restart and replay, with no duplicate persisted event IDs.

Every test must assert both reported status and relevant on-disk bytes. Test fixtures must be synthetic; no network, exchange credentials, orders, fills, PnL, or paper observation.

## 7. Decisions still required before coding

Explicitly freeze in a reviewed implementation contract:
- deterministic event-ID formula and complete observation schema;
- envelope versus journal digest names, byte projections, and source-binding coverage;
- generation-specific checkpoint naming and orphan handling;
- genesis and partial-genesis recovery;
- exact lock mechanism, stale-lock handling, and supported filesystem assumptions;
- journal/store capacity bounds and maintenance policy;
- source-ledger canonicalization adapter, if needed;
- approved durability-unknown recovery mechanism.

Until these decisions and the reconciliation acceptance criteria are closed, this document remains design-only. No persistence implementation or paper/runtime authorization follows from it.
