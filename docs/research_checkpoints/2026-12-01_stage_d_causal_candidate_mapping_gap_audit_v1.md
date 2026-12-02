# Stage D — Causal Candidate Mapping Gap Audit V1

**Date:** 2026-12-01  
**Status:** READ-ONLY REVIEW COMPLETE; NO DIRECT SIGNAL-TO-CANDIDATE MAPPING APPROVED  
**Branches reviewed:** `price-action-v1` and `paper-evidence-v1`  
**Purpose:** Determine whether the Stage C generic causal detector flags can safely populate the already accepted Phase 3 G0-05 candidate families.

## 1. Correct baseline

G0-05 is already technically accepted and closed for its canonical source/disposition scope. The accepted canonical ledger contains 4,947 source disposition records, including 2,856 `ELIGIBLE_FOR_FURTHER_VALIDATION`, 1,884 rejected and 207 expired records. Eligible family counts:
- SUPPORT_REJECTION: 558
- RESISTANCE_REJECTION: 596
- BREAKOUT_CONTINUATION: 1,038
- FAILED_BREAKOUT_REVERSAL: 735

These are historical source-candidate identities and availability records. They are not prospective live candidate generation, orders, fills, trades or performance evidence. The 4,947 rows are not independent trades/events; source-family linkage and overlap/repeated-signal metadata remain essential.

## 2. Stage C adapter output

`src/causal_signal_adapter_v1.py` reconstructs 14 generic `price_action_signals.py` flags on complete 15-minute OHLC candles, with causal 4h and 1d structure context. Every bootstrap event is labelled:
- `event_origin=HISTORICAL_BOOTSTRAP`
- `execution_mode=NONE`
- `event_type=signal`

It emits no G0-05 candidate ID, source identity, sideways-regime snapshot, expanding-prior P25/P40 threshold provenance, frozen range boundary, overlap cluster, repeated-signal group, or family lifecycle disposition.

## 3. Family-by-family mapping decision

| G0-05 family | Similar Stage C flag(s) | Mapping decision | Why |
|---|---|---|---|
| SUPPORT_REJECTION | `support_rejection`, `support_zone_touch` | NOT EQUIVALENT | Stage C uses its own pivot-clustered support zone, ATR-derived tolerance, minimum zone count and candle-close rule. G0-05 uses accepted sideways range snapshots, causal threshold eligibility and immutable boundary-test identity/timing. |
| RESISTANCE_REJECTION | `resistance_rejection`, `resistance_zone_touch` | NOT EQUIVALENT | Same mismatch on upper/resistance zone construction and source identity. |
| BREAKOUT_CONTINUATION | No direct G0-05 equivalent. OB creation / engulfing / pivots are not substitutes. | NO MAPPING | G0-05 continuation requires each accepted raw G0-04 range-boundary crossing, its exact snapshot, threshold and raw-crossing identity. |
| FAILED_BREAKOUT_REVERSAL | No direct equivalent. A bearish/bullish candle or OB retest is not a return-inside lifecycle. | NO MAPPING | Must link the exact valid G0-05 source breakout candidate and confirm the first completed 15m close back inside its original frozen boundary within the half-open 12h horizon. |

**Decision:** no Stage C flag may be relabelled or converted to a G0-05 candidate. Even the similarly named support/resistance flags are semantically distinct.

## 4. Required prospective Phase 3 candidate engine inputs

The next engine must be a separate versioned component. It must consume or causally derive, without look-ahead:
1. Confirmed 1-minute OHLC candles with exact source timestamp, instrument and provenance.
2. Complete 15-minute bars (exact 15 component minutes) and close-availability timestamps.
3. Complete 4-hour detector feature snapshots, their availability timestamps and half-open validity intervals.
4. Frozen G0-04 `EXPANDING_PRIOR + UNIQUE_4H_FEATURE_ROWS` threshold values, prior counts and manifest provenance; no in-engine threshold recalculation.
5. Exact boundary/rejection source semantics for the two rejection families.
6. Raw G0-04 crossing identity semantics for continuation.
7. Immutable source-breakout identity, original frozen boundary and 12h half-open lifecycle for failed-breakout reversal.
8. Instrument mapping and source-manifest identities.
9. Explicit missing/gap/duplicate/out-of-order and reconnect handling. No forward-fill, no shifted minute, no inferred confirmation.

The prospective engine must reproduce the frozen family rules, not import historical outcomes or the historical canonical ledger as if it were a live feed.

## 5. Candidate identity and deduplication

Reuse the accepted G0-05 identity, family, side, boundary, threshold, snapshot, overlap and repeated-signal contracts. Preserve:
- support and resistance rejection as separate families;
- upper breakout LONG and lower breakout SHORT;
- failed upper breakout SHORT and failed lower breakout LONG;
- all distinct source crossings/tests, including overlaps;
- exact failed-breakout link to its source breakout;
- strict/broad historical membership only as metadata, not as a future eligibility shortcut.

The historical canonical candidate IDs cannot simply be reused for new prospective events. Prospective event identity must be deterministic from new immutable source identity plus the frozen rule version, with source lineage explicit. Do not join a future event to a historical candidate merely because asset/time/family looks similar.

## 6. Stage C historical bootstrap boundary

The 576,664 Stage C events are a deterministic reconstruction of generic detector flags over the pinned historical 1m snapshot. They are useful as adapter/replay evidence, but not prospective paper observations and not the G0-05 eligible candidate population. Their `HISTORICAL_BOOTSTRAP` origin must remain immutable.

No backdated events may be presented as newly observed paper signals. If historical replay is later used for integration tests, keep its origin and execution mode separate from prospective capture.

## 7. Smallest safe next implementation

Implement a **read-only contract-mapping validator**, not an order engine:
- assert the 14 generic signal types are not automatically mapped to G0-05 candidate families;
- validate that the G0-05 four-family definitions and direction mappings are loaded from the frozen contract;
- check required causal source fields and availability timing before a prospective candidate could be emitted;
- produce explicit `UNMAPPED`, `MISSING_SOURCE`, `LATE_CONTEXT`, `INCOMPLETE_BAR`, `SOURCE_IDENTITY_MISMATCH` dispositions for integration fixtures only (version these reason codes separately; do not append them to the frozen G0-05 historical schema);
- use synthetic fixtures and no market capture, no historical outcome labels, no candidate rows, no order intents and no fills.

After this validator passes, prepare a separate prospective Phase 3 lifecycle engine design. Do not implement order-intent generation until candidate mapping, entry arm, fill basis, stop/target variant, risk/concurrency caps and interruption rules are frozen and reviewed.

## 8. Non-authorization

This audit does not reopen or modify G0-05. It does not pass Gate 0 or Gate 2, select a strategy, authorize execution simulation, create orders/fills, or establish profitability/live readiness. Continuous market capture remains disabled.
