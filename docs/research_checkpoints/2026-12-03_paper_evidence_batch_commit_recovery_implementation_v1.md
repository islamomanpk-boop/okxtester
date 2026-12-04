# Paper Evidence Batch Commit and Recovery — Implementation Checkpoint V1

**Date:** 2026-12-03; review addendum 2026-12-04  
**Branch:** `phase3-evidence-deterministic-batch-v1`  
**Scope:** Isolated offline batch-commit coordinator and deterministic fault-injection tests.  
**Disposition:** Engineering slice passes its focused CI and isolated VPS regression checks. It is not connected to the collector and does not authorize capture.

## Implemented

- Added `src/paper_evidence_batch_commit_v1.py`.
- `commit_current_batch()` first persists the pending compactor checkpoint, prepares a deterministic non-destructive batch, appends each event through `PaperEvidenceLedger.append_idempotent()`, verifies the complete ledger chain and every expected event, commits the in-memory batch, and only then writes the post-batch checkpoint.
- `recover_pending_batch()` restores the last durable checkpoint and repeats the same deterministic batch. Already appended records are accepted only through exact semantic idempotent replay.
- A new transaction refuses to overwrite an existing checkpoint that still contains pending ticker or trade buckets. The caller must recover that batch first.
- Checkpoint persistence exposes optional fault-injection hooks after temporary-file write, file fsync, atomic replace, and directory fsync. Default behavior remains unchanged when no hook is supplied.
- Ledger append loops until the complete JSONL record is written, handling legitimate short writes and interrupted system calls before fsync. If a write or fsync then fails, that ledger writer instance is disabled so callers cannot append behind a potentially torn tail.
- Batch commit and recovery accept an optional maximum ledger byte size. If the ceiling is reached partway through a batch, the durable pre-batch checkpoint remains available; after capacity is increased, recovery replays already-written events idempotently and appends the remainder.
- Damaged or torn ledger files are rejected by normal ledger verification. Recovery does not truncate, rewrite, repair, or append to a damaged ledger.
- Recovery now re-fsyncs an existing ledger before trusting idempotent replay. After all batch appends, it fsyncs the ledger file and its parent directory before verification and post-batch checkpoint advancement.

## Validation

- GitHub Actions PR validation run #78: [47355824659](https://github.com/islamomanpk-boop/okxtester/actions/runs/47355824659) — **success** on commit `99f56f9b438f5f5fdca87ce1fe921133fd6d70f1`.
- Isolated VPS worktree was fast-forwarded to `99f56f9`; focused local regression suite: **13 passed, 14 subtests passed, 0 failures** (0.42 seconds).
- Earlier focused GitHub Actions run #76: [47352770089](https://github.com/islamomanpk-boop/okxtester/actions/runs/47352770089) — success for the production fsync/directory-sync changes.
- Python compilation and focused compactor, checkpoint, ledger, and recovery validation passed in the recorded CI runs.
- Bounded target-host checks passed for file fsync, directory fsync, and cross-process flock.
- Real-filesystem ENOSPC check (2026-12-04): a dedicated 128 MiB ext4 loopback filesystem on the isolated VPS was filled to zero available space. A real `PaperEvidenceLedger.append()` raised `OSError(errno=28, ENOSPC)`. The ledger remained 0 bytes, the writer instance set `_append_failed=True`, and a subsequent append attempt was blocked with `RuntimeError`. This verifies the ledger append write-failure path on this isolated ext4 test filesystem only; it is not production-filesystem or power-loss validation.

### Independent review addendum — 2026-12-04

Review scope: ledger synchronization, batch commit/recovery ordering, checkpoint persistence, compactor state handling, and the new failure-injection regression tests at commit `99f56f9`.

- Recovery fails closed when fsync of an existing ledger file fails; the regression test asserts that ledger bytes and checkpoint bytes do not advance.
- If the parent-directory fsync after appends fails, the post-batch checkpoint is not advanced; the regression test asserts the checkpoint remains byte-for-byte at its pre-batch state.
- The success path syncs existing ledger state before replay, and syncs the ledger file plus parent directory after appends before post-checkpoint persistence.
- Exact semantic idempotent replay prevents duplicate rows when a batch is retried.
- Damaged/torn ledger data remains fail-closed; no automatic truncation or repair is performed.
- The reviewed ordering and tests support the conclusion that these specific injected failure paths do not falsely advance the post-batch checkpoint. This is a code-path/test conclusion, not proof against real power loss, kernel crash, controller-cache behavior, or hardware failure.

Fault-injection coverage includes interruption after pre-checkpoint persistence, after preparation, after each event append in the two-event test batch, after all appends, after ledger verification, after in-memory commit, and during checkpoint persistence boundaries. Tests cover idempotent replay, refusal to overwrite an unresolved checkpoint, preservation of a damaged ledger, successful short-write retry, failed partial append detection and writer disablement, storage-ceiling pause/resume without duplicate rows, recovery failure on ledger-file fsync, and parent-directory fsync failure before post-checkpoint advancement.

## Explicit limitations — still not accepted for operational use

- The coordinator acquires the same non-blocking `.paper-evidence.lock` file used by `DailyLedgerRouter`, and refuses to proceed if another writer already holds it. Focused tests verify both commit and recovery fail closed while the lock is held. The coordinator is not called from `capture()` or any scheduled/persistent service; no live collector integration is enabled.
- A hard interruption after the OS has written only part of a JSONL record still leaves a torn tail. This is deliberately detected and preserved; no automatic truncation or repair is attempted.
- Storage-ceiling interruption/resume is tested at the application append boundary. Actual disk-full behavior was verified only for the ledger append write path on the isolated ext4 loopback filesystem described above. Real checkpoint ENOSPC behavior, ENOSPC during ledger fsync, production target-filesystem semantics, and partial sector/page writes remain unvalidated.
- Parent-directory sync is exercised by fault-injection ordering tests, but durability under actual power loss or abrupt kernel/storage failure has not been established.
- Cross-session OKX trade replay semantics and target-filesystem fsync/flock durability remain unvalidated.
- Data arriving after the last durable pre-batch checkpoint can still be lost; the capture session must report an explicit coverage gap.
- No network capture, continuous observation, paper orders, simulated fills, PnL, or strategy testing is enabled.

## Decision

This is a successful isolated engineering validation slice only. The file and directory fsync ordering and the two newly injected failure paths are covered by passing tests, while real ext4 ENOSPC evidence remains limited to ledger append write failure. These results do not establish production-filesystem or power-loss durability and do not constitute operational approval.

Keep PR #14 Draft and unmerged. Keep all capture automation disconnected. No further production-code changes are authorized by this checkpoint. Any future collector integration or live capture work requires a separate explicit review and approval.
