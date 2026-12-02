# Durable observation protocol compatibility review — decision record v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: design decision record; no implementation authorization

## Code contracts inspected

- `src/unified_five_phase_atomic_checkpoint_v1.py`
- `src/paper_evidence_ledger_v1.py`

## Decisions grounded in existing code

1. **Canonical JSON:** Reuse `paper_evidence_ledger_v1.canonical_bytes` for canonical payload bytes: sorted keys, compact separators, UTF-8, and non-finite numbers rejected. Before using it for durable-store records, add explicit duplicate-key rejection at parse boundaries; Python's default `json.loads` currently accepts duplicate keys. Do not silently change the existing ledger schema or its hashing contract.
2. **Source-ledger binding:** Preserve the existing source ledger's `sequence`, `event_id`, `event_hash`, `previous_hash`, and `received_at_utc` identity fields. Reconciliation must compare the exact global cursor and each route's recorded source cursor; the current checkpoint validator already checks route sequence bounds and receipt-time bounds, but does not itself prove the complete per-asset ledger-row mapping. The replay coordinator remains responsible for exact row-to-route verification.
3. **Checkpoint compatibility:** The current checkpoint bundle already carries a generation, parent checkpoint SHA-256, source manifest ID, global ledger cursor, Phase 3 portfolio state, and all five Phase 1/2/4/5 context states. Durable-store manifest fields must bind to these existing values rather than inventing parallel cursor semantics.
4. **Immutable checkpoint files:** The current `write_atomic_checkpoint(path, ...)` atomically replaces one target path. The proposed store must call the same validation/serialization contract but use a generation-specific immutable target path; never overwrite the checkpoint referenced by the prior committed manifest.
5. **Hash-chain separation:** The source ledger's hash chain remains authoritative and read-only. The observation journal has its own chain, rooted at the defined genesis hash, and the manifest binds its committed terminal hash/range. Never conflate source event hashes with observation-record hashes.

## Proposed deployment constraint (requires review)

The initial implementation target is the existing Ubuntu VPS on a local filesystem. A POSIX advisory exclusive lock (for example, `flock` on a dedicated lock file) is a candidate single-writer mechanism, but it is **not yet frozen**. Before acceptance, specify behavior for process death, stale lock files, lock descriptor lifetime, and whether the configured data directory may reside on NFS or another filesystem with different locking/fsync guarantees. A lock file's existence alone must never be treated as proof of ownership or as a stale-lock test.

## Still unresolved before coding

- Exact deterministic observation event-ID formula, after the normalized observation schema is fixed.
- Duplicate-key-safe canonical JSON parser and canonical-byte compatibility tests.
- Exact record and manifest schema constants and versioning policy.
- Supported filesystem and lock semantics, including directory fsync and atomic rename guarantees.
- Bounded journal size/rotation policy and recovery scan limits.
- Exact crash ordering for generation-specific checkpoint, journal append, and manifest replacement, with old committed checkpoint preserved.
- Full reconciliation tests proving event-store/checkpoint/source-cursor parity across restart.

## Scope

This review is documentation only. It does not modify source code, run CI, write observation records, start a collector, authorize paper observation, or promote any gate.
