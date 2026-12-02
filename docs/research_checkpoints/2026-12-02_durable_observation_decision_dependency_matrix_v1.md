# Durable observation decision and dependency matrix v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: documentation-only planning matrix; not implementation authorization

## 1. Purpose and boundary

This matrix consolidates the blocker register, decision triage and independent-verifier check inventory into a practical order of decisions and evidence. It distinguishes policy approval, source/design specification, implementation authorization and acceptance evidence as separate stages.

This is a planning artifact only. It does not approve a design, close a blocker, authorize implementation or change the canonical `price-action-v1` research programme.

## 2. Decision/evidence stages

| Stage | Meaning | What it does not mean |
|---|---|---|
| D0 — Inventory | Existing code, documents and evidence are mapped. | No design has been approved. |
| D1 — Policy decision | An explicitly authorized owner selects a policy option and records rationale/scope. | No code change or proof of safety. |
| D2 — Contract freeze | Exact schema, byte rules, state transitions and failure semantics are versioned and reviewed. | No implementation or empirical acceptance. |
| D3 — Implementation authorization | A separate explicit authorization defines allowed files, scope, tests and environment. | No deployment, collector or paper observation authorization unless separately stated. |
| D4 — Acceptance | Required fixtures, fault tests, independent review and target-environment evidence pass on an exact commit. | No automatic production deployment or trading permission. |

A stage must not be inferred from completion of the previous stage. In particular, a documentation commit is D0 evidence only.

## 3. Dependency matrix

| Order | Decision / work package | Depends on | Required output before proceeding | Blockers |
|---|---|---|---|---|
| 1 | Authoritative source authority and event-family scope | None; first owner-level policy decision | Approved source-mode allowlist and trust-root model; explicit inclusion/exclusion of all Phase 3 lifecycle families including cluster-finalized | B1, B6 |
| 2 | Identity, canonicalization and source projections | 1 | Versioned field-by-field projection; separate ledger/envelope/journal hash domains; strict JSON duplicate-key/type rules; exact 15m/4H/1D/13-bar source reference tuples; Unicode golden vectors | B1 |
| 3 | Empty-store genesis and trusted checkpoint ancestry | 1, 2 | Exact genesis bytes/hashes, initial committed generation, trusted ancestry/head representation and retention requirements | B2 |
| 4 | Manifest transaction and ambiguous-durability recovery | 3 | Frozen commit ordering, generation selection, crash-state table, no-inference/no-repair rules and authorized recovery actor/actions | B3 |
| 5 | Target VPS filesystem and writer-lock boundary | 4 (candidate protocol known) | Exact deployment path and mount, supported filesystem constraints, lock ownership model and target-environment test plan | B5 |
| 6 | Capacity, reserve and retention | 2 (record shape frozen); workload assumptions documented | Measured record/batch/growth profile; approved hard ceiling, reserve, exhaustion behavior and archive/maintenance policy | B4 |
| 7 | Independent verifier and report contract | 1–6 | Versioned report schema, check IDs, trusted inputs, source/head authority, expected journal range, explicit BLOCKED/NOT_RUN semantics and non-mutation contract | B6 |
| 8 | Reconciliation and crash acceptance suite | 1–7 | Synthetic fixtures, missing/extra/fork/substitution/tamper cases, crash/fault matrix, ENOSPC/short-write and filesystem tests, byte-for-byte non-mutation, exact-commit CI | B7 |
| 9 | Independent final review | 1–8 | Review of all evidence and blocker register update with traceable artifacts | All |

The order is a dependency model, not a claim that every decision must be made in one uninterrupted sequence. A later package may be documented in parallel, but must not be frozen or accepted while its prerequisites remain unresolved.

## 4. Policy decisions that require an owner

The following are not to be selected by reading current code conventions:

