# Phase 3 Prospective Candidate Engine — Stage 2 Checkpoint

**Date:** 2026-12-01  
**Branch:** `paper-trading-v1`  
**Verified head:** `e12c050c9f1f93d8cbcd8361034f9be71f747e4c`  
**Status:** STAGE 2 TECHNICAL ACCEPTANCE PASS — synthetic engine tests and frozen G0-04/G0-05 historical-reference reconciliation passed. No live capture, paper orders or fills have been performed.

## 1. Implemented on the isolated branch

- Append-only, hash-chained paper evidence ledger.
- Bounded public OKX `candle1m` collector for BTC/ETH/SOL/DOGE/AVAX USDT swaps; confirmed candles only.
- Exact 1m-to-15m-to-4h aggregation with no forward-fill, gap repair or invented bars.
- Five-asset expanding-prior threshold seed and incremental 4h range-context builder.
- Reused rejection-boundary state machine and breakout/failed-breakout observers.
- Four-family candidate mapping: SUPPORT_REJECTION, RESISTANCE_REJECTION, BREAKOUT_CONTINUATION and FAILED_BREAKOUT_REVERSAL.
- Exact source-minute event IDs, event hashes and independently recomputed 15m source manifests.
- First-eligible-minute resolution, explicit gap/source-end censoring, failed-breakout source linkage and deterministic event IDs.
- Five-asset prospective candidate portfolio, checkpoint/restore and offline verified-ledger replay runner.
- No order intents, fills, PnL, live exchange requests or demo orders are emitted.

## 2. Exact-head validation

