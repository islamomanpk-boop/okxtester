# Unified Five-Phase Prospective Observation — Architecture and Gap Map V1

**Date:** 2026-12-01  
**Branch:** `paper-trading-v1`  
**Status:** DESIGN / REPOSITORY AUDIT ONLY — NO RUNTIME AUTHORIZATION  
**Observation ceiling:** Maximum seven calendar days, as separately agreed and recorded.

## 1. Decision and purpose

Build one prospective observation system that processes the same verified 1-minute candle stream for BTC, ETH, SOL, DOGE and AVAX USDT swaps. It must maintain five independently identifiable phase observations over the same UTC observation window:

1. Phase 1 — Uptrend / bullish 4H structure.
2. Phase 2 — Downtrend / bearish 4H structure.
3. Phase 3 — Sideways / range, represented by its four existing candidate families.
4. Phase 4 — Choppy / high volatility.
5. Phase 5 — Transition / directional expansion.

The phase labels are not mutually exclusive. A timestamp may carry more than one phase state, and Phase 3 candidate events may occur while another regime label is active. Preserve overlaps; do not force a single winning phase or silently use one phase as a filter for another.

This is an observation architecture, not a claim that five validated executable strategies exist. It must not create orders, fills, PnL, or profitability conclusions.

## 2. Existing implementation inventory

| Phase | Existing research implementation | Current capability | Prospective integration status |
|---|---|---|---|
| 1 — Uptrend | `research/phase1_uptrend_causal_structure_v1.py`; independent detector audit | Frozen five-asset batch detector; strict confirmed 4H pivots and 1D context | No streaming/checkpoint adapter is present in `src/`; integrate causally without changing the frozen definition |
| 2 — Downtrend | `research/phase2_downtrend_causal_structure_v1.py`; independent detector and roll-up audits | Frozen five-asset batch detector; same strict confirmed-pivot method with lower-high/lower-low label | No streaming/checkpoint adapter is present in `src/`; integrate causally without changing the frozen definition |
| 3 — Sideways / Range | `src/phase3_prospective_candidate_engine_v1.py`, `src/phase3_candle_aggregator_v1.py`, `src/phase3_family_observation_adapter_v1.py` | Prospective four-family candidate lifecycle, source provenance, deterministic IDs, checkpoint/restore and replay controls; Stage 2 synthetic acceptance passed | Existing prospective route; must be integrated with the common feed and shared reporting without enabling order lifecycle |
| 4 — Choppy / High Vol | `research/phase4_choppy_high_vol_causal_structure_v1.py`; independent raw-candle audit | Frozen batch detector: neutral confirmed-pivot structure + ER(24) <= 0.25 + RV(24) >= prior-540 RV Q75 | No streaming/checkpoint adapter is present in `src/`; requires prior-only rolling state and long warm-up |
| 5 — Transition / Expansion | `research/phase5_transition_expansion_causal_structure_v1.py`; independent raw-candle audit | Frozen batch detector: ER(24) >= 0.50 + RV(24) >= prior-540 RV Q75; direction from 24-bar displacement | No streaming/checkpoint adapter is present in `src/`; requires prior-only rolling state and long warm-up |

The Phase 1, 2, 4 and 5 research scripts are historical batch studies. Their independently audited outputs are valuable frozen references, but they are not themselves a live incremental observation service. Do not import their full batch runners into a long-running process or rerun their forward-path calculations during prospective observation.

## 3. Frozen detector rules to preserve

### 3.1 Shared candle and structure rules

- Consume only verified, confirmed 1-minute candles from the existing public OKX candle collector.
- Build epoch-aligned 4H bars only from exactly 240 complete 1M rows and 1D bars only from exactly 1,440 complete 1M rows.
- No forward-fill, gap repair, fabricated bars, or partial-bar promotion.
- Use strict two-left/two-right five-candle swing pivots. A pivot becomes usable only after the second following complete bar closes. Retain pivot time and confirmation/availability time separately.
- At each completed 4H close, compare the two latest confirmed highs and lows:
  - bullish: both latest high and latest low are strictly higher;
  - bearish: both latest high and latest low are strictly lower;
  - neutral: enough pivots exist, but neither directional pair is jointly true;
  - insufficient: fewer than two confirmed highs or lows.
