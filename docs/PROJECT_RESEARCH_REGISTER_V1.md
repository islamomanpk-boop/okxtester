# OKX Price Action V1 — Repository Reconciliation and Research Register V1

**Review date:** 2026-12-01  
**Canonical repository/ref:** `islamomanpk-boop/okxtester@price-action-v1`  
**Canonical tree commit reviewed:** `3587dc08bdd3ad932dc0cd61f74c8c76054210f6`  
**Supporting repository/ref:** `islamomanpk-boop/okxtester_private@main`  
**Supporting tree commit reviewed:** `cbeeae0fb61fcaa702a594543e6e440318520dce`  
**Snapshot provenance:** Initial full tracked-tree reconciliation (historical snapshot; see original commit metadata above).  
**Current status:** Five-phase restricted descriptive research and cross-phase synthesis COMPLETE; Phase 3 execution-validated extension DEFERRED. No gate status is promoted by this register correction.

This register is the navigation index for existing Price Action work. It records the repository snapshot actually inspected and distinguishes confirmed Price Action assets from likely unrelated legacy material. It is not a claim that every historical workflow run or every CSV has been independently re-executed.

## 1. Authority and repository roles

- **Canonical research record:** `okxtester`, branch `price-action-v1`. Research protocols, reusable code, tests, reports, evidence, decisions, and project documentation belong here.
- **Supporting operations:** `okxtester_private`, branch `main`. Its current tracked contents are VPS/data operations and Phase 3 readiness/range-measurement workflows. Reconcile useful results into the canonical record; do not blindly merge repositories.
- **Branch snapshot:** canonical branch head was `42ab2ed...`; canonical `main` was separately observed at `1239bae75cddffa03fb84aba54b96e72a9e79af3`. The supporting repository had only `main` at `cbeeae0...`.
- Preserve local-only funding inputs and other private source files. Their absence from Git is intentional where documented.

## 2. Five-phase project register

