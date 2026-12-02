# Durable observation decision and acceptance checklist v1

Date: 2026-12-02
Branch: detector-warmstart-v1
Status: documentation-only execution checklist; all policy choices and empirical acceptance remain pending

## 1. Purpose and boundary

This checklist turns the existing blocker register, decision/dependency matrix, source-authority review, identity/genesis/recovery reviews, verifier inventory and capacity review into a single traceable sequence. It is intended to prevent a documentation milestone, code presence or unrelated green workflow from being mistaken for implementation readiness.

Stages remain distinct: D0 inventory → D1 explicit policy decision → D2 frozen versioned contract → D3 separately authorized implementation → D4 empirical acceptance. Completing one stage does not imply the next.

Current activity remains D0 documentation-only review on `detector-warmstart-v1`. No implementation, tests, workflows, collector, runtime, VPS writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup, merge to `price-action-v1` or Price Action gate changes are authorized.

## 2. Ordered decision checklist

| Order | Decision package | Required decision / frozen output | Depends on | Blockers |
|---|---|---|---|---|
| 1 | Source authority and event scope | Select authoritative source mode(s), immutable trust root/head, historical CSV/REST allowance, and Phase 3 lifecycle scope including `candidate_cluster_finalized`. | None | B1, B6 |
| 2 | Identity and source projections | Freeze exact envelope/journal/ledger hash domains, canonical bytes, duplicate-key/type rules, source-binding tuples, candidate/source IDs and whether a journal digest exists. Include 15 minute, 13 context-bar, 4H/1D manifest bindings as applicable. | 1 | B1 |
| 3 | Genesis and trusted ancestry | Specify exact empty-store journal/manifest/checkpoint bytes, genesis install sequence, trusted head, full parent traversal, rollback/fork/gap/substitution detection and retention dependency. | 1–2 | B2 |
| 4 | Ambiguous durability recovery | Freeze every transaction boundary, restart classification, manifest-replace/directory-fsync ambiguity handling, recovery authority and permitted actions. No visible-file inference or implicit rollback. | 3 | B3 |
| 5 | Target filesystem and lock | Specify exact deployment path, filesystem/mount constraints, quota model, stable lock semantics, supported failure model and target test plan. | 4 candidate protocol | B5 |
| 6 | Capacity and retention | After record shape and workload are bounded, measure event/batch/checkpoint growth; approve hard ceiling, free-byte/inode reserve, runtime horizon, exhaustion behavior and independently verified archive/maintenance policy. | 2; workload definition; 5 for target capacity proof | B4 |
| 7 | Independent verifier/report | Freeze trusted inputs/head, report schema, check IDs, expected journal range, source-resolution rules, complete artifact inventory and PASS/BLOCKED/NOT_RUN semantics; preserve non-mutation. | 1–6 | B6 |
| 8 | Reconciliation and crash suite | Freeze fixtures and thresholds for genesis, identity, full-prefix reconstruction, journal comparison, forks/tamper, every crash boundary, filesystem/lock, ENOSPC/short writes and byte-for-byte non-mutation. | 1–7 | B7 |
| 9 | Independent final review | Independently reproduce evidence on exact commit, update blocker register with traceable artifacts and identify any residual limitations. | 1–8 | All |

## 3. Explicit owner decisions — none selected

These require an authorized decision recorded with rationale and scope; source-code conventions and the instruction to continue documentation are not approval:

- [ ] Source authority: ledger-only, ledger plus hash-pinned historical inputs, or separate versioned source-mode contracts.
- [ ] Historical CSV and REST bridge: whether each is in scope and its independent trust/row-binding contract.
- [ ] Phase 3 lifecycle scope: explicitly exclude cluster-finalized, map it as a fourth envelope family, or use a separate versioned auxiliary artifact.
- [ ] Exact source-binding identity and whether journal-level digest is required.
- [ ] Trusted genesis/head model and who controls its trust anchor.
- [ ] Durability-unknown recovery authority and exact permitted/prohibited actions.
- [ ] Supported VPS filesystem, mount, quota and writer-lock boundary.
- [ ] Hard store ceiling, free-space/inode reserve, observation horizon, retention and archive/restore policy.
- [ ] Independent verifier report attestation or external-head requirement.

Until a decision is explicitly recorded, its status is UNDECIDED/BLOCKED. Do not choose a default on the user's behalf.

## 4. Empirical acceptance checklist — not run

Each item requires an approved contract and separately authorized test execution. A passing unit test or CI job is not sufficient unless it exercises the stated contract and failure model on the exact reviewed commit.

### Identity, source and verifier