- Prospective Phase 3 workflow: [46673661385](https://github.com/islamomanpk-boop/okxtester/actions/runs/46673661385) — **passed**.
- Paper candle collector / evidence ledger workflow: [46673661274](https://github.com/islamomanpk-boop/okxtester/actions/runs/46673661274) — **passed**.
- The prospective workflow covers rejection equivalence, expanding-prior thresholds, breakout/failure observers, range context, exact candle aggregation, dependence metadata, candidate adapter, candidate evidence ledger, prospective engine, replay runner, checkpoint safety and four-family observation adapter.
- The replay-runner synthetic test processes 15 BTC minute records as 7 + 8 + 0 on initial run, resume and repeat. It verifies checkpoint recovery, no duplicate candidate events and a valid empty candidate ledger. This is a synthetic control test, not a market replay.

## 3. Independent G0-05 canonical-ledger reference audit

The downloaded G0-05 canonical artifact was checked independently. This audit validates canonical identities and family/source mappings; it does **not** claim that the new prospective engine has replayed raw historical candles.

- G0-05 source manifest ID: `8458ca73f07db7d3ff4517123dd0d6b33acb39e99174ecd39056b585a9988c82`.
- Canonical candidate CSV SHA-256: `325c714e5923612a711d18a855d1540e1f59b27d26d65636ebabd7578c81bb43`.
- G0-05 artifact ZIP SHA-256: `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`.
- 4,947 candidate rows / 60 columns.
- Family counts: 2,861 BREAKOUT_CONTINUATION; 932 FAILED_BREAKOUT_REVERSAL; 596 RESISTANCE_REJECTION; 558 SUPPORT_REJECTION.
- Candidate-ID formula: 4,947 / 4,947 matches.
- Source identities: 1,154 rejection physical-event identities; 2,861 breakout source identities; 932 failed-breakout source identities — zero mismatches.
- Failed-breakout source candidate links and repeated-signal-group inheritance: 932 / 932 exact.
- Family direction/side mappings and repeated-signal-group formats: zero mismatches.
- Source reconciliation: 2,861 EXACT_SOURCE_MATCH; 1,154 EXACT_PHYSICAL_EVENT_COLLAPSE; 932 EXACT_LINKED_SOURCE_BREAKOUT.
- Failed-breakout dispositions: 735 eligible, 167 expired, 30 rejected as `NO_VALID_SOURCE_BREAKOUT`.

The rejection group-ID case mismatch found during integration was corrected to preserve the canonical lowercase rejection direction. Breakout group IDs retain the canonical uppercase direction.

### 3.1 G0-04 raw-crossing to G0-05 breakout reference reconciliation

A direct, read-only join was also run between the frozen G0-04 raw-crossing artifact and the G0-05 canonical ledger:

- G0-04 raw crossing CSV SHA-256: `d8c5958f74b4fe4b75b876eb057642a2dae56167c7fc616764d170983901df20`.
- G0-04 expanding-prior threshold table SHA-256: `39bc0a66112bdce96282a46ef9caac82765131d0ff36ee9e722497bd5c908b0d`.
- All 2,861 G0-04 raw crossings joined one-to-one to the 2,861 G0-05 BREAKOUT_CONTINUATION rows using `asset|direction|signal_time_ms|context_snapshot_ms`; zero left-only or right-only rows.
- G0-05 cohort labels matched all 2,861 reference rows: 794 STRICT_P25, 244 BROAD_ONLY, 1,561 NOT_ELIGIBLE and 262 WARMUP.
- All 2,599 non-warmup threshold values matched the expanding-prior P25/P40 reference value; all 262 WARMUP rows correctly had no threshold value.
- Frozen upper boundary, lower boundary and channel width matched all 2,861 rows. Efficiency and overlap matched all 2,599 rows where those warmup values exist; the remaining 262 warmup rows were unavailable on both sides.

This is an artifact-to-artifact historical reference reconciliation. It did not feed historical candles into the prospective engine, create prospective candidate events, or write to a paper evidence ledger.

## 4. Stage 2 acceptance result

**TECHNICAL PASS**

- Exact-head prospective workflow [46677457318](https://github.com/islamomanpk-boop/okxtester/actions/runs/46677457318) — SUCCESS. Its 18 completed steps include the frozen G0-04/G0-05 reference download/reconciliation, rejection equivalence, threshold policy, breakout/failure observers, range context, candle aggregation, candidate adapters, evidence ledger, prospective engine, replay runner, checkpoint safety and four-family observation adapter.
- Paper candle / evidence-ledger workflow [46673661274](https://github.com/islamomanpk-boop/okxtester/actions/runs/46673661274) — SUCCESS, including exact source-manifest and candidate-ledger validation.
- Candidate event replay test confirms idempotent append and that candidate-availability ledger time equals the exact first-minute observation time.
- Support and resistance engine routes, breakout continuation and failed-breakout reversal have synthetic lifecycle coverage.
- The read-only G0-04/G0-05 reference audit is documented in Section 3.1. Historical data was not fed into the prospective engine or written as prospective observations.

Stage 2 is technically complete. This is programme-stage acceptance only; it does not close any formal Phase 3 research gate or authorize live capture, paper orders, fills or PnL.


## 5. Next stage and current safety state

- No live OKX WebSocket capture has been performed by this programme.
- No unattended or scheduled capture is enabled.
- No paper-order protocol, order intent, simulated fill, PnL or strategy-performance analysis has been started.
- No G0/Gate status has been promoted.
- PR #6 and PR #7 remain unmerged drafts; no whole-branch merge or wholesale port was performed.
- Historical reference data remains test evidence only. The prospective engine consumes verified prospective candle-ledger records only.

Next step: freeze Stage 3 paper-order protocol using the existing E0/E1/E2/E3 and execution-aware simulation contracts. Any unresolved sizing, concurrency or fill policy keeps paper-fill generation disabled.

## 6. Validation refresh — 2026-12-01 15:10 UTC

The replay-checkpoint test initially failed because the test called the engine's instance method `_ledger_event` as an unbound class method. The test fixture was corrected to bind the method on a lightweight instance; no candidate-engine production logic or accepted family definitions were changed.

- Test correction commit: `08020bc65abd850e9ea0a305bb0d59ad9f6d1cb7`.
- Workflow-trigger recovery: the Phase 3 workflow now also supports `workflow_dispatch`; push-based path filtering remains enabled.
- Exact validation run: [46675738002](https://github.com/islamomanpk-boop/okxtester/actions/runs/46675738002) — **SUCCESS** on workflow head `e988476e8eb386079cfd03feb706e83826e40785`.
- All 17 workflow steps completed successfully, including prospective engine tests, replay runner tests, replay checkpoint safety, and four-family observation adapter tests.
- The earlier collector/evidence-ledger workflow [46673661274](https://github.com/islamomanpk-boop/okxtester/actions/runs/46673661274) remains green on its tested source revision; no collector production source changed in this validation refresh.

**Interpretation:** The 17-step synthetic CI refresh closes the test defect. Stage 2 technical acceptance is determined by the later exact-head historical-reference reconciliation documented in Sections 4 and 7, not by this earlier run alone. No live capture, paper orders, fills, PnL, Gate 0 promotion, or trading authorization is implied.

## 7. Frozen historical reference reconciliation — 2026-12-01

A separate read-only reference audit was added and run against the exact G0-04 and G0-05 workflow artifacts. It intentionally does **not** invoke the prospective candidate engine or assign historical rows a prospective origin.

- Audit script: `scripts/reconcile_phase3_g0_05_historical_reference_v1.py`.
- Workflow: [46677457318](https://github.com/islamomanpk-boop/okxtester/actions/runs/46677457318) — **SUCCESS** on `1225f21115dd3a4f441899668b291ca9e9795f6e`.
- The workflow downloaded the frozen G0-04 artifact from run `45756061179` and G0-05 canonical artifact from run `46150045661`, then verified the pinned G0-04 threshold CSV, G0-04 raw-crossing CSV, G0-05 canonical CSV and canonical JSONL hashes before reconciliation.
- All **4,947 / 4,947** canonical candidate IDs recomputed correctly; family totals and all disposition totals matched.
- Source-to-canonical exact matches: **1,154 rejection**, **2,861 breakout**, **932 failed-breakout**.
- G0-04 to G0-05 raw breakout crossing joins: **2,861 / 2,861**.
- Expanding-prior threshold values checked: **2,599** mature contexts; the remaining 262 are warm-up rows with no threshold.
- Exact first-eligible minute timestamps: **2,856 / 2,856** eligible candidates; all 2,091 non-eligible rows had blank first-eligible fields.
- Failed-breakout source candidate links and repeated-signal group inheritance: **932 / 932**.
- No prospective candidate events were emitted and no paper evidence ledger was written.

### 7.1 Provenance limitation retained

The G0-04/G0-05 reference artifacts do not contain the prospective candle-ledger event IDs and event hashes required to compare the exact 15-minute source manifests emitted by the new collector/aggregator. The audit reports this as **NOT PRESENT / NOT CLAIMED**; it does not fabricate historical ledger hashes. The existing synthetic candidate-engine and aggregator tests do validate the manifest construction and fail-closed behavior, but they are not a historical hash-for-hash replay.

The mapping guard also explicitly rejects non-`PROSPECTIVE_MARKET_OBSERVATION` origins in the prospective candidate flow. Historical rows must therefore remain in this separate reference-only audit rather than being passed through the prospective candidate path under a false origin label.

**Stage 2 disposition: TECHNICAL ACCEPTANCE PASS, WITH A DOCUMENTED HISTORICAL-REPLAY LIMITATION.** The prospective engine's synthetic lifecycle, checkpoint/restore, replay-runner and source-manifest construction tests passed; the frozen G0-04/G0-05 source-to-canonical reference reconciliation is complete and green. Full historical raw-candle engine replay and exact historical 15-minute event-hash manifest parity are not established by the available frozen artifacts and are explicitly outside this technical acceptance. Do not relax the origin guard or synthesize purported original event hashes to force parity. This limitation does not revoke the Stage 2 prospective-engine technical pass and does not establish historical exchange execution or strategy performance.

The original G0-04 and G0-05 artifacts expire 2026-12-10 and 2026-12-28 respectively. To avoid breaking repeatable CI, the verified files were preserved in a new 90-day snapshot artifact:
- Snapshot source run: [46677837496](https://github.com/islamomanpk-boop/okxtester/actions/runs/46677837496).
- Preserved artifact ID: `15503127085`, name `phase3-g0-04-g0-05-reference-snapshot-v1`, expiry **2027-03-01**.
- The workflow now downloads this preserved snapshot instead of relying on the original expiring artifacts. A second validation run [46678015570](https://github.com/islamomanpk-boop/okxtester/actions/runs/46678015570) — **SUCCESS** — confirmed the snapshot download, hash verification, reconciliation and re-upload path; it created refreshed artifact `15503347257` (also expiring 2027-03-01).
- The workflow currently pins snapshot source run `46677837496`; refresh that pinned run ID before 2027-03-01 if repeatable CI is still required.
