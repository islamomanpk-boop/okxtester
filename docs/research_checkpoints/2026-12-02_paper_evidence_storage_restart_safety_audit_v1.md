# Paper Evidence Collector — Storage and Restart Safety Audit V1

**Date:** 2026-12-02  
**Scope:** Read-only review of the Stage A/B implementation on `paper-evidence-v1` at commit `8f1e3c2e71d4369474caf7c174d408d9d73e95c9`.  
**Disposition:** Persistent or scheduled capture remains blocked. This audit makes no strategy, candidate, paper-order, or trading-policy decisions.

## Executive finding

The collector has useful safety foundations: daily JSONL ledgers, a configurable aggregate byte ceiling, append-only SHA-256 chaining, full-ledger verification on open, bounded compactor buffers, and a graceful-shutdown flush. These are not yet sufficient to claim crash-safe, restart-safe continuous collection.

Do not enable a persistent service or schedule on the basis of the current implementation.

## Findings

### F1 — Storage ceiling is checked before, not against, the pending append

In `DailyLedgerRouter.append`, the current check compares accumulated `total_bytes` with `max_bytes - 1 MiB`. The encoded record size is only known after the ledger append, and `total_bytes` is incremented after the write. Therefore the safety margin is an assumption about maximum record size, not a strict upper bound. A sufficiently large message/record can cross the configured ceiling in one append.

**Required remediation before persistent use**
- Canonically encode/size the complete prospective ledger record before writing.
- Reject the append if current bytes + encoded bytes + newline exceed the configured cap (and preserve any explicitly reserved safety margin).
- Keep the limit check and append under the same single-writer protection.
- Add boundary tests: exact fit, one byte over, oversized record, and no file/chain mutation after rejection.
- Ensure the summary reports configured cap, pre/post bytes, and stop reason.

### F2 — Compacted ticker/trade buckets are memory-resident until flush

`MarketEventCompactor` buffers ticker snapshots, trade aggregates, and seen trade IDs in memory. The capture path flushes in its `finally` block, which covers ordinary completion and many handled failures. It does not make buffered observations durable during the capture. Abrupt termination (for example, process kill, host restart, power loss, or forced termination) can lose the pending buckets and deduplication state. Confirmed candles are emitted immediately, so the loss modes differ by channel.

**Required remediation before persistent use**
- Choose and document a bounded checkpoint cadence and a durable checkpoint format for pending buckets and deduplication state, or redesign compaction so accepted source observations are durably journaled before aggregation.
- Checkpoint writes must be atomic (temporary file, fsync, atomic replace, directory fsync where supported) and versioned.
- On restore, validate schema, asset/channel scope, bucket bounds, timestamps, and checkpoint integrity; fail closed on invalid state.
- Add crash/restart equivalence tests comparing uninterrupted processing with checkpoint/restore at multiple points, including a partially filled trade second.
- Record an explicit coverage gap when recovery cannot prove continuity. Never silently imply complete market coverage.

### F3 — Trade duplicate tracking is process-local

Trade-ID deduplication uses an in-memory set. It is reset when a new `MarketEventCompactor` is created. If capture windows overlap or source messages are replayed after restart, a trade already represented in an earlier aggregate may be counted again unless the operational protocol guarantees non-overlap and records that boundary.

**Required remediation before persistent use**
- Define whether capture sessions may overlap. If they may, persist deduplication state or use a deterministic cross-session trade identity ledger with a bounded retention rule justified by venue replay behavior.
- If overlap is prohibited, enforce and record a non-overlapping session boundary and make the restart gap explicit.
- Add tests for replaying the same trade across a restart and for the chosen policy.

### F4 — Hash-chain verification detects damage but does not repair it

`PaperEvidenceLedger` verifies the complete file on startup and rejects incomplete trailing records or hash/sequence breaks. This is the correct fail-closed posture for evidence integrity, but there is no recovery procedure for a torn final write. Automatic truncation or deletion would alter evidence and is not authorized.