- [ ] Golden byte/hash vectors for ledger, envelope and journal domains, including Unicode, malformed values and duplicate JSON keys.
- [ ] Unique source resolution for every referenced event, exact asset/instrument/type/time/status and zero/multiple-match rejection.
- [ ] Recompute all applicable 4H manifests from exactly 240 ordered confirmed 1m rows and daily context from exactly 1,440; preserve the distinct 15m and 13-context-bar requirements.
- [ ] Resolve Phase 3 candidate lifecycle source row, all 15 observation-minute references, 13 context bars and eligible/gap references; test missing, duplicate, wrong-type, wrong-asset and conflicting-hash cases.
- [ ] Verify the approved lifecycle-family scope consistently across producer, envelope, verifier and report.
- [ ] Independently reconstruct full history from trusted genesis and compare all five aggregators, pending Phase 3 state, contexts and persisted observation journal; suffix replay alone is insufficient.
- [ ] Verify complete checkpoint ancestry and trusted head; test missing/forked/substituted/gapped/rolled-back generations and rehashed semantic tampering.
- [ ] Independently reproduce report results and prove byte-for-byte non-mutation of source ledgers, journal, checkpoints and relevant directory inventory.

### Genesis, transactions and recovery

- [ ] Crash/failpoint at every genesis and transaction write/fsync/rename/replace boundary.
- [ ] Manifest replacement success followed by directory-fsync failure; restart must enter the contractually defined safe state without inferring commitment.
- [ ] Process kill and reboot recovery; distinguish confirmed commit, ordinary uncommitted tail, corruption and durability-unknown hold.
- [ ] Preserve committed prefix and all ambiguous/orphan artifacts byte-for-byte; repeated recovery is deterministic and idempotent.
- [ ] No automatic truncation, rollback, overwrite, rotation, compaction or deletion.

### Filesystem, lock and capacity

- [ ] Verify target filesystem, mount options, same-directory rename, file/directory fsync and documented failure model.
- [ ] Two-writer exclusion, process-death lock release, reacquisition and no stale-lock takeover race.
- [ ] Measure serialized record/batch sizes, peak/sustained event rate, checkpoint growth, temporary-file peak and retained artifact growth.
- [ ] Exact capacity-boundary and one-byte-over tests; reject whole transaction before mutation when ceiling/reserve is exceeded.
- [ ] Test byte, inode and quota exhaustion where supported; test external disk consumption after preflight.
- [ ] Test short writes, ENOSPC, read-only remount and fsync failures at journal, checkpoint and manifest stages.
- [ ] Verify capacity diagnostics and ensure no archive/cleanup is performed without separately approved, independently verified archive/restore procedure.

## 5. Blocker status snapshot

| Blocker | Current status | Closure evidence required |
|---|---|---|
| B1 — Identity, digest and source projections | OPEN | Approved source/event scope, frozen projections, strict parsing and independently reproduced golden vectors/source bindings. |
| B2 — Empty-store genesis | OPEN | Trusted genesis/head contract, exact bytes and interrupted-genesis recovery evidence. |
| B3 — Durability ambiguity recovery | OPEN | Approved recovery authority/rules plus crash, kill/reboot and target-filesystem evidence. |
| B4 — Capacity and retention | OPEN | Measured growth, approved ceiling/reserve/horizon/retention/archive policy and exhaustion fault tests. |
| B5 — VPS filesystem and lock | OPEN | Exact target mount/path inspection and successful target lock/rename/fsync/failure-model tests. |
| B6 — Independent verifier/report | OPEN | Frozen trust/report contract, independent full-prefix/source/head verification and non-mutation proof. |
| B7 — Reconciliation and crash suite | OPEN | Complete contract-driven synthetic/fault suite, exact-commit CI and independent reproduction. |

## 6. Current disposition

All seven blockers remain OPEN. The checklist is a planning aid, not an authorization or acceptance record. The current workstream remains separate from canonical `price-action-v1`; its gate status and project-control register are unchanged.

No tests, workflows, collector, runtime, VPS inspection/write, paper observation, exchange interaction or cleanup were performed for this checklist. The next safe work is additional source/document inventory only. If a policy decision is needed, pause and request that decision rather than infer it from 'continue'.

## 7. Source basis

- `2026-12-02_durable_observation_decision_dependency_matrix_v1.md` — current dependency order and D0–D4 stages.
- `2026-12-02_durable_observation_blocker_decision_triage_v1.md` — policy vs documentation vs empirical evidence.
- `2026-12-02_durable_observation_source_authority_event_scope_review_v1.md` — source modes and Phase 3 event scope.
- `2026-12-02_durable_observation_identity_source_binding_ambiguity_review_v1.md` — identity and provenance ambiguity.
- `2026-12-02_durable_observation_genesis_checkpoint_ancestry_gap_review_v1.md` — genesis and ancestry gaps.
- `2026-12-02_durable_observation_capacity_retention_storage_exhaustion_review_v1.md` — capacity, retention and exhaustion requirements.
- `2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md` — verifier check inventory.