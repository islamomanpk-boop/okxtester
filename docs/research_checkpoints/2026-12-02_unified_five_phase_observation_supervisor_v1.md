# Unified five-phase observation supervisor v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: **offline five-phase dispatcher and synthetic restart parity accepted; live collection remains blocked**.

## Purpose

Connect the accepted Phase 3 candidate lifecycle engine and Phase 1/2/4/5
incremental state context through one per-asset canonical confirmed-1M
aggregation route, while preserving detector semantics and the distinction
between phase-state snapshots and Phase 3 candidate events.

## Accepted implementation

- Supervisor: `src/unified_five_phase_observation_supervisor_v1.py`.
- Tests: `tests/test_unified_five_phase_observation_supervisor_v1.py`.
- The Phase 3 shared-stream adapter exposes its just-completed 15m/4h/1d bars
  to the supervisor without changing its existing candidate-event return
  contract. This completed-bar view is ephemeral and is not added to durable
  checkpoint state.
- Each accepted confirmed 1M market-candle record is passed once through the
  asset's Phase 3 shared-stream adapter and its single `UnifiedCandleAggregator`.
- The Phase 3 candidate engine continues to receive its existing 15m/4h inputs.
  Completed 4H/1D bars are also translated to the unchanged
  `IncrementalPhaseContext`, which produces the Phase 1/2/4/5 state snapshot.
- Candidate lifecycle events and 4H phase-state snapshots are wrapped by
  `UNIFIED_FIVE_PHASE_OBSERVATION_EVENT_V1` and deterministically ordered.
- If any downstream route or envelope mapping fails, the affected asset's
  Phase 3 adapter and Phase 1/2/4/5 context are restored to their pre-record
  checkpoints before the error is re-raised.
- Supervisor checkpoint/restore uses the accepted atomic five-phase checkpoint
  bundle and preserves the parent generation and supplied global ledger cursor.

## Synthetic evidence

CI [46798908594](https://github.com/islamomanpk-boop/okxtester/actions/runs/46798908594):
SUCCESS, 54 tests across the complete test workflow.

The supervisor test processes 240 confirmed synthetic 1M records per asset
(1,200 records total), interrupts after 62 minutes while 15m/4h/1d buckets are
partial, restores the supervisor, and continues through the 4H close. The
five emitted phase-state snapshots match the uninterrupted route exactly.
The restored final Phase 3 portfolio and all five incremental context
checkpoints also match the uninterrupted state.

A separate rollback test injects a downstream envelope failure on the 4H
completion record and verifies neither the Phase 3 aggregator nor the
Phase 1/2/4/5 context remains advanced. Unknown assets and non-market-candle
records are rejected.

## Scope limits

This is synthetic offline dispatch and restart parity, not a live WebSocket
collector or long-duration VPS observation. The supervisor accepts confirmed
market-candle records only; it does not independently replay/verify the full
append-only ledger, persist emitted envelope events, or provide exactly-once
cross-route event delivery. Its supplied checkpoint cursor still requires a
future ledger-tail verifier/replay coordinator. Atomic file commits remain
single-writer and have not been tested under real VPS power loss or concurrent
writers.

No live collector/runtime, paper observation, order intent, fill or PnL was
created or authorized. All execution boundaries remain hard-off.

## Next engineering gate

Build a read-only, hash-chain-verified ledger replay coordinator that:
1. verifies the append-only ledger and locates the exact committed cursor;
2. replays only subsequent confirmed market-candle records into the supervisor;
3. preserves original sequence/event IDs/hashes and rejects gaps, duplicates,
   stale records and conflicting event identities;
4. reconciles emitted envelope event IDs against persisted observation events
   without changing historical records;
5. produces a deterministic replay report and supports restart from the last
   committed checkpoint.

Do not start a WebSocket collector or paper runtime as part of this work.
