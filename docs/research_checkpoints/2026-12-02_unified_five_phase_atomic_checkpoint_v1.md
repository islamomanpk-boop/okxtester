# Unified five-phase atomic checkpoint v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: **offline checkpoint bundle and atomic file-commit tests accepted; production recovery remains open**.

## Purpose

Create one integrity-protected state bundle containing:
- the five-asset Phase 3 shared-stream portfolio checkpoint;
- all five Phase 1/2/4/5 incremental context checkpoints;
- the shared source-manifest identity;
- a global evidence-ledger cursor (sequence, event ID, event hash and receipt time);
- a generation number and parent checkpoint hash.

The bundle validates every per-asset Phase 3 sequenced cursor is not ahead of
the declared global cursor, all five contexts restore correctly, and no
completed 4H/1D context bar is ahead of the global cursor receipt time.

## Accepted implementation

- Coordinator: `src/unified_five_phase_atomic_checkpoint_v1.py`.
- Tests: `tests/test_unified_five_phase_atomic_checkpoint_v1.py`.
- Phase 3 adapter checkpoints now retain the last accepted ledger sequence,
  event ID and event hash. Sequence validation happens before advancing the
  unified candle aggregator, so a bad cursor cannot partially advance state.
- Atomic writer uses a temporary file in the destination directory, flushes
  and fsyncs the file, atomically replaces the committed checkpoint, then
  fsyncs the containing directory.
- Commit checks enforce exact generation/parent linkage and nondecreasing
  global ledger cursor identity. Same-sequence conflicting event IDs/hashes
  are rejected.
- Restore validates the checkpoint digest, source manifest identity, all five
  Phase 3 adapters, all five incremental contexts and cursor time boundaries.
- Crash failpoints test both sides of the atomic replace: a simulated crash
  before replace preserves the previous complete checkpoint; a simulated
  crash after replace recovers the new complete checkpoint.
- Additional tests cover stale route cursors, future context bars, tampering,
  wrong parent, and same-sequence conflicting global ledger head.
- CI [46798523188](https://github.com/islamomanpk-boop/okxtester/actions/runs/46798523188):
  SUCCESS, 51 tests across the complete incremental detector, historical
  parity, Phase 3 handoff, envelope and atomic checkpoint suites.

## Important scope limits

This is an offline, single-writer checkpoint bundle and atomic-file commit
protocol. The supplied global cursor is validated against the bundled
per-asset route cursors and timestamps, but this module does not independently
open and verify the full evidence-ledger file or replay its rows. It also does
not yet provide concurrent-writer locking, a unified live supervisor, or
cross-route exactly-once dispatch.

The crash tests use deterministic failpoints around atomic replace; they are
not a long-duration VPS power-loss test. VPS disk/resource ceilings, stop and
alert behavior, durable ledger-bound replay, cross-route deduplication and
end-to-end supervisor recovery remain open.

**Disposition:** accept the offline state bundle and atomic replace protocol
tests only. G5 remains PARTIAL. G1/G4 end-to-end supervisor routing and
reporting remain open. No live collector/runtime, paper observation, order
intent, fill or PnL was created or authorized.