- Phase 1 and Phase 2 use their respective bullish/bearish structure states as primary labels. Phase 4 and Phase 5 retain the four-state structure only as context where specified.
- Daily structure is context metadata only; it must not become an unregistered filter.

### 3.2 Phase 4 and Phase 5 rolling measures

- ER uses 25 completed 4H closes / 24 close-to-close changes.
- RV is population standard deviation (ddof=0) of the latest 24 completed 4H log returns.
- The RV threshold is the linearly interpolated 75th percentile of the previous 540 completed RV observations, excluding the current RV observation.
- Phase 4 requires neutral structure, ER <= 0.25 and RV >= the prior-540 Q75.
- Phase 5 requires ER >= 0.50 and RV >= the prior-540 Q75; direction comes from the 24-bar close displacement.
- Do not shorten the 540-observation history or backfill it. Mark insufficient history explicitly.

### 3.3 Phase 3 route

Retain the four accepted families and their existing causal provenance:
- SUPPORT_REJECTION
- RESISTANCE_REJECTION
- BREAKOUT_CONTINUATION
- FAILED_BREAKOUT_REVERSAL

Preserve the existing Phase 3 expanding-prior threshold policy and its verified historical seed. Do not replace its accepted detector with a newly invented range classifier. Do not treat candidate availability as an entry fill.

## 4. Critical integration gaps

### G1 — Shared canonical stream and candle aggregation

The existing collector emits confirmed 1M candle evidence. The Phase 3 aggregator currently constructs 15M and 4H bars through its own exact 1M-to-15M-to-4H path and has checkpoint support. The Phase 1/2/4/5 batch research uses direct complete 1M-to-4H and 1M-to-1D aggregation. There is no single accepted prospective 1D/4H aggregation contract shared by all five routes.

**Required:** define one common per-asset candle aggregation service, retaining exact source-minute identities/hashes and complete-bucket rules. It must prove parity with both the frozen direct aggregation and the Phase 3 1M→15M→4H route before replacing or bypassing either. Add 1D aggregation and checkpoint/recovery semantics. Until parity is demonstrated, do not alter the accepted Phase 3 aggregator.

### G2 — Historical warm-start and source continuity

Phase 4 and Phase 5 need 540 prior completed RV observations, in addition to the 24-return calculation. This represents roughly 90 days of completed 4H RV history, with additional preceding 4H closes needed to construct the first RV values. Their frozen historical research input ended on 2026-11-19; that archive alone does not establish an uninterrupted, current warm-start through a later prospective start date.

Phase 1/2 also need sufficient confirmed 4H pivots and daily context. Phase 3 needs its accepted expanding-prior threshold seed (minimum 180 prior contexts in the existing threshold state) and exact accepted historical feature/source manifests.

**Required:** create a separately verified, per-asset warm-start package with source provenance, exact hashes, timestamp continuity/gap manifest, aggregation parity and detector-state snapshots. Bridge any historical-to-prospective time gap with verified source candles; never silently assume continuity. Warm-up is preparation, not part of the seven-day observation clock. If valid warm-start evidence is unavailable, the affected detector must remain INSUFFICIENT_HISTORY rather than relaxing its rule.

### G3 — Incremental state for Phases 1, 2, 4 and 5

The current `src/` inventory contains no dedicated prospective adapters for these four batch detectors. Phase 4 imports structure logic from the Phase 2 research module, and Phase 5 imports both Phase 2 and Phase 4 research modules. Those dependencies are acceptable for reproducible batch analysis but are not yet an isolated streaming API.

**Required:** extract or implement small incremental state machines with explicit versioned inputs/outputs, causality timestamps, deterministic IDs, checkpoint/restore, replay idempotency and fail-closed validation. Preserve the frozen formulas and prove each incremental output against the frozen batch detector on historical replay before any runtime.

### G4 — Unified event envelope and reporting

There is no accepted five-phase common event/report schema.