**Required remediation before persistent use**
- Preserve the original damaged file unchanged.
- Define a forensic recovery workflow that copies the original, records its hash/size, identifies the last verified complete record, and writes any recovered continuation to a new explicitly linked segment/file.
- Require an independently reviewed recovery report; do not silently truncate or rewrite the original.
- Add fault-injection tests for short writes, process interruption during append, and restart on a damaged tail.

### F5 — Single-writer exclusion (implemented; CI passed)

The collector now opens a persistent lock file in the evidence directory and acquires a non-blocking OS-level exclusive `flock` for the router lifetime. A second collector targeting the same directory fails closed with an explicit error. The lock file records the owning PID and purpose. The operating system releases the advisory lock when the process exits, including abnormal process termination; the lock file itself is intentionally retained and is not treated as proof that a writer is active.

A test verifies that a second router is rejected while the first holds the lock, and that a new router can acquire it after the first closes. The ledger/capture CI workflow and broader offline tests passed for this change. A separate-process test now launches a child Python process and verifies that it cannot acquire the directory lock while the parent holds it; the updated GitHub Actions run completed successfully.

**Remaining limitation**
- This is an advisory filesystem lock. It must be validated on the actual target filesystem and runner/host before deployment; network filesystems and non-POSIX platforms may have different semantics.
- The separate-process contention test is now covered in CI. Target-filesystem validation on the intended long-running host remains outstanding.

## Existing controls confirmed

- Daily `events_YYYYMMDD.jsonl` routing.
- Startup verification of existing ledger contents and hash chain.
- Append-only records with sequence numbers, unique event IDs, UTC timestamps, and SHA-256 links.
- A configured aggregate JSONL byte ceiling and a pre-append safety-margin check.
- Bounded in-memory compactor bucket and trade-ID limits that raise rather than silently discard.
- Confirmed candles emitted immediately; compacted ticker/trade buckets flushed on normal/graceful exit.
- Capture duration is bounded; reconnects are disabled in this pilot version.
- Existing build plan explicitly keeps scheduled/persistent collection disabled and defers retention/rotation/restart design.

## Safe next implementation order

1. Add strict pre-write byte accounting and boundary tests (small, isolated change).
2. Add exclusive single-writer protection and contention tests.
3. Select and implement a durable compactor recovery policy, then add crash-injection tests.
4. Define evidence-preserving damaged-tail handling and session-overlap policy.
5. Re-run bounded engineering tests and a short, explicitly bounded pilot only after the above changes are independently reviewed.

No retention deletion, automatic truncation, scheduled capture, persistent service, live/demo order, candidate generation, paper-order intent, or paper fill is authorized by this audit.

## Progress update — 2026-12-02

- Exact prospective record-size enforcement: implemented; boundary tests and CI passed.
- Exclusive directory writer lock: implemented; contention/reacquisition test and CI passed. Separate-process contention test: implemented and passed in GitHub Actions. Target-filesystem validation remains outstanding.
- Capture-session lifecycle markers: implemented in the bounded collector. A new session first verifies every existing daily ledger, appends explicit interruption markers for any prior session without a terminal marker, then records its own start. Normal bounded completion records an end marker and final status.
- Session recovery is deliberately gap-first: it does not restore in-memory compactor buckets or deduplication IDs. It never truncates, rewrites, or repairs an existing ledger. A damaged ledger causes recovery to fail closed and leaves the source bytes unchanged.
- New session-recovery unit tests cover interrupted sessions, normally closed sessions, orphan terminal markers, and damaged-ledger refusal. The ledger/capture workflow run 46932857478 and broader offline workflow run 46932857486 passed for the helper; after collector integration, runs 46932924036 and 46932924017 both passed.
- Remaining: session markers do not make pending ticker/trade buckets durable. Abrupt termination can still lose buffered compacted observations; the interruption marker records the gap rather than recovering those observations. Cross-session trade replay/deduplication policy, durable checkpoints, torn-tail forensic recovery, and target-filesystem lock validation remain outstanding.

