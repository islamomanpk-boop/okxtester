# Phase 3 shared-stream adapter contract v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: engineering contract; implementation and acceptance remain open.

## Purpose

Connect the accepted Phase 3 prospective candidate engine to the canonical
`UnifiedCandleAggregator` stream without changing Phase 3 detector definitions,
candidate lifecycle rules, source eligibility, or the four-family observation
semantics.

This contract is offline engineering only. It does not authorize a collector,
runtime, exchange request, order intent, fill, PnL calculation, or paper
observation.

## Accepted evidence

- The five-asset shared-stream aggregation parity test passed in CI:
  `test_five_asset_shared_stream_gap_and_mid_bucket_restart`.
- The test confirms exact OHLCV parity for completed 15m/4h bars, gap resets,
  and checkpoint/restore continuity for both aggregation implementations.
- The unified aggregator checkpoint includes partial 15m, 4h, and 1d buckets.
- Phase 3 engine currently owns a `Phase3CandleAggregator` and its
  `process_record` method calls that aggregator directly.

## Required adapter boundary

The adapter must own exactly one canonical `UnifiedCandleAggregator` per
asset and feed each verified minute ledger record to it once. It must not also
call the Phase 3 engine's `process_record`, because that would aggregate the
same minute a second time.

For each accepted minute:
1. Validate the incoming ledger record and retain its exact receipt timestamp.
2. Pass it once to `UnifiedCandleAggregator.observe_record`.
3. Resolve Phase 3 pending first-minute candidate states using that original
   minute record, in the same causal order as the current engine.
4. When a shared 15m bar completes, convert it to the Phase 3 15m bar contract
   and call the existing Phase 3 bar-processing logic exactly once.
5. Supply the corresponding completed 4h bar only on the 15m event that
   completes the 4h interval.

## Provenance translation (mandatory)

The unified 15m bar exposes:
- `bar_open_ts_ms` and `available_ts_ms`
- exact `source_minute_event_ids` and `source_minute_event_hashes`
- unified source manifest identity

The Phase 3 15m contract expects:
- `ts` = 15m bar open
- `available_at_ts_ms` = bar close/availability
- the same exact 15 source event IDs and hashes
- `source_minute_event_count` = 15
- `source_minute_event_manifest_sha256` computed with schema
  `PHASE3_15M_SOURCE_MANIFEST_V1`, bar open, IDs, and hashes.

The unified 4h bar exposes the ordered 240 minute event IDs and hashes. The
adapter must split these into 16 consecutive groups of 15 and compute each
Phase 3 15m manifest using the exact Phase 3 canonical serialization. It then
builds the Phase 3 4h fields:
- `ts` = 4h bar close (`available_ts_ms`)
- OHLCV copied without alteration
- `component_15m_count` = 16
- `source_minute_event_count` = 240
- `source_15m_bar_count` = 16
- ordered `source_15m_bar_manifest_ids`
- `source_minute_event_manifest_sha256` using
  `PHASE3_4H_SOURCE_MANIFEST_V1`.

The resulting 4h object must pass the existing
`Phase3RangeContextBuilder._validate_4h_bar` unchanged. Do not weaken or bypass
that validator.

## State and restart

The adapter checkpoint must bind, in one versioned envelope:
- asset and source manifest identity
- canonical unified aggregator checkpoint (including its integrity hash)
- Phase 3 candidate-engine checkpoint (candidate state, observers, contexts,
  thresholds, and source identity)
- last accepted minute timestamp / receipt ordering
- adapter schema version and a deterministic integrity hash.

Restore must reject asset, source-manifest, schema, checkpoint-hash, or
last-minute inconsistencies. A restart test must compare uninterrupted and
restored event streams and final checkpoints byte-for-byte.

The Phase 3 engine's internal candle aggregator must remain unused by the
shared-stream route. Its empty-state invariant must be explicit and checked;
do not let two aggregators silently advance in parallel.

## Acceptance tests required before integration is accepted

1. Five assets receive identical minute records through the unified stream.
2. Completed 15m and 4h OHLCV and availability timestamps match the accepted
   Phase 3 aggregator output exactly.
3. Phase 3 source manifest IDs are reconstructed from the exact 240 source
   minute IDs/hashes and pass the unchanged validators.
4. All four family observer state machines receive the same completed 15m
   bars in the same order as the accepted Phase 3 route.
5. Pending first-minute candidate resolution remains minute-causal.
6. A missing minute resets partial aggregation consistently and does not
   fabricate bars or reset unrelated completed-bar rolling history.
7. Mid-15m and mid-4h checkpoint/restore produces identical events and state.
8. Partial daily bucket state is retained by the unified aggregator without
   being misrepresented as a completed daily bar.
9. The adapter does not create orders, fills, PnL, or paper-runtime activity.

## Current decision

The parity test establishes candle-value and restart compatibility, but does
not yet prove candidate-engine integration. Provenance reconstruction and the
single-aggregator adapter boundary are the next implementation task. Phase 3
remains unchanged and the shared-stream adapter remains unaccepted until all
tests above pass.
