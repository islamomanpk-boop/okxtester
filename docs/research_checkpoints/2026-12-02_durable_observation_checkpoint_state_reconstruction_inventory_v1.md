# Checkpoint state reconstruction inventory v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: documentation-only source inventory; no reconstruction or tests executed

## 1. Purpose

This inventory identifies the actual state components serialized into the current five-phase checkpoint and the independent evidence needed to prove that each component is correct. It is a source-level map, not an acceptance result or authorization to implement.

## 2. Reviewed source versions

| Source | Blob SHA | Role |
|---|---|---|
| `src/unified_five_phase_atomic_checkpoint_v1.py` | `43ec56e59f5e105e371a48798699accff4c84841` | Five-phase checkpoint schema, cursor checks, self-hash and atomic writer |
| `src/unified_five_phase_read_only_replay_v1.py` | `a8439d70de92db4767a7b445dd12596890345b2b` | Ledger verification, checkpoint cursor binding and suffix replay |
| `src/unified_five_phase_observation_supervisor_v1.py` | `c52e11ab1da73e0ea211f441cb59c2530bcf82f3` | Dispatches each confirmed 1m record through Phase 3 and 1/2/4/5 contexts |
| `src/incremental_phase_context_v1.py` | `0c1d8cc6b63a7817952ddb204e51bb64313fcc25` | Per-asset Phase 1/2/4/5 4H and daily incremental context |
| `src/phase3_unified_shared_stream_portfolio_adapter_v1.py` | `2301a53bea54371366a58cf013e96f789db158a5` | Five-asset Phase 3 portfolio checkpoint and restore |

## 3. What the current checkpoint contains

The atomic checkpoint payload contains:
- schema version, generation and immediate parent checkpoint digest;
- shared source manifest identity;
- one global ledger cursor (sequence, event ID, event hash, receipt timestamp);
- one Phase 3 portfolio checkpoint;
- exactly five Phase 1/2/4/5 per-asset context checkpoints;
- a top-level checkpoint digest over the canonical payload.

Phase 3 portfolio state contains a source manifest identity and one adapter checkpoint for each configured asset. The portfolio restore validates its own digest and asset set, then restores each adapter. The underlying candidate engine state is included through each adapter checkpoint; the current source inventory does not treat a valid nested digest as independent proof of semantic correctness.

Each non-Phase-3 per-asset context checkpoint includes incremental 4H structure state, daily structure state, ER/RV state, and retained last 4H/daily input/output values. Restore checks the nested component checkpoints and some last-input/output consistency.

The supervisor checkpoint operation assembles the Phase 3 portfolio and all five contexts. Its record-processing path snapshots the affected Phase 3 adapter and per-asset context for in-memory rollback if dispatch fails.

## 4. State-by-state reconstruction obligations

| State family | Current serialized representation | Independent reconstruction/equality obligation |
|---|---|---|
| Global source position | Ledger cursor sequence, event ID/hash, receipt time | Rebuild cursor from the trusted, complete ledger prefix; bind to exact raw ledger row and trusted ledger head |
| Phase 3 portfolio identity | Shared manifest ID, fixed asset adapter map, nested portfolio digest | Independently resolve source manifest and verify every asset route is present and correctly bound |
| Phase 3 per-asset stream adapter | Adapter checkpoint, including last route ledger cursor and engine state | Rebuild each asset route from the authoritative 1m prefix; compare canonical adapter state, cursor and source provenance |
| Phase 3 candidate engine | Nested engine checkpoint and pending candidate state within adapter state | Recompute candidate lifecycle, pending candidates, dispositions and cluster state from source events; verify lifecycle event-family scope and source references |
| Phase 1/2/4/5 4H structure | Incremental structure checkpoint | Rebuild 4H bars from the exact 240 confirmed 1m source rows per bar, then recompute structure state and compare canonical projection |
| Phase 1/2/4/5 daily structure | Incremental daily structure checkpoint | Rebuild daily bars from the exact 1,440 confirmed 1m source rows per bar, then recompute daily structure state and compare canonical projection |
| Phase 1/2/4/5 ER/RV | Incremental ER/RV checkpoint | Recompute from the full causal 4H prefix using the frozen indicator/state contract and compare canonical projection |
| Retained latest inputs/outputs | Last 4H/daily input and output fields | Resolve each retained input to exact source manifest constituent rows; recompute corresponding output and verify availability/as-of semantics |
| Five-asset synchronization | Five asset contexts plus five Phase 3 route cursors | Prove common prefix boundaries, no missing/duplicate/out-of-order source rows and no cross-asset state leakage |