## Current decision

**STAGE E NOT READY — CONTINUOUS CAPTURE BLOCKED.**

The 30-minute compacted pilot remains a bounded measurement, not a 30-day observation period. The observation clock has not started. Stage D's paper-order protocol remains a separate prerequisite before any simulated order lifecycle is introduced.


## Progress update — compactor checkpoint groundwork — 2026-12-02

- `MarketEventCompactor.export_checkpoint()` and `restore_checkpoint()` are implemented. The versioned snapshot includes pending ticker/trade buckets, tracked trade IDs, counters, configured limits, and a SHA-256 integrity value. Restore validates schema, hash, limits, shapes, capacities, bucket fields, decimal values, trade identity state, and requires an empty target compactor.
- Snapshot round-trip, tamper rejection without state mutation, mismatched-limit rejection, and non-empty-target rejection tests passed in GitHub Actions run 46933111795.
- Atomic checkpoint file helpers are implemented separately in `src/paper_compactor_checkpoint_v1.py`. Save uses a same-directory temporary file, restrictive file permissions, file fsync, atomic replace, and directory fsync. Restore rejects incomplete/non-JSON files and delegates integrity/schema checks to the compactor; it does not rewrite the checkpoint.
- The combined compactor workflow run 46933166778 passed, including module compilation, V2 compactor tests, and atomic checkpoint helper tests. Broader offline tests run 46933166783 also passed.
- **Important boundary:** the checkpoint helper is intentionally not connected to the market-capture loop. No checkpoint cadence, crash-window bound, capture resume behavior, or target-filesystem fsync behavior has been selected or validated. A crash can still lose pending observations since the last hypothetical checkpoint; currently there is no automatic checkpoint being written by the collector.
- Cross-session trade replay policy remains unresolved. A checkpoint can preserve the compactor's current in-memory trade-ID set, but it does not by itself prove how the exchange will replay trades across a reconnect/session boundary or prevent duplicates outside the retained set.

**Next safe step:** design and test a bounded checkpoint cadence and explicit restart policy, including a recorded coverage gap for observations after the last durable checkpoint. Keep checkpoint persistence disconnected from the collector until that policy and crash/replay tests pass.


## Additional integration blocker found during checkpoint review — 2026-12-02

Review of the current collector/compactor call path found a second-order recovery issue that must be solved before wiring checkpoint persistence:

- `MarketEventCompactor.flush()` currently increments compaction counters and clears the pending ticker/trade buckets before returning the output list.
- The collector then appends those returned events to the hash-chained ledger one at a time.
- If an append fails or the process stops part-way through that loop, the in-memory pending state has already been cleared, while only a prefix of the flush output may have reached the ledger.
- A checkpoint written before the flush would still contain the entire pending batch. Restoring it and replaying the flush without an idempotency/commit protocol could duplicate the prefix already written. A checkpoint written after the destructive flush would be too late if one of the ledger appends failed.

**Required design before integration:** make compaction output preparation non-destructive, and define a durable/idempotent commit boundary between the prepared batch and ledger writes. The design must handle interruption before the first append, between individual appends, after the final append but before checkpoint advancement, and during checkpoint replacement. Tests must prove that restart produces neither missing nor duplicate committed aggregates. Do not assume a multi-record JSONL append is atomic.

This finding is based on code-path inspection; it is not a test failure. It is an additional reason the standalone checkpoint helper must remain disconnected from the collector.


## Required batch-commit protocol — design decision — 2026-12-02

The recovery design must treat one compactor flush as a replayable batch, not as a destructive in-memory operation followed by unrelated ledger appends.

### Required ordering

