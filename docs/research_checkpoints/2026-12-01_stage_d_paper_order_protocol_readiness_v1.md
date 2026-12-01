# Stage D Paper-Order Protocol — Readiness Assessment V1

**Date:** 2026-12-01  
**Status:** READINESS REVIEW COMPLETE; CAUSAL MAPPING GAP AUDITED; READ-ONLY GUARD IMPLEMENTED; PAPER-ORDER PROTOCOL NOT FROZEN  
**Implementation branch:** `paper-evidence-v1`  
**Purpose:** Establish which already-audited Phase 3 decisions can be reused and which missing decisions must be frozen before a paper-order engine can safely emit intents or fills.

## 1. Executive decision

Stage C's causal signal adapter is engineering-complete, but it is not a trade-candidate engine and its bootstrap is reconstructed historical evidence. It emits 576,664 generic detector-flag events across five assets, all labelled `HISTORICAL_BOOTSTRAP` and `execution_mode=NONE`.

Do not connect those raw flags directly to paper orders. Doing so would invent candidate eligibility, duplicate-signal handling, order activation, entry/fill assumptions, stop/target selection and sizing.

The existing Phase 3 execution research already contains useful frozen scenario contracts and a reconciled 2,856-candidate cohort. Those artifacts describe historical OHLC scenarios, not a selected executable policy. Stage D starts with a read-only candidate-mapping guard and then a separate protocol-freeze task, not order-generation code.

## 2. Reusable evidence and contracts

1. **Candidate population:** retain the canonical G0-05 eligible cohort and its original candidate IDs, four Phase 3 families, assets, sides, overlap-cluster IDs and repeated-signal groups. Do not regenerate or optimize the historical cohort from path outcomes.
2. **Causal timing:** signal availability is the completed 15m candle close. No order intent may be timestamped or activated before its source signal/candidate is knowable.
3. **Entry scenario definitions:** the existing execution-aware simulation protocol already defines E0 immediate 1m reference, E3 completed 3m/5m confirmation, E1 midpoint limit hypotheses and E2 boundary retest hypotheses. It also defines timeout, source expiry, family-aware invalidation, open-through and same-candle ambiguity states.
4. **Stop/target geometry:** the existing structural geometry audit defines SIGNAL_EXTREME, FAMILY_INVALIDATION_BOUNDARY and OUTER_OF_BOTH stops, plus family-dependent range-midpoint, opposite-boundary and one-range-width targets. These are alternatives, not a selected policy.
5. **Fill uncertainty:** the existing evidence register explicitly distinguishes reference-price proxies, optimistic touch upper bounds, penetration proxies and unfilled lower bounds. OHLC touch is not a verified fill; queue position, partial fills, market impact, exact trigger source and intrabar ordering remain unobserved or unresolved.
6. **Cost convention:** use the already documented fee/funding assumptions if a later paper-accounting contract requires them. Do not repeat fee/funding audits absent material new evidence.
7. **Ledger:** the existing append-only hash-chain supports `signal`, `order_intent`, `order_state` and `paper_fill` events. Order lifecycle events must declare `execution_mode=PAPER`; each paper fill must declare a distinct basis (`MODELLED`, `VENUE_PAPER` or `SYNTHETIC_TEST`). Live/exchange order identifiers are rejected.

## 3. Critical integration boundary

- `causal_signal_adapter_v1.py` is historical-bootstrap-only and emits detector flags, not Phase 3 lifecycle candidates. Its historical events must never be represented as prospective live observations. The separate mapping audit confirms that even the similarly named support/resistance flags are semantically different from the G0-05 range-boundary rejection rules; no direct mapping is approved.
- `trade_candidate_engine.py` is Model A trend-only. It excludes SIDEWAYS/NO_TREND and is not the Phase 3 range candidate contract. Do not use it to create Phase 3 Range paper candidates.
- The prospective market collector is a bounded public-data capture tool. Its measured compact rate remains too high for continuous unattended operation; continuous capture stays disabled.
- The historical 2,856-candidate cohort is not itself a live candidate generator. A separate causal Phase 3 candidate/lifecycle adapter, with explicit source provenance and availability timing, is needed before prospective order intents can be emitted.

## 4. Candidate mapping audit and guard

