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

### F5 — Single-writer exclusion is not established by the reviewed router

The ledger is described as single-writer, but the reviewed router/ledger path does not establish an inter-process lock or lease. Two collectors pointed at the same output directory could each verify the same previous head and then append conflicting sequence/hash-chain records.

**Required remediation before persistent use**
- Add an OS-level exclusive lock/lease for the output directory or ledger segment, with owner/process metadata and safe stale-lock handling.
- Refuse a second writer; do not rely only on workflow concurrency settings.
- Add a two-process contention test proving one writer fails closed.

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
3. Design durable compactor checkpoint/recovery semantics and crash-injection tests.
4. Define evidence-preserving damaged-tail handling and session-overlap policy.
5. Re-run bounded engineering tests and a short, explicitly bounded pilot only after the above changes are independently reviewed.

No retention deletion, automatic truncation, scheduled capture, persistent service, live/demo order, candidate generation, paper-order intent, or paper fill is authorized by this audit.

## Current decision

**STAGE E NOT READY — CONTINUOUS CAPTURE BLOCKED.**

The 30-minute compacted pilot remains a bounded measurement, not a 30-day observation period. The observation clock has not started. Stage D's paper-order protocol remains a separate prerequisite before any simulated order lifecycle is introduced.
