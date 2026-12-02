# Unified five-phase observation envelope v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: **schema and offline adapter tests accepted; runtime orchestration remains open**.

## Purpose

Define one versioned outer event contract for the five research phases while
preserving the different semantics of periodic phase-state observations and
Phase 3 candidate lifecycle events.

- Phase 1, 2, 4 and 5 are represented together as one completed 4H
  `PHASE_STATE_SNAPSHOT`, retaining all four original labels, metrics,
  daily as-of context, source observation ID and source manifest hash.
- Phase 3 remains a distinct `PHASE3_CANDIDATE_LIFECYCLE` event for each
  existing candidate source-observed, available or disposition event. The
  original candidate payload is preserved unchanged inside the envelope.

## Accepted implementation

- Module: `src/unified_five_phase_observation_envelope_v1.py`.
- Tests: `tests/test_unified_five_phase_observation_envelope_v1.py`.
- Schema: `UNIFIED_FIVE_PHASE_OBSERVATION_EVENT_V1`.
- CI [46797775532](https://github.com/islamomanpk-boop/okxtester/actions/runs/46797775532):
  SUCCESS, 41 tests across the incremental detector, historical replay,
  Phase 3 handoff, shared-stream adapter, five-asset portfolio, candidate
  event parity and the new envelope tests.
- Envelope event identity is deterministic and includes route/event kind,
  asset, source identity and observation time. The event digest covers the
  complete normalized event.
- State snapshots require the frozen five-asset universe, valid 4H timestamps,
  all four phase labels, a SHA-256 source manifest and source observation ID.
- Phase 3 lifecycle wrappers require a recognized family, matching instrument
  identity, source event and candidate IDs, exact 15m observation-minute
  source manifest, and `execution_mode=NONE` when supplied.
- Deterministic ordering and duplicate unified event rejection are tested.
- Original source objects and Phase 3 candidate payloads are not mutated.
- Order, fill and PnL creation flags remain false. The module performs no
  detection, execution, network access or runtime startup.

## Important correction during implementation

The Phase 3 candidate event schema names its observation-bar provenance field
`observation_15m_source_minute_event_manifest_sha256`. The envelope initially
looked for a different field name. Inspection of the canonical candidate event
adapter identified the exact field; the envelope and tests were corrected to
require that exact manifest. Missing provenance now fails closed.

## Scope and remaining work

This accepts the versioned envelope schema and its offline wrapping/validation
tests only. It does not yet prove end-to-end event routing from the live
observation supervisor, durable event persistence, cross-route deduplication,
combined reporting/health metrics, atomic all-route checkpoint/recovery,
ledger-bound replay, or long-duration VPS resource/stop/alert behavior.

G4 (unified event envelope/reporting) is therefore **PARTIAL**, not closed.
G5 (checkpoint/restart/resource controls) remains **PARTIAL**. No live
collector/runtime, paper observation, order intent, fill or PnL was created
or authorized. Runtime remains blocked pending the remaining gates and
separate owner approval.
