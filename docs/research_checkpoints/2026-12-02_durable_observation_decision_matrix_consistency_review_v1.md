# Durable observation decision-matrix consistency review v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: documentation-only review; no implementation authorization

## 1. Scope reviewed

Compared the decision/dependency matrix against:
- blocker resolution register;
- blocker decision triage;
- independent-verifier check inventory;
- independent-verifier report outline;
- prior store proposal consistency review;
- project-control decision cross-check.

This review checks terminology, dependency direction and authority boundaries. It does not inspect or execute runtime behavior, close blockers or approve a design.

## 2. Result

The matrix is directionally consistent with the existing blocker register and verifier obligations. No reversal of the core dependency order was found. Three precision improvements are recorded below so later readers do not mistake shorthand for a frozen technical contract.

### Finding C1 — source-reference dimensions need separate labels

The matrix's phrase "exact 15m/4H/1D/13-bar source reference tuples" compresses distinct proof obligations and could be misread as one common tuple or one timeframe hierarchy.

The source obligations are separate:
- **4H state snapshot:** resolve and recompute the 4H manifest from exactly 240 ordered confirmed 1-minute source rows (IV-SRC-002).
- **Daily context:** where present, resolve and recompute the daily manifest from exactly 1,440 ordered confirmed 1-minute source rows (IV-SRC-003).
- **Phase 3 observation:** resolve the 15 observation-minute references and recompute the observation manifest (IV-SRC-004).
- **Phase 3 context:** resolve all 13 context bars to exact source identities and recompute the context digest (IV-SRC-006).
- **Other Phase 3 references:** separately resolve signal, first-eligible and first-later-after-gap references under their temporal and identity rules (IV-SRC-005).

These are not interchangeable. A timestamp-only list is not equivalent to a source identity tuple. The exact tuple remains a B1 contract decision.

### Finding C2 — B6 design freeze and B6 acceptance evidence should be staged separately

The matrix makes the verifier/report package depend on B1–B6. This is safe as a conservative acceptance dependency, but it can imply that no report schema work can be drafted until capacity and target-filesystem empirical work is complete.

Clarification:
- A **draft report schema and check inventory** may be documented earlier, provided unresolved authority, digest, capacity and filesystem fields are explicitly marked policy-blocked or empirical-required.
- The **authoritative schema/contract freeze** must wait for all relevant policies and protocol semantics, including B1–B5 decisions.
- The **verifier acceptance result** must wait for required empirical evidence and B7, including B4/B5 target-environment proof.
- No overall PASS may be issued while mandatory checks are BLOCKED, NOT_RUN or FAIL.

This matches the report outline's multi-state status vocabulary and avoids turning an ordering preference into an unnecessary documentation deadlock.

### Finding C3 — B3 protocol semantics and B5 platform proof are related but distinct

The design can specify a fail-closed durability-unknown state without knowing the exact VPS filesystem. However, no claim that the proposed transaction protocol is durable on the target deployment can be made until B5 evidence exists.

Therefore:
- B3 may define the abstract state machine and the rule "no acknowledgment; preserve bytes; recovery hold" as a candidate contract.
- B5 must establish the actual target path, filesystem/mount behavior, lock exclusion and reboot/process-death evidence.
- B3 acceptance on the target platform remains dependent on B5; platform evidence does not itself decide who has authority to resolve a hold.

This is consistent with the blocker register and the prior consistency review.

## 3. Cross-document alignment confirmed

- All seven blockers are OPEN in the authoritative blocker register, triage, and matrix.
- Envelope `event_id`/`event_sha256`, ledger `event_hash`, and any proposed journal digest remain distinct integrity concepts; a journal digest is not silently defined.
- Generation-one checkpoint shape is not treated as an approved empty-store genesis protocol.
- Manifest replacement followed by uncertain directory-fsync outcome remains a recovery hold; visible files alone do not prove durable commit.
- Local POSIX/`flock` remains a candidate until target VPS evidence and approval.
- Capacity limits remain measured/approved, not guessed from the proposed record maximum.
- The verifier's source authority, external head/attestation, full-prefix reconstruction and persisted-journal reconciliation remain unresolved proof obligations.
- The separate `detector-warmstart-v1` documentation boundary and canonical `price-action-v1` project-control boundary remain intact.

## 4. Dependency interpretation to carry forward

1. Source authority and event-family scope precede final B1 projections and B6 trust inputs.
2. B1 identity/source projections precede frozen journal and source-reference verification.
3. B2 genesis and B3 recovery must form one coherent generation protocol.
4. B5 target-platform evidence is required before any target durability claim; B3's abstract fail-closed rule can be documented before that evidence.
5. B4 measurement follows frozen record shape and approved workload assumptions.
6. B6 report/check schema can be drafted early, but cannot be frozen/accepted with unresolved mandatory policy or evidence.
7. B7 acceptance follows the frozen contracts and must exercise the declared failure model on the exact reviewed commit.

## 5. Disposition and guardrails

This review identifies wording precision, not a new blocker or a blocker closure. All seven blockers remain **OPEN**.

Continue documentation-only work on `detector-warmstart-v1`. No source edits, tests, workflows, collector/runtime operations, VPS writes, paper observation, exchange interaction, orders/fills/PnL, destructive cleanup, branch merge or Price Action gate change is authorized.

## 6. Source basis

- `2026-12-02_durable_observation_decision_dependency_matrix_v1.md` — blob `3fe4a643c5d91eccf1f0aac6bd2056d95253d11b`
- `2026-12-02_durable_observation_store_blocker_resolution_register_v1.md` — blob `08214cf89a0e496915e9b2309db55d37feef9b97`
- `2026-12-02_durable_observation_blocker_decision_triage_v1.md` — blob `5fd27646bd6e2cf5a5f0ce7b26bda40235109c17`
- `2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md` — blob `89cd72cc0819954e46e90b268482bbe34a693b4c`
- `2026-12-02_durable_observation_independent_verifier_report_outline_v1.md` — blob `29b2b618f991370262b40f51c02aab9cf1998f54`
- `2026-12-02_durable_observation_store_consistency_review_v1.md` — blob `dcb58ec2d29b20250c05eeffb8efa00be545f355`
- `2026-12-02_durable_observation_project_control_decision_crosscheck_v1.md` — blob `c7a2354e178c3e9f26352e774ae75a03e32d22a0`