**Required:** every phase observation should carry at minimum:
- schema version, phase ID, detector/family ID and detector version;
- asset/instrument and UTC source interval;
- source ledger event IDs/hashes and aggregation manifest;
- event/label time and exact availability time;
- current state, transition/disposition, and explicit insufficient/gap/censored status;
- deterministic observation ID and checkpoint/replay provenance.

Produce separate Phase 1–5 reports plus a combined portfolio-wide view. Keep phase/family, asset and time dimensions visible. Report overlapping states/events and missing coverage; do not deduplicate distinct phase observations into one label.

### G5 — Checkpoint, restart and resource controls

The accepted Phase 3 engine has checkpoint/restore and replay tests; the collector has bounded capture and an append-only hash-chained ledger. That does not prove the combined five-phase process can resume safely or run for hours/days.

**Required:** checkpoint all per-asset aggregators and detector states atomically or with a recoverable manifest; verify ledger hash chains on resume; make replay idempotent; detect stale/out-of-order/conflicting data; enforce one-writer locking, disk/free-space ceilings, CPU/RAM bounds, health heartbeats, stop controls and alerting. Reconnect/recovery behaviour must be explicitly tested rather than enabled by assumption.

### G6 — Stage and execution boundaries

The evidence ledger currently rejects `order_intent`, `order_state` and `paper_fill` writes. The order-emission gate remains hard-off. Phase 3 Stage 3B risk/policy and protocol semantics remain incomplete.

**Required:** keep the unified observation implementation candle-and-candidate-evidence only. No order intents, modeled fills, PnL, performance ranking or sizing integration. Any later Stage 4 pilot and Stage 5 paper-observation runtime requires its own acceptance review and separate approval.

## 5. Proposed architecture

1. **Collector:** existing public confirmed 1M candle source; no private/account/order channels.
2. **Evidence ledger:** existing append-only hash-chained market-candle evidence.
3. **Canonical per-asset aggregation:** exact 1M→15M, 1M→4H and 1M→1D outputs, with completeness and source provenance.
4. **Five independent observation routes:**
   - Phase 1 bullish structure state;
   - Phase 2 bearish structure state;
   - Phase 3 four-family candidate lifecycle;
   - Phase 4 choppy/high-vol state;
   - Phase 5 upward/downward expansion state.
5. **Unified observation ledger:** append-only, deterministic, versioned observation events; no order/fill event types.
6. **Reporting:** phase-specific health/sample reports and a combined cross-phase/portfolio exposure *diagnostic* view. The agreed provisional paper limits remain research-only and are not enforced as position sizing until Stage 3B policy is complete.
7. **Supervisor:** health, disk, CPU/RAM, data freshness, integrity, checkpoint age, stop conditions and notifications.

Each route consumes the same canonical candle sequence and records its own state. A failure in one route must not silently corrupt or relabel another; the supervisor should mark the affected route unhealthy and stop or quarantine according to a pre-registered policy.

## 6. Duration and observation rules

The user-agreed sequence remains:
- 30–60 minute initial technical pilot;
- 6–12 hour extended stability test;
- one unified prospective observation of no more than seven calendar days.

All five phase routes must share the same observation window. The pilot and stability test are prerequisites, not separate phase-by-phase trials. The seven-day clock begins only after the required warm-start, integration and runtime gates are accepted. Do not extend beyond seven days automatically.

Before any run, freeze UTC start/end boundaries, sample-sufficiency criteria, health thresholds, resource ceilings, recovery rules and stop conditions. Stop early on integrity or safety failure. Elapsed time alone does not establish adequate sample size or strategy validity.

## 7. Implementation order — bounded and testable

1. Freeze this gap map and keep all current hard-off controls unchanged.
2. Specify canonical aggregation and warm-start manifest contracts.
3. Build a read-only historical parity harness: replay the frozen source window through the proposed common aggregator and compare exact 4H/1D bars and phase labels to the independently audited batch outputs; compare Phase 3 4H outputs to its accepted aggregator.
4. Implement incremental Phase 1/2/4/5 detector adapters with checkpoint/restore and deterministic replay tests.
5. Integrate the existing Phase 3 engine without changing its accepted detector semantics or enabling order state.
6. Add common observation envelope, phase reports and combined overlap/health diagnostics.
7. Run CI, independent code review and resource-bound tests. Only then prepare a separate Stage 4 pilot approval request.