1. **Persist pre-flush state.** Atomically save a validated checkpoint containing all pending ticker/trade buckets and the trade-ID deduplication set. The checkpoint must remain available until the batch is fully committed.
2. **Prepare a deterministic batch.** Derive each output event's stable idempotency key from its canonical semantic content (including instrument, bucket, representation and source provenance). Re-preparing the same checkpoint must produce the same ordered events and keys.
3. **Append idempotently.** Append events one at a time to the hash-chained ledger. If a stable key already exists, accept it only if the stored event's semantic content matches exactly; a key collision with different content must fail closed. This handles a crash after any prefix of the batch has been appended.
4. **Verify commit.** Verify the ledger chain and confirm that every expected batch key is present with matching content.
5. **Advance checkpoint only after verification.** Persist the post-flush/empty pending state atomically. If the process stops before this final checkpoint replacement, replay from the pre-flush checkpoint; idempotent appends must skip the already committed prefix.
6. **Record recovery gaps honestly.** Observations received after the last durable pre-flush checkpoint can still be lost on abrupt termination. The capture lifecycle must mark this as a coverage gap; the protocol must not imply that checkpointing recovers data that was never checkpointed.

### Mandatory fault-injection cases

- Stop after pre-flush checkpoint, before first ledger append.
- Stop after the first append in a multi-event batch.
- Stop after an arbitrary middle append.
- Stop after the final append but before post-flush checkpoint replacement.
- Fail during temporary checkpoint write, file fsync, atomic replace, and directory fsync.
- Replay the same batch twice and prove no duplicate ledger records are created.
- Present an existing idempotency key with altered content and prove the system fails closed.
- Start with a damaged/torn ledger and prove recovery does not truncate, rewrite, or append to it.
- Enforce storage limits during a partial batch and prove restart can safely resume or explicitly mark the session incomplete without losing the checkpoint.

### Implementation boundary

This is a design decision and test plan only. The current compactor flush remains destructive, the ledger does not yet provide semantic idempotent append, and the collector does not restore checkpoints. No automatic checkpoint writes, collector integration, schedule, or observation clock is enabled by this document. Implement and test the ledger idempotency primitive and non-destructive batch preparation separately before any live collector wiring.


## First implementation slice — semantic idempotent ledger append — 2026-12-02

- Added `PaperEvidenceLedger.append_idempotent(...)` as a separate primitive; the existing strict `append()` behavior remains unchanged.
- On ledger open, the writer now indexes existing event records by `event_id` after the full chain has been verified. An exact replay of an existing stable ID returns the original stored record without appending; reusing that ID with different event type, normalized timestamps, instrument, or payload raises an idempotency conflict and leaves the file unchanged.
- Added tests for same-process exact replay, changed-content conflict, and exact replay after reopening the ledger.
- Updated the ledger test workflow to compile the checkpoint helper as well; its unittest discovery already includes the ledger test module.
- Commits: source `44fd29e5a2d50ea4b7bb9532f3b71ba0edc93693`; tests `ceddbcc40aee4f6ebc2ade5fa0881fdcb7aa932f`; workflow `f0d813bd0983d87e009729c2bc6447d63ae6fe2b`.
- **Validation pending:** no corresponding Actions run was visible for the latest workflow commit at the time of this update. Do not treat this primitive as accepted until CI passes.
- **Not integrated:** compactor outputs still do not carry deterministic stable IDs, the collector still uses ordinary append, and checkpoint restore/commit recovery remains disconnected.


## CI trigger visibility follow-up — 2026-12-02

The ledger test workflow path filters now include this audit checkpoint in both push and pull-request triggers. This allows a documentation-only validation-status update to produce a fresh run that compiles the modified ledger and executes the complete paper-evidence unittest discovery. The trigger update is commit `3b730ea869064f75175596ecc9ce895660d3a5ef`; this audit update is intended to trigger that workflow. The run result must be checked before accepting the idempotent append implementation.
