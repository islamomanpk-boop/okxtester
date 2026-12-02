# Durable observation capacity, retention and storage-exhaustion review v1

Date: 2026-12-02
Branch: detector-warmstart-v1
Status: documentation-only design review; no capacity values approved and no implementation authorization

## 1. Executive finding

The current v1 design candidate is a single append-only journal with no automatic rotation or compaction. It also retains generation-specific checkpoints and must preserve uncommitted tails, orphan checkpoints and ambiguous-recovery artifacts for diagnosis. This is deliberately conservative for evidence integrity, but it creates unbounded storage growth unless an explicit capacity ceiling and offline maintenance/archive policy are approved.

No measured event rate, serialized record-size distribution, checkpoint growth curve, target filesystem quota, free-space reserve or retention horizon was established by the reviewed documents. Therefore, no safe byte ceiling, reserve, maximum observation duration or paper-runtime duration can be claimed.

B4 remains OPEN. B3, B5 and B7 have linked requirements.

## 2. Current candidate behavior and its consequences

- One append-only journal; no automatic rotation or compaction in v1.
- Proposed per-record maximum is 1 MiB, but it is not frozen or acceptance-tested. The complete batch must also be bounded before append.
- A configured hard store-size ceiling and free-space reserve are mandatory before writes can be enabled; values must be measured and approved, not guessed.
- Preflight must include journal, manifest, immutable generation checkpoints, temporary files and retained orphan artifacts.
- Capacity failure must block the complete transaction before mutation. No partial batch acceptance, pruning, checkpoint overwrite or automatic deletion.
- Short writes, ENOSPC and fsync errors can occur after a successful preflight. The manifest must not advance; any appended remainder is preserved and classified only when the committed boundary is known.
- Orphan checkpoints and uncommitted tails are reported, not automatically removed. Durability-unknown states remain in recovery hold.

These rules protect evidence, but the store can eventually become unable to accept new records. That is a planned fail-closed stop, not a recoverable-by-deletion event.

## 3. Storage components that must be budgeted

| Component | Growth driver | Capacity treatment |
|---|---|---|
| Append-only journal | Confirmed source event rate × serialized bytes per event × elapsed time. | Primary cumulative growth; no v1 rotation/compaction. |
| Immutable checkpoints | Checkpoint frequency × full checkpoint byte size. | Generation files accumulate; do not assume only the latest is needed while ancestry verification is unresolved. |
| Current and historical manifests | Commit frequency and any approved durable-head history. | Include temporary replacement files and retained versions. |
| Temporary transaction files | Active transaction size and crash leftovers. | Reserve for the largest permitted batch plus checkpoint/manifest temp files. |
| Orphan checkpoints and journal tails | Interrupted or rejected commits and durability ambiguity. | Must be retained for diagnosis until an approved reconciliation procedure. |
| Lock and diagnostic/report artifacts | Operational frequency and failure reporting. | Bound and include in the same store or explicitly budget external storage. |
| Filesystem metadata/inodes | Number of immutable generation files, temp files and reports. | Byte capacity alone is insufficient; inode exhaustion can also block writes. |

## 4. Measurement model — no values assumed

A defensible capacity model should measure, at minimum:

- journal record count and exact serialized byte distribution by event type and asset;
- peak and sustained confirmed event rate, including multi-asset bursts and restart/replay catch-up;
- batch size distribution and maximum accepted batch bytes;
- checkpoint byte size over representative state growth and checkpoint frequency;
- manifest and diagnostic artifact growth;
- temporary-file peak during a transaction;
- filesystem available bytes, inode availability, quota limits and reserved blocks on the actual target mount;
- expected observation horizon and operational safety margin.

An initial planning equation is:

`required_bytes = journal_growth + retained_checkpoint_growth + manifest/report_growth + peak_transaction_temps + retained_recovery_artifacts + reserve`

where `journal_growth` is measured event count over the chosen horizon multiplied by a conservative serialized-byte percentile (and separately checked against worst observed records), and checkpoint growth uses measured checkpoint-size distributions and generation frequency. This is a measurement framework, not a deployment estimate.

Do not derive a safe retention duration from average bytes alone. Peak bursts, checkpoint frequency, orphan accumulation, filesystem quotas, inode limits and reserve requirements must be included.

## 5. Capacity preflight and transaction behavior

Before any append, a future implementation must:

1. Acquire the approved single-writer lock and validate the committed manifest/journal/checkpoint state.
2. Compute exact bytes for the entire proposed batch and all transaction artifacts before durable mutation.
3. Check configured hard store ceiling, available bytes, inode reserve and any filesystem quota information that can be reliably queried.
4. Include worst-case temporary files and the required post-transaction free-space reserve.
5. Reject the entire batch with a distinct capacity-blocked result if any bound would be crossed.
6. Recheck at the relevant write boundaries where practical; preflight is not a guarantee against concurrent filesystem consumption or sudden ENOSPC.
7. On short write, ENOSPC, read-only remount or fsync error, do not advance the manifest or acknowledge success. Preserve the previous confirmed commit and all bytes written.
8. If commit status becomes ambiguous, enter recovery hold; do not infer an uncommitted tail or roll back based on visible file sizes.