No runtime or live capture is authorized by this design note. No live trading, private API, exchange credentials, order submission, deposits, withdrawals or capital deployment are in scope.

## 8. Acceptance criteria before any Stage 4 pilot request

- [ ] Common 1M/15M/4H/1D aggregation is exact, gap-preserving and parity-tested.
- [ ] Warm-start manifests prove source identity and uninterrupted required history for every asset/detector.
- [ ] Phase 1/2/4/5 streaming labels match their frozen batch outputs on historical replay, including transition/availability timestamps.
- [ ] Phase 3 prospective outputs remain equivalent to accepted Stage 2 tests and frozen reference contracts.
- [ ] All five routes run from one shared candle stream and retain overlapping phase labels.
- [ ] Checkpoint/restore, crash/replay, duplicate, gap, stale, out-of-order and conflicting-source tests pass.
- [ ] Combined resource limits, stop controls, alerting and disk reserve are tested.
- [ ] No order/fill/PnL path is reachable; existing hard-off ledger and emission controls remain unchanged.
- [ ] Independent review and separate runtime approval are recorded.

**Current disposition:** architecture gaps identified; implementation not started by this document; runtime remains NOT AUTHORIZED.

## 9. Progress update — shared candle foundation

On 2026-12-01, a first isolated common aggregation component was added:
- `src/unified_candle_aggregator_v1.py` directly aggregates verified confirmed 1M ledger records into complete epoch-aligned 15M, 4H and 1D bars.
- Each bar carries explicit open and availability timestamps, ordered source event IDs/hashes, deterministic source-manifest hash and complete-bucket flag.
- Missing minutes discard partial buckets and resume only at natural timeframe boundaries; duplicate/out-of-order input fails closed.
- Checkpoint/restore covers partial timeframe buckets and includes a deterministic integrity hash.
- Synthetic tests compare 15M/4H OHLCV against the existing Phase 3 aggregator, with explicit normalization of Phase 3's 4H end timestamp.
- CI run [46701561812](https://github.com/islamomanpk-boop/okxtester/actions/runs/46701561812) passed on commit `ce4378598feff194febf877e05c313c631b44e13`: 6 tests passed.

This is **partial G1 progress only**. It does not yet establish historical source replay parity, 1D warm-start parity, integration into any phase detector, or runtime acceptance. The accepted Phase 3 aggregator has not been replaced or modified.

### Updated gap disposition

| Gap | Status |
|---|---|
| G1 — shared canonical stream and aggregation | Initial isolated implementation and synthetic Phase 3 15M/4H parity tests PASS; historical replay, 1D warm-start, cross-asset and integration parity remain OPEN |
| G2 — historical warm-start/source continuity | PARTIAL: frozen CSVs and 2026-11-25→2026-12-01 public bridge verified; 571 consecutive 4H bars after known SOL gap are available in principle; normalized historical adapter, 4H/1D replay parity and detector-state warm-start snapshots remain OPEN |
| G3 — incremental Phase 1/2/4/5 state machines | OPEN |
| G4 — unified event envelope and reporting | OPEN |
| G5 — checkpoint/restart and resource controls for the combined service | PARTIAL; aggregation checkpoint tests pass, whole-service recovery/resource limits remain OPEN |
| G6 — execution boundaries | HARD-OFF controls remain unchanged; Stage 3B and runtime authorization remain incomplete |

**Next bounded work:** build historical replay/parity tooling only after the actual source bytes are located. In parallel, design and test the four incremental detector adapters using synthetic fixtures and frozen batch functions; do not connect them to a live collector yet.

**Current disposition:** shared aggregation foundation has a first CI-tested implementation; the five-phase prospective system remains incomplete and runtime remains NOT AUTHORIZED.
### Warm-start source audit follow-up

Private read-only VPS audit [46702119660](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46702119660) verified all five frozen canonical SHA-256 hashes and found zero OHLC or canonical `vol`→VPS `volCcy` mismatches across the historical overlap. The VPS confirmed CSVs end between 2026-11-25 09:41 UTC (BTC, the earliest asset tail) and 11:40 UTC (AVAX). The known SOL 2026-08-28 08:30 UTC row remains absent from the confirmed-only CSV and is confirmed `confirm=0` in SQLite; SOL has one internal confirmed-sequence gap.

Therefore G2 remains OPEN: the existing CSV set does not bridge to 2026-12-01, and the SQLite latest-confirmed coverage check is still pending. No final warm-start state should be built from the stale CSV snapshot alone.
### Public history bridge verified

Private read-only/public-history workflow [46703778123](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46703778123) produced a private artifact with 45,247 confirmed 1M bridge candles across BTC/ETH/SOL/DOGE/AVAX, continuous from each VPS CSV endpoint through a common 2026-12-01 17:29 UTC. API/VPS overlap had zero OHLC and `volCcy` mismatches; one unconfirmed current candle per asset was excluded. No VPS file was changed.

The known SOL gap at 2026-08-28 08:30 UTC invalidates the 08:00 4H bar. Starting at the next 4H boundary (12:00 UTC), 571 complete 4H bars are available through the last complete bar on 2026-12-01, exceeding the 565-bar Phase 4/5 warm-up minimum by six bars. This is raw-history sufficiency only; historical aggregation parity and detector state warm-start are not yet accepted.

## 10. Real warm-start and incremental detector parity — accepted 2026-12-01

This section supersedes the earlier open G2/G3 status statements above only for the verified work described here; the original design and historical decision trail are retained.

Private VPS workflow [46724697742](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46724697742) completed successfully. Its derived report and five state snapshots were downloaded and inspected. The acceptance record is `docs/research_checkpoints/2026-12-01_real_five_asset_detector_warmstart_replay_acceptance_v1.md`.

- The common historical source replay and complete 4H/1D aggregation were consumed by the detector harness with pinned source and public-history bridge hashes.
- BTC, ETH, SOL, DOGE and AVAX all passed independent segmented frozen-batch detector parity with zero mismatches.
- Total: 12,229 complete 4H observations and 2,034 complete daily bars.
- SOL's known unconfirmed 2026-08-28 08:30 UTC minute remains excluded; one gap reset is applied and the batch oracle restarts at the corresponding missing intervals.
- Five integrity-hashed state snapshots were generated. Raw market data was not uploaded; source data was not modified.

### Updated gap disposition

| Gap | Updated status | Remaining work |
|---|---|---|
| G1 — shared canonical stream and aggregation | **HISTORICAL PARITY ACCEPTED** for pinned confirmed-only 1M→15M/4H/1D replay | Prospective collector-to-aggregator integration and cross-route single-stream orchestration still require tests |
| G2 — historical warm-start/source continuity | **ACCEPTED** for five pinned assets through common 2026-12-01 17:29 UTC endpoint | Preserve source pins and confirmed-only gap semantics in prospective handoff; no claim of legacy SOL post-gap equivalence |
| G3 — incremental Phase 1/2/4/5 state machines | **REAL HISTORICAL PARITY ACCEPTED**; 12,229 4H observations, zero mismatches | Integrate Phase 3 as a separate route; no detector threshold or definition changes |
| G4 — unified event envelope and reporting | **OPEN** | Common five-route observation envelope, phase/family identity, overlap-preserving reports and combined health/coverage diagnostics |
| G5 — checkpoint, restart and resource controls | **PARTIAL** | Atomic/recoverable multi-route checkpoint, ledger-bound replay, crash/restart tests and combined VPS resource/stop/alert validation |
| G6 — Stage and execution boundaries | **HARD-OFF / INCOMPLETE** | Stage 3 policy/protocol gates remain incomplete; preserve order/fill/PnL hard-off and separate runtime approvals |

**Next bounded engineering step:** audit and integrate the accepted Phase 3 four-family prospective engine with the common completed 1M/15M/4H/1D stream while leaving its detector semantics unchanged. Then define one versioned five-phase observation envelope. Do not start a collector or paper observation as part of this integration.


## 11. Phase 3 shared-stream handoff accepted — 2026-12-02

The Phase 3 candidate engine is now integrated offline with the unified per-asset
canonical stream through `src/phase3_unified_shared_stream_adapter_v1.py` and
the five-asset wrapper `src/phase3_unified_shared_stream_portfolio_adapter_v1.py`.
Acceptance evidence and scope limits are recorded in
`docs/research_checkpoints/2026-12-02_phase3_shared_stream_adapter_contract_v1.md`.

- CI [46796647494](https://github.com/islamomanpk-boop/okxtester/actions/runs/46796647494):
  SUCCESS, 34 tests.
- Five-asset 15m/4h aggregation and provenance translation, Phase 3 four-family
  event parity across BTC/ETH/SOL/DOGE/AVAX, source-manifest identity, and
  synthetic checkpoint/restart are accepted.
- The Phase 3 detector definitions and event semantics were not changed.
- No collector/runtime, paper observation, order intent, fill or PnL.

### Updated gap disposition — after unified envelope v1

| Gap | Updated status | Remaining work |
|---|---|---|
| G1 — shared canonical stream and aggregation | Historical parity and Phase 3 prospective adapter/five-asset synthetic event parity accepted | Route Phase 1/2/4/5 and Phase 3 through one observation supervisor; verify combined stream ordering and dispatch |
| G2 — historical warm-start/source continuity | Accepted for five pinned assets through common endpoint | Preserve pins and confirmed-only gap semantics in later prospective handoff |
| G3 — incremental Phase 1/2/4/5 state machines | Real historical parity accepted | Combined prospective orchestration and supervisor dispatch remain |
| G4 — unified event envelope and reporting | **PARTIAL — v1 envelope schema and offline wrappers accepted** | End-to-end routing, durable event persistence, cross-route deduplication, combined reports and health/coverage diagnostics |
| G5 — checkpoint, restart and resource controls | PARTIAL | Atomic all-route checkpoint, ledger-bound replay, crash/recovery, stale/duplicate/out-of-order cross-route tests, VPS resource ceilings and stop/alert tests |
| G6 — Stage and execution boundaries | HARD-OFF / INCOMPLETE | Keep order/fill/PnL paths unreachable; all paper/runtime prerequisites and approvals remain |

Envelope evidence: `docs/research_checkpoints/2026-12-02_unified_five_phase_observation_envelope_v1.md`.
CI [46797775532](https://github.com/islamomanpk-boop/okxtester/actions/runs/46797775532): SUCCESS, 41 tests.

**Next bounded step:** design and test an atomic five-asset, multi-route checkpoint coordinator bound to the canonical ledger cursor and source-manifest identity. Include crash-before-commit, crash-after-commit, restore, replay deduplication, and partial candle state. Do not start a WebSocket collector or paper runtime.


## 12. Atomic checkpoint bundle and recovery protocol — 2026-12-02

The offline five-phase checkpoint bundle and atomic file-commit protocol are
accepted at synthetic test scope. Evidence:
`docs/research_checkpoints/2026-12-02_unified_five_phase_atomic_checkpoint_v1.md`.

- CI [46798523188](https://github.com/islamomanpk-boop/okxtester/actions/runs/46798523188): SUCCESS, 51 tests.
- The bundle captures all five Phase 3 adapters, all five Phase 1/2/4/5
  contexts, source-manifest identity, declared global ledger cursor, generation
  and parent hash.
- Phase 3 route checkpoints retain last accepted ledger sequence/event ID/hash.
  Sequence checks happen before the shared aggregator advances.
- Atomic temp-write/fsync/replace/directory-fsync and before/after-replace
  recovery failpoints pass. Stale cursors, conflicting same-sequence heads,
  future context timestamps, tampering and wrong parents are rejected.

### Latest gap disposition

| Gap | Updated status | Remaining work |
|---|---|---|
| G1 — shared canonical stream and aggregation | Historical parity and Phase 3 offline shared-stream parity accepted | One prospective supervisor must dispatch one canonical stream to Phase 3 and Phase 1/2/4/5; verify cross-route ordering and no duplicate aggregation |
| G2 — historical warm-start/source continuity | ACCEPTED for five pinned assets through common 2026-12-01 17:29 UTC endpoint | Preserve pins and confirmed-only gap semantics |
| G3 — incremental Phase 1/2/4/5 state machines | REAL HISTORICAL PARITY ACCEPTED | Prospective supervisor integration remains; detector definitions stay frozen |
| G4 — unified event envelope and reporting | PARTIAL — versioned schema and offline wrappers accepted | End-to-end routing, durable persistence, cross-route deduplication, combined reports and health/coverage diagnostics |
| G5 — checkpoint, restart and resource controls | PARTIAL — offline bundle and atomic replace protocol tested | Independently verify/replay the full ledger, concurrent-writer coordination, integrated supervisor recovery, VPS power-loss/resource/stop/alert validation |
| G6 — Stage and execution boundaries | HARD-OFF / INCOMPLETE | Keep order/fill/PnL paths unreachable; paper/runtime gates and separate approval remain mandatory |

The checkpoint's supplied global cursor is validated against the bundled
per-asset cursors and timestamps; the coordinator does not independently read
or replay the full evidence ledger. Atomic tests simulate crashes at replace
boundaries and do not establish VPS power-loss durability.

**Next bounded step:** implement the offline five-phase supervisor/dispatcher
over the existing accepted aggregators and state routes, ensuring the 1m
record is consumed exactly once and completed 4H/1D bars are delivered to the
Phase 1/2/4/5 context while Phase 3 receives its required 15m/4H inputs.
Connect the dispatcher to the new envelope and checkpoint bundle only after
route ordering, restart and ledger replay parity tests pass. No WebSocket
collector or paper runtime.


## 13. Five-phase offline supervisor integration — 2026-12-02

Offline five-phase dispatcher and synthetic restart parity accepted.
Evidence: `docs/research_checkpoints/2026-12-02_unified_five_phase_observation_supervisor_v1.md`.

- CI [46798908594](https://github.com/islamomanpk-boop/okxtester/actions/runs/46798908594): SUCCESS, 54 tests.
- Each confirmed 1M market-candle record is aggregated once by the asset's
  canonical Phase 3 shared-stream adapter.
- Completed 4H/1D bars feed the Phase 1/2/4/5 incremental context; Phase 3
  retains its own candidate lifecycle events.
- The versioned unified envelope returns deterministic phase-state and
  candidate-lifecycle events.
- Five assets, 1,200 synthetic minutes, mid-bucket checkpoint/restore and
  final output/state parity pass; downstream mapping failure rolls back both
  affected routes.

### Latest gap disposition

| Gap | Updated status | Remaining work |
|---|---|---|
| G1 — shared canonical stream and aggregation | **OFFLINE FIVE-PHASE SUPERVISOR ACCEPTED** | Full ledger replay, live collector/reconnect, real source-route handoff and VPS stability remain |
| G2 — historical warm-start/source continuity | ACCEPTED for five pinned assets through common 2026-12-01 17:29 UTC endpoint | Preserve pins and confirmed-only gap semantics |
| G3 — incremental Phase 1/2/4/5 state machines | REAL HISTORICAL PARITY ACCEPTED | Frozen definitions; no tuning before gates |
| G4 — unified event envelope and reporting | PARTIAL — schema, offline wrappers and supervisor output accepted | Durable envelope persistence, full-ledger reconciliation, cross-route exactly-once deduplication, combined reports and health/coverage diagnostics |
| G5 — checkpoint, restart and resource controls | PARTIAL — five-route state bundle, atomic file commit, supervisor rollback/restart tests accepted | Hash-chain-verified ledger replay, concurrent-writer coordination, real VPS power-loss/resource/stop/alert validation |
| G6 — Stage and execution boundaries | HARD-OFF / INCOMPLETE | Keep order/fill/PnL paths unreachable; paper/runtime gates and separate approval remain mandatory |

**Next bounded step:** implement a read-only hash-chain-verified ledger replay
coordinator. It must verify the ledger tail against the checkpoint cursor,
replay only subsequent confirmed market-candle rows, preserve original
sequence/event IDs/hashes, reject stale/duplicate/conflicting rows, and
reconcile deterministic emitted observation IDs on restart. Do not start a
WebSocket collector or paper runtime.
