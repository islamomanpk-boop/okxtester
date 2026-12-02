# Durable observation decision sequence refinement v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: documentation-only sequencing refinement; no policy decisions selected

## 1. Purpose

This note reconciles the existing decision/dependency matrix and acceptance checklist with the additional independent-verifier blind spots review. It clarifies which packages are hard dependencies, which documentation can proceed in parallel, and where a policy owner decision is required. It does not replace the blocker register or authorize implementation.

Current stage remains D0 — inventory/documentation only. D1 policy decisions, D2 contract freeze, D3 implementation authorization and D4 empirical acceptance remain separate stages.

## 2. Recommended dependency order

| Sequence | Package | Must be settled before | Dependencies / notes | Blockers |
|---|---|---|---|---|
| 1 | Source authority, source modes and event-family scope | Identity projections and verifier authority claims | Select trusted source modes/root; decide historical CSV/REST treatment and all Phase 3 lifecycle families, including cluster-finalized | B1, B6 |
| 2 | Identity, canonical bytes, source bindings and time semantics | Genesis, journal contract and golden vectors | Freeze ledger/envelope/journal hash domains, strict raw JSON, duplicate-key/type rules, timestamp precision, source tuple cardinality and Unicode vectors | B1 |
| 3 | Genesis, initialization manifest and trusted ancestry/head | Transaction recovery and checkpoint acceptance | Define absent vs initialized-empty vs populated; exact initial bytes; trusted root/head; parent retention and complete traversal | B2 |
| 4 | Transaction protocol and durability-unknown recovery | Any durability claim or restart acceptance | Freeze journal/checkpoint/manifest commit order, crash-state table, no-repair policy and authorized recovery actor/actions | B3 |
| 5 | Target store root, filesystem/mount and writer-lock boundary | Target durability acceptance and final capacity proof | Define path/inventory policy, symlink/path-race handling, filesystem semantics, quotas and lock ownership; actual VPS tests need separate authorization | B5 |
| 6 | Record limits, workload profile, capacity and retention | Verifier resource-limit contract and any observation horizon claim | Use frozen record shape; measure bytes, rate, checkpoint/temp growth, inodes and quota; approve hard ceiling, reserve, retention/archive and exhaustion behavior | B4 |
| 7 | Independent verifier and report contract | Reconciliation acceptance | Freeze exact input snapshot semantics, store-root inventory, ancestry/source/journal checks, non-mutation proof, verifier provenance and report attestation; draft structure earlier, freeze only after 1–6 | B6 |
| 8 | Reconciliation and crash/fault acceptance | Any blocker closure | Exercise all frozen contracts: strict parsing, exact source resolution, full-prefix reconstruction, persisted-journal equality, mutation/race, crash/fsync/lock/capacity faults | B7 |
| 9 | Independent final review | Any readiness or later implementation proposal | Reproduce evidence on exact commit; report residual limitations and update blocker register only with proof | All |

## 3. Parallel documentation that is safe at D0

These activities can proceed without selecting policy, provided they remain descriptive and do not freeze a contract:
- Map current fields and exact source/blob versions for every ledger, envelope, checkpoint, journal candidate and Phase 3 lifecycle record.
- Inventory timestamp parsing/normalization behavior and produce candidate golden-vector cases without choosing the accepted policy.
- Draft strict-parser, immutable-input-snapshot, store-inventory and resource-bound proof obligations.
- Expand the verifier check-ID matrix for separate-read races, absent-versus-empty genesis, symlinks/path races, and report provenance.
- Draft crash-state tables as alternatives, clearly marked unselected until recovery authority and transaction policy are approved.

Documentation may be drafted early; acceptance and authoritative contract freeze must wait for prerequisite decisions.

## 4. Critical gates that must not be skipped

### 4.1 Stable, authoritative inputs

An independent verifier cannot claim PASS merely because a ledger hash chain validates. It needs a selected source authority and trusted head, explicit genesis status, and one stable byte snapshot shared by verification and replay. If the input changes between reads or cannot be anchored, the result must be BLOCKED/FAIL under the eventual policy.

### 4.2 Semantic state correctness

A checkpoint self-hash and immediate parent pointer are integrity/linkage checks, not proof that its state is correct. The acceptance contract must require full-prefix reconstruction from trusted genesis and canonical comparison of all five aggregators, pending Phase 3 state and all five incremental contexts.

### 4.3 Complete store and report trust

Verifier scope must cover the declared store root, not only a caller-selected ledger path and in-memory checkpoint. The committed manifest/inventory must account for required, missing, unexpected, orphaned and symlinked artifacts. Report checksum must be distinguished from external attestation or trusted report-head authority.

### 4.4 Capacity and resource limits

Do not freeze verifier size/memory/time limits or promise an observation horizon using the proposed 1 MiB record size or an unmeasured disk estimate. Measure representative workload after event/record shape is frozen; include bytes, inodes, quotas, checkpoint generations, temporary/orphan files and report artifacts. Exhaustion must fail closed and must not trigger unapproved deletion or rotation.

## 5. Explicit policy decisions still required

No decision is selected by this refinement. The owner must explicitly decide and record:
1. Authoritative source mode(s), historical-source treatment and trusted source root/head.
2. Phase 3 cluster-finalized event scope and representation.
3. Exact identity/source-binding projections, journal digest necessity and timestamp precision/canonicalization.
4. Genesis bytes, trusted checkpoint ancestry/head and retention.
5. Durability-unknown recovery authority and permitted/prohibited actions.
6. Supported VPS filesystem/mount/path/lock boundary.
7. Capacity ceiling, reserve, workload horizon, retention and archive policy.
8. Independent verifier attestation/external report-head policy.

Until decided, affected packages remain UNDECIDED/BLOCKED. The word “continue” authorizes continued bounded documentation review only; it does not select any of these policies.

## 6. Blocker status

- B1 identity, digest and source projections: OPEN.
- B2 empty-store genesis: OPEN.
- B3 durability ambiguity recovery: OPEN.
- B4 capacity and retention: OPEN.
- B5 VPS filesystem and lock: OPEN.
- B6 independent verifier/report: OPEN.
- B7 reconciliation and crash suite: OPEN.

No blocker is closed by this sequencing note, previous documentation commits, code presence or unrelated green CI.

## 7. Guardrails

No source edits, tests, workflows, collector starts, runtime writes, VPS inspection/write, paper observation, exchange actions, orders/fills/PnL, destructive cleanup, merge/cherry-pick to `price-action-v1` or canonical Price Action gate changes are authorized. Continue only with read-only source/document review and new documentation on `detector-warmstart-v1` until a separate explicit authorization changes scope.

## 8. Source basis

- `2026-12-02_durable_observation_decision_dependency_matrix_v1.md` — current dependency map.
- `2026-12-02_durable_observation_decision_acceptance_checklist_v1.md` — ordered decisions and acceptance checklist.
- `2026-12-02_durable_observation_independent_verifier_remaining_blind_spots_review_v1.md` — additional verifier risks IVB-01 through IVB-08.
- `src/paper_evidence_ledger_v1.py` — blob `2513fd4b20b0feb0e517e7a0e213b6c845b91822`.
- `src/unified_five_phase_read_only_replay_v1.py` — blob `a8439d70de92db4767a7b445dd12596890345b2b`.
- `src/unified_five_phase_atomic_checkpoint_v1.py` — blob `43ec56e59f5e105e371a48798699accff4c84841`.

## 9. Disposition

This is a D0 sequencing refinement only. All seven blockers remain OPEN. No implementation, test, runtime, VPS, paper-observation, exchange or trading activity was performed.