# Paper Evidence Compactor — Durable Batch-Commit Implementation Plan V1

**Date:** 2026-12-03  
**Status:** Design only; no code or capture integration authorized by this document  
**Parent:** Phase 3 reopening decision and R0 evidence inventory  
**Implementation location if separately started:** a new isolated branch based on `paper-evidence-v1`; never modify accepted baselines.

## 1. Verified starting point

The following facts were checked against `paper-evidence-v1`:

- `MarketEventCompactor.export_checkpoint()/restore_checkpoint()` and atomic checkpoint file helpers exist and have focused tests. The helpers are not connected to the collector.
- `MarketEventCompactor.flush()` currently increments counters and clears pending ticker/trade buckets before returning the prepared output. A failure during subsequent ledger appends can therefore lose the uncommitted suffix.
- `PaperEvidenceLedger.append_idempotent()` now exists as a separate primitive. Exact replay of an existing ID returns the original record; changed content under the same ID fails closed.
- Focused idempotency tests exist for exact replay, changed-content conflict, and replay after reopening.
- GitHub Actions run [46933579617](https://github.com/islamomanpk-boop/okxtester/actions/runs/46933579617) completed successfully. Its `ledger-tests` job passed compilation and the complete paper-evidence unittest discovery, including the idempotency tests.
- The idempotent primitive is still not used by the collector. Current compactor outputs do not yet have deterministic stable event IDs.

This is a verified engineering test result, not evidence of end-to-end crash-safe capture.

## 2. Next smallest implementation slice

Implement only a non-destructive, deterministic compactor batch-preparation API and its unit tests. Do not connect it to network capture or write checkpoints automatically.

Proposed contract:

1. `prepare_batch()` computes the same ordered output as the current flush but does not clear pending buckets or increment committed counters.
2. The prepared batch has a versioned batch identity and deterministic event IDs. IDs must be derived from canonical semantic content and include enough provenance to distinguish different evidence (instrument, channel/representation, bucket, source hash set, and canonical payload). Re-preparing an unchanged state must produce byte-identical ordered batch content and IDs.
3. The prepared batch is bound to a digest of the exact pending-state checkpoint. A stale batch cannot be committed after pending state has changed.
4. `commit_batch(batch_id)` clears only the exact pending state represented by the prepared batch and advances compaction counters exactly once. Unknown, altered, or stale batch IDs fail closed.
5. While a batch is prepared, either prohibit further ingestion until commit/abort or explicitly model post-prepare observations separately. The first implementation should choose the simpler fail-closed single-threaded policy and test it.
6. Keep the existing `flush()` behaviour/API unchanged for current callers until a separately reviewed migration. Do not silently alter old evidence semantics.

## 3. Follow-on integration protocol — not part of the first slice

Only after the pure preparation API is independently reviewed:

1. Persist the pre-flush checkpoint atomically.
2. Prepare the deterministic batch from that checkpoint.
3. Append each event with `append_idempotent()`, using the deterministic event ID and exact canonical event fields.
4. On a retry, verify that an existing ID has exactly matching semantic content; a conflict stops recovery.
5. Verify the full ledger chain and confirm every expected batch event is present.
6. Persist the post-flush checkpoint only after all expected events are verified.
7. If recovery starts from the pre-flush checkpoint, replay the batch. Already committed rows are recognized idempotently; missing suffix rows are appended. Never truncate or rewrite the ledger.
8. Mark observations received after the last durable checkpoint as a coverage gap. Checkpointing cannot recover messages that were never checkpointed.

The collector remains disconnected until this complete protocol passes fault-injection tests.

## 4. Mandatory tests for the first slice

- Repeated preparation from unchanged state yields identical batch bytes, order, digest, and event IDs.
- Preparation does not mutate pending buckets, trade-ID deduplication state, or committed counters.
- Two distinct semantic events never share an ID in the test population.
- Changing source provenance or semantic payload changes the corresponding event ID.
- Commit clears exactly the prepared state and advances counters once.
- Repeated commit is either explicitly idempotent with a recorded committed-batch token or rejected without a second counter increment; choose and freeze one behaviour.
- A stale batch cannot clear newly ingested observations.
- Ingestion while a batch is outstanding fails closed if the single-threaded freeze policy is selected.
- An altered batch or batch ID fails closed without state mutation.
- Existing `flush()` output remains unchanged on the frozen regression fixtures.

## 5. Mandatory tests for later collector integration

Inject termination/failure:
- after pre-checkpoint persistence;
- after preparation but before the first ledger append;
- after the first append and after an arbitrary middle append;
- after the final append but before ledger verification;
- after ledger verification but before post-checkpoint replacement;
- during temporary checkpoint write, file fsync, atomic replace, and directory fsync;
- when the storage ceiling blocks a middle append;
- with a torn ledger tail or corrupted checkpoint.

For every case prove: no committed record is duplicated, no expected event is silently lost, altered idempotency keys fail closed, and any unrecoverable interval is explicitly recorded as a gap. Preserve damaged source bytes unchanged.

## 6. Acceptance and stop rules

- First slice is accepted only after focused tests and a successful GitHub Actions run on the exact reviewed commit.
- Collector integration requires a separate review and a full crash/restart equivalence workflow.
- Target-filesystem durability and advisory-lock behaviour must be tested on the intended host before any unattended capture.
- No schedule, persistent service, observation clock, or 30-day capture is enabled by this plan.
- No candidate generation, paper-order intent, simulated fill, strategy PnL, private account access, live/demo order, or Gate 6 backtest is authorized.
- Stop if the deterministic batch identity or recovery semantics cannot be proven. Retain the existing fail-closed session-gap policy instead.

## 7. Current disposition

**The next engineering task is the isolated pure batch-preparation API and tests.** The existing idempotent ledger primitive has passing CI, but the destructive flush and disconnected checkpoint path remain hard blockers. No Gate status changes.