These obligations require a versioned canonical state projection for each state family. The projection must specify included fields, excluded diagnostic fields, ordering, numeric representation, timestamp representation and schema version. A digest of a checkpoint supplied by the writer is not a substitute for recomputing that projection independently.

## 5. What current replay does and does not prove

Current replay verifies the full ledger hash chain, checks the checkpoint global cursor against an exact ledger row, checks each Phase 3 route cursor against its exact ledger row, restores the supplied checkpoint and replays subsequent `market_candle` records. It rejects duplicate generated observation event IDs.

Current replay does not reconstruct the prefix before the checkpoint from genesis. It does not independently recompute the saved Phase 3 engine state, all five 4H/daily/ER-RV contexts or pending Phase 3 lifecycle state and compare those results with the checkpoint. Its report explicitly marks `persisted_observation_reconciliation` as `NOT_PERFORMED`.

Therefore the present replay result can support a bounded claim about ledger integrity, cursor binding and suffix replay under its current assumptions. It cannot support a claim that the checkpoint's complete historical state is independently proven correct.

## 6. Required independent reconstruction test matrix

1. **Golden baseline:** independently build a known prefix from trusted genesis and compare every canonical state projection against a checkpoint created at that exact cursor.
2. **All-five asset coverage:** independently reconstruct BTC, ETH, SOL, DOGE and AVAX routes and contexts; test missing, duplicated, reordered and cross-routed rows.
3. **Aggregation provenance:** for each 4H bar, verify exactly 240 ordered confirmed 1m constituents; for each daily bar, exactly 1,440. Reject gaps, duplicates, unconfirmed rows, wrong instrument and wrong interval.
4. **Phase 3 lifecycle:** cover source-observed, available, disposition and cluster-finalized policy; reconstruct pending and finalized candidates, source references and cluster membership.
5. **Context parity:** compare 4H structure, daily structure, ER/RV, last input/output and availability timestamps at every checkpoint boundary.
6. **Checkpoint tampering:** alter semantically meaningful state and recompute all nested and outer hashes; independent reconstruction must still detect mismatch.
7. **Ancestry faults:** missing parent, substituted parent, fork, generation gap, rollback, untrusted root and conflicting valid-looking heads.
8. **Replay boundary:** checkpoint at genesis, at each event-family boundary, at partial and complete aggregation buckets, and at the current ledger head; verify prefix plus suffix parity.
9. **Determinism:** repeated reconstruction from identical immutable input bytes yields byte-identical canonical projections and report check results.
10. **Resource and mutation controls:** exercise configured input bounds, concurrent source replacement, short reads and path substitution; ensure no overall PASS on incomplete verification.

Tests above are requirements only. None were run in this documentation review.

## 7. Acceptance/report requirements

The independent report should expose separate check IDs and statuses for: trusted genesis/head; ledger snapshot stability; complete ancestry; global cursor; each of five Phase 3 route cursors; each of five Phase 3 engine states; each of five 4H structure contexts; each of five daily contexts; each of five ER/RV contexts; retained input/output references; cross-asset synchronization; Phase 3 pending/finalized lifecycle; persisted observation journal reconciliation; and report/input provenance.

Use explicit `PASS`, `FAIL`, `BLOCKED` and `NOT_RUN` states. An absent artifact, unavailable source manifest, unresolved policy, resource limit, incomplete prefix or untrusted head must not be collapsed into a passing zero/empty result. Overall PASS must be impossible unless every required check is PASS under a frozen policy version.

## 8. Blocker mapping

- **B1 OPEN:** canonical projections, identity/source bindings, exact 1m-to-4H/daily constituent proof and lifecycle source references.
- **B2 OPEN:** trusted genesis and complete checkpoint ancestry.
- **B3 OPEN:** stable immutable input snapshot and durability-unknown recovery semantics.
- **B4 OPEN:** bounded reconstruction workload and capacity/resource limits.
- **B5 OPEN:** target filesystem, store-root path/inventory and lock/race proof.
- **B6 OPEN:** independent verifier implementation/report, semantic prefix reconstruction and provenance.
- **B7 OPEN:** complete reconstruction, replay parity, crash/fault and tamper acceptance suite.

## 9. Guardrails and disposition

All seven blockers remain OPEN. This inventory does not close a blocker, select a source or identity policy, authorize implementation or testing, start a collector, write runtime data, inspect or modify the VPS, begin paper observation, perform exchange actions, create orders/fills/PnL, or promote a Price Action gate. The work remains documentation-only on `detector-warmstart-v1`; canonical `price-action-v1` is untouched.