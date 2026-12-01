# Phase 3 Prospective Candidate Adapter — Design V1

**Date:** 2026-12-01  
**Status:** DESIGN ONLY; NO CANDIDATE GENERATION AUTHORIZED  
**Depends on:** Accepted G0-05 canonical contract; Stage C causal signal bootstrap; Stage D mapping guard pass.

## 1. Purpose

Design a future causal adapter that emits prospective Phase 3 candidate-availability events from newly observed public market data. It must reproduce the already frozen G0-05 family definitions, source identities, snapshot timing, threshold policy and lifecycle semantics. It must not reinterpret generic Stage C flags or use historical outcome labels.

The historical G0-05 canonical ledger is the contract and audit reference, not a live feed. The 576,664 Stage C bootstrap events remain `HISTORICAL_BOOTSTRAP` and must never be relabelled as prospective.

## 2. Frozen family rules to preserve

| Family | Causal source event | Direction | Confirmation/availability |
|---|---|---|---|
| SUPPORT_REJECTION | First qualifying strong rejection for each immutable lower-boundary test identity | LOWER → LONG | Completed 15m rejection close; first eligible 1m opens exactly at close |
| RESISTANCE_REJECTION | First qualifying strong rejection for each immutable upper-boundary test identity | UPPER → SHORT | Same completed 15m close rule |
| BREAKOUT_CONTINUATION | Every distinct accepted raw G0-04 crossing identity; no overlap deletion | UPPER → LONG; LOWER → SHORT | Completed 15m crossing close |
| FAILED_BREAKOUT_REVERSAL | First completed 15m close back inside the exact original boundary of a linked eligible breakout | Upper failure → SHORT; lower failure → LONG | Return-inside 15m close; strictly before source signal + 12h |

The 4h snapshot validity interval is half-open. A rejection must use the exact snapshot that was available by the rejection candle open and remains valid through confirmation. A failed breakout always retains the source breakout's original boundary, even if a later 4h snapshot appears.

## 3. Runtime input architecture

**A. Market observation layer**
- Consume confirmed 1m OHLC candles from the bounded public collector.
- Require exact instrument ID, asset, timestamp, source channel and connection/session provenance.
- Treat duplicate, out-of-order, conflicting, missing or gapped minute records as explicit integrity states. Never forward-fill or shift to a nearby bar.
- Reconstruct a 15m bar only from exactly 15 consecutive minute opens on the UTC grid. Availability is the 15m close timestamp.

**B. Range context layer**
- Reconstruct the frozen original sideways detector feature set on complete 4h contexts only.
- Apply strict/broad context eligibility prospectively from the causal expanding-prior thresholds at each snapshot. Never use the historical feature CSV's `width_p25_pct` / `width_p40_pct` columns as a live filter: the historical detector computed those values from full-sample quantiles.
- Attach a context only at its recorded availability timestamp; enforce half-open validity.
- Use the exact G0-05-selected `EXPANDING_PRIOR` / `UNIQUE_4H_FEATURE_ROWS` threshold rule. Historical artifact: `causal_thresholds_by_context.csv`, SHA-256 `39bc0a66112bdce96282a46ef9caac82765131d0ff36ee9e722497bd5c908b0d`; source manifest ID `8458ca73f07db7d3ff4517123dd0d6b33acb39e99174ecd39056b585a9988c82`. Calibration widths come from G0-04 `historical_breakout_context`, a one-4h-bar-lagged series, and only contexts with exactly 16 complete 15m bars in their following 4h window enter the prior population. The threshold at snapshot t is applied to the current detector feature at t. The new prequential state helper documents this matured-lagged input order, but must be proven equivalent before production use.
- Require at least 180 prior fully covered contexts (exactly 16 completed 15m rows per 4h context); include only strictly earlier unique 4h feature rows in calibration. Preserve calibration start/end, count, policy and population IDs.
- Keep frozen upper/lower boundary, channel width, efficiency, overlap, snapshot ID and source hashes with each event.