| Phase | Regime | Current register status | Boundary / next action |
|---|---|---|---|
| 1 | Uptrend / Bullish | **CLOSED — restricted descriptive regime-research scope** | Closeout: `docs/research_checkpoints/2026-12-01_phase1_uptrend_research_only_closeout_v1.md`; independent reconstruction 408/408, zero mismatches. No strategy or profitability claim. |
| 2 | Downtrend / Bearish | **CLOSED — restricted descriptive regime-research scope** | Closeout: `docs/research_checkpoints/2026-12-01_phase2_downtrend_research_only_closeout_v1.md`; no execution/PnL inference. |
| 3 | Sideways / Range | **CLOSED — restricted descriptive/OHLC scope; full execution-validation programme DEFERRED** | Closeout: `docs/research_checkpoints/2026-12-01_phase3_research_only_closeout_decision_v1.md`; Gate 0 remains conditional hold; no verified fills or execution-grade validation. |
| 4 | Choppy / High Volatility | **CLOSED — restricted descriptive regime-research scope** | Closeout: `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_research_only_closeout_v1.md`; no execution/PnL inference. |
| 5 | Transition / Expansion | **CLOSED — restricted descriptive regime-research scope** | Closeout: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_research_only_closeout_v1.md`; no execution/PnL inference. |

**Current disposition:** All five restricted descriptive phases and the five-phase cross-phase synthesis are **COMPLETE**. There is no active descriptive regime phase. The former Phase 1 → Phase 2 → Phase 4 → Phase 5 sequence and the initial statuses above it are historical planning snapshots, superseded by the phase closeouts and synthesis. Phase 3's full execution-validated trading-system extension remains **DEFERRED / NOT COMPLETE**. Do not treat descriptive closeout as a Gate 0 pass, verified fills, strategy profitability, or live readiness.

## 3. Phase 3 research register

The following statuses reflect archived code, tests, reports, and the formal scope audit. “Completed” means the specified descriptive study has archived evidence; it does not mean a trading strategy or executable edge has been validated.

| ID | Workstream | Status | Evidence locations | Gate mapping / limitation |
|---|---|---|---|---|
| P3-01 | Historical sideways detector and regime snapshots | Completed descriptive foundation | `research/sideways_detector_original_v1.py`, `research/sideways_detector_v1.py`, `reports/sideways_detector_v1/`, original archive and detector checkpoints | G0/G1; freeze exact detector version and provenance for downstream use. |
| P3-02 | Historical boundary reconstruction and test counts | Completed descriptive foundation | `research/sideways_boundary_events_historical_v1.py`, `reports/sideways_boundary_events_historical_v1/`, tests and historical reconstruction spec/audit checkpoints | G1; descriptive event ledger, not an order ledger. |
| P3-03 | Boundary interaction / penetration taxonomy | Completed | `research/sideways_boundary_interaction_taxonomy/sideways_boundary_interaction_taxonomy_v1.py`, matching test, workflow, `reports/sideways_boundary_interaction_taxonomy_v1/` | G1; 153,540 candle-level observations. Distinguishes approach, touch, wick penetration, close outside, and re-entry; candle rows are dependent. |
| P3-04 | Rejection episode / retest anatomy | Completed for archived selected cohort | `research/sideways_rejection_episode_retest_anatomy_v1.py`, test, workflow, `reports/sideways_phase3_research_archive_v1/episode_retest_anatomy_v1/` | G1; 1,992 eligible events, four horizons. Not a complete signal-to-fill study. |
| P3-05 | Rejection early-path sequence and follow-through | Completed descriptive study | `research/sideways_rejection_early_path_sequence_followthrough_v1.py`, test, workflow, `.../early_path_followthrough_v1/` | G1; observational associations, not causal/executable outcomes. |
| P3-06 | Calendar moving-block bootstrap | Completed exploratory uncertainty analysis | `research/sideways_rejection_block_bootstrap_v1.py`, `research/sideways_rejection_sequence_block_bootstrap_v1.py`, tests, `.../sequence_block_bootstrap_v1/` | G1; does not establish causality or profitability. |
| P3-07 | Per-asset / leave-one-asset-out robustness | Completed with small-sample caveats | `research/sideways_rejection_matched_asset_robustness_v1.py`, test, `.../asset_robustness_v1/` | G1; small matched-pair counts and residual design limitations. |
| P3-08 | Breakout prior-boundary-test classification | Completed descriptive study | `research/breakout_test_count/breakout_test_count_study_v1.py`, test, workflow, `reports/breakout_prior_test_count_v1/` | G1; classifications do not establish a trading rule. |
| P3-09 | Breakout forward-path outcomes | Completed descriptive study | `research/breakout_forward_outcomes/breakout_forward_outcome_study_v1.py`, test, workflow, `reports/breakout_forward_outcome_v1/` | G1; forward MFE/MAE/path outcomes are not executable PnL. |
| P3-10 | Pre-event matched-control investigation | Rejected for outcome comparison; retained | `research/matched_controls/`, `research/sideways_rejection_pre_event_matched_controls_*.py`, corresponding tests/workflows, `.../pre_event_matched_controls_v1..v6/` and V7–V10.11 diagnostic archives | G1; V6 cohort failed balance/joint-support requirements. Do not rematch or compare future outcomes using these pairs. Preserve all versions. |
| P3-11 | Five-asset 1M source quality and alignment | Prior preflight completed; runtime/source provenance reconciliation remains part of G0 | `reports/1m_data_quality_audit_2026-11-20.md`, `reports/cross_asset_timestamp_alignment.*`, `research/phase1_uptrend_data_preflight_v1.py` and test | G0; current market-data blobs are in Git despite an older doc saying raw data is local. Resolve documentation/source-of-truth discrepancy and freeze hashes. |
| P3-12 | Funding coverage and source manifest | **Local five-file audit passed; fail-closed engine contract implemented and focused CI passed; strict real-input/mark-price acceptance remains open** | `src/funding_coverage.py`, `src/funding_coverage_audit.py`, tests, `docs/research_checkpoints/2026-11-25_funding_coverage_and_engine_callsite_inventory_v1.md`, funding manifest/report archive | G0/G5; `simulate_trade` now requires an explicit coverage contract; portfolio validates schedule and coverage; workflow run 45624704814 passed compile plus seven focused test groups. CI uses synthetic fixtures. Exact settlement marks remain unverified; current experiment loader labels candle-close proxy. Keep G0-03 partially implemented until remaining real-input integration and mark policy are accepted. |
| P3-13 | Comprehensive rejection lifecycle (continuation/pullback, signal-level retests, depth, hold/failure, repeated crosses, candle anatomy) | **ACCEPTED — descriptive Module A complete** | `research/phase3_rejection_lifecycle_v1_1.py`, `tests/test_phase3_rejection_lifecycle_v1_1.py`, `reports/phase3_rejection_lifecycle_v1_1/PHASE3_REJECTION_LIFECYCLE_CLOSEOUT_V1_1.md` | G1; 1,992 events, 3,028 retest episodes, 7,968 horizon rows, 380 overlap clusters; 12 synthetic tests passed. No strategy/PnL inference. The old 2,095-cohort 1M follow-up remains superseded preliminary work and must not be reused. |
| P3-14 | Comprehensive failed-breakout / reversal lifecycle | **ACCEPTED — descriptive Module B V1.1 complete** | `research/phase3_breakout_lifecycle_v1_1.py`, `tests/test_phase3_breakout_lifecycle_v1_1.py`, `reports/phase3_breakout_lifecycle_v1_1/PHASE3_BREAKOUT_LIFECYCLE_CLOSEOUT_V1_1.md`, and the accepted reproducibility workflows recorded in that closeout | G1; 1,592 events, 6,368 complete event/horizon rows, 244 group summaries, 454 overlap clusters; 23/23 synthetic tests passed in the accepted same-revision reproducibility runs; 6,368/6,368 comparisons passed across the 18 fields available in the frozen forward archive. Five retest fields are explicitly descriptive-only because the benchmark lacks them. No orders/fills/costs/PnL. Module B formally accepted; Gate 1 descriptive lifecycle scope complete. |
| P3-15 | Same-signal execution resolution comparison (1M/3M/5M/15M) | Open | Controlling roadmap only | G2; same completed 15M cohort, first eligible execution bar at/after signal availability. |
| P3-16 | Candidate entry definitions and realistic fill/miss rules | Open | Existing execution-engine foundations/specifications; no Phase 3 entry study closeout | G3; market-style, pullback/limit, retest, and lower-timeframe confirmation hypotheses. OHLC touch is not guaranteed fill. |
| P3-17 | Stop, target, and trade management | Open | Existing generic engine/backtest docs and code are infrastructure only | G4; freeze structural/volatility stop and target/management hypotheses before outcome testing. |
| P3-18 | Execution engine acceptance for Phase 3 | Partial / open | `src/execution_engine.py`, `src/portfolio_backtester.py`, `src/funding_coverage.py`, docs and deterministic tests | G5; validate costs in risk sizing, spread/slippage, funding/mark policy, gaps/collisions, partial/missed fills, expiry, concurrency, shared equity. |
| P3-19 | Frozen Phase 3 family-specific strategy backtests | Not started / not authorized | Controlling roadmap | G6; only after G0–G5 pass. Test rejection, breakout continuation, failed-breakout reversal separately before combinations. |
| P3-20 | Chronological untouched out-of-sample validation | Not started | Controlling roadmap | G7; predeclare chronological splits, no shuffling or OOS peeking. |

### 3.1 Matched-control decision — permanent negative finding

The V6 matched-control branch and follow-up V7–V10.11 audits are preserved, not active work. Balance and joint common support were inadequate; V10.11 did not repair this. Do not widen thresholds, rematch, or use the pairs for future outcome contrasts. The rejected method is a completed research decision, not a missing task.

## 4. Controlling Phase 3 gate sequence

The single controlling roadmap is `docs/research_checkpoints/2026-11-25_phase3_execution_and_backtest_roadmap_v1.md`.

| Gate | Required outcome | Current status |
|---|---|---|
| G0 | Archive/source readiness: exact source/event ledgers and hashes, causal availability, market/funding inputs, instrument/fee/mark provenance | **CONDITIONAL HOLD — not passed**; G0-01/G0-02 closed for audited files; G0-04/G0-05 accepted/closed; G0-03, G0-07, G0-08 and G0-09 remain open/partial. See the 2026-11-30 [supporting-evidence reconciliation](research_checkpoints/2026-11-30_gate0_supporting_evidence_reconciliation_v1.md). |
| G1 | Complete descriptive lifecycle for rejection, breakout continuation, and failed-breakout reversal | **COMPLETE — descriptive lifecycle scope accepted**; P3-13 rejection Module A and P3-14 breakout/failed-breakout Module B both formally accepted. This does not imply strategy execution or profitability validation. |
| G2 | Compare 1M/3M/5M/15M execution on identical completed 15M signals | Open |
| G3 | Freeze and compare causal entry methods with fill/miss/expiry rules | Open |
| G4 | Freeze and study stop, target, and management hypotheses | Open |
| G5 | Accept single-trade and portfolio engines with realistic costs/funding and deterministic tests | Partial/open |
| G6 | Backtest each Phase 3 family separately under frozen risk/accounting rules | Not authorized |
| G7 | Chronological validation with untouched OOS data | Not started |

**Latest status reconciliation (2026-11-30):** G0-04 and G0-05 are accepted/closed; G0-03, G0-07, G0-08 and G0-09 remain open/partial. The detailed item-level evidence and limitations are recorded in [the supporting-evidence reconciliation addendum](research_checkpoints/2026-11-30_gate0_supporting_evidence_reconciliation_v1.md). This supersedes stale blocker wording in earlier snapshots only for the named items.

**Current hard stop:** Do not run Phase 3 strategy PnL backtests until G0–G5 have documented passes. Gate 0 remains conditional hold. The roadmap, G0 audit, and G0-03 funding checkpoint are the source of truth for individual blockers.

## 5. Supporting repository inventory

The complete recursive Git tree for `okxtester_private@main` was inspected (12 tracked files; tree not truncated). Its files are operational or Phase 3 support:

- Workflows: `okx-build-aligned-dataset.yml`, `okx-download-monitor.yml`, `okx-final-data-audit.yml`, `okx-phase3-range-measurement.yml`, `okx-phase3-readiness-audit.yml`, VPS data/health workflows, and two safe-cleanup workflow variants.
- Research: `research/PHASE3_REMAINING_RESEARCH_PROGRAMME.md`, `research/phase3_range_measurement.py`, `research/phase3_readiness_audit.py`.

No file in this 12-file supporting snapshot was classified as unrelated to Price Action operations. Do not delete this repository or its VPS workflows as “old files”; it contains supporting infrastructure and recent Phase 3 readiness work. Cleanup workflows are not evidence that cleanup has been performed.

## 6. Canonical repository snapshot and file classification

Historical snapshot: the canonical recursive Git tree was inspected at `42ab2ed...` and reported 1,325 tracked blobs. The updated 2026-11-25 inventory at commit `e025e1188c266b2c678b47de7953a65aa0a4ee30` is recorded in Section 12 below; use that newer snapshot for current counts.

Top-level tracked inventory:

| Area | Tracked files | Classification |
|---|---:|---|
| `.github/workflows/` | 34 | Price Action research, funding tests, Phase 1 preflight, archive checks, and VPS monitoring; retain pending workflow-by-workflow review. |
| `data/market_1m/` | 5 | Five core asset source datasets; retain. |
| `docs/` | 163 | Governance, specifications, research, provenance, and checkpoints. Includes some legacy-project provenance investigations; do not bulk-delete. |
| `reports/` | 1,001 | Research evidence and archives. Includes some clearly named EMA-pullback outputs and large generic exit-experiment archives requiring provenance review before cleanup. |
| `research/` | 48 | Phase 3 studies, breakout studies, matched-control audits, Phase 1 source preflight, and historical provenance scripts. |
| `src/` | 68 | Shared Price Action structure, signal, funding, execution, portfolio and audit components, plus separately named EMA-pullback code. |
| `tests/` | 38 | Tests for the above study and shared components. |
| `scripts/` | 1 | Repository sync helper; inspect before changing. |
| root files | 2 | `.gitignore`, `README.md`. |

### 6.1 Confirmed likely unrelated legacy EMA-pullback files — 12 deletion candidates only

The following 16 paths are explicitly named for the older EMA-pullback project and are the clearest non-Price-Action candidates in the canonical tree:

**Reports (5)**
- `reports/ema_pullback_diagnostic_by_regime.csv`
- `reports/ema_pullback_diagnostic_by_side_exit.csv`
- `reports/ema_pullback_diagnostic_overall.csv`
- `reports/ema_pullback_v1_1_holding_period_experiment.csv`
- `reports/ema_pullback_v1_1_summary.csv`

**Source (6)**
- `src/backtest_ema_pullback.py`
- `src/backtest_ema_pullback_v1_1.py`
- `src/backtest_ema_pullback_v1_1_audited.py`
- `src/backtest_ema_pullback_v1_1_risk_corrected.py`
- `src/diagnose_ema_pullback_losses.py`
- `src/diagnose_ema_pullback_v1_1.py`
- `src/validate_ema_pullback_inputs.py`

**Decision:** These are flagged for possible removal from the canonical Price Action branch, but **nothing has been deleted**. Before any deletion, inspect import/workflow dependencies and preserve an export/archive or other recovery route. The user must approve the exact deletion list. A filename alone is not enough to delete a file.

### 6.2 Not deletion candidates without further evidence

- `docs/research_checkpoints/*adaptive_bot*` and `*scalp*`: these are provenance-search/audit notes explaining recovery of shared five-asset data and historical source material. They are not themselves bot implementations; retain unless a later audit proves otherwise.
- `reports/exit_experiments/` (729 files) and `reports/exit_experiments_telemetry_v1/`: large and potentially legacy, but the current tree alone does not establish whether any are relied on by Price Action execution/portfolio components. Trace scripts, manifests, and dependencies before classifying.
- Generic execution, portfolio, funding, signal, cost-sensitivity, and performance code/reports: retain as potentially shared Price Action infrastructure until dependency and history review proves otherwise.
- Five `data/market_1m/*.csv` source files: retain. Never delete core market data during project cleanup.
- All Phase 3 reports, failed runs, rejected matching versions, and source hashes: retain permanently.

## 7. Next actions — in order

1. Finish content-level reconciliation of the canonical repository's Phase 3 protocols, code, tests, report manifests, run metadata, and workflow history. This register is a first evidence-backed index; it does not claim every 981 report blob has been read individually.
2. Audit the generic `reports/exit_experiments/` archive against its generating scripts, configs, manifests, and consumers. Classify each batch as Price Action, legacy EMA-pullback, or unknown.
3. Inspect dependencies and history for the 12 explicit EMA-pullback candidates. Present the final exact deletion proposal to the user before deleting anything.
4. Reconcile the three supporting-repo Phase 3 files and workflow run/artifact provenance into canonical documentation. Do not copy blindly.
5. Continue the controlling Phase 3 Gate 0 blockers; do not run strategy PnL backtests while G0 is on hold.
6. Update this register and the Project Control Center after each material decision or completed gate.

## 8. Preservation and cleanup policy

- This register does not authorize deletion, force-push, reset, moving, or overwriting.
- Do not delete a file merely because it is not obviously Phase 3; Phases 1, 2, 4, and 5 belong to the same Price Action project.
- Do not delete historical audit notes merely because they mention older projects; some document data provenance needed by Price Action.
- Any cleanup must be path-specific, dependency-checked, recoverable, and approved before execution.
- Keep the canonical research branch as the single project truth; supporting operational work must be linked with exact repo/ref/path/commit/workflow/artifact provenance.


## 9. Workflow and supporting-repository reconciliation update — 2026-11-25

### Supporting repository run evidence

- Phase 3 range measurement workflow run **45613180053** completed successfully: https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45613180053. This is an exploratory descriptive range-measurement artifact only; it does not pass Gate 0 or Gates 1–4.
- Phase 3 Gate 0 readiness inventory workflow run **45620563733** completed successfully: https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45620563733. Its workflow explicitly says inventory-only and does not auto-approve a gate.
- Aligned five-coin dataset build run **45612158710** and final data alignment audit run **45611757117** completed successfully. Their workflows use read-only SQLite access and preserve the raw database.
- Scheduled download/VPS monitor run **45623691013** completed successfully. This is operational health evidence, not a research gate result.
- Safe VPS cleanup and some VPS data-audit workflow runs failed; no cleanup is inferred from those failures. VPS/data deletion is outside this research reconciliation.

### Conflicting five-gate document corrected

The supporting repository's `research/PHASE3_REMAINING_RESEARCH_PROGRAMME.md` previously described itself as the canonical source of truth with five gates. That conflicts with the current eight-gate roadmap in the canonical repository. Its header has now been clarified as a historical condensed checklist; the canonical eight-gate roadmap remains controlling. Supporting-repo commit: `ad5aac7294f0650e800ad834a1642f335915a649`.

### Funding/execution contract workflow regression found and corrected

Canonical workflow history showed:
- Run **45570913178** passed all listed funding/execution compile and focused test steps.
- Runs **45572264154** and **45575145332** failed at the compile step; all later test steps were skipped.
- Comparing the changes after the passing run showed the new read-only OKX demo API inspection script was added to the compile command. The workflow's line-continuation before that script had two trailing backslashes instead of one.
- The extra backslash was corrected in `.github/workflows/funding-engine-contract-tests.yml`, commit `5b9b487b8081113470e5da490c4465262dd08672`.
- A new run **45624704814** was triggered by the fix and subsequently **completed successfully**: https://github.com/islamomanpk-boop/okxtester/actions/runs/45624704814. The compile step and all seven focused test groups completed successfully. This resolves the immediate workflow syntax regression; it does not by itself pass Phase 3 Gate 0 or authorize strategy backtesting.

This is a workflow syntax/command assembly correction only. It does not change engine code, data, or research conclusions. Gate 0 remains conditional hold until the full blocker register is formally closed.


## 10. Exit-experiment archive classification and result reconciliation — 2026-11-25

A deeper source-to-output audit was completed for the two large exit-experiment folders. They must not be treated as Phase 3 range-strategy research, and they must not be deleted as unrelated legacy files.

### 10.1 Original exit-experiment archive

- Source runner: `src/run_exit_experiments.py`; batch runner: `src/run_exit_experiment_batch.py`; frozen matrix builder: `src/exit_experiment_config.py`.
- Candidate generator: `src/trade_candidate_engine.py`, explicitly documented in `docs/trade_candidate_engine_v1.md` as **Model A trend candidates only**. It emits no trend candidate for `NO_TREND`; SIDEWAYS/range strategies are expressly separate research.
- Signal input path expected by the runner: `~/okx_adaptive_bot/reports/price_action_signals/`; execution candles/funding expected under `~/okx_scalping_data/`. The outputs are historical five-asset trend-candidate exit experiments, not candidates generated from the frozen Phase 3 boundary/rejection/breakout event ledgers.
- Matrix: 66 configurations (22 baseline, 22 trailing-stop, 22 trailing-take-profit). The committed manifest has 66 rows and all 66 marked completed. The comparison has 66 result rows. The folder has 729 tracked files: 66 × 11 expected experiment artifacts plus 3 batch-level files (manifest, comparison, log).
- Shared cohort: 17,943 candidates; five assets; synchronized 1M execution window 2025-10-20 08:50 UTC to 2026-11-19 14:14 UTC; 569,125 execution minutes; starting equity $1,000; risk fraction 0.5%; max gross exposure 1.0x; configured taker fee 0.05% per side and slippage 2 bps per side; funding uses an explicitly labelled candle-close proxy in the loader.
- Reconciled result: all 66 configurations finished below starting equity. Net return range was approximately **−99.89% to −34.34%**; maximum drawdown range approximately **47.72% to 99.89%**. Even the least-bad configuration lost approximately 34.34% over this historical sample. This is an important negative finding for that trend-candidate/exit setup, not a Phase 3 result.
- Research limitation: the 66-way full-sample matrix is exploratory historical evidence. No untouched chronological out-of-sample validation is evidenced by this archive. Do not select the least-bad row as an optimal exit, do not transfer its parameters to Phase 3, and do not treat the run as proof that Phase 3 rejection/breakout/reversal signals lose money.

**Classification:** retain as historical Price Action trend-pipeline and shared execution/portfolio/funding-engine evidence; exclude from Phase 3 signal-family conclusions. The use of a legacy-named input directory is a provenance dependency to document, not proof that the generated candidate logic is an unrelated EMA-pullback strategy.

### 10.2 Telemetry rerun archive

- `reports/exit_experiments_telemetry_v1/` contains 25 tracked files: the batch-level files plus the expected artifacts for only two completed experiments.
- Its manifest records 66 planned configurations: 2 completed, 1 left in `running`, and 63 `pending`. This is an incomplete/stale rerun snapshot, not a second completed 66-configuration study.
- Preserve its log and manifest as failed/incomplete operational history. Do not merge its partial results into the original 66-row comparison or claim that all telemetry experiments completed.

### 10.3 Gate mapping

These experiments are relevant only as historical shared-engine integration evidence and possibly background for G4 exit hypothesis generation. They do not pass Phase 3 G1 (range event lifecycle), G2 (same Phase 3 signal cohort at multiple execution resolutions), G3 (range entry rules), G4 (frozen Phase 3 exits), G6, or G7. The full-sample matrix must not be used to pre-select Phase 3 parameters. Preserve the negative results and the incomplete telemetry run.

### 10.4 Cleanup disposition

Neither exit-experiment folder is approved for deletion. The 729-file original archive is a completed, reproducible historical negative finding; the 25-file telemetry archive records an incomplete rerun. Retain both unless a future dependency/provenance review establishes a safe archival move and the user approves it.


## 11. Gate 1 protocol and historical rejection-cohort reconciliation — 2026-11-25

### 11.1 Frozen lifecycle protocol

Committed `docs/research_checkpoints/2026-11-25_phase3_boundary_lifecycle_closure_protocol_v1.md` (commit `1ebf38c7febbe8f778935069b2344c344c345667`, clarified in `9ff63478ddc6a31aefaa17cbdf6eae38710a6322`) and overlap-cluster amendment `docs/research_checkpoints/2026-11-25_phase3_rejection_lifecycle_v1_1_overlap_cluster_amendment.md`.

It defines two separate descriptive modules:
- Module A: complete rejection lifecycle, distinct retest episodes, inward separation, boundary close-through/reclaim, repeated close-to-close crosses, and reuse of accepted signal-candle anatomy.
- Module B: breakout outside retest, 1M return-inside, completed-15M return-inside confirmation, breakout-side reclaim, inside retest after failure, and reversal-direction path.

The protocol freezes the source populations, time-zero/availability conventions, 10% primary boundary band and 20% rejection separation geometry, no-gap/no-lookahead rules, same-bar ambiguity, censoring, event de-clustering, output fields, synthetic test requirements, and stopping criteria. Module A has now passed its 12 synthetic tests and historical source/output audit. Its closeout is `reports/phase3_rejection_lifecycle_v1_1/PHASE3_REJECTION_LIFECYCLE_CLOSEOUT_V1_1.md`; workflow run 45627723414 succeeded and outputs are committed under `reports/phase3_rejection_lifecycle_v1_1/`. Module B remains open. No strategy PnL, entry/exit simulation, or parameter optimization is authorized.

### 11.2 Earlier rejection follow-up is superseded preliminary evidence

`docs/research/sideways_rejection_1m_followup_empirical_results_v1.md` and the 2026-11-22 provisional post-rejection checkpoint describe an older 1M follow-up and non-touch controls sampled by candle-range quartile. The older checkpoint explicitly records 2,095 cohort checks and says its outcome-calculation audit was pending. Later accepted anatomy specifications explicitly prohibit using the prior unreconciled 2,095-event cohort/results and establish the reproducible source population of 1,154 broad + 838 nested strict events (1,992 eligible rows across those nested cohorts).

**Disposition:** preserve the older report/checkpoints for historical provenance, but classify their results as superseded preliminary evidence, not accepted Phase 3 findings. Do not use their control comparison, counts, or outcome values in candidate design or Gate 2. The accepted anatomy/early-path and current lifecycle protocol use the reconciled event ledger and exact snapshot joins.

### 11.3 Immediate implementation order

1. **Completed:** reproduce and hash the accepted rejection source ledger, frozen feature snapshots, minute candles, and event anatomy inputs; run Module A and independently audit its 1,992 events, 3,028 episodes, 7,968 horizons, and 380 overlap clusters.
2. **Next:** reproduce and hash the accepted breakout classifications, links, original-source identity and minute candles.
3. Build and test Module B in isolation.
4. Run Module B under the frozen protocol, archive all event-level evidence, and issue the overall Gate 1 closeout. Do not advance to Gate 2 until Module B passes or is formally rejected.


## 12. Cross-repository and Phase 3 inventory update — 2026-11-25

### 12.1 Canonical repository snapshot

The full recursive tree for `islamomanpk-boop/okxtester@price-action-v1` was read at commit `e025e1188c266b2c678b47de7953a65aa0a4ee30`; GitHub reported no tree truncation. It contains 1,421 tree entries: 1,360 tracked blobs and 61 directories.

| Area | Current tracked files |
|---|---:|
| `.github/workflows/` | 34 |
| `data/market_1m/` | 5 |
| `docs/` | 163 |
| `reports/` | 1,001 |
| `research/` | 48 |
| `scripts/` | 1 |
| `src/` | 68 |
| `tests/` | 38 |
| Root files | 2 |
| **Total blobs** | **1,360** |

A broad Phase 3/sideways/breakout filename filter finds 43 research Python files, 36 test Python files, and 30 workflows. This is an inventory filter, not a count of 43 accepted studies: it includes historical diagnostics, matched-control versions, superseded scripts and provenance investigations. Do not treat every matching file as current evidence.

### 12.2 Supporting repository snapshot and role

The separate private repository `islamomanpk-boop/okxtester_private@main` was inspected at commit `ad5aac7294f0650e800ad834a1642f335915a649`; its recursive tree contains 12 tracked blobs and is not truncated:
- Three research scripts: `PHASE3_REMAINING_RESEARCH_PROGRAMME.md`, `phase3_range_measurement.py`, and `phase3_readiness_audit.py`.
- Nine workflows: aligned dataset build, download monitor, final data audit, Phase 3 range measurement, Phase 3 readiness audit, VPS data audit/health monitor, and two safe-cleanup variants.

The private repository's programme document explicitly marks itself as a historical condensed five-gate checklist and defers to the canonical eight-gate roadmap. Keep it as supporting documentation; do not copy it over the canonical roadmap.

### 12.3 Supporting workflow evidence and limits

- Range measurement run [45613180053](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45613180053) succeeded. Its script calculates exploratory ATR, Bollinger-width, rolling-range and momentum distributions from aligned 1M inputs aggregated into completed 15M, 4H and 1D bars. It is not an event ledger, signal generator, causal entry study or Gate 1 pass.
- Gate 0 read-only inventory run [45620563733](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45620563733) succeeded and uploaded artifact `okx-phase3-gate0-readiness-inventory`. The report status is inventory-only. It found one SQLite `candles` table with 2,890,411 rows and candle timestamps, but no signal/event timestamp field or signal/event table in the inspected database; no funding-history, fee-history/configuration or execution-engine candidate was found in the inspected VPS project/repository roots. This is scoped absence, not proof those resources do not exist elsewhere.
- Aligned dataset build run [45612158710](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45612158710), final data alignment audit [45611757117](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45611757117), and download/VPS monitor [45636441925](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45636441925) succeeded. These support data-pipeline/operational provenance only; they do not certify the Phase 3 event definitions or execution inputs.
- The canonical Termux funding-file audit closed G0-01/G0-02 for five audited local processed funding files. That evidence does not establish that the VPS runtime has the same files, nor does it close exact settlement-mark valuation, fee/instrument assumptions or engine-side real-input integration.

### 12.4 Phase 3 lifecycle evidence reconciled

P3-13 rejection Module A remains accepted as a descriptive study under its own closeout report. P3-14 breakout Module B's historical run and output-level independent audit are complete; formal closeout remains pending. The independent audit checkpoint records the exact event/horizon/group reconciliation and limitations. Gate 1 remains PARTIAL / OPEN. No Gate 2 execution-resolution study is authorized until the controlling Gate 0 and Gate 1 dependencies are accepted.

### 12.5 Remaining reconciliation work

1. Finish the formal Module B closeout against every frozen protocol criterion, including explicit disposition of the five lifecycle retest fields missing from the frozen forward benchmark.
2. Reconcile VPS SQLite/data-generation provenance and exact five-asset source/instrument identity with canonical 1M sources; do not assume the VPS and Termux environments are interchangeable.
3. Verify Phase 3 signal/event availability timestamps and the three-family candidate-generation design required by G0.
4. Close the remaining G0 funding mark-price, fee, instrument, and real-input engine integration blockers.
5. Complete the report-manifest and workflow/artifact provenance audit for the remaining Phase 3 studies. The 1,001-file reports directory has not been read file-by-file; this register is an evidence-backed index, not a claim that every archived report has been individually reviewed.


### 12.6 Module B follow-up workflow evidence — 2026-11-25

The corrected Module B workflow run [45643682550](https://github.com/islamomanpk-boop/okxtester/actions/runs/45643682550) completed successfully on commit `52e89472bf5ea39044376f9f5535e8a07eaa3dcc`: 21/21 synthetic tests passed; the frozen historical run and archive contract validation passed (1,592 events, 6,368 horizon rows, 454 overlap clusters); and the seven-file artifact was uploaded (ID `15036347661`). The output-commit step reported no further report changes.

The two artifact ZIPs from runs 45639123024 and 45643682550 have different SHA-256 digests. A file-level comparison found expected schema changes in the group-summary, horizon and metadata files: the newer version includes horizon-scoped outside/inside same-bar ambiguity columns and event-level totals (107 outside ambiguities, 551 inside ambiguities, 630 confirmed inside retests). The event-level, forward-crosscheck and prior-link report blobs retained their identities. Since the older run predates this schema amendment, this is not a same-code/same-schema determinism comparison. Byte-identical reproducibility on identical code/schema/inputs remains unproven and is a formal closeout item; do not call this a determinism pass.

The follow-up tests specifically add incomplete-horizon censoring and completed-15M failure-close availability coverage. The detailed checkpoint is `docs/research_checkpoints/2026-11-25_phase3_moduleB_independent_review_timing_finding.md`. Module B remains open; Gate 1 remains PARTIAL / OPEN; Gate 2 and strategy PnL backtests remain unauthorized.


### 12.7 Module B protocol regression run — 2026-11-25

Workflow [45644799449](https://github.com/islamomanpk-boop/okxtester/actions/runs/45644799449) passed all workflow stages on `d791361a7fea4aa448907de3dfb5d3559c194d60`. The checked-in test file contains 23 test methods and its synthetic-test step passed, including the added strict-within-broad nesting and duplicate source-event identity tests. Frozen historical generation, archive-contract validation, artifact upload and output-commit step also passed. Artifact ID `15036019010`.

All five principal output CSV SHA-256 values in run metadata match exactly between the corrected historical run at `52e89472bf5ea39044376f9f5535e8a07eaa3dcc` and this run. Cohort totals and ambiguity totals match. This demonstrates cross-revision output consistency, not yet a same-revision deterministic rerun; the latter remains an explicit closeout requirement. Module B and Gate 1 remain open, and no strategy PnL backtest is authorized.


### 12.8 Gate 0 inventory-tool improvement — pending execution

The supporting repository's read-only Gate 0 inventory script was extended at `okxtester_private@main` commit `1c64dcb82f6c61b0bd5016595b5942510054f540` to inspect bounded source/config text for relevant evidence keywords and CSV headers, while recording only file paths and matched terms—not source snippets, credentials, environment values or log contents. Large files and binary datasets remain excluded from content scanning. The inserted scan fragment passed a Python syntax parse, but the updated VPS workflow has **not** yet been observed running; no new VPS evidence or Gate 0 status change is claimed. This enhancement is an inventory aid only and cannot itself establish correctness or acceptance.


### 12.9 Gate 0 audit false-positive review and correction — 2026-11-25

The enhanced supporting-repository audit did run on commit `1c64dcb82f6c61b0bd5016595b5942510054f540`: workflow [45645509580](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45645509580) completed with a successful job and uploaded artifact ID `15036204100` (SHA-256 `3eb875027f2bc037463a49836a225dfe91243de4fa51f14c98a792c614207846`). The SQLite quick check was `ok`; the inspected database had one `candles` table with 2,890,411 rows and only candle columns (`inst_id`, `ts`, OHLCV/quote-volume fields and `confirm`).

However, the first content scan produced **false-positive evidence candidates in all six categories**. Review of the job log and code found that the scanner inspected its own audit script, whose category-token definitions matched themselves, and its evidence helper accepted a keyword hit from any category. A generic `order` token also caused the downloader file to be labelled as an execution-engine candidate. Therefore, the six category statuses from run 45645509580 are invalid as evidence and must not be used to suggest that event data, signal timestamps, funding, fees, provenance or an execution engine were found. The only directly observed runtime fact from this run is the SQLite integrity/table inventory and the bounded candidate-file list.

A correction was committed to the supporting script at `okxtester_private@main` commit `f7c692f2e24b89cde46fd79934254a51741af326`: it excludes the audit script from its own scan, scopes content hits to their declared category, removes generic execution tokens, and allows large CSV files to be inspected by header only while continuing to skip large non-CSV files. **This correction has not yet been confirmed by a subsequent workflow run.** The workflow's optional notification step also logged a malformed-URL error; it is marked continue-on-error, so the overall run/job still concluded successfully. Gate 0 remains CONDITIONAL HOLD; no acceptance change is made.


### 12.10 Module B same-revision reproducibility — confirmed

The repeat run previously missed in the status note is [workflow 45645349572](https://github.com/islamomanpk-boop/okxtester/actions/runs/45645349572), on commit `90d0d5417830fac50a712c4418b6cb65e86c7a1f`. It completed successfully, all 23 synthetic tests passed, the frozen historical workflow completed, and the final output-commit step reported `No report changes to commit.`

A commit comparison from the prior successful analysis revision `d791361a7fea4aa448907de3dfb5d3559c194d60` to `90d0d5417830fac50a712c4418b6cb65e86c7a1f` shows only one workflow-comment change and two documentation changes; the analysis script, test file, frozen input files and report schema were unchanged. The repeat run therefore regenerated the same checked-in research outputs byte-for-byte. The ZIP artifact digests differ (`sha256:3005665e...` versus `sha256:1e2929e5...`), which is packaging-level variation and not a research-output difference; the workflow's no-change output commit is the direct evidence that generated report files were identical. **The same-source / same-test / same-input / same-schema reproducibility criterion is now confirmed.** This supersedes the still-open reproducibility wording in Sections 12.6–12.7.

Module B is not yet formally closed: the five outside-retest lifecycle fields remain absent from the frozen forward archive and are accepted only as descriptive measurements pending an explicit closeout disposition. A formal Module B closeout report and full criterion-by-criterion sign-off remain outstanding. Gate 1 remains PARTIAL / OPEN; Gate 2 remains closed.


### 12.11 Corrected VPS Gate 0 inventory — 2026-11-25

The corrected read-only audit was rerun after excluding self-matches, scoping hits to their own category, and separating downloader code from provenance records. Supporting workflow [45647247070](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45647247070) completed successfully on `okxtester_private@main` commit `87e80fbb71d2ffae0d7498bf17384807aec7b356`; all workflow steps, including the optional notification, passed. Artifact ID `15039230361`, SHA-256 `1eb0fb314193bb90fba2fbf0e1d243464e27f310e43e27e38eec4ce033a058fc`.

The corrected inventory found **no candidate evidence** in the inspected VPS/project/repository roots for event data, signal timestamps, funding history, fees, source-provenance records or an execution engine. The SQLite quick check remained `ok`; the inspected database still contained one `candles` table with 2,890,411 rows and only instrument/time/OHLCV/confirmation columns. The candidate file list included `download_okx.py` and five large per-asset 1M CSVs, but the presence of a downloader script is not proof of archived source provenance or of a working Phase 3 signal/event pipeline. CSV headers and bounded candidate source/config text were scanned; large non-CSV data and binary files were not read as text.

This is scoped negative inventory evidence, not proof that resources do not exist outside the inspected roots or that the downloader is invalid. It strengthens the case that the VPS runtime currently lacks discoverable event/signal, funding, fee, provenance-record and execution-engine inputs at those inspected locations. It does **not** change Gate 0: CONDITIONAL HOLD. Required next work remains source/event timestamp integration, funding runtime integration and settlement mark policy, fee/instrument verification, and execution-engine real-input readiness. No strategy backtest is authorized.


### 12.12 Module B formal closeout and Gate 1 decision — 2026-11-25

Formal closeout report committed at `reports/phase3_breakout_lifecycle_v1_1/PHASE3_BREAKOUT_LIFECYCLE_CLOSEOUT_V1_1.md` (commit `40550c71962a503facafe5e8e62216879344bc3b`). Module B V1.1 is **ACCEPTED as descriptive lifecycle evidence**, with the five outside-retest fields explicitly limited to descriptive-only measurements because they are absent from the frozen forward archive. The report records source reproduction, 1,592-event cohort, 6,368/6,368 forward cross-check rows across 18 available fields, 23/23 synthetic tests, 6,368 complete horizon rows, ambiguity and overlap counts, and same-revision deterministic-output evidence.

Together with the previously accepted Module A rejection lifecycle closeout, the descriptive lifecycle scope in Gate 1 is now **COMPLETE**. This does not pass Gate 0 or authorize Gate 2. Gate 0 remains CONDITIONAL HOLD; Gate 2 execution-resolution research, Gate 3 entries, Gate 4 risk/management, Gate 5 engine acceptance, Gate 6 strategy PnL backtests and Gate 7 OOS validation remain closed/not authorized in sequence. Phase 1 remains paused. The next active work is Gate 0 blocker resolution only.


### 12.13 Expanded Gate 0 inventory precision and market-source provenance correction — 2026-11-25

The supporting read-only Gate 0 audit was expanded at `okxtester_private@main` commit `dba90a7cee4c4508325da16fcf0aab2f972178a4` to include generic source/config formats (`.toml`, `.yaml`, `.yml`, `.ini`, `.cfg`) and CSV headers even when filenames do not contain evidence keywords. It records the number/suffixes scanned and large non-CSV skips; CSV scanning is header-only and tolerates a UTF-8 BOM. Workflow [45648685046](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45648685046) completed successfully but surfaced a false positive: the generic word `reclaim` in unrelated `.github/workflows/safe-vps-cleanup.yml` was labelled as possible event evidence. That category result was rejected, not counted as evidence.

The event category was narrowed to explicit ledger/timestamp identifiers (`event_ledger`, `event_data`, `breakout_event`, `rejection_event`, `range_event`, `signal_event`, `event_timestamp`) at commit `2c52e8d18a4c5c53f3b484f874789cdc01df955c`. Corrected workflow [45648774228](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45648774228) completed successfully; all steps passed. It reported no candidate evidence in any of the six categories (event data, signal timestamps, funding history, fees, source provenance, execution engine), and no static content keyword hits in the expanded scan. This remains a scoped read-only inventory of the configured VPS/project/repository roots and file types; it cannot prove absence outside those roots, discover untracked runtime state beyond its inventory rules, or validate the semantic correctness of any future candidate. Artifact ID `15037889283`, SHA-256 `25e632075729b7e4a94ba6c5d8cc5f98d24eb42251c66d6527e58587ea6bc4ad`.

G0-10 documentation correction: `docs/execution_data_audit_v1.md` now explicitly distinguishes its historical local-input snapshot from the current tracked canonical source. The five files under `data/market_1m/` are tracked in the canonical Git tree. Their exact paths, byte sizes, Git blob IDs and SHA-256 values are recorded in the corrected document and Module B run metadata. This closes the documentation contradiction only; VPS-to-canonical downloader lineage, refresh controls and runtime equivalence remain unverified. No source files were changed or deleted.

Gate 0 remains CONDITIONAL HOLD. No Gate 2 execution comparison or strategy backtest is authorized.


### 12.14 Phase 3 candidate availability/source timing audit — 2026-11-25

Read-only source/timestamp audit committed at `docs/research_checkpoints/2026-11-25_phase3_candidate_availability_audit_v1.md` (commit `e3325daff6672f5aeede2ab0b47f30395ecbeb3f`). It confirms the accepted rejection lifecycle's 15-minute rejection-candle close convention (`first_strong_rejection_ts_ms + 900000`), 4H snapshot availability metadata, and the recovered breakout script's completed 15M close labels, completed 4H context, backward as-of join, and first eligible 1M bar opening at the 15M close timestamp.

A material live-causality blocker is made explicit: `research/sideways_detector_original_v1.py:classify_asset()` calculates P25/P40/P50 channel-width thresholds across the **entire feature sample** and applies them retrospectively. The historical strict/broad labels and breakout cohorts therefore remain descriptive classifications, not live-knowable regime signals. A past-only threshold/calibration policy must be separately frozen before candidate generation. Failed-breakout reversal's proposed earliest confirmation is the completed 15M return-inside close, with opposite breakout direction; this remains a candidate-definition proposal, not an accepted trading rule.

The checkpoint records a minimum candidate-record contract and seven pre-implementation decisions. G0-04/G0-05 remain OPEN / CRITICAL; no candidate generator, execution comparison or strategy backtest is authorized. This audit does not invalidate either accepted descriptive lifecycle closeout.


### 12.18 VPS downloader static semantic review — 2026-11-25

Read-only AST inspection of the VPS `download_okx.py` source is recorded in `docs/research_checkpoints/2026-11-25_phase3_vps_downloader_static_semantic_review.md`. The inspected source SHA-256 is `b2cd563b373ca613e8e26a6a08e628f76a88ad3f927e10000a084279c4f28a01`, matching the preceding file fingerprint checkpoint. Workflow run `45652223245` completed its static inspection and produced sanitized artifact `15040652836`.

The source constructs the five `{asset}-USDT-SWAP` instrument IDs, requests 1M history candles using `instId`, `bar`, and `limit`, and uses the `after` pagination cursor. The request layer has up to eight attempts, a 30-second timeout, exponential delay capped at 30 seconds, checks API response code, and returns response data. The historical loop requires nine-field rows, casts row[0] to integer timestamp, and advances backward using the oldest timestamp with a no-progress guard.

The nine-field API response is mapped positionally into SQLite: row[0] timestamp; row[1:5] OHLC; row[5] `vol`; row[6] `vol_ccy`; row[7] `vol_ccy_quote`; row[8] integer `confirm`. The schema preserves all three volume fields separately. This does not establish their units or downstream suitability. The source uses SQLite `executemany` and commits, but the exact conflict clause and export SELECT/confirmed-only predicate remain unverified because SQL placeholders were redacted in the structural report. Timestamp end-to-end conversion/serialization also remains open.

Gate 0 remains CONDITIONAL HOLD. Source snapshot fingerprint and row-to-column mapping are identified, but historical acquisition-version lineage, exact CSV projection/filter, SQLite conflict/update policy, volume units, timestamp end-to-end semantics, and canonical Git snapshot byte identity remain unresolved. No candidate generation, Gate 2 execution comparison or PnL backtest is authorized. The inspection was static only: no downloader execution, OKX API request, database query/write, VPS modification, service change or cleanup.


### 12.19 VPS downloader SQL, update and CSV export semantics — 2026-11-25

A second read-only AST pass preserved sanitized SQL structure and completed the VPS downloader source review. Checkpoint: `docs/research_checkpoints/2026-11-25_phase3_vps_downloader_sql_export_update_semantics_v1.md`. Supporting workflow [45654166874](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45654166874) completed successfully on `okxtester_private@main` commit `7cbd0b171affbaa31dd4f437f35ccb114e5597ad`; artifact `15042235920`, SHA-256 `a09bba18e44e5e48c52bde379ba92d39cd0714703ee4d0f7c7646ddda63f3e3a`. The inspected VPS downloader SHA-256 remains `b2cd563b373ca613e8e26a6a08e628f76a88ad3f927e10000a084279c4f28a01`.

The exact SQLite insert uses `ON CONFLICT(inst_id, ts) DO UPDATE` and replaces OHLCV, all three volume fields, and `confirm` on a duplicate key. Therefore the VPS database is a mutable latest-state store, not an immutable download ledger; a later response can update a previously stored candle. The exact export query selects `ts, open, high, low, close, vol, vol_ccy, vol_ccy_quote, confirm`, filters to the requested instrument, `confirm=1`, and `ts>=START_MS`, and orders by timestamp ascending. The timestamp is retained as an integer without conversion to seconds; gap checks use 60,000-unit one-minute intervals. The raw database count is separately reported from the confirmed/start-bounded CSV count.

This closes the downloader source-code understanding items for the conflict/update clause and export projection/filter. It does not prove runtime database contents, immutable history, current VPS CSV byte identity with canonical Git data, timestamp provenance beyond source/API semantics, or volume-unit suitability. Gate 0 remains CONDITIONAL HOLD; no candidate generation, Gate 2 execution comparison, strategy PnL backtest, or Phase 1 handoff is authorized. Inspection was static only; no VPS data or services were changed.


### 12.20 VPS downloader start boundary and exact CSV headers — 2026-11-25

A further read-only AST extraction captured safe module constants and the exact CSV header list. Supporting workflow [45654783334](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45654783334) completed successfully on `okxtester_private@main` commit `39f144b9549fa82041380208adb083d5e76530c3`; artifact `15040529786`, SHA-256 `d8075dba2d6d3685583fb634b3b24e65fef67c2564d128594741ed51ec1fd92c`. The downloader source fingerprint remained `b2cd563b373ca613e8e26a6a08e628f76a88ad3f927e10000a084279c4f28a01`.

The downloader's configured start is `2025-10-20 00:00:00 UTC`, converted to milliseconds by `int(START.timestamp() * 1000)`. Its exact CSV header order is `ts, open, high, low, close, vol, volCcy, volCcyQuote, confirm`. The two API volume headers map positionally to SQLite's `vol_ccy` and `vol_ccy_quote` columns. The start boundary matches the first timestamp in the separate five-asset funding manifest, but does not by itself prove the first market-candle timestamp or VPS-to-canonical file identity. Full details are appended to the downloader SQL/export checkpoint.

Gate 0 remains CONDITIONAL HOLD. This is source-constant evidence only; no VPS data, services, or files were changed.


### 12.21 VPS market CSV snapshot and SQLite confirmation reconciliation — 2026-11-25

A metadata-only, read-only audit of the five actual VPS exports is recorded in `docs/research_checkpoints/2026-11-25_phase3_vps_market_csv_snapshot_audit_v1.md`. Supporting workflow [45655914596](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45655914596) completed successfully on `okxtester_private@main` commit `01110f9a8e9e5e61d0db4271a3220a6aa2fa8250`; artifact `15042212515`, SHA-256 `3fe4e98476f906435ef3a6e383a0fdea5389d1a29222cdfdd9102d9c578bfd45`. The workflow streamed CSV metadata and queried SQLite in read-only mode; it uploaded no raw market data.

All five VPS exports have the expected nine-column header and begin at 2025-10-20 00:00 UTC. Exported row counts are BTC 578,022; ETH 578,051; SOL 578,080; DOGE 578,111; AVAX 578,141. No duplicate or out-of-order timestamps, malformed rows, invalid timestamps, invalid OHLC, or invalid volume fields were found. The CSV end timestamps differ across assets (BTC 09:41, ETH 10:10, SOL 10:40, DOGE 11:10, AVAX 11:40 UTC on 2026-11-25), so this snapshot still needs explicit cross-asset timestamp-set reconciliation.

SQLite contains 2,890,411 rows. Per-instrument CSV row counts exactly equal the SQLite counts where `confirm=1`. There are six `confirm=0` rows: one latest incomplete row for each asset, plus a historical SOL row at 2026-08-28 08:30 UTC. That historical SOL row exists in SQLite but is excluded by the confirmed-only CSV predicate, creating the single internal one-minute gap between 08:29 and 08:31 UTC. It must not be imputed or silently relabelled. A narrow current-OKX endpoint check is required to determine whether this historical flag is stale.

The monitor run [45647566750](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45647566750) had reported 5/5 download completion and no running downloader process at 15:39 UTC. The VPS export is a distinct, later, nine-column snapshot than the earlier canonical Git market dataset; do not overwrite the canonical snapshot or treat the file hashes as directly comparable across different schemas/windows.

Gate 0 remains CONDITIONAL HOLD. Next: verify the historical SOL confirmation flag against the current public OKX history-candles response, then perform full five-asset timestamp alignment and source reconciliation. No VPS data was changed; no candidate generation, Gate 2 execution comparison, strategy PnL backtest, or Phase 1 handoff is authorized.


### 12.22 Historical SOL non-confirmed candle verified against current OKX API — 2026-11-25

The historical SOL timestamp responsible for the single internal gap in the confirmed-only VPS CSV was checked against the current public OKX history-candles endpoint. Supporting workflow [45656418316](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45656418316) completed successfully on `okxtester_private@main` commit `48c93964070bbf5634291872dc38e886f4771ce8`; artifact `15042463198`, SHA-256 `832935bdd17e86a412fcb64135cbb4d30ada0f79b50c88db4aaec8627b3d6081`.

For SOL-USDT-SWAP at 2026-08-28 08:30:00 UTC (`1787905800000` ms), the API returned the exact row with HTTP 200 / API code 0 and `confirm=0`. OHLC, `vol`, `volCcy`, and `volCcyQuote` all matched the read-only SQLite row exactly; SQLite also had `confirm=0`. The gap in the confirmed-only CSV is therefore consistent with the exchange's current response and the downloader's `confirm=1` export filter. It is not a local missing row or a demonstrated downloader/export mismatch.

The reason the exchange still marks this old candle unconfirmed is unknown. Preserve the source flag; do not relabel, impute, or modify the VPS row. The checkpoint's disposition is updated accordingly. Gate 0 remains CONDITIONAL HOLD; cross-asset timestamp alignment and the remaining source/execution readiness blockers remain open.


### 12.23 VPS five-asset timestamp-set alignment — 2026-11-25

The explicit streaming timestamp-set comparison is recorded in `docs/research_checkpoints/2026-11-25_phase3_vps_market_csv_snapshot_audit_v1.md`. Supporting workflow [45656654156](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45656654156) completed successfully on `okxtester_private@main` commit `93dd76ff5340e6d1a84d7c7ac1c7131f3eef48c5`; metadata-only artifact `15042707158`, SHA-256 `cd9538989b3a2bd97fd62c459844f421ad2ddfd5944e6b39792a89ed03fa446b`.

The five VPS CSVs have a 578,021-timestamp intersection from 2025-10-20 00:00 UTC through 2026-11-25 09:41 UTC. Their union contains 578,141 timestamps; 120 timestamps lie outside the intersection. Per-asset non-common counts are BTC 1, ETH 30, SOL 59, DOGE 90, AVAX 120. These differences are fully explained by the historical SOL 2026-08-28 08:30 UTC candle that the exchange currently returns with `confirm=0`, plus staggered per-asset final timestamps. The common intersection therefore retains one explicit one-minute hole; no timestamp was imputed.

This completes the timestamp-set characterization of the current VPS snapshot, not its adoption as the canonical research source. It remains a later, separately structured snapshot and still requires OHLCV-level reconciliation with canonical Git data and a versioned source-use decision. Gate 0 remains CONDITIONAL HOLD; no candidate generation, Gate 2 execution comparison, strategy PnL backtest, or Phase 1 handoff is authorized.


### 12.24 Canonical Git vs VPS OHLCV and volume-unit reconciliation — 2026-11-25

The full five-asset overlap comparison is recorded in `docs/research_checkpoints/2026-11-25_phase3_vps_canonical_ohlcv_reconciliation_v1.md`. Supporting workflow [45657820585](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45657820585) completed successfully on `okxtester_private@main` commit `0b798e4def1bd58ff3dbc1612c53fc0e5a986cd0`; artifact `15044456441`, SHA-256 `defe522a466fee197dc36a42cc08889dbc7f16d76468703b5d99771a1e5278e0`. Canonical files were pinned to `okxtester@d7502306e89b0b78980eb9e3c8a39570b3b05966`; both canonical and VPS file hashes matched their recorded manifests.

Every matched timestamp has exact Decimal OHLC equality across all five assets. Matched counts: BTC 569,125; ETH 569,125; SOL 569,125; DOGE 569,126; AVAX 569,127. No OHLC mismatch or non-monotonic timestamps were found. Canonical-only timestamp count is zero for BTC, ETH, DOGE, AVAX and one for SOL: 2026-08-28 08:30 UTC, the known exchange-returned `confirm=0` row that the confirmed-only VPS export excludes. That SOL row's canonical OHLC and volume match the read-only SQLite row.

Crucially, canonical Git `vol` equals VPS `volCcy` exactly on every matched timestamp across all five assets. OKX's official V5 candle schema defines derivative `vol` as contract quantity, `volCcy` as base-currency quantity, and `volCcyQuote` as quote-currency quantity. Thus canonical Git `vol` is base-currency volume, not contract count. This resolves the generic volume-field ambiguity for this dataset pair. The execution-data audit documentation has been updated to require explicit volume-unit labels and normalization for cross-asset volume features.

The VPS snapshot starts earlier and ends later than the canonical Git snapshot; it is not a replacement or byte-identical copy. Exact overlap-value equality does not recover the missing contemporaneous hashes of original Termux inputs or close full upstream acquisition provenance. Preserve both snapshots separately. Gate 0 remains CONDITIONAL HOLD; no candidate generation, Gate 2 execution comparison, strategy PnL backtest, or Phase 1 handoff is authorized.


### 12.25 Full-window public funding mark-price coverage — 2026-11-25

The full audit is documented in `docs/research_checkpoints/2026-11-25_phase3_full_window_mark_price_coverage_audit_v1.md`. It uses the committed PASS funding coverage manifest (SHA-256 `59c08bb34ac82e00e60066dad7e50d0cc62b4097a3580e186251a6c23de67c7e`) to reconstruct the verified 1,188 funding timestamps per asset for 2025-10-20 00:00 UTC through 2026-11-19 16:00 UTC. Public OKX 4H historical mark candles matched all 5,940 funding timestamps exactly: 2,375 candles per asset, all confirmed, zero gaps, zero missing event-time candles. A 60-point 1M mark-candle sample also returned 60/60 exact rows; the 1M mark open equalled the 4H mark open exactly at every sample point.

The VPS run compared all 5,940 events with the full VPS 1M trade dataset. An independent hosted-runner run against canonical Git data reproduced identical mark-candle coverage and 1M cross-resolution sample values; it had 1,185/1,188 trade-candle matches per asset because canonical Git data excludes three start/end boundary events. Pooled mark-4H-open versus trade-1M-open difference had mean absolute 0.650 bps (p05 -2.073, p95 +1.072, p99 +2.122). Mark-4H-open versus trade-1M-close had mean absolute 7.514 bps (p05 -16.217, p95 +15.428, p99 +29.380; observed maximum +363.923 bps). This supports the 4H mark-candle open at the exact funding timestamp as the best-supported public proxy candidate, not as an exact settlement mark.

Main audit run [45659424729](https://github.com/islamomanpk-boop/okxtester/actions/runs/45659424729) passed on commit `fc1e030d95a1c4cbd6a4ca4c46b3640d2d152ef4`, artifact `15043858498`, SHA-256 `632501e666f91c4b7d5b3f88a0345077d986923d308624be874bf370c1250dea`. VPS audit run [45659811546](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45659811546) passed on workflow commit `2d44491649408d89f9c370ca32ed49b5138eaec1`, artifact `15045165371`, SHA-256 `55f1330f735323b1353ca424ee101090bab7f9754432d7fb0858a172c89a76f5`. Synthetic helper tests [45659424766](https://github.com/islamomanpk-boop/okxtester/actions/runs/45659424766) passed.

Recommended but not yet accepted: add a clearly labelled `mark_candle_open_proxy` mode, retain `candle_close_proxy` as a sensitivity comparator, and keep `exact` mode fail-closed without an independently verified settlement mark. No engine mode was changed. The account-bills `px` field for funding-fee bill subtypes 173/174 remains the best candidate for independent realized-settlement validation; no production account bills were accessed. G0-03/G0-09 remain OPEN, Gate 0 remains CONDITIONAL HOLD, and Phase 3 strategy PnL backtests remain unauthorized.


### 12.26 Versioned public mark-price candidate snapshot archived — 2026-11-25

The 5,940-row event-time 4H mark-price dataset from Section 12.25 has been committed to `data/funding_mark_price_proxy_candidate_v1/`:
- CSV: `mark_price_at_funding_4h.csv`
- SHA-256: `22e2894a8c467777f9ee90d5824deaf243a8b3d6e44ebff7f7d33b3e88c4cc82`
- Git blob SHA-1: `7fa9f40cf189193fcd855578f5b7d89600e86e08`
- Size: 396,308 bytes; 1,188 rows per asset; all confirmed.
- Commit: `adaf25d7a27c1e01def1a14a011c99be99186c67`.
- README and manifest are committed alongside the CSV.

The snapshot hash was independently reproduced byte-for-byte by the hosted-runner and VPS-runner audits. The manifest explicitly records `exact_settlement_mark_verified=false`, `funding_proxy_policy_accepted=false`, and `engine_mode_changed=false`. This is an additive candidate research input only; it does not change the current execution engine, close G0-03/G0-09, or authorize PnL backtests.


### 12.27 G0-05 independent source identity, causal disposition and lifecycle verification — 2026-11-28

Step 22 is complete. The independent standard-library verifier at `research/phase3_g0_05_independent_source_verification_v1.py` imports neither the canonical candidate contract nor the primary source-audit implementation. Final workflow [46148537294](https://github.com/islamomanpk-boop/okxtester/actions/runs/46148537294) completed successfully on `price-action-v1` commit `8744a1981237f3aabfe73bacf3cc8bdfa5bb295f`. Evidence artifact `15264717673` (`phase3-g0-05-source-audit-46148537294`) has ZIP SHA-256 `865c8a1a5cf0fc2e0ce9a85df14200d64054738c063275f7ce675d471af48974`.

Independent results:
- Rejection: 1,154 physical identities / 1,992 nested cohort memberships; 1,083 eligible, 31 rejected, 40 expired. The independent check rebuilt source identities, memberships and causal dispositions; accepted Module A cluster IDs remain verified by the primary audit rather than independently re-clustered here.
- Breakout: all 2,861 raw crossings reconcile exactly once; P25/P40 causal flags and dispositions independently recomputed; 1,037 half-open 12-hour interval clusters rebuilt from raw 1M timestamps (BTC 220, ETH 201, SOL 212, DOGE 193, AVAX 211); 1,038 eligible and 1,823 rejected.
- Failed breakout: 1,592 Module B cohort rows collapse to 932 physical identities; all 932 source links and causal-source-cohort inheritance reconcile; the strict half-open 12-hour lifecycle is checked. One observed return-inside exactly at +12h is excluded from canonical confirmation. Final dispositions: 735 eligible, 30 rejected, 167 expired.
- Across the three source-only ledgers: 4,947 rows, 2,856 eligible, 1,884 rejected and 207 expired. These are source disposition rows, not 4,947 independent physical events.

The complete evidence, scope and limitations are recorded in `docs/research_checkpoints/2026-11-28_g0_05_independent_source_verification_closeout_v1.md`.

**Gate boundary:** Step 22 completion does not close G0-05 or Gate 0. The source-only ledgers are not canonical candidate rows; real candidate IDs and failed-breakout source candidate IDs remain unmaterialized. The 60-field contract has synthetic validation only. G0-05 remains OPEN / CRITICAL, Gate 0 remains CONDITIONAL HOLD, and Gate 2+ / strategy PnL backtests remain unauthorized. The next safe task is a read-only pre-generation review reconciling the older field-mapping matrix with the later frozen field-value decisions and confirming family-specific nullability/identity rules before any separately approved canonical build.


### 12.28 G0-05 pre-generation contract review and family-specific source semantics — 2026-11-28

The read-only pre-generation review compared `CANONICAL_REQUIRED_FIELDS`, the canonical serializer and the field-mapping matrix. All 60 required fields are present exactly once in the serializer, with no missing or extra keys; the matrix explicitly covers all 60 fields after adding the grouped overlap-window and NOT_APPLICABLE invalidation mappings.

The review identified that the row validator previously accepted any globally allowed source-reconciliation status/cardinality combination for any family. The validator now enforces:
- Rejection: `EXACT_PHYSICAL_EVENT_COLLAPSE` / `ONE_PHYSICAL_EVENT_TO_ONE_OR_TWO_COHORT_ROWS`, BROAD_P40 membership, one or two source cohort IDs.
- Breakout: `EXACT_SOURCE_MATCH` / `ONE_RAW_CROSSING_TO_ONE_DISPOSITION`, exactly one raw source row ID.
- Failed breakout: `EXACT_LINKED_SOURCE_BREAKOUT` / `ONE_FAILED_BREAKOUT_TO_ONE_SOURCE_BREAKOUT`, one or two cohort IDs plus exact source-breakout linkage/inheritance.

Contract commit `e1affcb1ed585546e181fb4ab7332f0c844f4d45`; tests commit `a2479ed6496f7e698c0f43d940573f7f77cc152f`. Push-triggered synthetic workflow [46149074209](https://github.com/islamomanpk-boop/okxtester/actions/runs/46149074209) completed successfully: **193/193 tests passed**.

**Pre-generation contract review: PASS for these static mapping and family-specific validator checks. Canonical build: HOLD — not authorized.** No real candidate IDs or canonical candidate rows have been generated. G0-05 remains OPEN and Gate 0 remains CONDITIONAL HOLD. The next step requiring project-owner authorization is a separately scoped real canonical candidate/disposition build and real-row validation/artifact review; this does not authorize execution simulation, Gate 2+, strategy PnL backtesting or live trading. Full details and independent-verifier limitations are in `docs/research_checkpoints/2026-11-28_g0_05_independent_source_verification_closeout_v1.md`.


### 12.29 Owner-authorized real G0-05 canonical candidate ledger — 2026-11-28

The project owner explicitly approved real canonical candidate/disposition generation. Normal push-triggered workflow [46149804561](https://github.com/islamomanpk-boop/okxtester/actions/runs/46149804561) succeeded on commit `26ac706767d3f9b490cfa2b8250c13417f46b356`. Artifact `phase3-g0-05-canonical-candidate-ledger-46149804561`, ID `15265550848`, ZIP SHA-256 `e66ea4b16811d158a9b86dfb90113be13cc5fccfc89f1c42b5330fba294456da` (2,587,810 bytes).

The corrected workflow reverified the frozen G0-04 archive, reran the primary source audit and independent source identity/lifecycle verifier, then generated and validated 4,947 real canonical records with exactly 60 fields each. Family counts: SUPPORT_REJECTION 558; RESISTANCE_REJECTION 596; BREAKOUT_CONTINUATION 2,861; FAILED_BREAKOUT_REVERSAL 932. Aggregate dispositions: 2,856 eligible, 1,884 rejected, 207 expired, 0 censored. Rejection: 1,083/31/40 eligible/rejected/expired; breakout: 1,038/1,823/0; failed breakout: 735/30/167. All deterministic IDs, unique family/source identities, full record/ledger checks and 932/932 failed-breakout source-candidate links passed.

Canonical output hashes:
- JSONL `202c44f456af021b9ec8cc642e82c349f4858baadb04bcdb2342973cb752db14`
- CSV `eca9f326bc44a74ba9631bc6b5d4a6c7b5691fea6b59c7031976f7fd7f5ff1a5`

The first real-row attempt exposed a real-data mapping issue: absent historical cohort membership was emitted as the sentinel `NONE`, but the canonical schema expects an empty list. The source mapper was corrected; the successful run reran all upstream checks and the canonical build. No ledger was emitted by the failed attempt.

Detailed checkpoint: `docs/research_checkpoints/2026-11-28_g0_05_canonical_candidate_ledger_build_v1.md`.

**Gate status:** the real canonical build and real-row validation step is complete. G0-05 remains pending final read-only post-build evidence review before formal closure. Gate 0 remains CONDITIONAL HOLD; funding/settlement mark, fees/instrument assumptions, standalone sizing, contract rounding, stop-gap risk and execution-engine acceptance remain separate blockers. No execution simulation, orders, fills, PnL, strategy comparison, Gate 2+ or live trading was performed or authorized.


### 12.30 Final G0-05 canonical ledger and independent post-build review — 2026-11-28

The authoritative final workflow is [46150045661](https://github.com/islamomanpk-boop/okxtester/actions/runs/46150045661), SUCCESS on commit `19a6325780693696890f9f3493a713702e8a8f7f`. It reran the pinned G0-04 ZIP verification, primary source audit, independent source identity/lifecycle verifier, real canonical build/full validator and a separate independent post-build reviewer.

Artifact: `phase3-g0-05-canonical-candidate-ledger-46150045661`, ID `15265023491`, ZIP SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935` (2,588,629 bytes). Complete source manifest ID: `8458ca73f07db7d3ff4517123dd0d6b33acb39e99174ecd39056b585a9988c82`.

Final ledger: 4,947 real records, exactly 60 fields each. Family totals: SUPPORT_REJECTION 558; RESISTANCE_REJECTION 596; BREAKOUT_CONTINUATION 2,861; FAILED_BREAKOUT_REVERSAL 932. Dispositions: 2,856 eligible, 1,884 rejected, 207 expired, 0 censored. All candidate IDs recomputed deterministically; family/source identities unique; full row and ledger validators passed; all 932 failed-breakout links/inherited fields passed.

Independent post-build reviewer status: `G0_05_POST_BUILD_EVIDENCE_REVIEW_PASS`. It independently checked the 60-field shape, JSONL/CSV semantic equivalence, canonical output hashes, source-manifest identity, source-to-canonical exact-once reconciliation, deterministic candidate IDs, disposition totals, and all 932 failed-breakout source links and inherited fields.

Canonical file hashes:
- JSONL: `387d376bc269587de6fb48686641cd27e885a2d3bd6c6a8ae96a9a9dd61333d8`
- CSV: `325c714e5923612a711d18a855d1540e1f59b27d26d65636ebabd7578c81bb43`

Detailed checkpoint: `docs/research_checkpoints/2026-11-28_g0_05_independent_source_verification_closeout_v1.md`; dedicated build checkpoint: `docs/research_checkpoints/2026-11-28_g0_05_canonical_candidate_ledger_build_v1.md`.

**Technical disposition:** G0-04 is ACCEPTED. G0-05 implementation, real canonical generation, full validation and independent post-build review are technically complete and READY FOR FORMAL CLOSEOUT. The project owner authorized generation; formal G0-05 acceptance has not yet been recorded and should not be inferred. Gate 0 remains CONDITIONAL HOLD due to independent funding/settlement-mark, fee/instrument, sizing/rounding/gap-risk and execution-engine acceptance blockers. No execution simulation, orders, fills, PnL, Gate 2+ or live trading was performed or authorized.


### 12.31 G0-05 technical acceptance — 2026-11-28

G0-05 is now **ACCEPTED — TECHNICAL CLOSEOUT COMPLETE** under `docs/research_checkpoints/2026-11-28_g0_05_acceptance_decision_v1.md`. The disposition is an assistant technical acceptance based on the owner's explicit canonical-build authorization and complete source, real-row and independent post-build evidence; it is not a human reviewer sign-off.

Accepted scope: frozen source provenance and causal dispositions; three-family source-to-canonical reconciliation; 4,947 real records with exactly 60 required fields; deterministic IDs and uniqueness; full canonical row/ledger validation; 932/932 failed-breakout source links and inheritance; independent post-build review of JSONL/CSV equivalence, output hashes, source-manifest identity, exact-once reconciliation and dispositions.

Final evidence remains workflow [46150045661](https://github.com/islamomanpk-boop/okxtester/actions/runs/46150045661), artifact ID `15265023491`, ZIP SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`.

**Gate 0 remains CONDITIONAL HOLD — not passed.** G0-03 real-input funding/settlement-mark acceptance, G0-07 standalone sizing/rounding/gap risk, G0-08 fee/instrument assumptions and G0-09 exact settlement-mark/execution-engine readiness remain separate blockers. Gate 2+, strategy PnL backtests, orders, fills, execution simulation and live trading remain unauthorized.


### 12.32 G0-03 funding contract integration progress — 2026-11-28

Added standalone/portfolio funding arithmetic parity tests and a read-only local real-input integration harness that exercises the production funding loader and contract validator. It verifies the actual five CSV hashes against the archived manifest, exact scheduled settlement rows, cross-asset timestamp equality, and entry-exclusive/exit-inclusive trade-window boundaries without running trades or calculating PnL.

Funding/execution workflow [46150715018](https://github.com/islamomanpk-boop/okxtester/actions/runs/46150715018) passed **90/90 tests**. New files: `src/test_funding_engine_parity.py`, `src/audit_funding_contract_integration.py`, `src/test_funding_contract_integration.py`. The local integration command and output contract are in `docs/research_checkpoints/2026-11-28_g0_03_funding_contract_integration_v1.md`.

**G0-03 remains PARTIALLY CLOSED / ACCEPTANCE OPEN** until the new harness is run against the user's local Termux CSVs and the resulting JSON is reconciled. The actual files are not in GitHub; synthetic CI does not replace that run. The current production loader uses the explicitly labelled `candle_close_proxy`; exact settlement mark-price fidelity remains a separate blocker. No strategy PnL or real-input trade simulation was performed.


### 12.33 G0-07 standalone cost-aware sizing alignment — 2026-11-28

A focused engineering correction aligns standalone single-trade sizing with the existing portfolio allocator's planned stop-risk cost model.

Changes on commit `8bcc79ab32cb24b6647330baf429f97325768b1f`:
- Added a shared `calculate_cost_adjusted_risk_per_unit` helper in `src/execution_engine.py`.
- Standalone sizing now reserves for adverse entry/stop-exit slippage and taker fees on both legs before deriving risk-based quantity.
- The portfolio backtester now calls the same helper rather than maintaining a duplicate formula.
- Added long/short cost-model tests and an integration test asserting identical standalone/portfolio quantities for the same entry, stop, fee and slippage assumptions.
- Updated `docs/execution_engine_v1.md` to describe the cost-adjusted model and its limits.

Funding/execution workflow [46154849952](https://github.com/islamomanpk-boop/okxtester/actions/runs/46154849952) completed SUCCESS on the same commit. Compilation and every workflow test step passed, including standalone execution-engine and portfolio backtester tests.

**G0-07 remains OPEN.** This closes only the standalone-versus-portfolio planned-cost sizing mismatch. It does not quantify empirical or stress-scenario stop-gap loss, apply exchange lot/tick/minimum-quantity rounding, or establish a maximum-loss guarantee. Contract rounding depends on verified G0-08 instrument metadata. The current sizing model remains a planned-stop estimate; gap-through-stop losses can exceed the nominal risk budget.

No strategy execution simulation, orders, fills, PnL backtest, or phase transition was performed.

### 12.34 G0-03 real Termux funding integration reconciliation — 2026-11-28

The user ran the read-only real-input integration harness locally in Termux against the actual five funding CSVs and archived manifest. Result: **`REAL_FUNDING_INPUT_CONTRACT_INTEGRATION_PASS`**. The production loader and fail-closed funding contract validated 5,940 rows (1,188 per asset) across AVAX, BTC, DOGE, ETH and SOL; all five assets share the same 1,188 scheduled timestamps; the entry timestamp is excluded and exit timestamp included. The user verified the saved JSON report; SHA-256: `557f59fd4c2aa1588ef0716aca4ed3411c6bc1f19b6702a93336a6ace2067e70`.

This completes the previously pending local real-input harness/reconciliation subtask. It does **not** verify exact OKX settlement mark prices: the report explicitly records `candle_close_proxy`, `exact_mark_price_available=false` and `exact_settlement_mark_price_verified=false`. No strategy PnL or trade simulation was performed; source CSVs and JSON report remain local and were not uploaded. Full scope and reproduction are in `docs/research_checkpoints/2026-11-28_g0_03_real_termux_funding_integration_reconciliation_v1.md`.

**Gate boundary:** G0-03's real-input integration subtask = PASS; overall G0-03 acceptance remains OPEN pending exact settlement-mark/funding-policy resolution and remaining gate-level reconciliation. G0-09 remains OPEN; Gate 0 remains CONDITIONAL HOLD. No Gate 2+, strategy PnL backtest, execution simulation, orders, fills or live trading is authorized.


### 12.35 G0-07 historical stop-gap risk audit — 2026-11-28

Added a read-only five-asset historical opening-gap audit, a synthetic stress grid and fail-closed synthetic tests. Successful workflow [46157300415](https://github.com/islamomanpk-boop/okxtester/actions/runs/46157300415) completed on the branch; the stop-gap audit passed 12 unit tests, the standalone execution engine passed 17 tests, and the portfolio backtester passed 20 tests. New long/short gap-fill tests confirm both engines fill beyond the stop at the worse opening price plus adverse slippage.

The audit analyzed 2,844,994 positive-volume candle-to-candle transitions over 2025-10-20 through 2026-11-19. At a hypothetical 0.05% stop distance it found 18 long and 30 short open-through-stop events; at 0.10% it found one long and one short event; at 0.15% and wider it found none. The largest observed opening jump was 13.1281 bps on SOL. Synthetic scenarios separately show how extra gap beyond a stop can multiply planned price risk (e.g. a 0.25% stop plus a 0.25% extra gap = 2R, plus a 1% extra gap = 5R).

**Full-file provenance limitation:** the 53.86%–58.47% statistic measures transitions where the next candle's open exactly equals the previous candle's close; it does not compare adjacent opens. The independent 35/35 OKX V5 sample match confirms that this continuity pattern is consistent with sampled native OKX candles and is not evidence by itself of synthetic stitching. The repository commit introducing the five CSVs, `966a23843d8bad6bc79e3ea48c56edcace9e3a5d`, added only the CSV files; the original full-file acquisition/normalization manifest remains undocumented. The observed gap counts are **PRELIMINARY ONLY** until full-file provenance is documented or independently certified.

Artifact ID `15268555549`; ZIP SHA-256 `e9b622a3b4d7aafdc5edb8aa8fc059640e86a778dc2f68b60293db602f2e8dbf`; JSON report SHA-256 `5262b452e72c9cd1765c9b8576a5fcfaa11bb22b8d81058f46e7d75e0252800c`. Full method, per-file hashes, counts and limitations are in `docs/research_checkpoints/2026-11-28_g0_07_historical_stop_gap_risk_audit_v1.md`.

**G0-07 remains OPEN.** Remaining work includes source-provenance verification, real stop-order liquidity/slippage/trigger limitations, and exchange contract rounding after G0-08 metadata is verified. The audit does not establish a maximum-loss guarantee. Gate 0 remains CONDITIONAL HOLD. No strategy PnL, execution simulation, orders, fills, Gate 2+ or live trading was performed or authorized.


### 12.36 G0-07 OKX public OHLCV source sample verification — 2026-11-28

Added a read-only public-API source sample verifier. Seven samples per asset (35 total) were compared with OKX V5 history-candles: **35/35 OHLC matches and 35/35 CSV volume matches to OKX volCcy (base-currency volume)**. No API errors occurred. CSV volume matched OKX contract volume only for SOL and AVAX in the sample; it did not match contract volume for BTC, ETH or DOGE. The CSV vol field must therefore be treated as base-currency volume, not contract count, for the verified samples.

The 53.86%–58.47% exact previous-close/next-open continuity rates are consistent with sampled OKX candles and are not, by themselves, evidence of synthetic stitching. This metric does not compare adjacent opens. The sample check strongly supports OKX as the source but is not full-file certification; the original acquisition/normalization manifest remains undocumented.

Successful workflow [46157813117](https://github.com/islamomanpk-boop/okxtester/actions/runs/46157813117); artifact ID `15267999478`; combined ZIP SHA-256 `9deaae351954f7046c42e4a189cef8a7f61b68bbfb09371aaa18f3cee14ea76d`; source verification JSON SHA-256 `346b81ad2beb3f82848ff47b1516be9d382b2f8dc12613c3e0108cbafc7de4e8`. Full evidence is in `docs/research_checkpoints/2026-11-28_g0_07_okx_source_sample_verification_v1.md`.

**G0-07 remains OPEN** pending actual stop-order execution risk assumptions and exchange-specific sizing/rounding work after G0-08 metadata verification. Gate 0 remains CONDITIONAL HOLD; no strategy PnL, execution simulation, orders, fills, Gate 2+ or live trading is authorized.


### 12.37 G0-07 stop-trigger reference and execution-model review — 2026-11-28

The stop-gap audit's continuity metric was renamed in commit `1ecf70f0b7771b5906934b00f8373cd8ad12c2ad` to explicitly describe previous-close-to-next-open equality. The corrected report uses `exact_close_to_next_open_*` and `exact_active_close_to_next_open_*`; it no longer labels these values as adjacent opens. The full workflow [46159298047](https://github.com/islamomanpk-boop/okxtester/actions/runs/46159298047) completed SUCCESS, including all stop-gap tests, the five-asset audit, 35-row OKX source comparison and all existing funding/execution/portfolio test suites.

Corrected artifact: `g0-07-stop-gap-and-source-verification-v1`, ID `15268323536`, ZIP SHA-256 `30b87233aac3c06f52f68407cd698a6fb1e523e41e19311c475d8dc687c15397`. Report status remains `UNVERIFIED_FULL_FILE_PROVENANCE`; the 35-row source check is positive sample evidence, not full-file certification.

Historical open-through-stop results remain unchanged: 48 events at the 0.05% hypothetical stop distance (18 long, 30 short), 2 at 0.10% (one each direction), and none at 0.15% or wider. The maximum observed gap-loss multiple across the tested cases was 2.6256R on SOL short at a 0.05% stop (3 events); DOGE long reached 2.5163R (3 events); AVAX short had the highest count at 23 events and a 1.7050R maximum. These are candle-open proxies, not actual exchange stop fills or tail guarantees.

**Execution-model review:** `src/execution_engine.py` and `src/portfolio_backtester.py` currently evaluate stops using one-minute OHLC highs/lows and handle a gap using the next candle open plus a configured fixed slippage assumption. The source candles are last-trade OHLC; no explicit `triggerPxType` policy exists in the engine. This is an implicit last-price candle model, not a verified OKX stop-order emulator. The fee and slippage inputs are required configuration values; no calibrated universal slippage value is established.

OKX's current API documentation exposes `last`, `index` and `mark` trigger references for derivatives; `last` is the default, while the documentation describes mark as the wick-resistant recommended reference for derivatives. A triggered order can submit a market order using `orderPx=-1` (or `slOrdPx=-1` for a stop-loss). Trigger price and eventual fill price are distinct. The public order-book REST endpoint is refreshed about every 50 ms, but it returns a current snapshot, not a historical order-book archive. Therefore spread, historical depth, latency, market impact and actual stop-market slippage remain unmeasured.

Official references:
- OKX algo/trigger order API: https://www.okx.com/docs-v5/en/#order-book-trading-algo-trading-post-place-algo-order
- OKX order-book API: https://www.okx.com/docs-v5/en/#order-book-trading-market-data-get-order-book

**Next safe G0-07 work:** explicitly decide whether the model is intended to represent last-price-triggered stops or mark/index-triggered stops. If mark/index is selected, obtain matching historical trigger-reference candles and validate the stop path against them before changing the engine. If last is retained, document it as a deliberate modeling scope rather than an implicit default. Separately define evidence-backed spread/depth/slippage stress assumptions; do not infer historical fills from current order-book snapshots.

G0-07 remains OPEN pending stop-trigger policy, real execution-cost evidence/stress assumptions, and contract rounding after G0-08 instrument metadata. Gate 0 remains CONDITIONAL HOLD. No strategy PnL, execution simulation, orders, fills, Gate 2+ or live trading was performed or authorized.


### 12.38 G0-08 current public instrument metadata snapshot — 2026-11-28

Added a read-only public OKX V5 instrument metadata audit for BTC, ETH, SOL, DOGE and AVAX USDT perpetual swaps. The validator and snapshot workflow [46159574942](https://github.com/islamomanpk-boop/okxtester/actions/runs/46159574942) completed SUCCESS. All five records passed exact instrument identity, live state, linear contract type, USDT settlement, base-currency contract value, positive tick/lot/minimum sizes and minimum-size/lot-step consistency. No API errors occurred.

Current snapshot (capture time 2026-11-28 15:23:07.736–15:23:09.254 UTC):

| Instrument | ctVal | ctMult | tickSz (USDT) | lotSz (contracts) | minSz (contracts) | min base units | maxMktSz / maxStopSz (contracts) | groupId |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BTC-USDT-SWAP | 0.01 BTC | 1 | 0.1 | 0.01 | 0.01 | 0.0001 BTC | 35,000 / 35,000 | 4 |
| ETH-USDT-SWAP | 0.1 ETH | 1 | 0.01 | 0.01 | 0.01 | 0.001 ETH | 90,000 / 90,000 | 4 |
| SOL-USDT-SWAP | 1 SOL | 1 | 0.01 | 0.01 | 0.01 | 0.01 SOL | 39,000 / 39,000 | 4 |
| DOGE-USDT-SWAP | 1,000 DOGE | 1 | 0.00001 | 0.01 | 0.01 | 10 DOGE | 24,000 / 24,000 | 4 |
| AVAX-USDT-SWAP | 1 AVAX | 1 | 0.001 | 0.1 | 0.1 | 0.1 AVAX | 27,000 / 27,000 | 4 |

All five instruments were live, linear and USDT-settled; all returned an empty upcChg list at capture. Derivative lotSz and minSz are contract counts, not base-asset quantities. The previously verified CSV volume values represent base-currency volume, not exchange contract sz; they must not be used directly as contract order quantities.

- Commit: 2030c5a0976d8a54d984dda928f65c2f0ac1ebce.
- Artifact: g0-08-public-instrument-metadata-v1, ID 15269286504.
- Artifact ZIP SHA-256: 2db7e1ef98469d0ca4a08702c92600d8dfca55e32b606eb8728a6bee3b6ca5f8.
- Canonical raw metadata SHA-256: b435bb456abb3cc388462ff3cd28067ecf95a2cebd572602d11a67216dace9cf.
- Report status: OKX_PUBLIC_INSTRUMENT_METADATA_SNAPSHOT_PASS_CURRENT_ONLY.

**Limits:** this is a current public snapshot only. It does not establish historical tick size, lot size, minimum size or contract value throughout the 2025-10 to 2026-11 candle history. The public response's upcChg field reports upcoming changes, not a historical change log. Account-specific fee tier was not fetched: GET /api/v5/account/trade-fee is an authenticated account endpoint; groupId=4 is an instrument fee-group identifier, not proof of the user's VIP level or actual taker rate. No credentials were used or requested.

**G0-08 remains OPEN** pending historical-effective instrument metadata and verified account-specific fee assumptions. Current metadata is a useful input for designing contract-rounding logic, but must not be retroactively applied across the full historical sample without effective-date evidence. G0-07 contract rounding remains blocked on that historical metadata/fee reconciliation. Gate 0 remains CONDITIONAL HOLD; no strategy PnL, execution simulation, orders, fills, Gate 2+ or live trading was performed or authorized.


### 12.39 G0-08 local read-only account fee-rate probe — 2026-11-28

Added a local-only authenticated fee-rate probe in commit a5ac62831cfba902b2af5dae3b35c13b46a4d333:
- Script: src/inspect_okx_account_fee_rates_readonly.py
- Offline tests: src/test_okx_account_fee_rates_readonly.py
- The script calls only GET /api/v5/public/time and GET /api/v5/account/trade-fee for the five project SWAP instrument families.
- It requires environment variables set locally and a dedicated API key with Read permission only. It does not call any trading, order, position or withdrawal endpoint; it does not print or persist API credentials.
- It matches feeGroup groupId 4, records account fee level and raw maker/taker rates, and converts negative commission rates to nonnegative cost rates. Positive rebates are not credited as negative costs.
- The account-specific JSON report is written locally and is not uploaded by CI.

Workflow [46159858988](https://github.com/islamomanpk-boop/okxtester/actions/runs/46159858988) completed SUCCESS. Compilation, public metadata validation, all 10 offline fee-probe tests and the current public metadata fetch/upload passed. Artifact ID 15269490178; ZIP SHA-256 c789262b49b71841d91afb41fe541155128d93f14c4aa40f96af4f12fbc6a911. CI did not run the authenticated fee probe and did not receive credentials.

The Termux instructions are in docs/g0_08_fee_instrument_assumptions_methodology_v1.md. The user must create/use a dedicated read-only key locally; never paste the API key, secret or passphrase into chat or commit them. The local report contains account-specific fee data and should only be shared at the user's discretion.

**G0-08 remains OPEN** until actual account fee rates are obtained or an explicitly approved conservative fee assumption is documented, and historical effective instrument metadata is reconstructed for the full 2025-10 to 2026-11 data interval. The current public snapshot does not prove historical tick/lot/contract-value settings. G0-07 rounding remains blocked on this reconciliation. Gate 0 remains CONDITIONAL HOLD; no strategy PnL, execution simulation, orders, fills, Gate 2+ or live trading was performed or authorized.


### 12.40 G0-08 historical parameter-change evidence review — 2026-11-28

The current-only metadata snapshot cannot be treated as a historical effective-dated record. Additional official OKX documentation confirms:
- On 2025-12-23, OKX announced automatic adjustment of tick size and minimum trade amount beginning 2026-01-15. Except in special cases, individual routine adjustment notices would not be published; advance notice is provided through GET /api/v5/public/instruments or the WebSocket Instruments channel.
- On 2026-04-24, OKX announced a parameter-adjustment notification page consolidating upcoming position-tier, discount-rate, tick-size and minimum-order-size changes. Routine changes would no longer be individually announced.
- The public instruments response field upcChg is explicitly an upcoming-change list. An empty list at the 2026-11-28 snapshot means no pending changes at that capture; it does not prove no historical changes.
- The instruments WebSocket channel publishes a parameter change when the task is created and again when it becomes effective. No archived channel-event history for the project instruments was found in the repository.

A dated pre-sample example exists: OKX changed the AVAX/USDT perpetual tick size from 0.01 to 0.001 effective 2023-08-24. The current AVAX-USDT-SWAP tickSz is 0.001, consistent with that post-change value; this event predates the project dataset start in 2025-10. The targeted official notices reviewed for 2025 and early 2026 did not identify BTC, ETH, SOL, DOGE or AVAX changes in their listed affected pairs, but this is not a complete history because routine adjustments became automatic from 2026-01-15 and individual notices stopped.

Official references:
- Automatic adjustments effective 2026-01-15: https://www.okx.com/en-us/help/okx-to-enable-automatic-adjustment-of-several-trading-parameters
- Parameter notification page, 2026-04-24: https://www.okx.com/en-gb/help/okx-launches-parameter-adjustment-notification-page
- AVAX perpetual tick change, 2023-08-17 notice: https://www.okx.com/en-us/help/okx-to-adjust-tick-size-and-trading-amount-precision-2023-08-17
- API instruments and upcoming changes: https://www.okx.com/docs-v5/en/#public-data-rest-api-get-instruments

**Result:** historical tickSz, minSz and lotSz effective dates from 2025-10 through 2026-11 remain UNVERIFIED. The parameter notification page offers a status filter, but whether completed records can be exported/recovered for these instruments has not yet been established. The next research step is to inspect that page's completed/status history for the five instrument IDs or obtain archived instruments-channel events. Do not apply the current snapshot retroactively.

G0-08 remains OPEN; G0-07 contract rounding remains blocked pending effective-dated instrument metadata and fee assumptions. Gate 0 remains CONDITIONAL HOLD.


### 12.41 G0-07 historical L2 order-book availability and sample stream validation — 2026-11-28

A new public OKX data source was identified: GET /api/v5/public/market-data-history. Official documentation identifies module 4 (400-level order book), module 5 (5,000-level order book from 2025-11-01), and warns that backfill availability varies by instrument and date. The public historical-data page advertises L2 history from March 2023.

A read-only availability probe checked five instrument families (BTC, ETH, SOL, DOGE, AVAX) at seven sample date/module combinations spanning 2025-10-20 to 2026-11-19. All 35/35 archive slots returned metadata. Sample combined archive sizes ranged from 284.76 MB to 1,749.41 MB per day across five assets, so a full-period bulk download is not appropriate for the 24 GB VPS. Availability artifact ID 15273647547; workflow [46170780016](https://github.com/islamomanpk-boop/okxtester/actions/runs/46170780016).

A representative BTC-USDT-SWAP module-5 archive for 2025-11-01 was downloaded to a GitHub Actions runner, fully parsed, and deleted after inspection. It contained 86,400 JSONL records (96 snapshots, 86,304 updates), with 5,000 bid and 5,000 ask levels in the initial snapshot. 86,351/86,399 adjacent timestamp deltas were exactly 1,000 ms; no duplicate or backwards timestamps were observed. The records did not contain seqId/prevSeqId, so timestamp ordering is not a proof of lossless sequence continuity. Workflow [46171069740](https://github.com/islamomanpk-boop/okxtester/actions/runs/46171069740); report artifact ID 15272739253; archive SHA-256 940c807fec7e39cf10fba718afe36ac2fb2ecfeb887e1645d4b7c07c6cf4e102.

**Disposition:** historical L2 data is available for targeted execution-cost research, but only sample-date availability and one BTC day have been validated. Do not bulk-download to the VPS or treat the sample as all-period/all-asset evidence. Next: reconstruct the evolving book from snapshots and updates, test resynchronization and non-1,000-ms intervals, then validate additional assets/dates and align depth/spread to stop events. L2 depth cannot establish queue position, hidden liquidity, latency or guaranteed fills. G0-07 remains OPEN; Gate 0 remains CONDITIONAL HOLD.


### 12.42 G0-07 BTC historical L2 book reconstruction sample — 2026-11-28

The OKX public historical L2 archive for BTC-USDT-SWAP, module 5, 2025-11-01 was reconstructed in memory using snapshot replacement and incremental price-level updates (zero size removes a level). OKX documentation describes snapshot/update semantics and identifies derivative order-book quantity as contracts. No seqId/prevSeqId fields were present in this historical archive, so the reconstruction is provisional and cannot certify lossless update continuity.

Workflow [46171636969](https://github.com/islamomanpk-boop/okxtester/actions/runs/46171636969) parsed 86,400 records (96 snapshots, 86,304 updates), with snapshots approximately every 15 minutes. 86,351/86,399 adjacent timestamps were exactly 1,000 ms; there were no duplicate or backwards timestamps. At 8,641 ten-second-spaced metric points, no crossed or empty books were observed. Spread: p50 0.00908663 bps, p95 0.00912432 bps. Top-10 depth: bid p50 452.10 / p95 1,547.03 contracts; ask p50 483.43 / p95 1,671.72 contracts.

A second successful one-minute-sampled run [46171705890](https://github.com/islamomanpk-boop/okxtester/actions/runs/46171705890) produced closely matching spread p50/p95 of 0.00908654/0.00912471 bps, with top-10 depth p50 434.44 bid and 466.44 ask contracts. This supports stability of the sampled BTC spread summary for this day, but not full-period execution assumptions.

**Limits:** one instrument/day only; no sequence IDs; no historical effective contract-value metadata; visible depth is not guaranteed executable liquidity and does not prove queue position, hidden liquidity, latency, or market impact. Raw archive was deleted after each CI run; compact report artifacts only. The five-asset same-day extension is pending. G0-07 remains OPEN and Gate 0 remains CONDITIONAL HOLD.


### 12.43 G0-07 five-asset historical L2 book reconstruction sample — 2026-11-28

The five-asset module-5 historical order-book reconstruction for 2025-11-01 completed successfully in GitHub Actions [46172153289](https://github.com/islamomanpk-boop/okxtester/actions/runs/46172153289), commit `f55b18bba393d8ba0de06da15886140b3f61d0ed`. All three focused reconstruction tests passed. The workflow parsed its compact JSON report before upload; artifact ID `15274400627`, ZIP SHA-256 `67beabeee39f8e37b5ba4b23e4c8c886e9b33e3f801686fc516dd58168d5d1f0`. Raw archives were not retained.

All five instruments had 96 snapshots. BTC, ETH, SOL and DOGE each contained 86,400 records (96 snapshots and 86,304 updates), and every snapshot had 5,000 bid and 5,000 ask levels. AVAX contained 86,397 records (96 snapshots and 86,301 updates); snapshot depth ranged from 2,155–2,558 bid levels and 4,391–4,722 ask levels. AVAX had three 2,000 ms timestamp intervals. No duplicate or backwards timestamps were observed for any asset. No archive contained seqId/prevSeqId, so update continuity cannot be certified and the AVAX timestamp gaps cannot be definitively classified.

One-minute sampled spread summaries (bps):

| Instrument | p50 | p95 |
|---|---:|---:|
| BTC-USDT-SWAP | 0.00908654 | 0.00912471 |
| ETH-USDT-SWAP | 0.02583682 | 0.02602327 |
| SOL-USDT-SWAP | 0.53753326 | 0.54049672 |
| DOGE-USDT-SWAP | 0.53526027 | 0.53843048 |
| AVAX-USDT-SWAP | 0.53860448 | 0.54985841 |

No crossed or empty books were observed at sampled points. Top-10 depth is in contracts and cannot be compared across assets without effective historical contract-value metadata. The lower AVAX level counts are present in its archive snapshots, not introduced by artificial reconstruction truncation.

**Disposition:** this is a one-day cross-asset sample, not full-period validation. The absent sequence IDs, AVAX timestamp irregularities, lower AVAX snapshot depth, lack of historical contract-value metadata, and uncalibrated market impact/latency/queue effects remain material limitations. Spread/depth observations are not executable fills or calibrated slippage assumptions. G0-07 remains OPEN; Gate 0 remains CONDITIONAL HOLD. No strategy PnL, execution simulation, orders, fills, Gate 2+ or live trading was performed.


### 12.44 G0-07 module-4 BTC historical L2 archive stream inspection — 2026-11-28

Workflow [46173396236](https://github.com/islamomanpk-boop/okxtester/actions/runs/46173396236) completed SUCCESS on commit `170ed819b8ddbcf0f1c72b4d7154309323d59116`; four focused unit tests passed. The BTC-USDT-SWAP module-4 archive for 2025-10-20 was streamed on a GitHub-hosted runner. Compact report artifact ID `15274204016`, ZIP SHA-256 `154bcaa0bb2e8e0c604a0a15dd87b7ee835a9ce4ea7406583f9de9370871612d`. Downloaded archive size 491,283,675 bytes; uncompressed JSONL member 3,320,895,476 bytes; archive SHA-256 `8f730ffe83ec71eb819a29881259a36b68c701e4a65b1cc9287e914ca50ee6f6`. Raw archive was not retained.

The full stream contained 6,876,834 records over 86,399.975 seconds: 1,440 snapshots and 6,875,394 updates. Every snapshot had exactly 400 bid and 400 ask levels. No duplicate or backwards timestamps. Timestamp intervals were predominantly 10 ms (5,978,609), 20 ms (511,928), 30 ms (188,716) and 40 ms (88,902); other intervals were also present. No seqId/prevSeqId fields were present.

This validates archive availability, JSONL structure and timestamp ordering for one BTC date only. It does not yet validate evolving-book reconstruction, spread/depth metrics, cross-asset consistency or execution cost. Module-4 cadence and format must be separately reconstructed/tested before combining its evidence with module-5 results.

**Disposition:** G0-07 remains OPEN; Gate 0 remains CONDITIONAL HOLD. No fills, PnL, execution simulation or live trading.


### 12.45 G0-07 module-4 BTC historical L2 book reconstruction — 2026-11-28

The module-4 BTC-USDT-SWAP 400-level historical book reconstruction for 2025-10-20 completed SUCCESS in GitHub Actions [46173859847](https://github.com/islamomanpk-boop/okxtester/actions/runs/46173859847), commit `0e81fd1bed535af58a2152995774e47ad2f9ff1e). Compilation and all five focused unit tests passed. Full reconstruction ran in memory; compact report artifact ID `15274908032`, ZIP SHA-256 `b58a53bccf1611dd10b01f275e50da232e24070446619d0dc9c364ecf10b3b75`. The report was downloaded and parsed successfully; raw archive was not retained.

The stream contained 6,876,834 records over 86,399.975 seconds: 1,440 snapshots and 6,875,394 updates. Every snapshot contained exactly 400 bid and 400 ask levels. No duplicate or non-monotonic timestamps. Timestamp intervals were predominantly 10 ms (5,978,609), 20 ms (511,928), 30 ms (188,716) and 40 ms (88,902). No seqId/prevSeqId fields were present. Reconstruction semantics: snapshot replaces both sides; updates replace/insert price levels; zero size removes a price level.

At 689 metric samples (one every 10,000 records), no crossed or empty books were observed. Spread (bps): min 0.00895848, p50 0.00902937, p95 0.00926145, max 6.09560315. Top-10 visible depth in contracts: bid p50 538.82 / p95 1,784.45; ask p50 493.27 / p95 1,636.69.

**Limits:** one BTC instrument/day only; sampling misses transient states; absent sequence IDs mean timestamps cannot prove lossless update continuity; visible depth does not establish queue position, hidden liquidity, latency, market impact or fills; historical effective contract-value metadata remains unresolved. These are observed visible-book metrics, not calibrated slippage or executable-fill assumptions. The successful reconstruction closes the implementation test for this single sample only, not G0-07. G0-07 remains OPEN; Gate 0 remains CONDITIONAL HOLD. No strategy PnL, execution simulation, orders or fills.


### 12.46 G0-08 targeted historical instrument-parameter notice review — 2026-11-28

A targeted follow-up confirmed the official parameter notification page URL: https://www.okx.com/en-gb/trade-market/parameter-changes. OKX's 2026-04-24 announcement says it supports business-line, instrument and status filters and consolidates position tiers, discount rate, tick size and minimum order size. The announcement does not establish completed-record retention or export availability.

The official 2025-10-21 notice for the 2025-10-24 adjustment batch and the 2025-12-22 notice for the 2025-12-24 batch were reviewed. Their listed perpetual instruments do not include BTC, ETH, SOL, DOGE or AVAX. This is negative evidence for those two batches only, not a complete history. Routine tick-size/minimum-size adjustments became automatic from 2026-01-15 and are generally no longer individually announced.

The API's current `upcChg` is upcoming-only and documents `tickSz`, `minSz` (with synchronous `lotSz` change for SWAP/FUTURES) and `maxMktSz`. It does not establish historical `ctVal`, `ctMult`, `maxStopSz` or `maxTriggerSz` changes. Instruments WebSocket updates could provide effective-dated events if archived, but no such archive is recorded in the repository.

**Disposition / next evidence step:** historical tickSz/minSz/lotSz from 2025-10 onward remain UNVERIFIED; historical contract value/multiplier and maximum stop/trigger-size history also remain UNVERIFIED. The notification page's completed history must be inspected for the five project SWAP IDs, or authoritative archived channel events/OKX support records obtained. Do not infer no change from an empty current `upcChg` list or missing post-2026-01-15 announcements. Do not apply the current snapshot retroactively. G0-08 remains OPEN; G0-07 contract-rounding integration remains blocked; Gate 0 remains CONDITIONAL HOLD.

Official sources:
- 2025-10-21 adjustment notice: https://www.okx.com/en-us/help/okx-to-adjust-tick-size-of-spots-margins-and-futures-20251021
- 2025-12-22 adjustment notice: https://www.okx.com/en-us/help/okx-to-adjust-tick-size-of-spots-margins-and-futures-20251222
- 2025-12-23 automatic-adjustment announcement: https://www.okx.com/en-gb/help/okx-to-enable-automatic-adjustment-of-several-trading-parameters
- 2026-04-24 parameter notification announcement: https://www.okx.com/en-gb/help/okx-launches-parameter-adjustment-notification-page
- API instrument fields and `upcChg`: https://www.okx.com/docs-v5/en/#public-data-rest-api-get-instruments


### 12.47 G0-08 VPS public instrument API snapshot — 2026-11-28

A read-only VPS request successfully queried all five project SWAP instruments using OKX V5 `GET /api/v5/public/instruments`. Both `openapi.okx.com` and `www.okx.com` returned HTTP 200 in the diagnostic test; all five instrument requests returned API code `0`, state `live`, and `upcChg=[]`. Capture time printed by the VPS: 2026-11-28 18:50:46 UTC. No API key or credentials were used.

| Instrument | tickSz | lotSz | minSz | ctVal | ctMult | maxMktSz | maxStopSz | maxTriggerSz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BTC-USDT-SWAP | 0.1 | 0.01 | 0.01 | 0.01 BTC | 1 | 35,000 | 35,000 | 100,000,000 |
| ETH-USDT-SWAP | 0.01 | 0.01 | 0.01 | 0.1 ETH | 1 | 90,000 | 90,000 | 100,000,000 |
| SOL-USDT-SWAP | 0.01 | 0.01 | 0.01 | 1 SOL | 1 | 39,000 | 39,000 | 100,000,000 |
| DOGE-USDT-SWAP | 0.00001 | 0.01 | 0.01 | 1,000 DOGE | 1 | 24,000 | 24,000 | 100,000,000 |
| AVAX-USDT-SWAP | 0.001 | 0.1 | 0.1 | 1 AVAX | 1 | 27,000 | 27,000 | 100,000,000 |

Full checkpoint: `docs/research_checkpoints/2026-11-28_g0_08_public_instrument_api_snapshot_v2.md`.

**Limits/disposition:** this is a current-state snapshot, not a completed-change history. An empty `upcChg` list is not proof of no prior changes. The raw response was not saved as a separate file or hashed. Historical effective-dated metadata remains UNVERIFIED; do not apply current values retroactively. G0-08 remains OPEN, G0-07 contract-rounding integration remains blocked on historical metadata/fee reconciliation, and Gate 0 remains CONDITIONAL HOLD.


### 12.48 G0-08 additional official historical tick-size matches — 2026-11-30

A bounded follow-up found two further official OKX tick-size records for project instruments:
- AVAX-USDT-SWAP: tickSz 0.01 → 0.001, listed in the 2023-08-17 notice for the scheduled 2023-08-24 adjustment.
- SOL-USDT-SWAP: tickSz 0.001 → 0.01, listed in the 2023-11-04 notice for 2023-11-10 06:33:00–06:34:59 UTC.

The 2026-11-30 current snapshot values (AVAX 0.001; SOL 0.01) agree with those post-change values. These changes predate the canonical 2025-10-20 dataset start and do not establish that no later changes occurred. This pass did not identify a new BTC, ETH or DOGE tick-size record; that is not proof that none exists. The SOL lot/minimum-size transition from 0.1 to 0.01 remains separately undated; tick size must not be conflated with lot/minimum size.

Private detailed evidence: `okxtester_private/research/G0_08_HISTORICAL_TICK_SIZE_OFFICIAL_NOTICE_ADDENDUM_2026-11-30.md`. Official notices: https://www.okx.com/en-us/help/okx-to-adjust-tick-size-and-trading-amount-precision-2023-08-17 and https://www.okx.com/en-ae/help/okx-to-adjust-tick-size-of-spots-margins-and-perpetual-swaps-2023-11-04.

**Disposition:** useful pre-sample historical tick-size evidence for AVAX and SOL only; G0-08 remains OPEN and Gate 0 remains CONDITIONAL HOLD.



### 12.49 G0-08 SOL minimum-size and original face-value notice addendum — 2026-11-30

A bounded official-notice follow-up resolved the previously undated SOL minimum-size transition:
- SOL-USDT-SWAP minimum order quantity / step size: 0.1 → 0.01 contract, scheduled 2024-06-06 06:00–08:00 UTC (OKX notice published 2024-05-31). This follows the earlier 1 → 0.1 contract scheduled 2024-03-28.
- SOL-USDT-SWAP original listing notice (2021-01-22 07:00 UTC) specifies face value 1 SOL and initial tick size 0.001. This is a dated original baseline, not proof of no intervening ctVal changes.
- The 2023-11-10 SOL tick-size change 0.001 → 0.01 remains a separate parameter event.
- No qualifying official production Main-account AVAX-USDT-SWAP ctVal history was identified in this pass. The 2024-11-05 OKX demo-trading maintenance notice is demo-only and is explicitly excluded as production instrument evidence. Current AVAX snapshot ctVal 1 AVAX is not backdated.

Private detailed evidence: `okxtester_private/research/G0_08_SOL_MIN_SIZE_AND_FACE_VALUE_NOTICE_ADDENDUM_2026-11-30.md`. Official sources:
- SOL minimum-size change: https://www.okx.com/en-gb/help/okx-to-adjust-the-minimum-order-quantities-for-several-futures-240531
- SOL original listing / face value: https://www.okx.com/es-la/help/okx-to-enable-margin-trading-savings-and-list-perpetual-for-sol-lon

**Disposition:** the specific SOL minimum-size date gap is resolved at scheduled-notice level. Historical AVAX ctVal/ctMult and the complete effective-dated parameter history for all five instruments remain incomplete. G0-08 remains OPEN; G0-07 historical contract-rounding remains blocked; Gate 0 remains CONDITIONAL HOLD.



### 12.50 G0-08 2026 Futures fee-group effective-date evidence — 2026-11-30

OKX's official 2026-07-30 “Upcoming Token Pair Groups Adjustment” notice explicitly lists all five project USDT perpetual pairs — BTC-USDT, ETH-USDT, SOL-USDT, DOGE-USDT and AVAX-USDT — in Futures Group 1 for updated group definitions scheduled effective 2026-08-05 15:00–17:00 UTC+8. This gives symbol-specific post-change public group evidence, including AVAX, which was Group 2 under the 2025-11-25 framework's “all other Futures pairs” definition.

This is public pair-group classification only. It does not establish account-specific fee tier/rates or the user's jurisdiction/legal-entity applicability. A separate 2026-07-31 Group 2 fee-consolidation notice effective 2026-08-14 remains a distinct regional/framework notice; do not merge the two schedules or assume either governs the user's account without jurisdiction evidence.

Private detail: `okxtester_private/research/G0_08_FUTURES_FEE_GROUP_EFFECTIVE_DATE_ADDENDUM_2026-11-30.md`. Official notices:
- https://www.okx.com/en-gb/help/important-notice-token-pairs-adjustment
- https://www.okx.com/en-us/help/important-notice-token-pairs-adjustment

**Disposition:** public post-2026-08-05 Group 1 classification for all five target USDT pairs is now evidenced. Historical account-specific maker/taker rates and jurisdiction mapping remain unresolved. G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD.


### 12.51 G0-08 AVAX-USDT historical position-tier adjustment — 2026-02-04

OKX's 2026-01-30 official notice schedules an AVAXUSDT Perpetual position-tier adjustment for 2026-02-04 06:00–10:00 UTC. In the first three tiers, maximum contract limits change from 7,800 / 15,000 / 32,000 to 4,800 / 10,000 / 18,000 contracts. MMR, minimum initial margin ratio and maximum leverage remain 1.00%/2.00%/50x, 1.50%/2.50%/40x, and 3.00%/5.00%/20x respectively. Tier 4's incremental contract step changes from 32,000 to 18,000.

This is dated risk-tier metadata, not AVAX face-value evidence. Contract counts cannot be converted to token exposure without effective-dated ctVal/ctMult. The notice does not establish the user's account-specific tier or regional applicability.

Private detail: okxtester_private/research/G0_08_AVAX_POSITION_TIER_CHANGE_2026-02-04_EVIDENCE_2026-11-30.md. Official source: https://www.okx.com/ro/help/okx-to-adjust-position-tiers-of-several-futures-20260130

**Disposition:** one additional effective-dated AVAX position-tier change is evidenced. AVAX historical ctVal/ctMult, full five-asset parameter history, and account-specific fee/jurisdiction evidence remain open. G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD.


### 12.52 G0-08 AVAX-USDT 2025 position-tier adjustment — 2025-02-10

A targeted official-notice check found an additional AVAXUSDT Perpetual risk-tier change scheduled for 2025-02-10 06:00–10:00 UTC (OKX notice published 2025-02-07). Tier 1/2/3 maximum contract limits increased from 1,000 / 2,000 / 4,500 to 4,500 / 10,000 / 18,000 contracts; MMR, minimum IMR and maximum leverage remained 0.65%/2.00%/50x, 1.00%/2.50%/40x, and 1.50%/5.00%/20x. Tier 4's incremental amount step changed from 4,500 to 18,000 contracts.

Official source: https://www.okx.com/en-us/help/okx-to-adjust-position-tiers-of-several-futures-20250207. Detailed evidence is in the private AVAX position-tier addendum. This is contract-count risk-tier metadata, not contract face-value evidence; historical AVAX ctVal/ctMult remains unresolved. The notice does not establish account-specific margin tier or jurisdiction applicability.

**Disposition:** the public AVAX tier history now includes a dated Feb 2025 increase and Feb 2026 reduction in maximum contract limits. G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD.


### 12.53 G0-08 SOL-USDT 2023 position-tier baseline — 2023-08-07

OKX's 2023-08-02 official notice schedules a SOLUSDT Perpetual position-tier adjustment for 2023-08-07 06:00–07:00 UTC. Tier 1/2/3 maximum contract limits expand from 500 / 2,000 / 6,000 to 2,500 / 10,000 / 20,000 contracts. MMR, minimum IMR and maximum leverage remain 0.50%/1.33%/75x, 0.75%/2.00%/50x and 1.00%/2.50%/40x. Tier 4's incremental amount step changes from 6,000 to 20,000 contracts.

This is contract-count risk-tier metadata, not face-value evidence. It predates the canonical sample (2025-10-20), and the notice does not establish account/jurisdiction applicability. The same notice includes SOLUSD separately; this record is only for SOLUSDT.

Private detail: `okxtester_private/research/G0_08_SOL_POSITION_TIER_CHANGE_2023-08-07_EVIDENCE_2026-11-30.md`. Official source: https://www.okx.com/en-us/help/okx-to-adjust-position-tiers-of-perpetual-swaps-2023-08-02

**Disposition:** one additional dated SOL risk-tier baseline is documented. G0-08 remains OPEN; historical parameter coverage for all five instruments and account-specific fee evidence remain incomplete.


### 12.54 G0-08 — 2022 five-asset contract-size change lead (secondary, unverified)

A secondary reproduction of an OKX notice lists DOGE-USDT perpetual at 1,000→10 DOGE/contract scheduled 2022-04-14 09:10–09:30 UTC, and AVAX/BTC/ETH/SOL-USDT perpetuals scheduled 2022-04-21 09:10–09:30 UTC: AVAX 1→0.1, BTC 0.01→0.001, ETH 0.1→0.001, SOL 1→0.1 base units per contract. The reproduced page links to legacy OKX Zendesk article ID 5195605187853, but the original is inaccessible; its footer also says the impossible date April 31, 2022. Treat every 2022 value as an unverified secondary-source lead, not a confirmed completed production change.

Cross-check: OKX's official 2021-05-08 postponement article confirms the earlier BTC/ETH/DOGE proposal was postponed, not completed. It does not include SOL/AVAX. This 2021 postponement does not authenticate the 2022 rescheduled event.

Private evidence: `okxtester_private/research/G0_08_2022_CONTRACT_SIZE_NOTICE_CROSS_ASSET_LEAD_2026-11-30.md`. Secondary reproduction: https://www.coincarp.com/exchange/announcement/okex-5195605187853-okx-will-adjust-the-contract-size-for-usdt-margined-perpetual-futures-contracts/. Official 2021 postponement: https://www.okx.com/de/help/postponement-of-face-value-adjustment

**Disposition:** No historical values are accepted for backtesting from this lead. Confirmed effective dates and any subsequent reversals remain unknown. G0-08 remains OPEN.


### 12.55 G0-08 five-asset Live-aligned contract-value cross-check and account-history route — 2026-11-30

A 2024-10-25 OKX Demo Trading maintenance notice lists post-maintenance contract sizes for BTC-USDT, ETH-USDT, AVAX-USDT, DOGE-USDT and SOL-USDT perpetuals and explicitly says the demo changes are intended to align the related pairs with Live trading. The post-maintenance values are:
- BTC: 0.01 BTC per contract
- ETH: 0.1 ETH per contract
- SOL: 1 SOL per contract
- DOGE: 1,000 DOGE per contract
- AVAX: 1 AVAX per contract

This is contemporaneous official Live-alignment corroboration by the November 2024 maintenance event, but the notice is framed as Demo maintenance. It does **not** establish exact production effective timestamps, prove continuous stability across the canonical 2025-10-20 to 2026-11-19 sample, or replace a complete historical production parameter archive. It also does not resolve any later changes. Treat these values as a dated cross-check baseline, not a fully effective-dated sample-period parameter series.

Official notice: https://www.okx.com/en-us/help/demo-trading-maintenance-for-several-contracts. Detailed evidence: `okxtester_private/research/G0_08_FIVE_ASSET_LIVE_CONTRACT_VALUE_2024_ALIGNMENT_CROSS_CHECK_2026-11-30.md`.

A separate official OKX help article documents a user-controlled Position History export downloadable from 2021-01-28 onward, including Contract Face Value and Contract Multiplier; Position Snapshots from 2022-12-01 onward also include these fields and a snapshot timestamp. This may provide account-specific corroboration for instruments/dates where the account has position records, without using the Main-account API. It is not a complete exchange-wide history and absence of rows is not evidence of no parameter changes. No export has been requested or examined.

Official export documentation: https://www.okx.com/en-us/help/how-to-check-download-order-history-position-history-and-trading-history. Detailed route assessment: `okxtester_private/research/G0_08_POSITION_HISTORY_EXPORT_CONTRACT_METADATA_EVIDENCE_ROUTE_2026-11-30.md`.

**Disposition:** this improves the five-asset face-value evidence baseline and identifies a non-API account-history route. Historical effective-dated ctVal/ctMult throughout the canonical sample remains incomplete; historical tick/lot/minimum/maximum-size history and account-specific fee evidence remain separate unresolved items. G0-08 remains OPEN; G0-07 historical contract-rounding remains blocked; Gate 0 remains CONDITIONAL HOLD. Do not backdate the 2024 values or change backtester assumptions from this cross-check alone.


### 12.56 G0-08 parameter-notification page access limitation — 2026-11-30

The official OKX parameter notification page was opened directly, but the publicly retrievable response exposed only the site shell/navigation and no parameter records or completed-history table. OKX's 2026-04-24 launch announcement describes the page as a preview of upcoming adjustments, with business-line, instrument and status filters; it does not promise a completed-history archive or export. This does not establish that no logged-in records exist, and it does not establish that no historical changes occurred.

Official page: https://www.okx.com/en-gb/trade-market/parameter-changes. Official launch announcement: https://www.okx.com/en-gb/help/okx-launches-parameter-adjustment-notification-page. Private evidence-route addendum: `okxtester_private/research/G0_08_POSITION_HISTORY_EXPORT_CONTRACT_METADATA_EVIDENCE_ROUTE_2026-11-30.md`.

**Disposition:** the page is not currently a publicly verifiable completed-history source. The user-controlled Position History export remains the best identified non-API account-specific route, subject to whether records exist for the five instruments. G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD.


### 12.57 G0-08 third-party dated contract-value dataset lead — 2026-11-30

A third-party Market History provider documents a dated `/v1/contract-values` route with `valid_from`, exact-decimal `ct_val`, `ct_val_ccy`, evidence `basis`, and `recorded_at`; its docs expose a `feed=okx` parameter. The provider states the route is free of bar charges with any provider API key, regardless of balance, though a separate provider key is required and requests count toward limits. Its documented evidence bases include venue minute contract/coin-volume data, listing data, and observed instrument-metadata captures; unknown values are null rather than guessed.

This is a promising independent route that does not depend on the user's sparse OKX trading history or an OKX Main-account API/deposit. However, **no API query has been run**. The provider's public coverage page describes the `crypto/perps` bar feeds as Binance and Bybit, while the contract-value docs mention `feed=okx`; the contract-values product is also marked “Not live” in the docs navigation. Therefore OKX-feed availability for BTC, ETH, SOL, DOGE and AVAX USDT swaps is unverified. Provider-reconstructed values are not official OKX change notices; the `basis` and `recorded_at` fields must be retained and every effective date independently cross-checked. The provider warns some pre-2023-08-20 intra-listing changes may not be visible.

Private assessment: `okxtester_private/research/G0_08_INDEPENDENT_CONTRACT_VALUE_DATASET_ROUTE_ASSESSMENT_2026-11-30.md`. Public docs: https://getmarkethistory.com/docs/contract-values, https://getmarkethistory.com/docs/api/reference/, https://getmarkethistory.com/coverage.

**Disposition:** candidate third-party route only; no contract values accepted from it yet. G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD. No backtester assumptions change.


### 12.58 G0-08 first-party dual-volume candle route for historical contract-value reconstruction — 2026-11-30

OKX's official public API docs define historical 1m candle rows as `[ts,o,h,l,c,vol,volCcy,volCcyQuote,confirm]`. For derivatives, `vol` is number of contracts and `volCcy` is traded volume in base currency. The public history-candles endpoint retrieves recent-years historical candles, supports 1m bars and pagination (up to 300 rows/request), and OKX documents Public Data endpoints as not requiring authentication. Therefore, for an active linear USDT perpetual candle, `volCcy / vol` is an independently reconstructible implied contract face value (`ctVal`), subject to validation of exact units, decimal precision, candle completeness and volume rounding. Repeated stable ratios can establish plateaus; ratio changes can bound a change to a candle interval, but not prove an exact within-minute effective timestamp.

This route applies in principle to BTC-USDT-SWAP, ETH-USDT-SWAP, SOL-USDT-SWAP, DOGE-USDT-SWAP and AVAX-USDT-SWAP, without using the user's sparse personal trade history, account API, or deposit. It also directly addresses an important data-lineage distinction: the existing canonical CSV `vol` was mapped to OKX `volCcy` (base-currency volume), not contract count. The reconstruction must retrieve and preserve both original fields; the existing canonical `vol` column must not be misread as contract volume.

No actual dual-volume candle payload has yet been queried. Per-symbol coverage, exact ratio plateaus, transition boundaries, decimal consistency, and reconciliation to official notices remain to be tested. The method is limited to linear contracts and does not resolve tick/lot/minimum/maximum-size history, position tiers, account-specific historical fees, or G0-07 L2 semantics.

Official sources: https://my.okx.com/docs-v5/en/ (Market Data: GET / Candlesticks and GET / Candlesticks history; Public Data). OKX historical-data portal: https://www.okx.com/historical-data. Private assessment: `okxtester_private/research/G0_08_OKX_HISTORICAL_CANDLE_DUAL_VOLUME_CONTRACT_VALUE_RECONSTRUCTION_ROUTE_2026-11-30.md`.

**Disposition:** strong first-party public no-account-credentials candidate for historical `ctVal`, but not yet empirically validated. G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD. No backtester assumptions change.


### 12.59 G0-08 OKX dual-volume historical candle pilot — implementation and empirical result — 2026-11-30

OKX's official API guide defines historical derivative candle `vol` as number of contracts, `volCcy` as base-currency volume, and `confirm=1` as a completed candle. The response schema is `[ts,o,h,l,c,vol,volCcy,volCcyQuote,confirm]`. For completed nonzero-volume linear USDT SWAP candles, `volCcy / vol` calculated with exact decimal arithmetic is an implied base-coin value per contract. The endpoint supports historical candles from recent years, 1m bars, and pagination; OKX defines `after` as returning records earlier than the requested timestamp.

A read-only GitHub Actions pilot samples 20 completed 1m candles in each of three 20-minute UTC windows (2025-10-20 08:50, 2026-05-20 12:00, 2026-11-19 14:00) for BTC-USDT-SWAP, ETH-USDT-SWAP, SOL-USDT-SWAP, DOGE-USDT-SWAP and AVAX-USDT-SWAP. The corrected script uses a single `after` cursor at the exclusive end of the target window and filters returned rows to the exact interval. A first incorrect cursor run failed (0/15 usable pairs); the cursor was corrected. A subsequent successful run revealed a redundant duplicate `after` key, which was removed before final validation.

**Final validation:** GitHub Actions run 46460700786 on commit `b03c8fb698d22e69606140e8628498f4bcf79c1b` completed successfully. All 15 asset/window pairs returned 20 completed nonzero-volume candles each (300/300 total). Each of the 20 candles in each window yielded one exact ratio:
- BTC: 0.01 BTC/contract
- ETH: 0.1 ETH/contract
- SOL: 1 SOL/contract
- DOGE: 1,000 DOGE/contract
- AVAX: 1 AVAX/contract

These values agree with the known current contract face values and empirically validate the dual-volume field interpretation in the sampled 2025–2026 windows. The artifact was downloaded and its JSON inspected; artifact ID 15399515065, SHA-256 `f18af2ddb594243a929b9a4ece51828a7492dc2cc6805ddec57c59078abc3d0a`. Corrected source fetchback verified at blob SHA `cf3dad5e5bf1217e2326d4ec65dca8da66bcf253`.

**Limitations:** three sparse windows do not prove continuous historical plateaus or identify the exact effective dates of past contract-value changes. A ratio shift can at most bound a transition to a candle interval without additional evidence. This pilot does not resolve tick size, lot/minimum/maximum size, position tiers, account-specific historical fees, or G0-07 L2 semantics. The canonical CSV `vol` remains mapped to base-currency volume (`volCcy`), not contract count. No canonical data, strategy, or backtester assumptions were changed.

Private evidence report: `okxtester_private/research/G0_08_DUAL_VOLUME_CANDLE_PILOT_RESULTS_2026-11-30.md`.

**Next step:** extend bounded public candle sampling to earlier historical dates, especially around the disputed 2022 contract-size leads, earliest available listings and the 2024 Live-alignment notices. Use denser sampling only around candidate transitions; preserve raw fields and exact UTC timestamps; record unavailable dates as gaps.

**Disposition:** the dual-volume method is empirically validated for sparse 2025–2026 samples across all five target assets, but full historical change dates and plateaus remain unverified. G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD. No backtester assumptions change.



### 12.60 G0-08 historical contract-value event-window reconstruction — 2026-11-30

A second read-only public-candle audit sampled 20 one-minute candles in each of 20 UTC windows (400 candles total) around two candidate historical events:
- Secondary-source 2022 scheduled contract-size notice leads: DOGE 2022-04-14 09:10–09:30 UTC; BTC/ETH/SOL/AVAX 2022-04-21 09:10–09:30 UTC. Samples were taken immediately before (08:50–09:10) and after (09:40–10:00).
- Official 2024-11-01 Demo-to-Live alignment maintenance reference: all five assets sampled before (05:30–05:50) and after (08:30–08:50) the 06:00–08:00 UTC maintenance window.

**Result:** GitHub Actions run 46461003163 completed successfully. All 20/20 asset-window pairs returned 20 completed nonzero-volume candles (400/400). Implied contract values were unchanged in every pre/post window:
- BTC: 0.01 BTC/contract
- ETH: 0.1 ETH/contract
- SOL: 1 SOL/contract
- DOGE: 1,000 DOGE/contract
- AVAX: 1 AVAX/contract

This is material negative evidence against the claim that the secondary-source 2022 reductions were executed at their stated scheduled windows: none of the claimed post-change values appeared immediately after those windows. The 2022 original linked OKX Zendesk article remains inaccessible, and the secondary reproduction is not authenticated. The correct interpretation is that the claimed scheduled reductions were not observed at those dates; this does not prove that no later or earlier change ever occurred. The 2024 pre/post stability is consistent with the official notice's statement that Demo was being aligned to already-existing Live values.

Implementation:
- `src/g0_08_historical_contract_value_event_windows.py`
- `.github/workflows/g0-08-historical-contract-value-event-windows.yml`
- Workflow commit `fd2f3b001e8ba6a83bfe8e64b9dfb7bb4a4c5395`; script commit `c2bdeca48d5aa50eed18aedd51d5249b6a5ee4e9`.
- Artifact ID 15400005849; SHA-256 `9080f6be8dfaf352de9c9079b27f436107703b4048ffa4bff85eba139890fe61`. Artifact downloaded and JSON inspected.

Private evidence report: `okxtester_private/research/G0_08_HISTORICAL_CONTRACT_VALUE_EVENT_WINDOW_RESULTS_2026-11-30.md`.

**Next step:** extend coarse sampling across earlier 2021–2025 dates for all five assets; if a ratio change appears, densify around that interval and cross-check official notices. Sparse windows cannot establish continuity across the entire sample and do not resolve tick/lot/minimum/maximum-size history, tiers, account-specific historical fees or G0-07.

**Disposition:** the dual-volume method has now been empirically validated at sparse 2022, 2024 and 2025–2026 windows for all five target assets. G0-08 remains OPEN because complete historical plateaus/effective dates and other instrument parameters remain unverified. Gate 0 remains CONDITIONAL HOLD. No backtester assumptions change.



### 12.61 G0-08 correction — asset-specific November 2024 maintenance windows — 2026-11-30

A direct review of the two official OKX notices found that the November 2024 Demo-to-Live alignment was split across two schedules, not one:
- BTC-USDT and ETH-USDT perpetuals: 2024-11-01, 06:00–08:00 UTC. Official notice published 2024-10-25: https://www.okx.com/en-us/help/demo-trading-maintenance-for-several-contracts
- AVAX-USDT, DOGE-USDT and SOL-USDT perpetuals: 2024-11-07, 02:00–10:00 UTC. Official notice published 2024-11-05: https://www.okx.com/en-gb/help/demo-trading-maintenance-for-several-contracts-241105

The Nov 7 notice lists BTC/USDC and ETH/USDC contracts, not the target BTC-USDT and ETH-USDT instruments. The Nov 1 event-window samples are applicable to BTC/ETH only; the earlier Nov 1 samples for AVAX/DOGE/SOL are comparison observations, not their actual maintenance windows.

The event-window sampler was corrected and rerun. GitHub Actions run 46461397190 completed successfully: 20/20 corrected asset-window pairs, 400/400 completed nonzero-volume candles. Each asset's implied contract value was unchanged before/after its correct schedule:
- BTC: 0.01 BTC/contract (Nov 1)
- ETH: 0.1 ETH/contract (Nov 1)
- SOL: 1 SOL/contract (Nov 7)
- DOGE: 1,000 DOGE/contract (Nov 7)
- AVAX: 1 AVAX/contract (Nov 7)

Corrected source commit `c494bd898ac0a15f377ad3c9e652068da4cd84d0`; fetchback blob SHA `d585e99af0d69ed5055a652d10d9fc68b6d4a764`. Artifact ID 15397833195; SHA-256 `cdf93fce435072138dd7d295b64f54a5a2e3e5fc16ff10facad1f9adf6c7cd6f`; downloaded and JSON inspected.

Private evidence: `okxtester_private/research/G0_08_HISTORICAL_CONTRACT_VALUE_EVENT_WINDOW_RESULTS_2026-11-30.md` and corrected 2024 source reconciliation `okxtester_private/research/G0_08_FIVE_ASSET_LIVE_CONTRACT_VALUE_2024_ALIGNMENT_CROSS_CHECK_2026-11-30.md`.

**Disposition:** the 2024 event-window evidence is now asset-date-correct. This corrects the scope of the initial 12.60 run; the 2022 findings are unchanged. G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD.


### 12.62 G0-08 quarterly historical contract-value grid — 2021–2026 — 2026-11-30

A read-only quarterly grid sampled 20 one-minute candles at 22 UTC anchors from 2021-12-01 through 2026-11-19 for each of BTC-USDT-SWAP, ETH-USDT-SWAP, SOL-USDT-SWAP, DOGE-USDT-SWAP and AVAX-USDT-SWAP.

**Result:** GitHub Actions run 46461261277 completed successfully. All 110/110 asset/date windows returned usable data, with 2,195/2,200 completed nonzero-volume candles. AVAX on 2023-03-01 had 15 valid candles and 5 zero-contract-volume candles; all 15 valid rows agreed. Every other window had 20 valid candles. No window showed ratio dispersion or a different contract value:
- BTC: 0.01 BTC/contract at all 22 anchors (440 valid candles)
- ETH: 0.1 ETH/contract at all 22 anchors (440)
- SOL: 1 SOL/contract at all 22 anchors (440)
- DOGE: 1,000 DOGE/contract at all 22 anchors (440)
- AVAX: 1 AVAX/contract at all 22 anchors (435)

This is materially stronger sampled evidence than the initial three-window pilot and supports stable implied contract face values at quarterly checkpoints from December 2021 to November 2026. It is still a coarse grid: it cannot exclude a temporary change between checkpoints or establish exact effective timestamps. The 2022 secondary-source notice remains unauthenticated and is not accepted as a completed change.

Implementation:
- `src/g0_08_quarterly_contract_value_grid.py`
- `.github/workflows/g0-08-quarterly-contract-value-grid.yml`
- Workflow commit `4a2821768a11df35729d202fdf485f113d859980`; script commit `c530f8fdd6454457cde19dd64ac9136999cd30b7`.
- Artifact ID 15398368272; SHA-256 `39f95360673b1a6036458f4b45ed1855384147cc7eda7f4dbc0e740a130b3ced`. Artifact downloaded and JSON inspected.

Private evidence: `okxtester_private/research/G0_08_QUARTERLY_CONTRACT_VALUE_GRID_RESULTS_2026-11-30.md`.

**Next step:** cross-check the 2021 listing baseline and known official parameter notices. Only expand to monthly/daily sampling if a specific gap remains; no need to indiscriminately densify every interval when all quarterly points agree.

**Disposition:** the dual-volume method now has empirical support across sparse 2021–2026 checkpoints for all five target assets. G0-08 remains OPEN because quarterly sampling does not prove a continuous historical timeline and other instrument-parameter/account-fee requirements remain unresolved. Gate 0 remains CONDITIONAL HOLD. No backtester assumptions change.



### 12.63 G0-08 official historical listing/postponement baseline — 2020–2021 — 2026-11-30

New official OKX announcements strengthen the earliest historical contract-value baselines for four assets:
- BTC-USDT perpetual: official 2020 adjustment from 0.0001 BTC to 0.01 BTC, scheduled 2020-03-20 08:00–08:30 UTC.
- ETH-USDT perpetual: official 2020 adjustment from 0.001 ETH to 0.1 ETH, scheduled 2020-03-19 08:00–08:30 UTC.
- DOGE-USDT perpetual: official listing notice states face value 1,000 DOGE at launch on 2020-07-10 03:00 UTC.
- SOL-USDT perpetual: official listing notice states face value 1 SOL at launch on 2021-01-22 07:00 UTC.

The official May 8, 2021 OKX postponement notice states that the proposed May 25 face-value adjustment was postponed. Its embedded proposal listed BTC 0.01→0.001, ETH 0.1→0.001 and DOGE 1,000→10. This confirms those reductions did not occur on the original May 25 schedule. It does not exclude a later rescheduling; the 2022 secondary-source lead remains unverified, and the April 2022 event-window candle samples did not show the reductions.

Official sources:
- BTC/ETH 2020 adjustment: https://www.okx.com/en-eu/help/adjustment-of-face-value-for-usdt-margined-perpetual-swap-futures-trading
- DOGE 2020 listing: https://www.okx.com/ro/help/margin-trading-and-savings-for-doge-and-dogeusdt-perpetual-swap-now-available
- SOL 2021 listing: https://www.okx.com/en-us/help/okx-to-enable-margin-trading-savings-and-list-perpetual-for-sol-lon
- 2021 postponement: https://www.okx.com/de/help/postponement-of-face-value-adjustment

AVAX: the located official 2020 AVAX listing notice establishes AVAX/USDT spot listing only; it does not establish an AVAX-USDT perpetual launch specification. Do not treat it as perpetual evidence. The first currently sampled public dual-volume grid point for AVAX perpetual is 2021-12-01 at 1 AVAX/contract; official 2024 Demo-to-Live alignment notice also corroborates 1 AVAX/contract by Nov 7, 2024. The earlier AVAX perpetual listing baseline remains an archival gap.

Private evidence: `okxtester_private/research/G0_08_OFFICIAL_LISTING_AND_2021_POSTPONEMENT_BASELINE_2026-11-30.md`.

**Disposition:** official early baseline evidence now supports BTC, ETH, DOGE and SOL; AVAX initial perpetual listing remains unresolved. G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD. No backtester assumptions change.



### 12.64 G0-08 January–December 2021 five-asset historical candle probe — 2026-11-30

A bounded early-history probe tested nine UTC anchors from 2021-01-25 through 2021-12-01 for BTC-USDT-SWAP, ETH-USDT-SWAP, SOL-USDT-SWAP, DOGE-USDT-SWAP and AVAX-USDT-SWAP.

**Result:** GitHub Actions run 46461964969 completed successfully. All 45/45 asset/date windows returned 20 completed nonzero-volume candles (900/900); zero no-data windows and zero API/data errors. All nine windows for each asset produced one identical implied contract value:
- BTC: 0.01 BTC/contract
- ETH: 0.1 ETH/contract
- SOL: 1 SOL/contract
- DOGE: 1,000 DOGE/contract
- AVAX: 1 AVAX/contract

All five values were already present in the earliest tested window, 2021-01-25, and remained the same at all sampled dates through Dec 1, 2021. This materially extends the five-asset public candle evidence earlier than the quarterly grid's original Dec 2021 start. It remains sparse sampling and cannot exclude changes between sampled dates.

Implementation:
- `src/g0_08_pre_december_2021_history_probe.py`
- `.github/workflows/g0-08-pre-december-2021-history-probe.yml`
- Script commit `724c51376c30d68b4eadc94e6a3554efb9787ef2`; workflow commit `bcfa8744133071c4cb78db41a320a9ec594dd20f`.
- Artifact ID 15399436204; SHA-256 `cf89bffd672f01d6de78777778cba9f279588cef623525dbd4fcdcb166f189d9`. Artifact downloaded and JSON inspected.

Private evidence: `okxtester_private/research/G0_08_JANUARY_TO_DECEMBER_2021_DUAL_VOLUME_PROBE_2026-11-30.md`.

**Next step:** investigate the AVAX-USDT perpetual's original listing record and, if useful, probe public candle availability around the third-party reported 2020-09-23 date. Keep that date unverified until primary evidence is located. Do not treat the official AVAX spot listing notice as a perpetual listing specification.

**Disposition:** five-asset implied contract values are now supported by sparse 2021 samples and quarterly 2021–2026 samples. G0-08 remains OPEN because the timeline is not continuous and tick/lot/minimum/maximum-size history, tiers, fees and L2 evidence remain incomplete. Gate 0 remains CONDITIONAL HOLD. No backtester assumptions change.



### 12.65 G0-08 AVAX-USDT-SWAP 2020 public candle baseline — 2026-11-30

The official OKX AVAX notice found so far (published 2020-09-21) confirms AVAX/USDT spot listing but does not state the perpetual listing specification. A third-party listing-history source reports an OKX AVAX-USDT perpetual listing on 2020-09-23; this was treated only as an unverified date lead.

A read-only public OKX history-candles probe sampled 20 completed one-minute candles in each of five windows: 2020-09-23, 2020-09-24, 2020-10-01, 2020-11-01 and 2020-12-01 (all at 12:00 UTC). GitHub Actions run 46462271270 completed successfully: 5/5 windows, 100/100 valid completed nonzero-volume candles, zero API/data errors. Every window implied exactly 1 AVAX/contract using `volCcy / vol`.

This is direct public OKX market-data evidence that AVAX-USDT-SWAP candles existed by the 2020-09-23 window and that the implied contract face value was 1 AVAX/contract at all five sampled dates through Dec 1, 2020. It corroborates, but does not independently prove, the third-party reported Sep 23 listing date. It does not replace an official launch specification or establish the exact first listing time. The 2020-09-21 OKX announcement remains a spot listing notice only.

Implementation:
- `src/g0_08_avax_2020_listing_window_probe.py`
- `.github/workflows/g0-08-avax-2020-listing-window-probe.yml`
- Workflow commit `0a7b048f589af4baa82af5c82968d3b16a6dc9ac`; script commit `7381da344d69f189a03faf6242b29d54948538b0`.
- Artifact ID 15399991943; SHA-256 `b6feeabceba919f54918d8576673528f7e7e5fab9b5a10deea8989af15199e91`. Artifact downloaded and JSON inspected.

Private evidence: `okxtester_private/research/G0_08_AVAX_2020_PERPETUAL_CANDLE_BASELINE_2026-11-30.md`.

**Correction to 12.63/12.64:** the earliest AVAX public candle evidence is now 2020-09-23, not 2021-12-01 or 2021-01-25. Those later samples remain valid checkpoints. The original official AVAX perpetual listing specification is still unlocated.

**Disposition:** the five target assets now have public market-data-implied contract-value observations as early as 2020-09-23 (AVAX) and official baseline sources for BTC, ETH, DOGE and SOL. G0-08 remains OPEN because continuous daily/effective-dated history and other instrument parameters remain incomplete. Gate 0 remains CONDITIONAL HOLD. No backtester assumptions change.



### 12.66 G0-08 monthly 2021–2026 five-asset contract-value grid — 2026-11-30

A read-only monthly grid sampled 20 one-minute candles at 12:00 UTC on the first day of each month from 2021-02-01 through 2026-11-01 (70 monthly anchors per asset) for BTC-USDT-SWAP, ETH-USDT-SWAP, SOL-USDT-SWAP, DOGE-USDT-SWAP and AVAX-USDT-SWAP.

**Result:** GitHub Actions run 46462540466 completed successfully. All 350/350 asset-month windows returned at least 15 completed nonzero-volume candles; zero no-data windows and zero API/data errors. Total 6,980/7,000 valid candles:
- BTC: 70 windows, 1,400 valid candles, all 0.01 BTC/contract.
- ETH: 70 windows, 1,400 valid candles, all 0.1 ETH/contract.
- SOL: 70 windows, 1,400 valid candles, all 1 SOL/contract.
- DOGE: 70 windows, 1,400 valid candles, all 1,000 DOGE/contract.
- AVAX: 70 windows, 1,380 valid candles, all 1 AVAX/contract.

The 20 omitted candles were zero-contract-volume AVAX candles across seven months (Oct 2022, Jan/Mar/Apr/May/Jul/Aug 2023); every valid AVAX candle in those windows still agreed on 1 AVAX/contract. No window showed ratio dispersion. All five assets retained one distinct exact implied value across all 70 monthly anchors.

This is substantially stronger than the prior quarterly grid. Combined with the Jan–Dec 2021 probe and AVAX Sep–Dec 2020 probe, public market data now supports the same effective base-coin amount per contract at sampled checkpoints from Sep 2020 through Nov 2026.

**Important limitation:** `volCcy/vol` identifies effective base-coin amount per contract; it does not independently separate historical `ctVal` from `ctMult`. Monthly sampling also cannot exclude temporary changes between monthly checkpoints. Historical `ctMult`, tick/lot/minimum/maximum size, position tiers, account-specific historical fees and G0-07 L2 semantics remain separate open items.

Implementation:
- `src/g0_08_monthly_contract_value_grid.py`
- `.github/workflows/g0-08-monthly-contract-value-grid.yml`
- Workflow commit `54e4010f136ca37dcd90a502cdc409f9a8ae4a87`; script commit `3b0cc99d7a1949cd90eb9e525e1438d33c0cb1d7`.
- Artifact ID 15399072143; SHA-256 `1f1c32bafc3782794e2a8a0cf7ce6a392c56f23c469c0d40fec670c29e8d6f22`. Artifact downloaded and JSON inspected.

Private evidence: `okxtester_private/research/G0_08_MONTHLY_2021_2026_CONTRACT_VALUE_GRID_RESULTS_2026-11-30.md`.

**Next step:** stop indiscriminate volume-ratio sampling. Use this monthly evidence to target the remaining gaps: historical `ctMult` and effective-dated tick/lot/minimum quantity, position tiers, and account fee applicability. Densify candle sampling only around any newly identified official candidate transition dates.

**Disposition:** the five effective contract face-value ratios are now strongly supported by public market data across monthly checkpoints from Feb 2021 through Nov 2026, plus earlier 2020 AVAX and 2021 January checks. G0-08 remains OPEN because continuous effective-dated proof, separate historical `ctVal`/`ctMult`, other instrument parameters and account-specific historical fees are incomplete. Gate 0 remains CONDITIONAL HOLD. No backtester assumptions change.



### 12.67 G0-08 external-source expansion — Tardis, Market History, Kaiko and social platforms — 2026-11-30

The external-source sweep moved beyond OKX help pages and public API documentation.

**Highest-value new lead: Tardis.dev OKX Swap archive.** Tardis documents OKX perpetual-swap historical data since 2019-03-30. Its OKX Swap WebSocket archive includes an `instruments` channel, described as listing, suspension and parameter-change updates, available in the documented v5 channel set from 2021-12-23. Tardis says it stores exchange-originated WebSocket messages without modification. The raw API examples require an API key; do not assume the no-key monthly CSV sample route includes the instruments channel. The documented legacy v3 channels through 2021-12-23 do not list an instruments channel. This is a third-party preserved archive of OKX-originated messages, potentially useful for exact parameter change times and values from Dec 2021 onward.

Sources:
- https://docs.tardis.dev/historical-data-details/okex-swap
- https://docs.tardis.dev/historical-data-details
- https://docs.tardis.dev/faq/data

**Market History contract-value dataset lead.** Market History documents a dated `ct_val` dataset with `valid_from`, `ct_val_ccy`, evidence `basis` and `recorded_at`; however, the Contract Values product is labelled Not live. Its documentation says pre-2023-08-20 16:00 UTC minute data lacks coin-volume fields in its source, and earlier values rely on listing records or the 2022-07-22 coin-denominated trade day. It warns that changes inside listings ending before then may be missed. Source: https://getmarkethistory.com/docs/contract-values/

**Important validation caveat:** current OKX API documentation defines derivative candle `vol` as contract count and `volCcy` as base-currency volume. The Market History source limitation raises a question about what historical data fields are actually populated before 2023-08-20. Therefore, the previous pre-2023-08-20 `volCcy/vol` ratio samples are now **provisional pending raw-field reconciliation**; they are not deleted or declared false. Do not treat them as independently conclusive until reconciled.

**Other provider routes:** Kaiko publicly describes reference data with derivatives contract details and exchange asset mapping, but historical effective-date coverage and access for the exact five swaps remain unverified. Tardis also documents historical trades, book, funding, mark/index and derivative-ticker feeds. CoinAPI, CryptoCompare and Coin Metrics remain candidate sources; no exact five-asset effective-dated OKX contract metadata was verified in this pass.

**Social platforms:** initial indexed searches targeting X/Twitter and Reddit for exact OKX swap IDs, `ctVal`, face value and contract-size terms produced no reliable historical records suitable for acceptance. This is not exhaustive of logged-in search, deleted posts or private groups. Community posts remain leads only. GitHub search surfaced OKX's public agent-skill docs for current instrument fields and an independent research toolkit; neither is itself a historical parameter archive.

Private evidence report: `okxtester_private/research/G0_08_EXTERNAL_SOURCE_EXPANSION_TARDIS_MARKETHISTORY_KAIKO_2026-11-30.md`.

**Next step:** prioritize determining whether Tardis's historical `instruments` channel contains the five target USDT swaps and the required parameter fields from 2021-12-23 onward; separately reconcile pre-2023-08-20 candle-volume semantics before relying on the old ratio grid. No vendor plan has been purchased and no credentials were shared.

**Disposition:** G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD. No backtester assumptions change.


### 12.68 G0-08 Tardis instruments-channel and metadata-access assessment — 2026-11-30

A focused review of Tardis's current API documentation confirms that its OKX Swap historical archive lists the v5 `instruments` WebSocket channel from 2021-12-23, describing it as instrument listing, suspension and parameter-change updates. Tardis says OKX swap history overall begins 2019-03-30, but the documented legacy v3 channel set before 2021-12-23 does not include `instruments`. This makes the raw channel a high-value candidate for effective-dated evidence from the v5 boundary onward, if the five target IDs and their change events are present.

The official OKX instruments payload schema contains the exact fields relevant to this audit: `ctVal`, `ctMult`, `ctValCcy`, `ctType`, `tickSz`, `lotSz`, `minSz`, size limits, `state`, `listTime` and `expTime`. Tardis's raw replay is described as exchange-native messages with local capture timestamps.

**Access caution:** Tardis documentation says first-day-of-month CSV samples are available without an API key, but the documented normalized CSV data types do not include an `instruments` dataset. Its HTTP API reference says unauthenticated raw feeds are available for first days of each month, while its FAQ describes raw replay as a Pro/Business feature. This access ambiguity is unresolved. No assumption is made that free access includes the instruments channel; no account, payment, paid plan or credentials are involved.

**Separate metadata API limitation:** Tardis's Instruments Metadata API requires active Pro or Business access for most exchanges. Its own documentation says the `changes` history is complete only for `contractMultiplier` updates tracked from exchange announcements; other historical changes are best-effort and may be incomplete. Therefore it is only a potential cross-check for contract multiplier, not a complete historical source for `ctVal`, tick, lot or minimum-size timelines.

Target IDs for any future no-cost sample validation: BTC-USDT-SWAP, ETH-USDT-SWAP, SOL-USDT-SWAP, DOGE-USDT-SWAP and AVAX-USDT-SWAP. Public documentation does not provide a per-symbol event coverage matrix or a sample historical change payload for these five IDs, so exact coverage, event density and payload completeness remain unverified. An attempt to inspect the live vendor metadata endpoint through the research browser was unsuccessful; this is a tooling limitation, not evidence that the endpoint is unavailable.

Sources:
- https://docs.tardis.dev/historical-data-details/okex-swap
- https://docs.tardis.dev/api/http-api-reference
- https://docs.tardis.dev/downloadable-csv-files/api
- https://docs.tardis.dev/faq/data
- https://docs.tardis.dev/api/instruments-metadata-api
- https://my.okx.com/docs-v5/en/

Private evidence: `okxtester_private/research/G0_08_TARDIS_INSTRUMENTS_CHANNEL_ACCESS_ASSESSMENT_2026-11-30.md`.

**Next step:** seek a genuinely free, no-key raw sample or written vendor clarification for the `instruments` channel. If free access is not confirmed, stop at the access gate; do not purchase. If a sample is available, inspect one monthly date for all five target IDs and validate the actual payload fields and timestamp semantics before designing bulk extraction. Pre-2021-12-23 and pre-2023-08-20 volume-ratio caveats remain unchanged.

**Disposition:** G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD. No historical parameter is newly accepted from documentation alone. No paid service was purchased, no credentials were shared, and no backtester assumptions changed.


### 12.69 G0-08 Tardis no-key instruments probe prepared — 2026-11-30

To resolve the documentation's no-key access ambiguity without purchasing a service or sharing credentials, a bounded manual GitHub Actions probe has been added to the private evidence repository.

- Script: `src/g0_08_tardis_no_key_instruments_probe.py`
- Workflow: `.github/workflows/g0-08-tardis-no-key-instruments-probe.yml`
- Manual trigger only (`workflow_dispatch`); it does not run automatically on pushes.
- Uses 2024-01-01 (a first-of-month sample date), requests three one-minute offsets (00:00, 12:00, 23:59 UTC) for the raw `instruments` channel, and checks the public exchange metadata endpoint.
- Examines only BTC-USDT-SWAP, ETH-USDT-SWAP, SOL-USDT-SWAP, DOGE-USDT-SWAP and AVAX-USDT-SWAP.
- Uses no API key, account credentials or paid access. Output is a JSON artifact retained for 30 days.

Both files were fetched back from GitHub and verified. The workflow has **not** been run; therefore no access outcome is claimed. If the three minutes return no matching records, that is inconclusive because no instrument parameter update may have occurred at those exact moments. An HTTP 401/403 would indicate that the raw channel is blocked without authorization under this test.

Private workflow: https://github.com/islamomanpk-boop/okxtester_private/blob/main/.github/workflows/g0-08-tardis-no-key-instruments-probe.yml
Private evidence report: `research/G0_08_TARDIS_INSTRUMENTS_CHANNEL_ACCESS_ASSESSMENT_2026-11-30.md`.

**Disposition:** G0-08 remains OPEN; Gate 0 remains CONDITIONAL HOLD. This is a prepared test only, not a completed data audit. No paid access, credentials, account data or trading actions were used.


### 12.70 G0-14 official full-day AVAX and SOL L2 archive audits — 2026-11-30

The canonical G0-14 report now records full-day streamed official 400-level L2 archive audits for both tick-size transition dates:

- **AVAX, 2023-08-24:** 1,419,755 JSON records; 0 malformed; 1,440 snapshots. Exact-Decimal snapshot prices corroborate the 0.01 → 0.001 displayed grid transition within the official 06:00–08:00 UTC adjustment window. First observed finer-grid level: 06:50:00.007 UTC. Archive SHA-256: `ce3e75cd0525ea2ba29c8590bdb4f3d7a70887842c2f28995f0f7a93d82ed4a9`.
- **SOL, 2023-11-10:** 7,328,240 JSON records; 0 malformed; 1,440 snapshots. Exact-Decimal snapshot prices corroborate the 0.001 → 0.01 displayed grid transition within the official 06:00–08:00 UTC adjustment window. Finer-grid prices remain in the 06:00 bucket; all examined snapshots from 07:00 onward use the 0.01 grid. Archive SHA-256: `93eb0ea98ff2c06cc31a49bb62ec540a462fadec46289caa74e8586b696eb263`.

The analyses use observed L2 snapshot levels, not exchange validation logs. They corroborate displayed price grids but do not prove every permitted order price or the exact activation instant.

**Gate disposition:** supporting evidence for G0-08 historical tick-size research; G0-08 remains OPEN because effective-dated tick/lot/minimum/contract metadata, historical fees and full five-asset coverage are incomplete. The full-day archive checks provide limited support for G0-07 data integrity, but do not resolve archive continuity guarantees, empty-side update semantics or execution-grade replay; G0-07 remains OPEN. G0-03 and G0-09 are unchanged. Gate 0 remains CONDITIONAL HOLD; Gate 1 COMPLETE; no Gate 2+ work is authorized.

Canonical report: `reports/g0_14_historical_instrument_metadata_archive_research_v1.json` (report commit `cc09fdb08f0ec605d19b801bdab80bc127afde26`).


## 12.71 Gate 2 immediate-entry alignment preflight — 2026-11-30

The final G0-05 canonical candidate artifact (workflow 46150045661; artifact ID 15265023491; ZIP SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`) was downloaded and independently inspected. The 4,947-row ledger contains 2,856 eligible-for-further-validation records: BTC 595, ETH 534, SOL 631, DOGE 494, AVAX 602. All 2,856 are confirmed and have `first_eligible_execution_bar_open_ts_ms = signal_available_at_ts_ms`. All 2,856 signal-availability timestamps align exactly to 1M, 3M, 5M and 15M bar boundaries. Under standard epoch-aligned OHLC resampling from the same 1M source, the first eligible aggregated-bar open is therefore the same first 1M constituent open. A separate broad comparison of immediate next-open market entries across these four resolutions is redundant for this cohort. Retain 1M as the primary path reference and focus further entry research on completed-lower-timeframe confirmation, pullback/limit, boundary retest, expiry/fill and adverse-selection rules. This is a preflight result only; it does not pass Gate 0, close Gate 2, or authorize PnL simulation. Full details: `docs/research_checkpoints/2026-11-30_gate2_immediate_entry_alignment_preflight_v1.md`.


### 12.72 Phase 3 entry-rule comparison protocol predeclared — 2026-11-30

A bounded entry-opportunity protocol is now recorded in `docs/research_checkpoints/2026-11-30_phase3_entry_rule_protocol_v1.md`.

It reuses the exact existing G0-05 eligible cohort (2,856 candidates; four families; five assets) and preserves all other dispositions and overlap/dependence metadata. Four methods are frozen: immediate 1m reference (no redundant timeframe rerun), signal-candle midpoint pullback, frozen range-boundary retest, and completed 3m/5m directional-close confirmation. Limit methods have a fixed 60-minute maximum wait, family-aware boundary invalidation, and separate touch/open-through/ambiguous classifications. OHLC touches are explicitly not exchange fills.

The planned output is descriptive opportunity, delay, waiting-path adverse/favourable movement, touch/confirmation, expiry/invalidation/censoring and cluster-aware summaries only. No PnL, stops/targets, profitability or strategy selection is authorized by this protocol. Gate 0 remains CONDITIONAL HOLD; this is not a Gate 2/3 closeout. Fee/funding audits are not repeated.

Checkpoint commit: `274da4fb21b273795957806d22881da4598d85a6`; verified file blob SHA: `e7d636d46c711c857b0b685594d71af147624cd1`.


### 12.73 Phase 3 entry opportunity audit completed — 2026-11-30

The predeclared E0–E3 descriptive entry-opportunity audit completed successfully in GitHub Actions run [46484355206](https://github.com/islamomanpk-boop/okxtester/actions/runs/46484355206). The exact canonical G0-05 cohort was reused: 4,947 dispositions (2,856 eligible, 1,884 rejected, 207 expired), 2,856 unique source events, 855 overlap clusters and 1,726 repeated-signal groups. Output artifact ID `15408643862`, ZIP SHA-256 `ddc0c789fbc56f7d9343b7a22aa9ea996f42215abb61c1ece348c25df66a00e7`; canonical candidate artifact ID `15265023491`, ZIP SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`.

Overall reference/touch opportunity rates: E0 immediate 1m 2,856/2,856; E1 signal midpoint 1,883/2,856 (65.9%); E2 frozen boundary 1,619/2,856 (56.7%); E3 completed 3m confirmation 2,428/2,856 (85.0%); E3 completed 5m confirmation 2,342/2,856 (82.0%). E1/E2 counts are OHLC touch opportunities only, not fills. Of E1 touches, 1,070 had no ambiguity flag, 484 were open-through/gap-crossed, and 329 shared a candle with invalidation. Of E2 touches, 701 had no ambiguity flag, 19 were open-through/gap-crossed, and 899 shared a candle with invalidation. Family-specific results and limitations are in `docs/research_checkpoints/2026-11-30_phase3_entry_opportunity_results_v1.md`.

Implementation: `research/phase3_entry_rule_opportunity_audit_v1.py`; synthetic tests 7/7 passed; workflow `.github/workflows/phase3-entry-opportunity-audit.yml`. The artifact contains the JSON summary and 14,280-row candidate/method CSV. Source CSV hashes and Git blob IDs are included in the report.

**Interpretation:** the four Phase 3 families have materially different midpoint and boundary-touch rates; the same-candle ambiguity on boundary retests is substantial. Completed 3m/5m confirmation occurs more often in this cohort, but this is not evidence of superior price, fills, risk or profitability. Next research remains descriptive: entry reference price versus signal close/boundary and pre-entry favourable/adverse path by family, asset and overlap cluster.

**Disposition:** no fill model, stop/target simulation, trade PnL or profitability claim. Fees/funding were not re-audited. Gate 0 remains CONDITIONAL HOLD; this is not a Gate 2/3 closeout.


### 12.74 Entry reference-price and waiting-path descriptives — 2026-11-30

A follow-up audit in GitHub Actions run [46484843862](https://github.com/islamomanpk-boop/okxtester/actions/runs/46484843862) succeeded with the same frozen 2,856 eligible candidates and 14,280 method rows. Artifact ID `15408304876`, ZIP SHA-256 `b1a8171b396bd6040f236ef081d44eb0ab894110d72181862b83f55cfc6b0250`. The output adds side-adjusted reference-price distance to signal close and frozen boundary, plus family/asset/status summaries of wait favourable/adverse excursions.

Side-adjusted distance median versus signal close: E0 immediate 1m 0.00 bps; E1 midpoint touch -7.23 bps; E2 boundary touch -14.08 bps; E3 3m confirmation +7.36 bps; E3 5m confirmation +9.22 bps. Positive is adverse and negative favourable. E1/E2 values are frozen limit reference levels conditional on OHLC touch opportunity, not fill prices. E3 is conditional on confirmation. Family-specific medians and waiting-path distributions are in `docs/research_checkpoints/2026-11-30_phase3_entry_price_and_waiting_path_v1.md`.

Waiting-path median favourable/adverse excursions: E1 17.96/9.40 bps (n=2,061); E2 24.41/15.58 bps (n=2,502); E3 3m 11.86/9.92 bps (n=2,856); E3 5m 14.55/12.64 bps (n=2,856). E1/E2 exclude the touch candle; E3 includes complete confirmation bars. Different conditional denominators mean these are descriptive, not directly comparable trade returns.

**Next:** post-reference adverse path distributions by family, asset, side and overlap cluster, keeping conditional denominators explicit. No entry winner selected, no stop/target/PnL work, no fees/funding rerun. Gate 0 remains CONDITIONAL HOLD; no Gate 2/3 closeout.


### 12.75 Post-reference adverse-path and overlap-cluster descriptives — 2026-11-30

The next bounded descriptive pass succeeded in GitHub Actions [run 46485273539](https://github.com/islamomanpk-boop/okxtester/actions/runs/46485273539); 10/10 synthetic tests passed. Artifact ID `15408093290`, ZIP SHA-256 `84218440ac2f80582c24991a550572a86f45c96ae45df8cd5f8cbef28978532d`. It retains the same 2,856 candidates and adds 292 method/family/asset/side/boundary/disposition path groups and 150 overlap-cluster adverse-path groups.

At the pooled method level, candidate-level P50/P90 adverse excursion (bps) at 15m/60m/240m respectively: E0 16.10/51.13, 32.80/107.80, 64.13/205.19; E1 18.96/62.68, 35.69/121.75, 68.22/210.10; E2 17.97/63.85, 35.67/118.53, 67.07/209.94; E3 3m 16.04/51.07, 33.98/109.04, 63.81/199.87; E3 5m 16.37/51.80, 33.14/104.14, 62.32/193.99. Equal-weighted overlap-cluster median P50/P90 distributions are reported separately in `docs/research_checkpoints/2026-11-30_phase3_post_reference_adverse_path_v1.md`.

**Measurement caveat:** E1/E2 adverse windows start after the touch candle and are not post-fill outcomes; E0/E3 start from bar-open references, and confirmation/touch denominators differ. No method ranking or profitability inference is allowed. The cluster summaries preserve dependence; candidate rows are not independent.

Next: review the detailed family/asset/side/cluster tables for material outliers, then decide whether entry work is sufficient to move to a separately predeclared stop/target hypothesis study. Do not expand into a large parameter grid. No stop/target simulation or PnL yet; Gate 0 remains CONDITIONAL HOLD.


A further review of the 150 cluster-path groups added a bounded high-tail watchlist to the checkpoint. Notable 60m cluster-median P90 cells include E2 SOL support rejection LONG 230.1 bps (22 clusters), E2 SOL resistance rejection SHORT 229.6 bps (21 clusters), E1 AVAX support rejection LONG 214.2 bps (45 clusters), E1 SOL resistance rejection SHORT 193.1 bps (42 clusters), and E0 DOGE breakout continuation LONG 185.0 bps (47 clusters). These are outlier-review targets, not exclusions or independent-trade estimates. See section 6 of `docs/research_checkpoints/2026-11-30_phase3_post_reference_adverse_path_v1.md`.



### 12.76 Phase 3 structural stop/target geometry audit (2026-11-30)

GitHub Actions [run 46487993105](https://github.com/islamomanpk-boop/okxtester/actions/runs/46487993105) succeeded; 10/10 synthetic contract tests passed. The same G0-05 canonical ledger (4,947 dispositions; 2,856 eligible) was reused and all dispositions retained. Artifact ID 15409823711, ZIP SHA-256 de358e6bfae0bc8ae0bbd18ace94fbef2763a7a58ac8dc4b35072830652e2861. The 46,698 output rows cover E0 immediate 1m and E3 completed 3m/5m references; E1/E2 touch-only methods were excluded because OHLC touch is not a verified fill.

Predeclared stop references: signal-candle extreme, family invalidation boundary, and the farther adverse of both. Targets: range midpoint; opposite range boundary for rejection families; one-range-width measured move for breakout continuation. The report includes 600 family/asset/side/stop/target groups.

For the farther-of-both stop, pooled geometric R P50 values for E0 were 3.01 (midpoint), 6.89 (opposite boundary/rejections), and 7.85 (measured move/breakouts); E3 3m 2.39, 5.66, 6.10; E3 5m 2.26, 5.42, 5.79. Cluster-median R P50/P90 and full family/asset breakdowns are in docs/research_checkpoints/2026-11-30_phase3_structural_stop_target_geometry_v1.md.

**Critical limitation:** these are geometric distances only, not evidence targets are reached or stops survive. E3 has 428 no-confirmation candidates at 3m and 514 at 5m. No path collision, intrabar ordering, fill, PnL, win rate, expectancy, drawdown or profitability was tested. No entry or stop/target winner selected. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 remain not formally closed.

Next bounded step: 1m path feasibility with conservative same-candle ambiguity, stop gaps, missing-minute censoring, expiry, and cluster dependence. Do not tune the geometry using outcomes.



### 12.77 Phase 3 1m stop/target path feasibility (2026-11-30)

GitHub Actions run 46489797496 succeeded; 12/12 synthetic tests passed. The workflow checksum-verified and reused the frozen geometry artifact 15409823711 and canonical G0-05 ledger artifact 15265023491. Exact cohort: 2,856 eligible candidates, no regeneration; 46,698 geometry rows and 600 summary groups. Output artifact 15412151006, ZIP SHA-256 8dc592fab14c1510fa178ee102d9441c4a1109d7f95b539f04c751735ee0939a.

Conservative 1m OHLC first-event scan: maximum 240 minutes or candidate expiry. Full 46,698-row accounting: 9,244 geometry-invalid rows; 22,128 stop touches; 59 exact stop-open touches; 3,049 target touches; 12,077 no-touch window ends; 141 expired/no-touch; zero same-bar stop/target ambiguities; zero strict gap-through events; zero missing-minute/data-end censors.

For valid OUTER_OF_BOTH geometry rows, first-stop-event rates ranged 46.8–63.4% across E0/E3 references and target definitions. First-target-touch rates ranged 1.4–19.3%; no-touch/expiry ranged 29.0–49.3%. Full table and limitations are in docs/research_checkpoints/2026-11-30_phase3_stop_target_1m_path_feasibility_v1.md.

These are dependent geometry variants, not independent trades. Stop touch is not a verified stop fill; target touch is not a verified limit fill. No PnL, realised R, win rate, expectancy, drawdown, profitability or strategy selection. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 not formally closed.



### 12.78 Family-level path interpretation (derived from frozen 1m path artifact)

The family-level and stop-model sensitivity tables were added to the 2026-11-30 path checkpoint. Under OUTER_OF_BOTH, primary target first-touch rates were low for measured-move breakout targets (4.7–5.7%) and opposite-boundary targets for failed-breakout/rejection families (1.0–2.1%) during the 4h window. Midpoint first-touch rates were higher for rejection families (13.8–24.6%) and failed-breakout reversals (13.1–16.1%). These are not fills or profitability. Family invalidation stops had materially higher first-stop event rates for breakout and failed-breakout families than the farther-of-both / signal-extreme stop. Wider stop distances trade lower touch frequency for higher risk distance; no stop model is selected. Keep the path and geometry outputs together for any later execution accounting.



### 12.79 Dependence-aware path cluster rollup

GitHub Actions run 46490746983 succeeded; 4/4 tests passed. The job verified and reprocessed the frozen path artifact; output artifact 15412496635, ZIP SHA-256 6044145ca6588c59367773d1b566d569e7e594cc17c65ab07654290ebfaaf6b8. For OUTER_OF_BOTH, it classified 6,140 entry/family/asset/side/target/overlap-cluster combinations: E0 2,174 (794 STOP_FIRST, 142 TARGET_FIRST, 499 NO_TOUCH, 739 MIXED); E3 3m 1,999 (634, 152, 610, 603); E3 5m 1,967 (613, 160, 613, 581). These are cluster-combination units, not unique independent market events. Mixed groups confirm candidate-level outcomes often disagree within an overlap cluster. Full details are in the Phase 3 1m path checkpoint and artifact.


### 12.80 Target-first, later-stop follow-up under an unfilled-target assumption — 2026-12-01

GitHub Actions [run 46567367409](https://github.com/islamomanpk-boop/okxtester/actions/runs/46567367409) succeeded; 8/8 synthetic contract tests passed. The first run caught a non-contiguous test fixture; the fixture was corrected and the data-gap censoring rule retained. The workflow checksum-verified and reused the frozen 1m path artifact 15412151006 and G0-05 canonical candidate artifact 15265023491. Output artifact 15447814118; ZIP SHA-256 `a66d12b76aef42f7e432e7438a99321e55c2c2c1f969870e4048503a2960232a`.

For valid `OUTER_OF_BOTH` rows whose first path event was a target touch/open touch/target gap, the scan began strictly after the target-touch candle and continued to 240m from entry or source expiry. It retained the same 2,856 eligible candidates and yielded 1,089 target-first geometry rows / 129 method-family-asset-side-target groups. Outcomes: 989 no later stop touch by window end (90.82%); 99 later stop touches under the conditional unfilled-target scenario (9.09%); 1 row had no follow-up window (0.09%); zero stop gaps or data censors. For the 99 later stop touches, median delay from target-touch candle to later stop-touch candle was 100m (P90 163m; range 9–221m).

Family counts: breakout continuation 0/144 later stop touches; failed-breakout reversal 30/330; resistance rejection 39/371; support rejection 30/244 (one row had no follow-up window). Dependence-aware grouping yielded 885 cluster-combination units: 809 uniformly no-later-stop, 54 uniformly later-stop, and 22 mixed within cluster. These are not independent market events.

**Interpretation:** most target-first rows did not revisit the stop within the remaining observation window in this conditional scenario; a smaller portion did. This is not a claim that target orders fail to fill, and it is not a post-fill trade outcome. Target touch is not a verified fill; stop touch is not a verified execution. No PnL, win rate, expectancy, drawdown, profitability or strategy selection. Full methodology and caveats: `docs/research_checkpoints/2026-12-01_phase3_target_touch_unfilled_later_stop_v1.md`. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 are not formally closed.

### 12.81 Frozen Phase 3 execution-state consolidation — 2026-12-01

GitHub Actions [run 46568143241](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568143241) succeeded; 7/7 contract tests passed. It checksum-verified and reused the three prior artifacts: entry opportunity (14,280 rows; artifact 15408643862), 1m stop/target path (46,698 rows; artifact 15412151006), and target-unfilled later-stop follow-up (1,089 rows; artifact 15447814118). Frozen cohort remained 2,856 eligible candidates across BTC/ETH/SOL/DOGE/AVAX. Consolidated output artifact 15449003004, ZIP SHA-256 `108a51d1aef95017e3d59407283272410eb4e4cd7537df5362247a500f2eb128`; output is a 62,067-row ledger with separate ENTRY_METHOD (14,280), BARRIER_PATH (46,698) and TARGET_UNFILLED_FOLLOWUP (1,089) record types.

Entry-state accounting retains the five predeclared methods: E0 reference open 2,856; E1 midpoint touch opportunity 1,883 / expired 559 / invalidated 414; E2 boundary touch opportunity 1,619 / expired 1,237; E3 3m confirmation 2,428 / no confirmation 428; E3 5m confirmation 2,342 / no confirmation 514. E1/E2 touches remain unfilled opportunities.

Barrier-path rows across geometry variants: E0 9,000 stop touches (including exact open touches), 963 target touches, 4,001 no-barrier/expiry and 3,172 invalid geometry; E3 3m 6,780 / 1,039 / 4,118 / 3,059; E3 5m 6,407 / 1,047 / 4,099 / 3,013. These are variant rows, not unique trades. The OUTER_OF_BOTH cluster rollup retained mixed-within-cluster groups (742 E0, 606 E3 3m, 584 E3 5m).

Target-first/unfilled-target follow-up: 99 later stop touches, 989 no later stop touches by window end, and 1 no-follow-up-window row. This is a conditional counterfactual path state; no target non-fill is asserted. E1/E2 were not given barrier outcomes as if touch opportunities were filled.

Full checkpoint: `docs/research_checkpoints/2026-12-01_phase3_execution_state_consolidation_v1.md`. This is a reproducible accounting contract, not a trade simulation. No fills, PnL, win rate, expectancy, drawdown, profitability or strategy selection. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 are not formally closed. Next bounded step: predeclare an assumption-labelled execution simulation protocol and synthetic tests before applying it to the frozen cohort. Do not repeat fees/funding absent a concrete material defect.
### 12.82 Predeclared execution-aware simulation protocol — 2026-12-01

Following the frozen state consolidation (section 12.81), protocol V1 was committed at `docs/research_checkpoints/2026-12-01_phase3_execution_aware_simulation_protocol_v1.md`. It freezes E0/E3 market-entry proxies; E1/E2 limit scenarios (unfilled lower bound, clean-touch upper bound, strict-penetration proxy); separate open-through and same-bar invalidation states; stop-gap handling; target-touch upper-bound versus target-unfilled counterfactual; 240m/source-expiry horizon; and missing-minute censoring. No scenario is asserted to be a historical fill.

Protocol is predeclared and **not yet executed**. Next: implement synthetic contract tests for activation, expiry, fill-proxy separation, stop/target ambiguity, gaps and censoring. Only after those pass should bounded scenario accounting run on the frozen cohort. No PnL/profitability claims; Gate 0 remains CONDITIONAL HOLD.

### 12.83 Execution-contract primitives synthetic validation — 2026-12-01

GitHub Actions [run 46568541366](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568541366) succeeded; **16/16 synthetic tests passed**. Pure primitives now classify first eligible 1m bar, earliest E1/E2 expiry, touch-upper-bound versus strict penetration, open-through limit, same-bar invalidation, stop gap/open touch, target touch/open-through, same-bar barrier ambiguity and missing-minute censoring. Implementation: research/phase3_execution_contract_primitives_v1.py; tests: tests/test_phase3_execution_contract_primitives_v1.py; workflow: .github/workflows/phase3-execution-contract-synthetic-tests.yml. Full note: docs/research_checkpoints/2026-12-01_phase3_execution_contract_synthetic_validation_v1.md.

This validates state-classification primitives only. No frozen-cohort scenario runner or market-data execution has been run yet; no historical fill fidelity, PnL or profitability is established. Next: integrate the primitives into bounded scenario accounting over the unchanged 2,856 candidates, preserving unfilled/touch-upper-bound/penetration scenarios separately. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 not formally closed.

### 12.84 E1/E2 limit-entry scenario accounting — corrected run — 2026-12-01

GitHub Actions [run 46568913378](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568913378) succeeded; 10/10 scenario tests passed. The execution primitive regression workflow [run 46568906715](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568906715) also passed 18/18 tests. The same frozen entry-opportunity artifact 15408643862 and 2,856 candidates were reused; 5,712 E1/E2 rows expanded into 17,136 method/scenario rows. Output artifact 15449541051, ZIP SHA-256 `bf52dad9298df5ec8c393d885119a30da038c68b3f3592d4e416cebfd9ef56cb`.

Corrected clean-touch upper-bound proxy counts: E1 midpoint 1,070; E2 boundary 701. Strict-penetration proxy counts: E1 1,003; E2 549. The E1 correction is important: the initial 1,015 count included 12 tiny floating-point representation tails in serialized reference levels. Decimal comparison plus a numerical-noise tolerance (1e-12 × max(abs(level), 1)) now suppresses those representation artefacts; this is not a tick-size or execution buffer. E1 has 484 open-through and 329 same-bar touch/invalidation cases; E2 has 19 open-through and 899 same-bar ambiguity cases. These remain unresolved, not fills. Overlap clusters with at least one touch-upper-bound / penetration proxy: E1 566 / 550 of 855; E2 400 / 354 of 855.

This is entry-only sensitivity accounting. No E1/E2 stop/target path was simulated because entry fill is unverified. No PnL or profitability. Full checkpoint: `docs/research_checkpoints/2026-12-01_phase3_limit_entry_fill_scenarios_v1.md`. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 not formally closed. Next decision: whether to run E1/E2 exit paths under clearly separated conditional fill scenarios or avoid an assumption-heavy expansion.
### 12.85 E1/E2 conditional exit-path scenarios — 2026-12-01

GitHub Actions [run 46569572159](https://github.com/islamomanpk-boop/okxtester/actions/runs/46569572159) succeeded; 10/10 synthetic path tests passed. The exact 2,856 eligible G0-05 candidates and frozen E1/E2 entry-opportunity rows were reused. The output contains 102,816 geometry/path rows across two methods, three fill scenarios and six stop/target variants per candidate. Artifact 15448839765; ZIP SHA-256 `c68fab548571cd9ce544b8caac003c25a4f715d01df91e99d15b1a179a942a82`.

Touch-upper-bound / strict-penetration proxy entries: E1 1,070 / 1,003; E2 701 / 549. Valid geometry rows: E1 5,295 / 4,970; E2 1,724 / 1,298. The unfilled lower-bound has no position and no exit path. All paths begin strictly after the touch candle and run to 240m from its open or source expiry. Valid-geometry outcomes (touch-upper / penetration): E1 stop touches 3,778 / 3,536 (including exact stop-open and stop gaps), target touches 236 / 230, no barrier or expiry 1,275 / 1,204; E2 stop touches 1,290 / 942, target touches 64 / 56, no barrier or expiry 370 / 300. These are geometry variants, not independent trades.

Important structural finding: for E2 touch-upper-bound entries, FAMILY_INVALIDATION_BOUNDARY generated 1,402 STOP_NOT_BEYOND_ENTRY rows and zero valid geometries because the entry reference is the frozen boundary itself. SIGNAL_EXTREME and OUTER_OF_BOTH each retained 862 valid rows, 228 stop-not-beyond and 312 target-not-favourable rows. Do not force a zero/negative stop distance into a trade.

No same-bar stop/target ambiguity, target-gap-open, missing-minute gap or data-end censor was observed in valid post-touch paths. This is conditional OHLC path feasibility, not verified fills or profitability. Full checkpoint: `docs/research_checkpoints/2026-12-01_phase3_e1_e2_conditional_exit_path_scenarios_v1.md`. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 not formally closed.
### 12.86 Combined E0/E3 reference and E1/E2 conditional path comparison — 2026-12-01

A cross-audit of frozen path artifacts 15412151006 and 15448839765 compared first-event distributions across the five entry methods and E1/E2 fill scenarios. Valid geometry rows and conditional stop/target/no-barrier counts are tabulated in `docs/research_checkpoints/2026-12-01_phase3_entry_method_fill_scenario_comparison_v1.md`.

Key caution: E0/E3 paths begin at the reference-entry 1m bar; E1/E2 paths begin strictly after the touch candle. The conditional cohorts and path windows differ, and every candidate has multiple stop/target geometry variants. The resulting percentages are not method rankings, win rates or independent-trade estimates. E2 family-invalidation stop is structurally not beyond the range-boundary entry and remains invalid rather than repaired. No PnL/profitability or strategy selection. Gate 0 remains CONDITIONAL HOLD.

**Disposition:** stop adding more entry-price variants for now. Next bounded task: cluster-aware family × asset × side aggregation of existing path states, to determine whether descriptive patterns are concentrated in particular coins or repeated-event clusters. Only material anomalies should trigger another execution audit.
### 12.87 Family × asset × side cluster path review — 2026-12-01

GitHub Actions [run 46570236987](https://github.com/islamomanpk-boop/okxtester/actions/runs/46570236987) succeeded; 8/8 tests passed. It checksum-verified and combined the frozen E0/E3 path artifact 15412151006 and E1/E2 conditional path artifact 15448839765, filtering to the fixed OUTER_OF_BOTH stop for dependence review only. Output artifact 15449861660; 208 family × asset × side × method/scenario cells.

Mixed-within-cluster counts: E0 739/2,174 (34.0%); E3 3m 603/1,999 (30.2%); E3 5m 581/1,967 (29.5%); E1 touch upper 201/1,207 (16.7%); E1 penetration 183/1,161 (15.8%); E2 touch upper 50/664 (7.5%); E2 penetration 30/535 (5.6%). Units are method/scenario × family × asset × side × target-model × overlap-cluster combinations, not unique independent events. Smaller E1/E2 denominators reflect their proxy-fill and valid-geometry subsets.

High mixed-proportion review cells include E0 BTC failed-breakout SHORT 37/77 (48.1%), E3 3m BTC resistance-rejection SHORT 41/91 (45.1%), E0 AVAX support-rejection LONG 45/100 (45.0%), E0 DOGE support-rejection LONG 35/78 (44.9%) and E0 ETH support-rejection LONG 39/90 (43.3%). These are review priorities, not exclusions or strategy rankings. Full checkpoint: `docs/research_checkpoints/2026-12-01_phase3_family_asset_side_cluster_path_review_v1.md`.

**Disposition:** freeze further entry/path variant expansion. Next prepare a Phase 3 evidence-and-readiness matrix separating completed descriptive work from remaining material Gate 0 blockers and minimum acceptance requirements. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 not formally closed.
### 12.88 Phase 3 evidence/readiness matrix — 2026-12-01

Created `docs/research_checkpoints/2026-12-01_phase3_evidence_readiness_matrix_v1.md` to freeze completed descriptive research, current Gate 0 statuses and the minimum remaining acceptance work. Phase 3's candidate, entry, geometry, OHLC path, conditional fill-scenario and dependence-aware cluster research is substantially complete and reproducible. Verified exchange fills / execution-grade replay remain open.

G0-04/G0-05 remain accepted/closed; G0-03/G0-07/G0-08/G0-09 remain open as previously documented. Gate 0 remains CONDITIONAL HOLD; Gate 1 complete; Gates 2+ not formally closed. Efficiency decision retained: do not repeat funding coverage or fee probes; G0-08 only gets a materiality follow-up. Next bounded focus: G0-07 historical L2/replay semantics and G0-09 stop/funding trigger provenance, with G0-03 limited to exact settlement mark/time provenance.

## 12.89 User-approved research-only Phase 3 acceptance — 2026-12-01

The user explicitly approved the research-only acceptance route for G0-07 and G0-09. Full decision: `docs/research_checkpoints/2026-12-01_phase3_research_only_acceptance_decision_v1.md`.

- G0-07 and G0-09 are accepted **as limitations for bounded research**, not technically passed. Historical L2 execution-grade replay, queue/latency/market impact, historical account stop-trigger selection and exact historical funding/mark assessment provenance remain unverified.
- G0-03 exact funding assessment mark/time provenance remains unresolved; completed coverage/integration work is not repeated, and candle-close values remain labelled proxies.
- G0-08 historical effective-dated fee/instrument metadata remains incomplete; the existing demo snapshot and frozen baseline assumptions are reused without repeating probes.
- **Gate 0 remains CONDITIONAL HOLD / not passed. Gate 1 remains COMPLETE.** This decision does not authorize Gate 2 execution-resolution claims, Gate 6 strategy PnL, profitability claims, verified fills, or live readiness.
- The permitted next step is bounded, assumption-labelled scenario accounting on the unchanged frozen five-asset / 2,856-candidate cohort, using existing artifacts and preserving unfilled bounds, touch proxies, gaps, same-bar ambiguity, expiry, missing-data censoring and overlap-cluster dependence.
- No more entry-variant expansion or broad L2, fee, funding-coverage, or trigger-provenance searches absent a concrete material defect. Do not start the other phases until Phase 3 is formally closed.



## 12.90 Phase 3 research-only scenario accounting closeout — 2026-12-01

Checkpoint: `docs/research_checkpoints/2026-12-01_phase3_research_only_scenario_accounting_closeout_v1.md`. Consolidates the frozen 2,856-candidate / five-asset entry opportunity, E0/E3 path, E1/E2 conditional fill/path, target-unfilled counterfactual and dependence-aware cluster results. The seven scenario denominators remain separate; E1/E2 are conditional unverified fill proxies and path variants are not independent trades. No method selected and no asset excluded.

**Disposition:** stop further entry/stop/target variant expansion absent material defect. Next bounded task: Phase 3 evidence synthesis and completion-scope decision. G0-07/G0-09 are accepted limitations, not technically passed; G0-03/G0-08 remain unresolved. Gate 0 CONDITIONAL HOLD; Gate 1 COMPLETE; Gates 2+ not formally closed. No fills, execution-grade replay, PnL or profitability claims.


## 12.91 Phase 3 research-only completion-scope assessment — 2026-12-01

Assessment: `docs/research_checkpoints/2026-12-01_phase3_research_only_completion_scope_assessment_v1.md`. Descriptive and OHLC scenario work is substantially complete; the full eight-gate trading-system roadmap is not. Gate 2 is not a complete same-cohort fill-validated 1M/3M/5M/15M comparison; Gates 3–5 remain partial/not accepted; Gates 6–7 have not run.

G0-07/G0-09 are accepted limitations by user approval. G0-03 exact funding assessment mark/time and G0-08 historical effective-dated fee/instrument metadata remain unresolved. Recommendation: for a restricted research-only closeout, retain G0-03/G0-08 as limitations too, without repeating coverage/fee probes. They remain blockers to executable cost/funding/PnL claims.

**Await explicit user decision** on accepting G0-03/G0-08 as limitations and closing Phase 3 at research-only scope. No automatic Phase 1 handoff. Gate 0 remains CONDITIONAL HOLD; no Gate 2–7 technical completion or profitability claim.

## 13. Phase 3 Strategy Discovery kickoff — 2026-12-01

**Status:** STARTED — exploratory protocol frozen; results not yet reviewed.

- Frozen protocol: `docs/research_checkpoints/2026-12-01_phase3_strategy_discovery_protocol_v1.md`.
- Protocol commit: `d84280bb9f4247163c0603713168b757d887c248`.
- Population: existing frozen G0-05 ledger only (4,947 ledger rows; 2,856 eligible candidate IDs), five assets BTC/ETH/SOL/DOGE/AVAX.
- Separate families: breakout continuation, failed-breakout reversal, resistance rejection, support rejection.
- Method: synthesize existing entry-opportunity, path-feasibility, conditional E1/E2, and family/asset/side/cluster evidence. Preserve distinct entry/fill scenarios and their differing path start conventions. Count overlap clusters as dependence groups, not automatically independent events.
- No new candidate generation, broad fee/funding/L2 audit, entry-variant expansion, parameter optimization, PnL backtest, profitability claim, or OOS inspection.
- Decision labels: FOLLOW-UP CANDIDATE, WEAKENED / DO NOT PROMOTE, or UNRESOLVED. No family is selected at kickoff.

**Next action:** implement and test the reproducible evidence synthesis, then archive its output, provenance, interpretation and family-by-family disposition. Gate 0 remains CONDITIONAL HOLD; Gate 2–7 statuses are unchanged. This kickoff does not close Phase 3 or authorize Phase 1.

## 13.1 Phase 3 Strategy Discovery results — 2026-12-01

Checkpoint: `docs/research_checkpoints/2026-12-01_phase3_strategy_discovery_results_v1.md`.

- Reproducible synthesis workflow run `46575499076` SUCCESS; 7/7 tests passed; output artifact `15452582200`; ZIP SHA-256 `1ef46a1d48de3c35e18d90ed761f2c3156cd71a4d4118f621639e0d3048c1cad`. All four frozen input archives were SHA-256-verified in the workflow.
- Frozen population remains 2,856 eligible candidates / 855 overlap clusters / five assets. No candidates were regenerated and no parameter grid or new data were introduced.
- Fixed E3-3m / existing family target / OUTER_OF_BOTH screen: breakout continuation 871 valid (56.7% stop-first, 5.5% target-first, 37.8% no barrier); failed-breakout reversal 625 (54.1%, 15.8%, 30.1%); resistance rejection 490 (40.8%, 24.1%, 35.1%); support rejection 437 (45.5%, 17.2%, 37.3%).
- Dispositions: breakout continuation WEAKENED / DO NOT PROMOTE; failed-breakout reversal UNRESOLVED; resistance rejection FOLLOW-UP CANDIDATE only; support rejection UNRESOLVED.
- Resistance rejection midpoint target-first paths appear in all five assets (21.6–26.9% candidate-level by asset); 34 target-first cluster groups, 55 stop-first, 42 no-barrier and 88 mixed out of 219 target-model-specific cluster groups. This warrants a bounded robustness question only, not strategy selection.
- Next: commit a separate pre-analysis protocol for a time-segment / overlap-cluster robustness review of resistance rejection, defining segmentation and stopping rules before subgroup outcome inspection. Keep the frozen candidate, entry, stop and target definitions. Do not inspect reserved final OOS.
- E0/E3 and E1/E2 timing/fill bases remain separate; E1/E2 touches are not verified fills. No PnL/profitability/live-readiness claim. Gate 0 CONDITIONAL HOLD; G0-03/G0-08 unresolved, G0-07/G0-09 accepted only as research limitations; no phase handoff.

## 13.2 Resistance rejection robustness results — 2026-12-01

Checkpoint: `docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_robustness_results_v1.md`.

- Frozen pre-analysis protocol: `docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_robustness_protocol_v1.md`; workflow run `46578428895` SUCCESS; 5/5 tests passed; output artifact `15453671647`, digest `sha256:e1f04c458d8785298600449e39c96354ca84a3d186f8e94c0bff64864c70e025`.
- Frozen eligible cohort unchanged: 563 resistance-rejection candidates / 243 overlap clusters / five assets. Fixed E3-3m / RANGE_MIDPOINT / OUTER_OF_BOTH scenario: 490 valid paths, 200 stop-first (40.8%), 118 target-first (24.1%), 172 no-barrier (35.1%).
- Four eligible UTC quarters met the predeclared descriptive direction rule: 2026-Q1 (56 valid), Q2 (172), Q3 (160), and partial Q4 (56). 2025-Q4 is coverage-only (19 cohort clusters, below 20 minimum; only three assets met valid-outcome coverage). Do not treat partial Q4 as a complete quarter.
- 219 valid-path overlap-cluster groups: 55 STOP_FIRST, 34 TARGET_FIRST, 42 NO_BARRIER, 88 MIXED (40.2%). Stop-first remained more common than target-first in every eligible quarter. Cluster dependence and mixed outcomes remain material.
- Disposition: resistance rejection remains FOLLOW-UP RESEARCH CANDIDATE ONLY; no strategy selected. Stop adding variants. Next decision: whether to accept G0-03/G0-08 as limitations and formally close Phase 3 at restricted research-only scope, or keep Phase 3 open. G0-07/G0-09 remain accepted only as research limitations; Gate 0 CONDITIONAL HOLD; no Phase 1 handoff or profitability claim.


## 12.92 Phase 3 restricted research-only closeout decision — 2026-12-01

Decision record: `docs/research_checkpoints/2026-12-01_phase3_research_only_closeout_decision_v1.md`.

The user delegated the decision after the recommendation to close the bounded research scope. Phase 3 is now **CLOSED AT RESTRICTED DESCRIPTIVE/OHLC SCENARIO RESEARCH SCOPE**. G0-03 and G0-08 are accepted as limitations for this scope; G0-07 and G0-09 were already accepted as research limitations. None of these items is technically passed by this decision.

Gate 0 remains CONDITIONAL HOLD / NOT PASSED; Gate 1 COMPLETE; Gate 2 NOT FORMALLY COMPLETE; Gate 3 PARTIAL; Gate 4 PARTIAL; Gate 5 NOT COMPLETE; Gates 6–7 NOT RUN. No verified fills, execution-grade replay, realized PnL, expectancy, profitability, live readiness, or selected strategy is established. Resistance rejection remains FOLLOW-UP RESEARCH CANDIDATE ONLY.

The full trading-system Phase 3 scope is deferred, not deleted. Stop broad repeated fee/funding/L2/trigger-provenance and entry/stop/target variant searches absent concrete material new evidence. Phase 1 is next in the agreed sequence but has not been started by this closeout; it requires a separate protocol kickoff.


## 13.3 Resistance-rejection executable strategy test — 2026-12-01

- Protocol: docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_executable_strategy_test_protocol_v1.md.
- Results: docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_strategy_test_results_v1.md.
- Workflow 46581447699 SUCCESS; 8/8 tests passed; artifact 15454773066; digest sha256:e71bc7e0107e92bc6f9ed35c4b76ad9ee25f212b55d00b1b65abe6d381701ac4.
- 563 frozen resistance-rejection candidates / 243 clusters; 491 E3 3m confirmations / 72 no-confirmations. Five assets used the frozen 569,125-row common 1m intersection.
- Seven fixed variants: common 0.75% stop / 1.50% target across all assets; signal-high, upper-boundary and outer-of-both structural stops, each paired with 1R and 1.5R targets.
- All seven combined five-asset independent-ledger results were negative. Common fixed baseline: 421 trades, -$136.25 across $5,000 total ring-fenced starting equity (-2.73%), expectancy -0.0648R, profit factor 0.85. Structural variants: -5.00% to -8.65%. No variant was positive across all five assets.
- Fees/slippage included (0.05% taker each side; 2 bps each side); funding excluded. Results are before funding, not verified fills, not shared-capital portfolio results and not OOS validation. Drawdown uses closed trades only.
- **Disposition:** do not promote or tune this resistance-rejection specification further. This user-authorized bounded test supersedes the previous no-PnL exclusion only for this one test; Gate 0 remains CONDITIONAL HOLD and no live-readiness or profitability claim is made.


## 17. Phase 1 handoff and protocol freeze — 2026-12-01

The Phase 3 restricted research-only closeout is the controlling handoff decision. It closes the bounded descriptive/OHLC scope, leaves Gate 0 CONDITIONAL HOLD, and defers the full execution-validated Phase 3 trading-system programme. The next descriptive regime phase is Phase 1.

Phase 1 source preflight passed for BTC, ETH, SOL, DOGE and AVAX; the independent 1M-to-15M/4H aggregation audit also passed all ten comparisons. Do not repeat those audits absent a material source change or contradiction.

Frozen pre-analysis contract: `docs/research_checkpoints/2026-12-01_phase1_uptrend_causal_price_structure_protocol_v1.md`. The protocol defines causal 4H higher-high/higher-low structure using confirmed pivots, keeps 1D structure as separate context, and predeclares episode and forward-path measurements. It is descriptive only. As of this register update, no Phase 1 regime labels or outcome summaries have been generated under this protocol.

**Next task:** implement the causal label ledger and synthetic/no-look-ahead tests; only run the predeclared descriptive outcome analysis after those checks pass.


## 18. Phase 1 causal structure V1 first descriptive pass — 2026-12-01

Results checkpoint: `docs/research_checkpoints/2026-12-01_phase1_uptrend_causal_structure_results_v1.md`. GitHub Actions [run 46588313620](https://github.com/islamomanpk-boop/okxtester/actions/runs/46588313620) succeeded; 9/9 synthetic tests passed. Frozen source hashes matched. The study generated 408 causal 4H bullish-structure episodes across BTC, ETH, SOL, DOGE and AVAX, 2,040 forward-path rows, monthly/quarterly/ISO-week coverage, daily-context summaries, daily-context-stratified forward paths and cross-asset overlap diagnostics.

This is a first descriptive pass, not Phase 1 completion or strategy validation. Median episode duration was 20–24 hours; most 4H bullish episodes began while daily structure was not bullish. Seven-day favourable and adverse first-passage results are asset-specific, and median seven-day close returns were negative for all five assets. Cross-asset dependence is material: 566 overlapping episode pairs and peak concurrency of five.

**Next:** second implementation review of causal detector timing and aggregation; summary roll-ups have been independently reproduced, then decide whether the frozen 4H structural definition is adequate as the Phase 1 descriptive regime label. Do not tune the pivot convention or infer profitability.


## 19. Phase 1 independent detector reconstruction — 2026-12-01

Checkpoint: `docs/research_checkpoints/2026-12-01_phase1_independent_detector_reconstruction_v1.md`. Independent reconstruction workflow [46590608893](https://github.com/islamomanpk-boop/okxtester/actions/runs/46590608893) SUCCESS. A separate Python-standard-library implementation rebuilt epoch-aligned 4H/1D bars from the five frozen 1M sources and independently detected strict two-left/two-right swing pivots; it did not import the production detector. All five source hashes and row counts matched preflight. It reconstructed the same 408 episodes (BTC 83, ETH 91, SOL 78, DOGE 81, AVAX 75) and compared 24 event-ledger fields: 0 missing episodes, 0 unexpected episodes, 0 field mismatches. The machine-readable report is archived at `reports/phase1_uptrend_research_v1/independent_detector_audit_v1/reconstruction_report_v1.json`.

This closes the independent detector-reconstruction check for the frozen V1 label. The earlier roll-up arithmetic checks and 10/10 synthetic tests remain separate supporting checks. For record accuracy, the latest original descriptive run is [46588700003](https://github.com/islamomanpk-boop/okxtester/actions/runs/46588700003), with 10/10 tests; older references to 46588313620 / 9/9 describe an earlier run and are superseded for the latest test count. Phase 1 remains open: no strategy, entry/exit, execution, PnL, profitability or live-readiness validation is established. Next: proceed to the next predeclared descriptive anatomy question under the frozen protocol, without pivot tuning or repeated source/fee/funding audits.


## 20. Phase 1 restricted descriptive closeout — 2026-12-01

Decision: `docs/research_checkpoints/2026-12-01_phase1_uptrend_research_only_closeout_v1.md`. Phase 1 is **CLOSED AT RESTRICTED DESCRIPTIVE PRICE-STRUCTURE SCOPE ONLY**. Accepted evidence includes the frozen protocol and complete descriptive outputs, latest original workflow 46588700003 (10/10 synthetic tests), independent summary checks, and independent detector reconstruction workflow 46590608893. The independent reconstruction matched all 408/408 episodes across five assets and all 24 compared event fields, with no missing/extra events and zero mismatches. Phase 1 descriptive findings and limitations are recorded in the closeout. This does not validate a strategy, execution, PnL, profitability or live readiness.

## 21. Phase 2 Downtrend protocol freeze — 2026-12-01

Frozen protocol: `docs/research_checkpoints/2026-12-01_phase2_downtrend_causal_price_structure_protocol_v1.md`. Phase 2 is now the active descriptive research phase. It reuses the same five canonical 1M sources and frozen source hashes, applies the same strict causal two-left/two-right pivot convention, and defines bearish 4H structure as lower-high AND lower-low, with 1D bearish structure reported separately as context. Forward paths use a positive-is-favourable-downward sign convention and predeclared horizons/thresholds. Strategy, optimization, execution, fees/funding re-audits and profitability claims are excluded. Next: implement the independent Phase 2 bearish label/forward-path study and synthetic tests before running any real-source outcome analysis.


## 22. Phase 2 Downtrend first descriptive pass — 2026-12-01

Results checkpoint: `docs/research_checkpoints/2026-12-01_phase2_downtrend_causal_structure_results_v1.md`. Workflow [46591595857](https://github.com/islamomanpk-boop/okxtester/actions/runs/46591595857) SUCCESS; 11/11 synthetic tests passed; five-asset study and archival steps succeeded. Frozen Phase 1 source hashes/row counts were verified. The 4H bearish lower-high AND lower-low detector produced 443 episodes: BTC 83, ETH 88, SOL 88, DOGE 91, AVAX 93; 2,215 path rows, 25 summary rows, 75 daily-context summary rows and 366 calendar coverage rows. At 168h there are 428 complete and 15 incomplete horizons. Median directional close returns are BTC -0.26%, ETH +0.13%, SOL +1.63%, DOGE +1.34%, AVAX 0.00% (positive is favourable downward). Median downward MFE is 3.59%–6.61%; median adverse upward MAE is 3.42%–6.83%. Cross-asset overlap: 641 episode pairs; peak concurrency 5; 57/57 active ISO weeks have multi-asset starts. These are gross OHLC paths, not executable outcomes.

Phase 2 remains OPEN. Next: independent raw-source reconstruction of the 443 bearish labels and independent reproduction of summary/first-passage roll-ups. No strategy or profitability claims; no repeated fees/funding/source audits.


## 23. Phase 2 restricted descriptive closeout — 2026-12-01

Decision: `docs/research_checkpoints/2026-12-01_phase2_downtrend_research_only_closeout_v1.md`. Phase 2 is **CLOSED AT RESTRICTED DESCRIPTIVE PRICE-STRUCTURE SCOPE ONLY**. Final descriptive workflow [46592172892](https://github.com/islamomanpk-boop/okxtester/actions/runs/46592172892) passed 12/12 tests and archived five-asset results. Independent detector workflow [46592421821](https://github.com/islamomanpk-boop/okxtester/actions/runs/46592421821) reproduced 443/443 bearish episodes and all 24 ledger fields with zero mismatches. Independent 168h roll-up audit exactly matched six per-asset/pooled groups (324 fields) and 18 asset/pool × daily-context groups (972 fields), zero mismatches. No strategy, execution, PnL, profitability or live-readiness claim is made. Phase 3 remains restricted-scope closed with full execution-validated trading-system work deferred; Gate 0 remains CONDITIONAL HOLD / NOT PASSED.

## 24. Phase 4 Choppy/High-Volatility protocol freeze — 2026-12-01

Frozen protocol: `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_causal_protocol_v1.md`. Phase 4 is now the active descriptive phase. The fixed 4H regime requires NEUTRAL_STRUCTURE, a 24-bar efficiency ratio <=0.25, and 24-return population realized volatility at/above the 75th percentile of the previous 540 completed RV observations (90 days), excluding the current observation. Daily structure remains context only. Forward-path measures are direction-neutral, with upward and downward first-passage thresholds reported separately. Next: implement the causal regime detector and synthetic tests before any five-asset outcome analysis.


## 25. Phase 4 Choppy/High-Volatility descriptive results and closeout — 2026-12-01

Results: `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_causal_structure_results_v1.md`. Closeout: `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_research_only_closeout_v1.md`.

- Main workflow [46594382478](https://github.com/islamomanpk-boop/okxtester/actions/runs/46594382478) SUCCESS; 9/9 synthetic tests passed; frozen source hashes/row counts matched. The 4H regime was fixed before outcome inspection: NEUTRAL_STRUCTURE + ER(24 changes) <=0.25 + 24-return population RV >= prior 540-RV linear Q75, excluding current.
- 167 episodes / 569 qualifying 4H bars: BTC 31, ETH 28, SOL 30, DOGE 38, AVAX 40. Episode durations median 2–3 bars; no episode was right-censored. Seven-day horizons: 163 complete, four incomplete (two SOL, two DOGE).
- Independent raw-1M reconstruction [46594662982](https://github.com/islamomanpk-boop/okxtester/actions/runs/46594662982) SUCCESS: 167/167 episode starts and ER/RV/threshold/rank values matched; 167/167 168h paths matched; 324 per-asset/pooled summary fields independently reproduced; zero mismatches. Report: `reports/phase4_choppy_high_vol_research_v1/causal_structure_v1/independent_raw_candle_audit_v1.json`.
- Cross-asset dependence: 149 overlapping episode pairs, peak concurrency five; 32 ISO weeks with episode starts, 17 with multiple assets. Daily structure varied across bearish, neutral and bullish contexts and remains context-only. Seven-day paths were bidirectional; excursions and threshold touches are not fills or realized returns.
- **Disposition:** Phase 4 CLOSED at restricted descriptive regime-research scope. Proceed to freeze Phase 5 Transition/Expansion protocol before outcome analysis. No strategy, execution, PnL, profitability or live-readiness claim. Phase 3 Gate 0 remains CONDITIONAL HOLD / NOT PASSED; full Phase 3 execution-validated work remains deferred.


## 26. Phase 5 Transition/Expansion protocol freeze — 2026-12-01

Frozen protocol: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_causal_protocol_v1.md`. Phase 5 is now the active descriptive research phase; outcome analysis has not started.

- Primary expansion definition: 24-change 4H efficiency ratio ER >=0.50 AND 24-return population RV >= the linear 75th percentile of the previous 540 completed RV observations, excluding current.
- Direction is the sign of the 24-bar close displacement: UPWARD_EXPANSION or DOWNWARD_EXPANSION. Four-state confirmed-pivot structure on 4H and 1D is context only, not an eligibility filter.
- Consecutive qualifying bars with the same direction form one episode; a non-expansion/insufficient bar or direction change ends the prior episode.
- The protocol reuses the five frozen 1M source files and preflight hashes. No repeat source/aggregation, fee, funding, L2 or account-provenance audits.
- **Next:** implement the causal detector and required synthetic/no-look-ahead tests; run the five-asset descriptive study only after tests pass. No strategy, execution, PnL, profitability or live-readiness claim.


## 27. Phase 5 Transition/Expansion results and closeout — 2026-12-01

Results: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_causal_structure_results_v1.md`. Closeout: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_research_only_closeout_v1.md`.

- Main workflow [46595731203](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595731203) SUCCESS; 9/9 synthetic tests passed; frozen five-asset source hashes/row counts matched.
- Frozen ER >=0.50 plus 24-return population RV >= prior-540 linear Q75 produced 453 qualifying 4H bars and 115 episodes: BTC 22, ETH 31, SOL 26, DOGE 18, AVAX 18; 41 upward and 74 downward episodes. Eleven 168h horizons were incomplete.
- Independent raw-1M workflow [46595866629](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595866629) SUCCESS: 115/115 episode starts/metrics and 115/115 seven-day paths reproduced; 324 per-asset/pooled summary fields matched, zero mismatches. Report: `reports/phase5_transition_expansion_research_v1/causal_structure_v1/independent_raw_candle_audit_v1.json`.
- Cross-asset dependence: 131 overlapping episode pairs, peak concurrency five; 31 ISO weeks with starts, 21 with multiple assets. Daily structure remains context only. No execution or profitability inference.
- **Disposition:** Phase 5 CLOSED at restricted descriptive scope. The five-phase descriptive regime-research sequence is complete. Next optional task: bounded cross-phase synthesis. Phase 3 remains restricted-scope closed; its full execution-validated programme is deferred; Gate 0 remains CONDITIONAL HOLD / NOT PASSED.


## 27. Phase 5 Transition/Expansion closeout — 2026-12-01

Decision: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_research_only_closeout_v1.md`. Phase 5 is **CLOSED AT RESTRICTED DESCRIPTIVE REGIME-RESEARCH SCOPE ONLY**. This completes the five-phase restricted descriptive regime-research sequence; it does not complete any execution-validated trading system.

- Main workflow [46595731203](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595731203) SUCCESS; 9/9 synthetic tests passed; frozen source hashes/row counts matched. It produced 115 episodes: BTC 22, ETH 31, SOL 26, DOGE 18, AVAX 18; 41 upward and 74 downward.
- Main output: 575 forward-path rows, 25 per-asset forward-summary rows, 75 daily-context forward-summary rows and 150 calendar-coverage rows. Seven-day horizons: 104 complete, 11 incomplete.
- Independent raw-1M audit workflow [46595866629](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595866629) SUCCESS: 115/115 episode starts and metric records, 115/115 seven-day paths and 324 summary/first-passage fields independently reproduced; zero mismatches. Report: `reports/phase5_transition_expansion_research_v1/causal_structure_v1/independent_raw_candle_audit_v1.json`.
- Cross-asset dependence: 131 overlapping episode pairs, peak concurrency five; 31 ISO weeks with episode starts, 21 with multi-asset starts. Daily bearish, neutral and bullish structures all occurred; daily structure remains context only.
- No entries, fills, execution, PnL, profitability, strategy selection or live-readiness claim. Threshold touches and OHLC excursions are not capturable-return evidence.
- **Next:** prepare a bounded cross-phase synthesis comparing the five frozen descriptive regime studies and their limitations. Do not tune thresholds or treat overlapping episodes as independent. Phase 3 Gate 0 remains CONDITIONAL HOLD / NOT PASSED; the full Phase 3 execution programme remains deferred.


## 28. Five-phase cross-phase descriptive synthesis — 2026-12-01

Synthesis: `docs/research_checkpoints/2026-12-01_five_phase_cross_phase_descriptive_synthesis_v1.md`. This is a read-only synthesis of the frozen Phase 1, 2, 3 restricted-scope, 4 and 5 reports; it introduces no new candidate cohort, thresholds, data, or backtests.

- Phase 1: 408 confirmed bullish-structure episodes; all five assets had negative median seven-day close returns.
- Phase 2: 443 confirmed bearish-structure episodes; directional seven-day medians varied by asset and were not uniformly favourable downward.
- Phase 3: 2,856 frozen eligible candidates and separate entry/conditional OHLC scenario accounting; no verified fills or execution-grade validation. The bounded resistance-rejection strategy test was negative across all seven tested variants.
- Phase 4: 167 choppy/high-volatility episodes; forward paths were bidirectional and daily context was not a universal filter.
- Phase 5: 115 directional expansion episodes (41 upward, 74 downward); seven-day results remained asset-specific and bidirectional.
- Cross-asset overlap and common-calendar dependence are material across all four regime detector studies. Pooled outputs remain secondary; phase event counts and percentages are not directly comparable because definitions and populations differ.

**Disposition:** five-phase restricted descriptive regime research and cross-phase synthesis are complete. No strategy is selected; no fills, execution-grade replay, profitability or live readiness are established. Phase 3 full execution-validated programme remains deferred. Gate 0 CONDITIONAL HOLD / NOT PASSED; Gate 1 COMPLETE; Gate 2 NOT FORMALLY COMPLETE; Gates 3–4 PARTIAL; Gate 5 NOT COMPLETE; Gates 6–7 NOT RUN. Any further execution/strategy programme requires a separate scoped decision.


## 28. Five-phase cross-phase synthesis — 2026-12-01

Synthesis: `docs/research_checkpoints/2026-12-01_five_phase_descriptive_synthesis_v1.md`. The five restricted descriptive regime phases are complete. Their event units and definitions are not directly comparable; no combined event count or strategy inference is made. Cross-asset overlap and serial dependence remain material, and all forward paths are descriptive OHLC measurements rather than fills or realized returns. Phase 3 Gate 0 remains CONDITIONAL HOLD / NOT PASSED; its full execution-validated trading-system programme remains deferred. Any reopening requires a separately scoped decision.


## 29. Phase 3 bounded execution-validation reopening — 2026-12-01

The owner explicitly authorized a separately versioned bounded reopening. The original Phase 3 descriptive closeout remains intact. All new work is on `phase3-execution-validation-v1`, tracked by draft PR [#5](https://github.com/islamomanpk-boop/okxtester/pull/5).

1. Scope/authorization: `docs/research_checkpoints/2026-12-01_phase3_bounded_execution_validation_reopening_v1.md`.
2. Stage A repository audit: `docs/research_checkpoints/2026-12-01_phase3_execution_validation_stage_a_repository_audit_v1.md`.
3. Reconciliation results: workflow [46597779206](https://github.com/islamomanpk-boop/okxtester/actions/runs/46597779206), 8/8 tests, 46,698 E0/E3 rows + 102,816 E1/E2 rows = 149,514 rows; 2,856 candidates per source layer; 270 summary cells.
4. Independent audit: workflow [46598128678](https://github.com/islamomanpk-boop/okxtester/actions/runs/46598128678), 6/6 tests, exact row-key coverage, identity and raw-state preservation.
5. Stage C scenario coverage: `docs/research_checkpoints/2026-12-01_phase3_execution_scenario_coverage_stage_c_v1.md`.
6. Evidence/assumption register: `docs/research_checkpoints/2026-12-01_phase3_execution_evidence_assumption_register_v1.md`.

The scenario rates are descriptive proxy-entry bounds only. OHLC stop/target events do not prove fills. The E2 conditional path has a material invalid-geometry share; unresolved execution facts include queue priority, partial fills, actual stop trigger source, intrabar order and market impact. No PnL, profitability, strategy selection or live-readiness claim is made.

**Disposition:** bounded frozen-artifact reconciliation and evidence classification are complete; execution-grade validity is not established. Gate 0 remains CONDITIONAL HOLD / NOT PASSED; Gate 1 COMPLETE; Gates 2–7 remain formally unclosed. Do not repeat fees/funding/L2 audits or market-data scans absent a material defect or genuinely new evidence.


### 12.90 PR #5 merge and bounded Phase 3 execution-scenario disposition — 2026-12-01

PR [#5](https://github.com/islamomanpk-boop/okxtester/pull/5) was merged into canonical `price-action-v1`; merge commit `735c49bfb545e36361f67ab2ce74218d91be4174`. This supersedes the earlier draft-PR/in-progress wording in Section 12.89 and the initial Section 29 snapshot of the control center.

- Reconciliation workflow [46597779206](https://github.com/islamomanpk-boop/okxtester/actions/runs/46597779206): SUCCESS, 8/8 tests, 149,514 rows reconciled from frozen E0/E3 and E1/E2 artifacts, 2,856 candidate identities per source layer, 270 summary cells.
- Independent deterministic audit [46598128678](https://github.com/islamomanpk-boop/okxtester/actions/runs/46598128678): SUCCESS, 6/6 tests; exact source/output key coverage, no missing/extra/duplicate keys, candidate identity and raw-state preservation.
- Stage C coverage report: `docs/research_checkpoints/2026-12-01_phase3_execution_scenario_coverage_stage_c_v1.md`. Corrected E2 stop-event counts are 1,290 touch-upper-bound and 942 penetration-proxy; four expired-no-barrier rows per scenario are excluded from stop-event totals.
- Disposition: bounded frozen-artifact reconciliation and independent implementation audit are complete. OHLC touch/penetration and barrier contacts remain scenario proxies, not exchange fills. Stop further OHLC-only variant/simulator expansion absent a specific material defect or genuinely new execution evidence.

The five-phase descriptive research sequence and cross-phase synthesis are complete. The full Phase 3 execution-validated trading-system roadmap remains incomplete: Gate 0 CONDITIONAL HOLD / NOT PASSED; Gate 1 COMPLETE; Gate 2 NOT FORMALLY COMPLETE; Gates 3–4 PARTIAL; Gate 5 NOT COMPLETE; Gates 6–7 NOT RUN. G0-03/G0-08 retain their documented funding-mark and historical fee/instrument limitations; G0-07/G0-09 remain accepted limitations for restricted research, not technical passes. No verified fills, execution-grade replay, realized PnL, profitability or live readiness is established.

**Next project-control action:** do not open another exploratory audit. Maintain the completed descriptive programme as closed. If the owner chooses to pursue an execution-validated trading system later, first produce one feasibility decision identifying which remaining gate requirements can actually be evidenced from available data and which are impossible without historical account/order/fill records. Only then scope new work.


### 12.91 Remaining-gate feasibility decision — 2026-12-01

Decision record: `docs/research_checkpoints/2026-12-01_remaining_gate_feasibility_decision_v1.md` (commit `1b2cfa5f4bab67bbf14af6e36b643dab0c939430`). This is the consolidated evidence-feasibility assessment for the deferred full Phase 3 execution/backtest roadmap.

- Five-phase restricted descriptive research and cross-phase synthesis: COMPLETE.
- Phase 3 bounded frozen-artifact OHLC scenario reconciliation and independent deterministic audit: COMPLETE at the stated proxy/reproducibility scope; PR #5 merged to `price-action-v1`.
- Gate 0: CONDITIONAL HOLD / NOT PASSED. G0-04/G0-05 closed; G0-03 exact assessment mark/time, G0-07 historical execution realism, G0-08 historical effective-dated fee/instrument rules, and G0-09 account-specific stop/funding provenance remain unresolved or accepted limitations for restricted research only.
- Gate 1 COMPLETE; Gate 2 NOT FORMALLY COMPLETE; Gates 3–4 PARTIAL; Gate 5 NOT COMPLETE; Gates 6–7 NOT RUN.
- Current data does not support execution-grade historical replay or defensible strategy PnL/OOS validation. Do not repeat completed broad audits or run strategy PnL on OHLC fill proxies.

**Disposition:** the current evidence-feasible descriptive research project is complete. The execution-validated trading-system extension remains deferred until genuinely new qualifying historical evidence or a separately approved prospective validation programme exists. No gate is promoted by this decision.

### 12.92 Multi-agent research automation — Stage E guarded architecture — 2026-12-01

Architecture proposal: `docs/research_checkpoints/2026-12-01_multi_agent_research_automation_stage_e_guarded_agent_architecture_v1.md`.

- Hermes Agent is proposed as a future coordinator for operational memory, scheduling, research queues, delegation, and notifications; no Hermes runtime is installed.
- Claude Code is proposed as an optional engineering specialist for isolated branch/PR work; no unattended merge or unrestricted permissions.
- GitHub remains the durable source of truth; deterministic Actions remain the validation authority; human review remains required for merges and all research-scope/gate decisions.
- Initial scope is research-process improvement only. No exchange credentials, live orders, paper-trading actions, strategy mutation, gate promotion, or raw-data mutation are permitted.
- The current 1-vCPU / approximately 1-GB VPS is not approved for a persistent agent installation without measured resource and cost feasibility.
- Adoption stages E0–E4 and success/rollback criteria are defined in the architecture proposal. This does not change any Phase 3 execution gate or the deferred trading-system programme.

### 12.93 Real five-asset incremental detector warm-start parity — 2026-12-01

Acceptance record: `docs/research_checkpoints/2026-12-01_real_five_asset_detector_warmstart_replay_acceptance_v1.md`.

- Private VPS workflow [46724697742](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46724697742): SUCCESS; derived artifact ID `15527989716`.
- Independent inspection confirms all five assets present and `all_five_detector_parity_passed=true`.
- 12,229 complete 4H observations, 2,034 complete 1D bars; mismatch count zero for every asset.
- SOL has one explicit confirmed-source gap reset. Its unconfirmed 2026-08-28 08:30 UTC minute remains excluded; the batch oracle restarts at missing intervals.
- Five state snapshots were produced and their checkpoint SHA-256 values match the report. No raw data upload or source modification.
- No live runtime, orders/fills, PnL or paper observation.

**Disposition:** accept historical incremental detector parity only. Do not promote any Phase 3 execution gate or infer strategy/operational readiness. Next work is unified five-phase observation-schema integration and prerequisite audit, with all runtime and paper stages remaining separately gated and unauthorized.


### 12.94 Phase 3 shared-stream adapter integration — 2026-12-02

Evidence: `docs/research_checkpoints/2026-12-02_phase3_shared_stream_adapter_contract_v1.md`.

- CI [46796647494](https://github.com/islamomanpk-boop/okxtester/actions/runs/46796647494): SUCCESS, 34 tests.
- Accepted offline integration of the Phase 3 candidate engine with the unified per-asset canonical stream.
- Five-asset routing, common source-manifest identity, integrity-checked checkpoint/restore, tamper rejection, gap handling, partial 15m/4h/1d buckets, and exact 15m/4h provenance translation are tested.
- Candidate event dictionaries match the legacy route for all four Phase 3 families across BTC, ETH, SOL, DOGE and AVAX.
- Breakout/failed-breakout candidate state survives a mid-15m/mid-4h restart with identical subsequent event output.
- Observer-required 15m component count was restored in the adapter after event-level testing exposed its omission.

**Disposition:** accept synthetic offline shared-stream adapter and candidate-event parity only. No live collector/runtime, paper observation, order intent, fill or PnL. The next engineering gate is the unified five-phase observation envelope plus atomic multi-route checkpoint/recovery, ledger-bound replay, and combined VPS resource/stop/alert audit. Phase 3 execution Gate 0 and downstream gate statuses do not change.


### 12.95 Unified five-phase observation envelope v1 — 2026-12-02

Evidence: `docs/research_checkpoints/2026-12-02_unified_five_phase_observation_envelope_v1.md`.

- CI [46797775532](https://github.com/islamomanpk-boop/okxtester/actions/runs/46797775532): SUCCESS, 41 tests.
- Accepted versioned offline envelope `UNIFIED_FIVE_PHASE_OBSERVATION_EVENT_V1`.
- Phase 1/2/4/5 share a causal 4H state snapshot; Phase 3 remains individual candidate lifecycle events with original candidate payload and exact observation-minute source manifest.
- Deterministic identity/order, five-asset restrictions, source validation, duplicate rejection, immutable source inputs and execution-off flags are tested.
- G4 is PARTIAL: envelope schema/wrappers accepted, end-to-end routing/persistence/deduplication/reporting/health still open.
- G5 remains PARTIAL: atomic multi-route checkpoint, ledger-bound replay, crash recovery and VPS resource/stop/alert tests remain.
- No collector/runtime, paper observation, order intent, fill or PnL.



### 12.96 Unified five-phase atomic checkpoint v1 — 2026-12-02

Evidence: `docs/research_checkpoints/2026-12-02_unified_five_phase_atomic_checkpoint_v1.md`.

- CI [46798523188](https://github.com/islamomanpk-boop/okxtester/actions/runs/46798523188): SUCCESS, 51 tests.
- Accepted offline atomic bundle for five Phase 3 asset adapters, five Phase 1/2/4/5 contexts, shared manifest identity and declared global ledger cursor.
- Phase 3 adapter persists last accepted sequence/event ID/event hash. Sequence validation precedes aggregator mutation.
- Same-directory temp write, fsync, atomic replace and directory fsync; before/after replace crash failpoints recover old/new complete checkpoints respectively.
- Parent/generation linkage, monotonic ledger cursor, cursor identity conflicts, context timestamps, tampering and all five state restores tested.
- G5 remains PARTIAL: no independent full-ledger verification/replay, concurrent writer lock, integrated live supervisor, exactly-once cross-route dispatch, or VPS resource/power-loss/stop/alert validation.
- No live collector/runtime, paper observation, order intent, fill or PnL.



### 12.97 Unified five-phase offline supervisor — 2026-12-02

Evidence: `docs/research_checkpoints/2026-12-02_unified_five_phase_observation_supervisor_v1.md`.

- CI [46798908594](https://github.com/islamomanpk-boop/okxtester/actions/runs/46798908594): SUCCESS, 54 tests.
- Accepted offline supervisor routes each confirmed 1M record once through the asset's canonical Phase 3 shared-stream aggregator, then delivers completed 4H/1D bars to Phase 1/2/4/5 context.
- The unified envelope combines the distinct Phase 3 candidate lifecycle events with four-phase 4H state snapshots.
- Five-asset synthetic 1,200-minute replay interrupted at minute 62, restored with partial 15m/4h/1d buckets, and continued through 4H close; all five snapshots and final checkpoints matched uninterrupted execution.
- Downstream failure rollback restores the affected Phase 3 adapter and Phase 1/2/4/5 context.
- Still no full-ledger hash-chain replay, persisted envelope-event reconciliation, exactly-once delivery, live collector/runtime, paper observation, order intent, fill or PnL.