Capacity diagnostics should report configured ceiling, observed store bytes, free bytes, free inodes, quota status (known/unknown), estimated next-transaction bytes, reserve, and the exact reason for blocking. Avoid claiming a complete inventory if any artifact path cannot be read.

## 6. Retention and maintenance decisions

### V1 candidate

Keep the journal append-only and do not rotate or compact. Retain immutable checkpoint ancestry and all artifacts required by the approved trusted-head and recovery model. Do not overwrite older checkpoints.

### Still undecided

- Whether every checkpoint generation must be retained forever, or whether a separately designed and verified archival format can preserve complete ancestry and trusted-head proof.
- Whether journal segments/rotation belong in a future schema version, and how segment IDs, terminal hashes, manifest chaining and cross-segment verification would work.
- Which offline archive procedure is permitted, how archive bytes are independently verified, where the trust anchor is held, and how restore is proven before local space is reclaimed.
- Whether diagnostic reports and non-authoritative temporary artifacts have a bounded retention policy that does not erase evidence needed for an unresolved recovery incident.
- Who authorizes maintenance, how it is recorded, and what happens if archive verification or deletion fails midway.

No archive, rotation, pruning, compaction or deletion policy is approved by this review. Until one is, capacity exhaustion must stop writes and preserve artifacts.

## 7. Required acceptance fixtures

Before B4 can close, the acceptance plan should include:

- exact-boundary test: batch fits ceiling and reserve, then commits normally;
- one-byte-over ceiling and insufficient-reserve tests: whole transaction rejected before any durable mutation;
- inode exhaustion and quota exhaustion where supported by the target environment;
- post-preflight ENOSPC, short write and fsync failure at journal, checkpoint and manifest stages;
- concurrent external disk consumption between preflight and append;
- oversized single record and oversized aggregate batch rejection before parsing/durable mutation as specified;
- checkpoint growth and retained-orphan growth included in capacity accounting;
- repeated capacity-block/restart attempts preserve committed bytes and remain deterministic;
- no automatic truncation, rotation, compaction, overwrite or orphan deletion;
- operator diagnostics distinguish capacity-blocked, ordinary uncommitted tail, corruption and durability-unknown recovery hold;
- an independently verified archive/restore suite if an archive policy is ever proposed.

All fixtures must compare byte-for-byte committed prefixes and complete relevant directory inventories before and after. A test that merely observes an error return is insufficient.

## 8. Blocker mapping

| Blocker | Capacity/retention dependency | Status |
|---|---|---|
| B1 identity/digest/source projections | Exact journal and checkpoint contents determine measured byte growth. | OPEN |
| B2 empty-store genesis | Genesis artifacts and retained trusted ancestry consume storage and require protected retention. | OPEN |
| B3 durability ambiguity | Ambiguous tails/manifests/checkpoints must be retained; reserve must cover recovery artifacts. | OPEN |
| B4 capacity and retention | Ceiling, reserve, horizon, growth measurements and maintenance/archive policy are not approved. | OPEN |
| B5 VPS filesystem and lock | Actual filesystem, quotas, bytes, inodes, mount and lock behavior remain unverified. | OPEN |
| B6 verifier/report | Must report complete artifact inventory, exact byte sizes and capacity state. | OPEN |
| B7 reconciliation/crash suite | Must test disk-full, short writes, orphan growth and no-mutation recovery. | OPEN |

## 9. Disposition and guardrails

All seven blockers remain OPEN. This review used existing source and proposal documents only. No VPS filesystem inspection, disk measurement, test, workflow, collector, runtime, paper observation, exchange action, order/fill/PnL activity or file mutation outside this documentation commit occurred. No storage cleanup, archive, deletion, rotation, merge to price-action-v1 or Price Action gate change is authorized.

## 10. Source basis

- `docs/research_checkpoints/2026-12-02_durable_observation_journal_bounds_tail_recovery_proposal_v1.md` — blob `a966491aa999e8934df16d2b7c99d6256da184ac`.
- `docs/research_checkpoints/2026-12-02_durable_observation_store_filesystem_lock_contract_proposal_v1.md` — blob `94ce83b079db9a75e27a6a3d38f91a658ffe5639`.
- `docs/research_checkpoints/2026-12-02_durable_observation_store_authoritative_implementation_contract_proposal_v1.md` — blob `7febc8ff21a155b7e730af3cecd12489a43e9479`.
- `src/paper_evidence_ledger_v1.py` — blob `2513fd4b20b0feb0e517e7a0e213b6c845b91822`.