1. Which source modes are authoritative for durable observation, and what immutable trust root identifies the source history?
2. Are all four Phase 3 candidate lifecycle event families in scope? If yes, how is `candidate_cluster_finalized` represented and reconciled?
3. What exact source-binding tuple identifies a row across asset, instrument, event type, event ID/hash, event timestamp, receipt timestamp and payload row hash?
4. Is a separate journal-event digest required? If so, what exact canonical projection and version?
5. What exact genesis representation and trusted committed-head authority are accepted?
6. Who may resolve a durability-unknown state, and which read-only or recovery actions are permitted? Is any repair action explicitly prohibited?
7. Which VPS filesystem/mount configurations and lock semantics are acceptable?
8. What are the approved capacity ceiling, free-space reserve, retention and archive policy?
9. What report attestation or external head is required for an independent verifier result to be trusted?

No default answer is inferred in this document.

## 5. Evidence that cannot be replaced by policy or documentation

Even after policy decisions and contract freeze, the following must be demonstrated empirically:
- byte-exact canonicalization and identity golden vectors, including Unicode and malformed/duplicate-key inputs;
- genesis creation interrupted at every write/fsync/rename boundary and deterministic restart classification;
- manifest replacement and directory-fsync ambiguity under process kill/reboot;
- source-reference uniqueness and exact manifest recomputation from verified source rows;
- full-prefix reconstruction equality for all five aggregators, pending Phase 3 state and incremental contexts;
- persisted observation journal versus independently reconstructed expected stream;
- lock exclusion, process-death release, rename/fsync behavior on the actual target filesystem;
- capacity growth, ENOSPC and short-write behavior under the approved workload envelope;
- before/after byte and directory inventory proving verifier non-mutation;
- exact-commit CI and independent reviewer reproduction.

A simulated failpoint is useful but does not replace target-filesystem reboot and durability evidence.

## 6. Current inventory status

All seven blockers remain OPEN:

| Blocker | Current stage | Next legitimate action |
|---|---|---|
| B1 | D0 inventory | Obtain policy decisions for source authority, event scope and identity projections; then draft a versioned contract. |
| B2 | D0 inventory | Decide trusted genesis/head model; then specify exact bytes and initialization/recovery contract. |
| B3 | D0 inventory | Approve recovery authority and ambiguity semantics after genesis model is defined. |
| B4 | D0 inventory | Freeze record shape first; then measure growth and request explicit bounds/retention approval. |
| B5 | D0 inventory | Define candidate deployment boundary; inspect/test actual VPS filesystem only under separate authorization. |
| B6 | D0 inventory | Resolve source authority and event scope; then freeze report/trust schema and independently implement/review verifier under separate authorization. |
| B7 | D0 inventory | Do not claim acceptance until contracts 1–7 are frozen and test execution is separately authorized. |

## 7. Guardrails

- Documentation work may continue only as read-only analysis and new documentation on `detector-warmstart-v1`.
- No source edits, tests, workflows, collector starts, runtime writes, VPS changes, paper observation, exchange interaction, orders/fills/PnL or destructive cleanup are authorized.
- Do not merge, cherry-pick or copy this work into `price-action-v1` without a separate decision.
- No Phase 3 gate status or project-control register changes are authorized.
- A green CI result is relevant only if it exercises the specified contract and failure model on the exact reviewed commit.
- If a required policy owner/authority is unknown, mark the item BLOCKED; do not silently assign it to the user or infer approval from “continue”.

## 8. Source basis

- `docs/research_checkpoints/2026-12-02_durable_observation_store_blocker_resolution_register_v1.md` — blob `08214cf89a0e496915e9b2309db55d37feef9b97`
- `docs/research_checkpoints/2026-12-02_durable_observation_blocker_decision_triage_v1.md` — blob `5fd27646bd6e2cf5a5f0ce7b26bda40235109c17`
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md` — blob `89cd72cc0819954e46e90b268482bbe34a693b4c`
- `src/unified_five_phase_atomic_checkpoint_v1.py` — blob `43ec56e59f5e105e371a48798699accff4c84841`
- `src/unified_five_phase_read_only_replay_v1.py` — blob `a8439d70de92db4767a7b445dd12596890345b2b`
- `src/paper_evidence_ledger_v1.py` — blob `2513fd4b20b0feb0e517e7a0e213b6c845b91822`

## 9. Disposition

This matrix adds traceability and sequencing only. It does not close any blocker or authorize a later stage. All seven blockers remain **OPEN**.
