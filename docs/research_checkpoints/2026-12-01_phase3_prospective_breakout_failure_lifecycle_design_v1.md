# Phase 3 Prospective Breakout and Failed-Breakout Lifecycle Design V1

**Date:** 2026-12-01  
**Branch:** `paper-evidence-v1`  
**Status:** DESIGN FROZEN FOR SYNTHETIC IMPLEMENTATION; NO CANDIDATE GENERATION AUTHORIZED  
**Scope:** Reconstruct the accepted G0-04/G0-05 breakout continuation and failed-breakout timing contracts as a prospective, checkpointable observation state machine.

## 1. Canonical source contracts

Inspected canonical sources:

- `research/phase3_g0_04_causal_breakout_reconstruction_v1.py`, blob `bd09db658dcb4522419a98006cddbaf7d08b8c01`.
- `research/phase3_g0_05_candidate_contract_v1.py`, blob `0be9513e73413270f0a84fbd5c88de86fc7a632c`.
- `research/phase3_g0_05_source_manifest_audit_v1.py`, source manifest audit and lifecycle helpers on `price-action-v1`.

No alternate breakout detector, Stage C generic flag, EMA, or retrospective signal is an acceptable substitute.

## 2. Breakout continuation raw crossing identity

The canonical G0-04 raw crossing key is exactly:

`(asset, direction, signal_time_ms, context_snapshot_ms)`

where `signal_time_ms` is the open timestamp of the completed 15m candle and `context_snapshot_ms` is the exact historical breakout-context snapshot assigned to that candle.

A crossing is emitted only when the immediately previous 15m row has the same context snapshot:

- Upper crossing: previous close `<= frozen upper`, current completed 15m close `> frozen upper`.
- Lower crossing: previous close `>= frozen lower`, current completed 15m close `< frozen lower`.

The first 15m bar after a context change cannot create a crossing because there is no prior close under the same snapshot. No forward context assignment, interpolation, gap repair, or nearby snapshot substitution is allowed.

The prospective observation event must preserve the exact asset, direction, 15m bar open/close/availability, context snapshot, frozen upper/lower, channel width, efficiency, overlap, selected causal threshold metadata and source manifest references. The signal is available only at the completed 15m close: `bar_open + 900000ms`. First eligible 1m execution time is a separate later contract and is not generated here.

### Breakout context and threshold lineage

G0-04 breakout reconstruction uses the one-4h-bar-lagged `historical_breakout_context`, not the current sideways detector context. Its channel, efficiency and overlap series must remain aligned to the exact snapshot. Threshold calibration uses the selected `EXPANDING_PRIOR` / `UNIQUE_4H_FEATURE_ROWS` policy, with strictly earlier fully matured contexts and the 180-context warm-up. The prequential helper has already matched all 10,885 selected historical threshold rows.

## 3. Failed-breakout reversal lifecycle

A failed-breakout reversal is not an independent raw signal. It must be linked to one exact eligible source breakout and must retain that breakout's original frozen boundary and direction.

- Source breakout direction `UPPER`: return-inside condition is completed 15m close `<= original upper boundary`; resulting side is SHORT.
- Source breakout direction `LOWER`: return-inside condition is completed 15m close `>= original lower boundary`; resulting side is LONG.
- Only the first qualifying completed 15m return-inside close is eligible.
- The 12-hour observation horizon is half-open: a confirmation must be strictly after source signal availability and strictly before `source_signal_available + 43,200,000ms`.
- A return observation exactly at the 12-hour endpoint is excluded from confirmation; observations after the endpoint are outside the descriptive horizon.
- Confirmation is available at the completed 15m close, not at the first intrabar touch or provisional ticker update.
- If a return-inside observation exists but its 15m candle cannot be completed from exactly 15 consecutive 1m opens, disposition is CENSORED, not CONFIRMED.
- If the full 12-hour window is observed with no qualifying return, disposition is NOT_CONFIRMED. If source coverage ends early or has gaps that prevent a complete observation window, disposition is CENSORED.
- Preserve ambiguity metadata when the confirmation candle opens outside and closes inside, or wicks outside and closes inside. Do not discard or reinterpret these cases.
- Failed-breakout repeated-signal group metadata inherits the exact source breakout group.

The original frozen boundary must never be recomputed from a later context. The source breakout candidate ID and source event identity must both reconcile exactly; one failed breakout cannot link to multiple source breakouts, and an orphan failure is rejected.

## 4. Required synthetic tests

### Breakout continuation

1. Upper crossing at exact equality on the prior close and strict close above the upper boundary.
2. Lower crossing at exact equality on the prior close and strict close below the lower boundary.
3. No event on the first bar after a snapshot change.
4. No event when previous and current bars have different context snapshot IDs.
5. No event on provisional/incomplete 15m data; exact 15 consecutive minute opens required.
6. Gap, duplicate and out-of-order 15m observations reset or fail closed without carrying a prior close across the gap.
7. Checkpoint/restart preserves prior close and emits no duplicate crossing.
8. Frozen context and source hash mismatch fail closed.

### Failed-breakout reversal

1. Exact source breakout link required; missing/ambiguous source is rejected.
2. Upper and lower directions use the original source boundary and correct side mapping.
3. First completed return-inside close wins; later returns do not create another event.
4. `signal_ms + 12h - 1ms` accepted when it is a valid completed 15m close.
5. Exact `signal_ms + 12h` excluded; after endpoint rejected.
6. Confirmation must follow source breakout availability.
7. Incomplete 15m component minutes or gaps censor; never infer a close from a partial candle.
8. Full observed horizon with no return becomes NOT_CONFIRMED; incomplete horizon becomes CENSORED.
9. Outside-open and outside-wick confirmation ambiguity flags preserved.
10. Original boundary, source candidate ID, source event ID and repeated-signal group survive checkpoint/restart unchanged.
11. Restart at the bar before confirmation and at the 12h endpoint produces identical final disposition and no duplicate event.

## 5. Integration and safety boundaries

The first implementation is an isolated source-observation state machine plus synthetic tests. It may emit raw observation events for testing, but it must not call the G0-05 candidate serializer, create candidate ledger rows, produce first-eligible execution bars, or simulate orders/fills.

After synthetic tests pass, compare the prospective raw breakout keys and failure lifecycle outputs against the accepted historical Module B source and horizon ledger using the pinned 1m-derived 15m bars. Explain every difference. Do not infer candidate or trade independence from counts.

The rejection boundary state component is already synthetic/reference-tested; this design does not change that component. The draft PR remains draft. No Phase 3 gate status changes.
