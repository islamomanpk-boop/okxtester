# Durable observation blocker decision triage v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: documentation-only triage; no implementation authorization

## 1. Purpose

This note maps the seven open blockers against the deterministic reconstruction gap review and independent-verifier report outline. It separates:
- matters that can be resolved by inspecting existing source and recording exact facts;
- policy choices that require explicit approval rather than inference;
- empirical acceptance evidence that cannot be supplied by documentation.

This triage does not close any blocker.

## 2. Blocker-by-blocker disposition

| Blocker | Can be established from current evidence | Requires explicit policy decision | Requires new empirical evidence | Status |
|---|---|---|---|---|
| B1 Identity, digest and source projections | Existing envelope/ledger canonicalization rules, current identity fields, source-reference fields and schema gaps can be inventoried. | Whether to define a journal-event digest; exact source-binding tuple; cluster-finalized scope; canonical projection version and duplicate-key rejection boundary. | Golden byte/hash vectors (including Unicode), duplicate-key rejection tests and independent reproduction. | OPEN |
| B2 Empty-store genesis | Current generation-1 checkpoint shape and zero-hash ledger convention can be documented; neither is an empty-store protocol. | Exact empty journal bytes, genesis manifest/checkpoint contents, trusted root and first-generation installation contract. | Crash/fault matrix for partial genesis, restart classification and byte-for-byte fixtures. | OPEN |
| B3 Durability ambiguity recovery | Existing candidate transaction order and known ambiguity boundary can be restated. File visibility alone cannot prove directory-entry durability. | Recovery authority, permitted operator action, durable-generation selection rule and whether any repair operation is allowed. | Fault injection around replace/fsync, process kill/reboot and restart recovery tests on target filesystem. | OPEN |
| B4 Capacity and retention | Current event schemas and proposed record limits can be measured once a frozen record shape and workload are supplied. | Hard ceiling, reserve, retention/archive policy, maximum batch and response to capacity exhaustion. | Synthetic growth measurements, ENOSPC and short-write tests, sustained workload evidence. | OPEN |
| B5 VPS filesystem and lock | Candidate local-POSIX/flock design and required probes are documented. | Exact store path, deployment boundary, single-writer ownership and accepted filesystem/mount configuration. | Actual target VPS filesystem/mount inspection, rename/fsync checks, lock exclusion, process-death and reboot tests. | OPEN |
| B6 Independent verifier/report | Current source fields, replay report limitations and a proposed report outline are documented. | Authoritative source modes/trust root, external committed-head model, report attestation policy, exact journal range and lifecycle-family scope. | Independent verifier reproduction, deterministic report fixtures, source/head/cursor/hash checks and non-mutation evidence. | OPEN |
| B7 Reconciliation/crash suite | Existing test inventory and missing proof obligations can be enumerated from source review. | Final protocol, identity, genesis and recovery contracts must be frozen first; acceptance thresholds and supported failure model must be approved. | Full synthetic five-asset fixtures, duplicate/missing/fork/substitution cases, every crash boundary, non-mutation checks and exact-commit CI. | OPEN |

## 3. Work that can proceed without policy approval

The following are safe documentation-only tasks:
1. Complete a source-field inventory with exact paths/blob SHAs for each envelope and checkpoint member.
2. Record existing canonicalization and validation behavior without changing it.
3. Convert each missing proof obligation into a traceable verifier check ID and fixture requirement.
4. Maintain a dependency map so B7 tests cannot accidentally be treated as acceptance before B1-B6 contracts are frozen.
5. Record which checks the current replay coordinator performs versus reports as NOT_PERFORMED.

These tasks must not be represented as blocker closure.

## 4. Decisions that must not be guessed

The following remain explicit decision points:
- authoritative source mode and immutable source trust root;
- whether the four Phase 3 lifecycle event families are all in scope, including `candidate_cluster_finalized`;
- exact 13-bar Phase 3 context-source manifest projection;
- journal digest necessity and projection;
- checkpoint genesis bytes, trusted ancestry root and committed-head retention;
- durability-unknown recovery authority and permitted actions;
- external report-head/attestation requirement;
- target VPS filesystem, mount and lock deployment boundary;
- capacity ceiling, reserve and retention/archive policy.

A source-code convention is not automatically an approved policy.

## 5. Dependency order

1. Resolve B1's identity and source projection contract.
2. Approve the source authority and event-family scope needed by B1/B6.
3. Define B2 genesis and B3 ambiguity recovery as one coherent generation protocol.
4. Establish B5 target-filesystem/lock facts before asserting durability.
5. Freeze record shape, then measure and approve B4 bounds.
6. Freeze B6 verifier schema and trust inputs.
7. Build and run B7 acceptance fixtures against the frozen contracts.
8. Perform an independent final review; only then consider a separate implementation authorization.

This order refines, but does not replace, the blocker register's dependency sequence.

## 6. Current evidence boundary

The reviewed code provides useful building blocks: internally verified ledger chaining, schema/self-hash validation, checkpoint cursors, source-manifest digests and suffix replay. It does not currently demonstrate trusted empty-store genesis, complete checkpoint ancestry, full-prefix reconstruction, persisted observation-journal reconciliation, target-filesystem durability or crash recovery.

The independent verifier report outline is a proposed reporting structure, not an implemented verifier. A report status of PASS must be reserved for checks actually executed against declared trusted inputs; missing authority or fixtures must remain BLOCKED or NOT_RUN.

## 7. Disposition and guardrails

All seven blockers remain **OPEN**. No blocker is closed by this triage, prior documentation commits, code presence or an unrelated green workflow.

No source/runtime changes, tests, workflows, collector start, VPS writes, paper observation, exchange interaction, orders/fills/PnL, destructive cleanup or Phase 3 gate promotion are authorized. Preserve existing evidence. Keep this work separate from `price-action-v1`.

## 8. Reviewed documents and source basis

- `docs/research_checkpoints/2026-12-02_durable_observation_store_blocker_resolution_register_v1.md` — blob `08214cf89a0e496915e9b2309db55d37feef9b97`
- `docs/research_checkpoints/2026-12-02_durable_observation_deterministic_reconstruction_gap_review_v1.md` — blob `f533dac68303b47a2d4b537a053e61a067058dce`
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_report_outline_v1.md` — blob `29b2b618f991370262b40f51c02aab9cf1998f54`
- `src/unified_five_phase_observation_envelope_v1.py` — previously reviewed blob `20d88f76c2fa7863436c3ca979afe19c330a038f`
- `src/unified_five_phase_read_only_replay_v1.py` — previously reviewed blob `a8439d70de92db4767a7b445dd12596890345b2b`
- `src/paper_evidence_ledger_v1.py` — previously reviewed blob `2513fd4b20b0feb0e517e7a0e213b6c845b91822`
- `src/phase3_candidate_event_adapter_v1.py` — previously reviewed blob `8ae479fbb8329cae2812a454b7a05247ec627f8b`