The read-only comparison is recorded in `2026-12-01_stage_d_causal_candidate_mapping_gap_audit_v1.md`. It confirms no direct mapping from Stage C's 14 generic flags to the four G0-05 candidate families. A small synthetic-tested guard validates the six frozen family/direction combinations, rejects direct Stage C flag mapping, rejects historical-bootstrap origin, and enforces completed-15m availability plus exact first eligible minute. It does not generate candidate rows or orders. The guard CI passed in [run 46623913682](https://github.com/islamomanpk-boop/okxtester/actions/runs/46623913682): compile checks and 54 focused tests passed. The accepted G0-05 source manifest and exact G0-04 threshold artifact are now retrieved and pinned in `2026-12-01_stage_d_source_provenance_feasibility_audit_v1.md`. A prequential `EXPANDING_PRIOR` / `UNIQUE_4H_FEATURE_ROWS` helper has been added; its corrected focused CI run [46626361144](https://github.com/islamomanpk-boop/okxtester/actions/runs/46626361144) passed with **62 tests**. The helper uses the one-4h-bar-lagged calibration width and only admits a context after its following 4h window contains 16 completed 15m bars. A further source review found the historical rejection boundary ledger was generated only after retrospective full-sample P25/P40 context filtering, then causally dispositioned by G0-05. A prospective adapter must instead apply the causal screen across all valid snapshots. The bounded reconciliation using 15m bars derived from the pinned 1m source found 1,120 common physical identities with zero payload mismatches, 161 causal-only additions outside the retrospective broad screen, and 34 historical-only events all explained by warm-up, non-causal regime or expiry. The G0-05 historical causal disposition counts matched exactly. Original external 15m file hashes remain unpinned, but there are no unexplained identity differences in the derived-source comparison.

## 5. Decisions that must be frozen before any order intent

| Decision | Existing evidence | Required Stage D disposition |
|---|---|---|
| Candidate families and eligibility | G0-05 four-family eligible cohort | Map each family to a prospective causal candidate rule; preserve all reject/expire reasons |
| Duplicate/repeated signals | Candidate and repeated-signal IDs preserved | Freeze one-position/one-order policy, cooldown, supersession and cluster exposure rules |
| Entry arms | E0/E3 references and E1/E2 limit hypotheses | Decide which arms are paper-observed; keep each arm separately identified; no best-method selection from pooled counts |
| Order activation/expiry | Availability, 60m timeout, source expiry and family invalidation contracts | Freeze exact event ordering and cancellation precedence |
| Fill semantics | OHLC touch/penetration bounds; no queue evidence | Choose a conservative modelled fill rule or use venue paper fills only if independently supported; never call an OHLC touch an actual fill |
| Stops and targets | Three stop geometries and family-specific target geometries | Freeze one or more named variants without outcome-driven selection; define stop trigger source and gap handling |
| Position sizing and concurrency | Existing backtester baseline is not a paper-order authorization | Freeze notional/risk budget, max concurrent exposure, per-asset and cluster caps, and rounding/contract rules |
| Paper account lifecycle | Ledger supports order intent/state/fill evidence | Define submit/activate/partial/cancel/expire/reject/close states and idempotent event identities |
| Data interruptions | Collector connection and candle events available | Freeze stale-data, reconnect, duplicate, out-of-order, missing-candle and restart behavior |
| Audit/reporting | Append-only ledger and bounded capture | Define daily reconciliation and hard storage/resource stops before any persistent run |

## 6. Required safeguards

- No API keys, private/account endpoints, exchange order submission, deposits or real-money actions.
- No actual OKX demo order submission until a separate explicit authorization and dedicated safety review; this Stage D scope is evidence-ledger paper simulation only.
- No paper fill may be emitted from a raw candle touch without a named fill basis and the matching conservative/optimistic scenario label.
- Keep modelled fills, venue paper fills and synthetic test fills disjoint in every report.
- Preserve candidate identity and overlap/repeated-signal dependence; do not count geometry variants as independent trades.
- Do not calculate or claim profitability, win rate, expectancy or live readiness until the relevant execution and research gates are formally satisfied.
- Continuous collector service remains disabled until storage reduction, retention/rotation, restart recovery, single-writer protection and disk-cap stop/alert behavior are validated.

## 7. Next bounded implementation sequence

1. Historical rejection population-selection reconciliation is complete; use prospective causal cohort labels, not historical full-sample membership.
2. Prequential threshold helper parity is verified for all 10,885 selected G0-04 snapshots with zero mismatches.
3. Build and test the prospective streaming rejection boundary-test state machine: snapshot indexing, first-bar suppression, upper/lower independence, test rank and segment resets, gaps, deterministic IDs, replay and restart. No candidate rows yet.
4. Build synthetic source/lifecycle fixtures for breakout and failed-breakout linkage, all family/direction mappings, exact timing/expiry, restart/idempotency and gap/reconnect fail-closed behavior; no market replay yet.
4. Separately freeze candidate deduplication, entry arms, fill basis, stop/target variants, risk limits and interruption handling.
5. Only after protocol review, consider a paper-intent adapter that writes `order_intent` and `order_state` events. Keep `paper_fill` disabled until fill semantics are separately validated.

**Stopping rule:** if a required execution fact is not supported by the available evidence, label it unresolved and keep it out of the baseline. Do not invent a fill, trigger source, strategy choice or risk budget to make the pipeline appear complete.

## 8. Current disposition

- Stage C causal signal adapter: ENGINEERING-COMPLETE within frozen scope.
- Stage D paper-order protocol: NOT FROZEN.
- Prospective Phase 3 candidate/lifecycle adapter: NOT BUILT.
- Paper order intents/fills: DISABLED.
- Continuous capture: DISABLED.
- Phase 3 Gate 0: CONDITIONAL HOLD; no Phase 3 gate is passed by this readiness review.
