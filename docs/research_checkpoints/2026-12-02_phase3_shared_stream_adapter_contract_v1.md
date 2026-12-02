# Phase 3 shared-stream adapter contract v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: **offline shared-stream adapter integration accepted at synthetic parity scope**.

## Purpose

Connect the accepted Phase 3 prospective candidate engine to the canonical
`UnifiedCandleAggregator` stream without changing Phase 3 detector definitions,
candidate lifecycle rules, source eligibility, or four-family observation
semantics.

This is offline engineering only. It does not authorize a collector, runtime,
exchange request, order intent, fill, PnL calculation, or paper observation.

## Accepted evidence

- Five-asset aggregation parity test:
  `test_five_asset_shared_stream_gap_and_mid_bucket_restart`.
  It confirms exact completed 15m/4h OHLCV parity, gap resets, and
  checkpoint/restore continuity; the unified 1d partial bucket is retained.
- Phase 3 4h provenance reconstruction passes the unchanged
  `Phase3RangeContextBuilder._validate_4h_bar` validator. The exact 16
  ordered 15m source manifests are rebuilt from the 240 minute IDs/hashes.
- Five-asset portfolio wrapper routes only the frozen BTC/ETH/SOL/DOGE/AVAX
  instruments, requires one shared source-manifest identity, and restores
  integrity-checked per-asset unified-aggregator and Phase 3 engine states.
- Candidate-event parity test compares the legacy engine route and shared
  adapter route for **all five assets** and all four Phase 3 families:
  support rejection, resistance rejection, breakout continuation, and failed
  breakout reversal. Emitted event dictionaries match exactly.
- The breakout/failed-breakout lifecycle test checkpoints and restores after
  candidate eligibility while the next 15m and 4h buckets are partial, then
  verifies the subsequent failed-breakout event and availability event remain
  identical between routes.
- The adapter maps `component_minute_count=15` explicitly. This was found
  missing by event-level tests and corrected; observer validation was not
  weakened.
- CI run [46796647494](https://github.com/islamomanpk-boop/okxtester/actions/runs/46796647494)
  passed: 34 tests across incremental detector, historical replay, five-asset
  candle handoff, adapter provenance, portfolio routing/restart, and candidate
  event parity.

## Required adapter boundary

The adapter owns one canonical `UnifiedCandleAggregator` per asset and feeds
each verified minute ledger record to it once. It must not also call the
Phase 3 engine's `process_record`, which would aggregate the same minute twice.

For each accepted minute:
1. Validate the incoming ledger record and retain its exact receipt timestamp.
2. Pass it once to `UnifiedCandleAggregator.observe_record`.
3. Resolve pending Phase 3 first-minute candidate states using that original
   minute record, in the same causal order as the current engine.
4. When a shared 15m bar completes, convert it to the Phase 3 15m contract and
   call the existing Phase 3 bar-processing logic exactly once.
5. Supply the corresponding completed 4h bar only on the 15m event that
   completes the 4h interval.

## Provenance translation

The unified 15m bar is translated to:
- `ts` = 15m bar open
- `available_at_ts_ms` = bar close/availability
- exact 15 source event IDs and hashes
- `source_minute_event_count=15`
- exact `PHASE3_15M_SOURCE_MANIFEST_V1` hash
- `component_minute_count=15`, required by the Phase 3 observers.

The unified 4h bar's ordered 240 minute IDs/hashes are split into 16
consecutive groups of 15. Each Phase 3 15m manifest is rebuilt using the
legacy canonical serialization. The adapter then provides:
- `ts` = 4h bar close (`available_ts_ms`)
- unchanged OHLCV
- `component_15m_count=16`
- `source_minute_event_count=240`
- `source_15m_bar_count=16`
- ordered `source_15m_bar_manifest_ids`
- exact `PHASE3_4H_SOURCE_MANIFEST_V1` hash.

The unchanged `Phase3RangeContextBuilder._validate_4h_bar` validator is used;
it is not weakened or bypassed.

## State and restart

The per-asset adapter checkpoint binds:
- asset and source-manifest identity
- canonical unified aggregator checkpoint, including partial 15m/4h/1d buckets
- Phase 3 candidate-engine checkpoint, including candidate/observer/context state
- last accepted receipt timestamp
- schema version and deterministic integrity hash.

The five-asset wrapper checkpoint binds all five per-asset adapter checkpoints
under one shared source-manifest identity and its own integrity hash. Restore
rejects tampering, asset-set mismatch, and source-identity mismatch. The legacy
Phase 3 candle aggregator remains pristine on the shared-stream route.

## Scope limitations and next boundary

Acceptance is limited to deterministic synthetic parity and checkpoint tests.
It does not prove exchange WebSocket uptime, reconnect behavior, long-duration
VPS resource stability, real-ledger persistence, or paper-runtime safety.
No live collector, paper collector, order intent, fill, PnL, or paper observation
was started or authorized.

The next work must be a separate prerequisite audit of the unified five-phase
observation envelope, atomic multi-route checkpoint/recovery, ledger-bound
replay, and combined resource/stop/alert behavior. Runtime remains blocked
until the required gates pass and the owner separately approves it.