**C. Family lifecycle layer**
- Rejection: run the immutable boundary-test state machine only within snapshots admitted by the causal strict/broad regime screen; preserve physical identity and first qualifying strong rejection. Do not replace expired snapshot context with a newer snapshot.
- Breakout: preserve every unique raw crossing identity and exact frozen context. Do not merge retest execution hypotheses into candidate identity.
- Failed breakout: link only to a valid prospective breakout candidate; evaluate completed 15m closes against its immutable original boundary for the strict half-open 12h window.
- Preserve overlap and repeated-signal group IDs as metadata; neither group may filter or delete candidates.

**D. Evidence layer**
- Emit append-only `candidate_available` / `candidate_disposition` evidence records under a new schema version, not as generic `signal` events.
- Every record must identify `event_origin=PROSPECTIVE_MARKET_OBSERVATION`, source manifest, source event identity, family/rule version, instrument, event/availability time and integrity state.
- Keep historical bootstrap, prospective candidate evidence, paper order intents, modelled fills and venue paper fills distinct.
- No order, position, fill, stop, target or PnL fields belong in this adapter.

## 4. Required integrity gates

1. Pinned instrument metadata and exact instrument ID; no asset-name inference.
2. Exact 1m source timestamp grid and confirmed candle state.
3. Complete 15m and 4h aggregation; no missing-minute repair.
4. No future context: context availability <= event availability.
5. Exact threshold lookup, prior-only calibration and minimum 180 prior observations.
6. Rejection snapshot remains valid at confirmation under half-open semantics.
7. Breakout raw source identity is unique and reconciles exactly once.
8. Failed-breakout source candidate exists, is eligible and has matching immutable boundary/context.
9. 12h right endpoint excluded; gaps before resolution become censored, not expired.
10. Deterministic IDs, idempotent replay, restart-safe state and append-only hash-chain verification.
11. Reconnect, duplicate, late, conflicting and out-of-order observations fail closed and are fully recorded.
12. Bounded memory, disk ceiling, rotation/recovery and single-writer protection proven before persistent operation.

## 5. Required test matrix before any market replay

- Six family/direction mappings, including both failed-breakout directions.
- Every 15m aggregation edge: 14/15 minutes, missing middle minute, duplicate minute, exact close and delayed minute.
- 4h snapshot available exactly at signal, unavailable at signal, and expiry exactly at confirmation endpoint.
- Threshold warm-up at 179 versus 180 prior contexts; P25/P40 boundary equality; calibration end must precede classified snapshot; compare prequential output to the pinned G0-04 table for all available per-asset snapshots.
- Rejection repeated tests with distinct ranks and shared repeated-signal group.
- Multiple breakout crossings in one context remain distinct.
- Failed breakout at 12h minus 1ms accepted; exactly 12h excluded; after 12h excluded.
- Later 4h snapshot does not change the source breakout's original boundary.
- Historical Stage C events are rejected as prospective origin.
- Identical replay produces identical event IDs and substantive payloads.
- Restart/reconnect does not duplicate or omit committed events.
- Missing or corrupt provenance blocks emission.

## 6. Open decisions before implementation

- Confirm the exact runtime source for the historical boundary-test event anatomy required by rejection families. If this cannot be causally reconstructed from public observations, rejection candidate generation must remain unavailable rather than borrowing historical labels.
- Confirm whether the exact G0-04 threshold table can be packaged as a pinned read-only runtime artifact for forward use, or whether a new prequential threshold-state implementation is required and independently proven equivalent.
- Confirm public collector instrument/candle channel semantics and exact confirmed-candle guarantees.
- Define prospective source-manifest versioning and state checkpoint format.
- Complete bounded storage/retention/restart design for any longer prospective observation window.

## 7. Explicit non-goals

This design does not select E0/E1/E2/E3 entry arms, choose fill semantics, choose stop/target geometry, set risk budgets or concurrency caps, emit order intents, model fills, calculate PnL, select a strategy, pass Gate 0/2, or authorize live/demo exchange orders.

**Next authorized engineering task:** first perform the bounded historical rejection population-selection reconciliation using 15m bars derived from the pinned 1m inputs; separate retrospective-versus-causal screen differences from the unpinned original 15m source limitation. In parallel, compare the prequential threshold helper against the pinned G0-04 table. Only then implement the prospective rejection boundary-test state machine. Do not connect this work to continuous capture or paper-order generation yet.
