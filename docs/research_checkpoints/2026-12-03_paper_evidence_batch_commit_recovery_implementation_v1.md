# Paper Evidence Batch Commit and Recovery — Implementation Checkpoint V1

**Date:** 2026-12-03  
**Branch:** `phase3-evidence-deterministic-batch-v1`  
**Scope:** Isolated offline batch-commit coordinator and deterministic fault-injection tests.  
**Disposition:** Engineering slice passes its focused CI suite. It is not connected to the collector and does not authorize capture.

## Implemented

- Added `src/paper_evidence_batch_commit_v1.py`.
- `commit_current_batch()` first persists the pending compactor checkpoint, prepares a deterministic non-destructive batch, appends each event through `PaperEvidenceLedger.append_idempotent()`, verifies the complete ledger chain and every expected event, commits the in-memory batch, and only then writes the post-batch checkpoint.
- `recover_pending_batch()` restores the last durable checkpoint and repeats the same deterministic batch. Already appended records are accepted only through exact semantic idempotent replay.
- A new transaction refuses to overwrite an existing checkpoint that still contains pending ticker or trade buckets. The caller must recover that batch first.
- Checkpoint persistence now exposes optional fault-injection hooks after temporary-file write, file fsync, atomic replace, and directory fsync. Default behavior remains unchanged when no hook is supplied.
- Ledger append now loops until the complete JSONL record is written, handling legitimate short writes and interrupted system calls before fsync. If a write or fsync then fails, that ledger writer instance is disabled so callers cannot append behind a potentially torn tail.
- Batch commit and recovery accept an optional maximum ledger byte size. If the ceiling is reached partway through a batch, the durable pre-batch checkpoint remains available; after capacity is increased, recovery replays already-written events idempotently and appends the remainder.
- Damaged or torn ledger files are rejected by normal ledger verification. Recovery does not truncate, rewrite, repair, or append to a damaged ledger.

## Validation

GitHub Actions PR validation run (61 tests, five suites): [47094625320](https://github.com/islamomanpk-boop/okxtester/actions/runs/47094625320)
Code/test head: `d27d6f6981dc1c07d28cab9cbd19ad9689b8f4b2`

- Python compilation passed.
- Compactor tests: 22 passed.
- Checkpoint tests: 2 passed.
- Ledger tests: 19 passed.
- Batch recovery tests: 9 passed.
- Market capture tests: 9 passed.
- Total: **61 tests passed** across five focused suites.
- After the local Ledger validation hardening and regression test (not included in the recorded CI head), all five focused suites passed on the isolated VPS worktree: **62 tests**. This is local VPS evidence, not GitHub Actions evidence; it does not establish real power-loss durability.
- Bounded target-host checks passed for file fsync, directory fsync, and cross-process flock.
- Follow-up real-filesystem ENOSPC check (2026-12-04): a dedicated 128 MiB ext4 loopback filesystem on the isolated VPS was filled to zero available space. A real `PaperEvidenceLedger.append()` then raised `OSError(errno=28, ENOSPC)`. The ledger remained 0 bytes, the writer instance set `_append_failed=True`, and a subsequent append attempt was blocked with `RuntimeError`. This verifies the ledger append write-failure path on this isolated ext4 test filesystem only; it is not production-filesystem or power-loss validation.

Fault-injection coverage includes interruption after pre-checkpoint persistence, after preparation, after each event append in the two-event test batch, after all appends, after ledger verification, after in-memory commit, and during each checkpoint persistence boundary. Tests also cover idempotent replay, refusal to overwrite an unresolved checkpoint, preservation of a damaged ledger, a successful short-write retry, a failed partial append that remains detectably torn and disables further writes through the same writer instance, and storage-ceiling pause/resume without duplicate rows.

## Explicit limitations — still not accepted for operational use

- The coordinator acquires the same non-blocking `.paper-evidence.lock` file used by `DailyLedgerRouter`, and refuses to proceed if another writer already holds it. Focused tests verify both commit and recovery fail closed while the lock is held. The coordinator is not called from `capture()` or any scheduled/persistent service; no live collector integration is enabled.
- A hard interruption after the OS has written only part of a JSONL record still leaves a torn tail. This is deliberately detected and preserved; no automatic truncation or repair is attempted.
- Storage-ceiling interruption/resume is tested at the application append boundary. Actual disk-full behavior was additionally verified only for the ledger append write path on the isolated ext4 loopback test filesystem described above. Real checkpoint ENOSPC behavior, ENOSPC during ledger fsync, production target-filesystem semantics, and partial sector/page writes remain unvalidated.
- Cross-session OKX trade replay semantics and target-filesystem fsync/flock durability remain unvalidated.
- Data arriving after the last durable pre-batch checkpoint can still be lost; the capture session must report an explicit coverage gap.
- No network capture, continuous observation, paper orders, simulated fills, PnL, or strategy testing is enabled.

## Decision

This is a successful isolated engineering test slice only. The real ext4 loopback test adds evidence for the ledger append ENOSPC write-failure path, but does not establish production-filesystem or power-loss durability. Keep PR #14 Draft and unmerged. Keep all capture automation disconnected. The next safe work is independent review of the updated evidence and remaining durability gaps. Do not propose collector integration until that review is complete.
