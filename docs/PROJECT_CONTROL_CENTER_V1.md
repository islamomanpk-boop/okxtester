# OKX Price Action V1 — Project Control Center

**Status:** Active project control document  
**Project:** OKX Multi-Regime Price Action V1  
**Canonical repository:** `islamomanpk-boop/okxtester`  
**Canonical working branch:** `price-action-v1`  
**Last control review:** 2026-12-01

This document is the project-level navigation and control record. It does not replace detailed research protocols, phase roadmaps, source data, reports, or engineering specifications. Those remain in their specialist locations and must be linked here when discovered or created.

## 1. Project identity and boundaries

The project is **Price Action V1**, a five-phase market-regime research programme for OKX swap market data. The five phases are:

1. **Phase 1 — Uptrend / Bullish**
2. **Phase 2 — Downtrend / Bearish**
3. **Phase 3 — Sideways / Range**
4. **Phase 4 — Choppy / High Volatility**
5. **Phase 5 — Transition / Expansion**

The descriptive research sequence Phase 3 restricted scope → Phase 1 → Phase 2 → Phase 4 → Phase 5 is complete. All five phases are closed at their approved restricted descriptive scopes. Phase 3's full execution-validated trading-system programme remains deferred. A descriptive phase closeout is not a strategy or trading-system acceptance.

Keep this project separate from older adaptive-bot, EMA-pullback, and unrelated trading projects.

## 2. Repository and branch authority

### Canonical research home

- Repository: `islamomanpk-boop/okxtester`
- Working branch: `price-action-v1`
- This branch is the primary home for Price Action research code, protocols, tests, reports, decisions, and durable project documentation.

### Supporting/operational repository

- Repository: `islamomanpk-boop/okxtester_private`
- Branch currently used for newer VPS/GitHub Actions work: `main`
- Treat this as supporting operational infrastructure and a source of work that must be reconciled into the canonical research record.
- Do not silently split project truth across repositories. When a result or useful implementation exists here, record its exact path, commit, workflow run, and artifact in the canonical project documentation. Do not blindly copy or merge files; inspect history, dependencies, and provenance first.

### Local and remote data safeguards

- Preserve raw market data and historical research outputs.
- Do not delete, reset, overwrite, force-push, or move valuable project data as routine cleanup.
- Local funding CSVs and other private/local source files must not be committed or uploaded unless explicitly authorized.
- GitHub is the durable versioned research record; local working copies must be reconciled carefully before pull/push operations.
- Do not assume a workflow success means a research gate passed.

## 3. Current project status

### Current phase status: Five-phase descriptive sequence complete

Phases 1, 2, 4 and 5 are closed at restricted descriptive regime-research scope. Phase 3 is closed at restricted descriptive/OHLC scenario scope; its full execution-validated trading-system programme remains deferred. The five-phase descriptive sequence and the cross-phase synthesis are complete. There is no active regime phase. Any further work requires a separately scoped decision; the deferred Phase 3 execution-validated programme is not automatically reopened.

The five-asset 1M source preflight and 1M-to-15M/4H aggregation checks are already archived and reused across the descriptive phases. Do not repeat those audits absent a source hash change or concrete contradiction.

### Phase 3 — Sideways / Range

**Restricted descriptive/OHLC research scope:** CLOSED on 2026-12-01 under the formal research-only closeout decision.

**Full execution-validated trading-system programme:** DEFERRED, not completed. Gate 0 remains CONDITIONAL HOLD — NOT PASSED; Gate 1 is COMPLETE; Gates 2–5 remain incomplete/partial; Gates 6–7 have not run. No strategy was selected. Resistance rejection remains a follow-up research candidate only, and its first bounded strategy test did not promote any variant.

The Phase 3 closeout preserves the five-asset evidence and all prior artifacts. It does not establish verified fills, execution-grade replay, realized PnL, profitability or live readiness. The full Phase 3 execution programme may be reopened only through a separately scoped decision. Do not repeat broad fee/funding/L2/provenance audits or entry/stop/target variant searches absent a material defect or genuinely new evidence.

### Descriptive research sequence — completed

The five restricted descriptive regime phases (Phases 1–5) and the five-phase cross-phase synthesis are **COMPLETE**. There is no active descriptive regime phase. The former Phase 1 → Phase 2 → Phase 4 → Phase 5 sequence is a historical plan and is superseded by the archived phase closeouts and synthesis.

The full Phase 3 execution-validated trading-system extension remains **DEFERRED / NOT COMPLETE**. Any further work requires a separately scoped decision and must preserve the existing evidence, negative findings, five-asset universe (BTC, ETH, SOL, DOGE, AVAX), and separation of price-action structure from indicator filters. A descriptive phase closeout is not a strategy or profitability claim.

## 4. Phase 3 controlling documents

These documents govern current Phase 3 work. Read them before starting or changing a Phase 3 study.

1. Project-wide research rules: `docs/RESEARCH_GOVERNANCE_RULES_V1.md`
2. Phase 3 scope reconciliation: `reports/sideways_phase3_research_archive_v1/PHASE3_SCOPE_COMPLETENESS_AUDIT_V1.md`
3. Phase 3 completion/scope decision: `reports/sideways_phase3_research_archive_v1/PHASE3_COMPLETION_DECISION_V1.md`
4. Phase 3 execution/backtest roadmap: `docs/research_checkpoints/2026-11-25_phase3_execution_and_backtest_roadmap_v1.md`
5. Phase 3 knowledge synthesis: `reports/sideways_phase3_research_archive_v1/PHASE3_KNOWLEDGE_SYNTHESIS_V1.md`
6. Phase 3 boundary lifecycle closure protocol: `docs/research_checkpoints/2026-11-25_phase3_boundary_lifecycle_closure_protocol_v1.md`
7. Rejection lifecycle V1.1 overlap-cluster amendment: `docs/research_checkpoints/2026-11-25_phase3_rejection_lifecycle_v1_1_overlap_cluster_amendment.md`
8. Rejection lifecycle Module A closeout: `reports/phase3_rejection_lifecycle_v1_1/PHASE3_REJECTION_LIFECYCLE_CLOSEOUT_V1_1.md`
9. Evidence-backed repository research register: `docs/PROJECT_RESEARCH_REGISTER_V1.md`

The Phase 3 execution roadmap has the single ordered gate sequence:

- **Gate 0:** Archive and source readiness audit.
- **Gate 1:** Complete descriptive lifecycle work.
- **Gate 2:** Compare 1M, 3M, 5M, and 15M execution using the same completed 15M signal cohort.
- **Gate 3:** Compare predeclared candidate entry definitions.
- **Gate 4:** Research stops, targets, and trade management.
- **Gate 5:** Accept the execution engine and its inputs.
- **Gate 6:** Backtest each Phase 3 trade family separately.
- **Gate 7:** Chronological validation with untouched out-of-sample data.

Do not renumber, skip, or silently redefine these gates. The earlier five-gate checklist is a condensed view; the eight-gate roadmap above is the controlling execution/backtest sequence. Preserve both documents and reconcile their item-level mapping rather than maintaining competing gate systems.

### Current gate decision

**Gate 0: CONDITIONAL HOLD — not passed. Gate 1: COMPLETE.** The latest item-by-item reconciliation is recorded in [the 2026-11-30 Gate 0 supporting-evidence addendum](research_checkpoints/2026-11-30_gate0_supporting_evidence_reconciliation_v1.md).

The addendum reconciles newer evidence from the supporting private repository. In particular, G0-04 and G0-05 are now accepted/closed; do not continue treating them as open blockers. G0-03 remains partial/open because exact funding-assessment mark/time evidence is not fully established. G0-07 remains open because historical L2 archive continuity/empty-side semantics and execution-grade stop assumptions are unresolved. G0-08 remains open because historical fee attribution and effective-dated instrument parameters are incomplete. G0-09 remains open because account-specific funding/trigger provenance is incomplete.

The detailed addendum preserves exact report paths, bounded sample limitations, and the distinction between public/demo/current evidence and historical account-specific evidence. It does not authorize production account API access, new account exports, orders, fills, execution simulation, strategy PnL, or live trading. Do not repeat completed funding-candle coverage or demo-fee checks.

**Hard stop:** Do not begin Gate 2 execution-resolution comparison or Gate 6 strategy PnL backtests until the controlling roadmap's prerequisites are formally satisfied. A successful workflow is not, by itself, a gate pass.

## 4A. Repository reconciliation and research register

The evidence-backed repository and five-phase research index is `docs/PROJECT_RESEARCH_REGISTER_V1.md`. It records the canonical and supporting repository snapshots, Phase 3 workstream statuses, Gate 0–7 mapping, known unrelated legacy candidates, and the next reconciliation actions. It is an index, not a replacement for the underlying protocols, scripts, tests, reports, or source artifacts.

Cleanup rule: do not delete ambiguous or historical provenance material. Explicit EMA-pullback files are flagged as candidates only; no deletion is authorized until dependencies are checked and the user approves the exact path list.


### Newly frozen Gate 1 protocol

`docs/research_checkpoints/2026-11-25_phase3_boundary_lifecycle_closure_protocol_v1.md` defines the two descriptive lifecycle modules: rejection retest/cross lifecycle and breakout return-inside/reclaim/reversal lifecycle. It was frozen before implementation. Rejection Module A and breakout Module B are now both formally accepted as descriptive lifecycle studies. Module B closeout: `reports/phase3_breakout_lifecycle_v1_1/PHASE3_BREAKOUT_LIFECYCLE_CLOSEOUT_V1_1.md`. The five outside-retest fields absent from the frozen forward archive are accepted only as descriptive measurements, not independently cross-validated.


### Gate 1 progress

Rejection lifecycle Module A is accepted as a descriptive study: 1,992 events, 3,028 retest episodes, 7,968 horizon rows, and 380 overlap clusters; 12 synthetic tests passed. See `reports/phase3_rejection_lifecycle_v1_1/PHASE3_REJECTION_LIFECYCLE_CLOSEOUT_V1_1.md`. Breakout lifecycle Module B is now formally ACCEPTED as descriptive evidence. Its 1,592 events, 6,368 horizon rows, 244 group summaries, 23 synthetic tests and same-revision deterministic rerun are recorded in the formal closeout report. The five retest fields absent from the frozen benchmark remain descriptive-only limitations. With Module A also accepted, Gate 1 is COMPLETE. Gate 0 remains CONDITIONAL HOLD, so Gate 2 remains closed.

## 5. Mandatory research governance

The full standard is `docs/RESEARCH_GOVERNANCE_RULES_V1.md`. Its rules are mandatory for every phase and study.

### Before any study

Create or update a version-controlled protocol that records:
1. Research question and why it matters.
2. Hypothesis and competing explanations (or exploratory label).
3. Data, population, dates, assets, source files, inclusion/exclusion rules.
4. Method and unit of analysis.
5. Causal timestamp/no-look-ahead, gap, and complete-bar safeguards.
6. Decision criteria.
7. Stopping rule.
8. Practical decision that the result could change.

Freeze thresholds and parameters before examining outcomes that they could influence.

### After any study

Archive:
1. What was tested.
2. Evidence, sample sizes, coverage, uncertainty, robustness, and negative findings.
3. Plain-language lesson.
4. Decision: accept, reject, defer, or investigate.
5. Practical implication.
6. Limitations and unknowns.
7. Code/version, source hashes, tests, workflow run, and archive paths.
8. One next question or a justified stop.

A successful script, test, workflow, or artifact upload alone does not complete a study or gate.

### Interpretation safeguards

- Separate descriptive association, prediction, causality, and executable trading performance.
- Never claim profitability from MFE/MAE, forward returns, or target-touch rates alone.
- Preserve null, adverse, failed, rejected, and superseded work.
- Account for overlapping events and serial dependence.
- Do not tune thresholds or matching rules to force favourable sample sizes/results.
- No broad parameter sweeps or final-test peeking.
- Missing funding must never be silently treated as zero.
- Do not infer intrabar ordering from OHLC when it is ambiguous; use conservative rules or label ambiguity.

## 6. Shared evidence and infrastructure rules

Evidence that applies across phases must be stored once in a shared, discoverable location and referenced by later phases, rather than re-created independently.

Examples include:
- Five-asset market-data quality and timestamp alignment.
- Funding coverage, settlement timestamps, hashes, and provenance.
- Fee, spread, slippage, mark-price, and instrument specifications.
- Reusable execution-engine safeguards and tests.
- Portfolio risk, sizing, and accounting conventions.

A completed data audit does not prove an execution engine correctly consumes the data. A tested reusable component does not prove every caller is integrated. Track these separately.

Current shared market universe in the existing research: BTC, ETH, SOL, DOGE, and AVAX OKX swaps. Any change in assets, instrument identity, or time coverage must be explicit and documented.

## 7. File and evidence management standard

Use this layout as the project-wide organizing convention; preserve established specialist folders and do not move existing archives merely to make the tree look uniform.

- `docs/` — governance, architecture, specifications, roadmaps, protocols, decision records.
- `src/` — reusable production/research code and tests.
- `research/` — study-specific scripts and reproducible research implementations.
- `reports/` — immutable or versioned outputs, summaries, manifests, and evidence archives.
- `.github/workflows/` — reproducible automation.
- `data/` or local data locations — source/derived data, with privacy and size safeguards; never casually commit raw/private files.

For each study, keep its protocol, code, tests, output, summary/decision, and workflow provenance linked. Use versioned names (V1, V2, etc.) for materially different methods; do not silently overwrite an earlier result. Keep a study register and phase register updated whenever meaningful work is completed.

## 8. Operating procedure for the assistant

I am responsible for maintaining project continuity and should not make the user act as the project's memory or file manager.

Before starting work:
1. Read this control center and the applicable phase roadmap/governance.
2. Inspect the canonical repository and current branch history, including prior research and artifacts where accessible.
3. Search both canonical and supporting repositories for existing work before proposing a new study.
4. Check whether the question was already answered, partially answered, or rejected.
5. Identify the exact next unfinished numbered item and its dependencies.
6. State the research question/protocol before implementation when required.

While working:
- Prefer read-only inspection first.
- Use the existing canonical branch and established folders.
- Preserve existing files and outputs; no destructive cleanup.
- Use automation only when reproducible and appropriate; report exactly what ran.
- Do not ask the user to repeat information already in project records.
- Ask only for genuinely missing decisions or high-risk/destructive actions.
- Never claim direct VPS access; distinguish GitHub workflow execution from independent shell access.

After working:
- Update the source-of-truth document(s), study/phase register, and this control center when status materially changes.
- Record commit SHA, workflow run URL, artifact path, data hashes, and test results as applicable.
- Reconcile supporting-repository work into the canonical record without blindly copying.
- Give the user a concise plain-language report: what changed, evidence, decision, limitations, and next step.

## 9. Repository reconciliation status — 2026-11-25

The first cross-repository inventory and Gate 1 lifecycle reconciliation are recorded in `docs/research_checkpoints/2026-11-25_repository_reconciliation_checkpoint_02.md` and `docs/research_checkpoints/2026-11-25_phase3_moduleB_independent_review_timing_finding.md`.

- Canonical `okxtester@price-action-v1`: recursive tree inspected at commit `e025e1188c266b2c678b47de7953a65aa0a4ee30`; 1,360 tracked blobs (1,421 tree entries including 61 directories). Counts: 34 workflows, 48 research Python files, 38 test Python files, 1,001 report files, 163 docs, 68 shared source files, five tracked 1M market datasets, and one helper script.
- Supporting `okxtester_private@main`: recursive tree inspected at `ad5aac7294f0650e800ad834a1642f335915a649`; 12 tracked blobs (three research scripts and nine workflows). It remains supporting VPS/data infrastructure, not a replacement for the canonical research archive.
- Supporting Phase 3 range-measurement and Gate 0 inventory workflow results are linked in the register. Their successful execution is not a Gate 0 pass. The VPS inventory did not find event/signal timestamps, funding history, fee history or an execution engine in its inspected roots; the separate canonical Termux funding-file audit does not prove those inputs are installed or consumed by the VPS runtime.
- Module B formal closeout is complete; its five unbenchmarked lifecycle fields are explicitly restricted to descriptive-only use. Gate 1 is COMPLETE, while Gate 0 remains CONDITIONAL HOLD.
- The older master checklist and five-gate supporting checklist remain historical aids; the eight-gate roadmap is controlling.

## 10. Current project-control disposition — 2026-12-01

The current project-control decision is recorded in [the final project handoff](research_checkpoints/2026-12-01_final_project_handoff_v1.md) and [the remaining-gate feasibility decision](research_checkpoints/2026-12-01_remaining_gate_feasibility_decision_v1.md).

- The five-phase restricted descriptive research sequence and cross-phase synthesis are **COMPLETE**. No descriptive regime phase remains active.
- The Phase 3 bounded frozen-artifact OHLC scenario reconciliation and independent deterministic audit are complete only at their stated proxy/reproducibility scope.
- The full execution-validated trading-system programme remains **DEFERRED / NOT COMPLETE**.
- Gate 0 remains **CONDITIONAL HOLD — NOT PASSED**; Gate 1 is **COMPLETE**; Gate 2 is **NOT FORMALLY COMPLETE**; Gates 3–4 are **PARTIAL**; Gate 5 is **NOT COMPLETE**; Gates 6–7 are **NOT RUN**.
- No strategy is selected. Verified historical fills, execution-grade replay, realized PnL, profitability, and live readiness have not been established.

Do not restart broad fee/funding/L2 scans, repeat completed audits, run strategy PnL on OHLC fill proxies, or treat workflow success as a gate pass. Any future execution-validation work requires a separately scoped decision and genuinely new qualifying evidence or a prospective validation design. Preserve all Gate 0–7 statuses unless a formal evidence-backed gate decision changes them.

The detailed 2026-11-30 Gate 0 blocker list below this section is retained as a **historical evidence snapshot**, not the current immediate-next-action instruction. Its limitations remain relevant where referenced by the current remaining-gate feasibility decision.
 
## Latest Gate 0 evidence update — 2026-11-25

The expanded read-only VPS inventory [45648774228](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/45648774228) completed successfully after the audit was widened to generic source/config files and CSV headers and the event tokens were narrowed to avoid generic-word false positives. It found no candidate evidence in the six inspected categories and no static content keyword hits. This is scoped to the configured VPS/project/repository roots and scan rules; it is not proof of global absence. The earlier generic `reclaim` hit in an unrelated cleanup workflow was reviewed and rejected as a false positive. Full evidence and artifact digest are in research register Section 12.13.

G0-10 documentation correction: `docs/execution_data_audit_v1.md` now corrects the stale claim that current market data is local-only. The five canonical one-minute CSVs are tracked under `data/market_1m/`, and the exact byte sizes, Git blob IDs and SHA-256 values are recorded in that document and Module B run metadata. This closes the documentation contradiction only; VPS downloader lineage, runtime equivalence and refresh/retention controls remain unverified.

**Current gate decision remains unchanged:** Gate 0 CONDITIONAL HOLD; Gate 1 COMPLETE (descriptive lifecycle only); Gate 2 remains closed. No strategy PnL backtest is authorized.


### Candidate availability and causal-timing blocker — 2026-11-25

The read-only audit in `docs/research_checkpoints/2026-11-25_phase3_candidate_availability_audit_v1.md` is now recorded in research register Section 12.14. It confirms the rejection-family 15-minute candle-close availability convention, the completed 15-minute/4-hour breakout source chain and first eligible one-minute bar timing, and a critical causal limitation: historical STRICT_P25 / BROAD_P40 thresholds were calculated from the full feature sample. Those historical regime labels are descriptive only and must not be treated as live-knowable candidate signals.

G0-04/G0-05 remain OPEN / CRITICAL. Before any candidate generator is implemented, a past-only regime-threshold/calibration policy and a single causal candidate contract covering rejection, breakout continuation and failed-breakout reversal must be specified and frozen. The failed-breakout return-inside 15-minute close is only a proposed confirmation point, not an accepted rule. No candidate generation, Gate 2 execution comparison or strategy PnL backtest is authorized.

The next research step is to reconcile any available raw 15-minute source files against exact 15-minute aggregation from the five tracked canonical one-minute datasets, including hashes, bar counts, close-time labels and missing-bar handling. Do not claim source equivalence until those checks are reproducibly completed.


### VPS downloader SQL and export semantics — 2026-11-25

The static downloader review is now complete through the SQL/export layer. See `docs/research_checkpoints/2026-11-25_phase3_vps_downloader_sql_export_update_semantics_v1.md` and research register Section 12.19. The inspected source uses a SQLite upsert that **updates existing candle rows** on `(inst_id, ts)` conflicts; the operational DB is therefore mutable, not an immutable acquisition archive. The confirmed-only CSV export selects the timestamp, OHLC, all three volume fields and confirmation flag, filters `confirm=1` and `ts>=START_MS`, and sorts ascending. The timestamp remains an integer in the CSV; the source's one-minute gap check uses 60,000 timestamp units.

This closes source-code understanding of the conflict clause and export filter, but not runtime snapshot identity, byte identity with canonical Git data, immutable history, timestamp provenance, or volume-unit validation. Gate 0 remains CONDITIONAL HOLD. The workflow was static-only; no downloader, API request, SQLite operation, VPS service change or data cleanup was performed.


A follow-up safe-constant extraction also confirmed the VPS downloader's lower bound is 2025-10-20 00:00:00 UTC and its exact CSV headers are `ts, open, high, low, close, vol, volCcy, volCcyQuote, confirm`. This start date matches the separate funding manifest's first timestamp, but does not prove the market CSVs begin there or that VPS exports are byte-identical to canonical Git data. See research register Section 12.20 and the same downloader checkpoint.


### VPS market CSV snapshot reconciliation — 2026-11-25

A read-only manifest audit of the five actual VPS CSV exports and targeted SQLite checks is recorded in `docs/research_checkpoints/2026-11-25_phase3_vps_market_csv_snapshot_audit_v1.md` and research register Section 12.21. All five exports begin at 2025-10-20 00:00 UTC and their row counts match the SQLite `confirm=1` counts exactly. The CSVs have different final timestamps (BTC 09:41 through AVAX 11:40 UTC on 2026-11-25), so the VPS snapshot still needs explicit cross-asset alignment. One internal SOL CSV gap is explained by a historical SQLite row at 2026-08-28 08:30 UTC with `confirm=0`; it is present in the database but excluded by the confirmed-only export filter. Do not impute or change this row. First compare its current OKX history-candles confirmation flag, then complete five-asset timestamp alignment. Gate 0 remains CONDITIONAL HOLD; no strategy PnL backtest is authorized.


A targeted public OKX history-candles probe has now confirmed the old SOL 2026-08-28 08:30 UTC row itself is returned with `confirm=0`, and its OHLCV/volume fields match the VPS SQLite row exactly. The single internal gap in the confirmed-only SOL CSV is therefore consistent with the exchange response and the `confirm=1` export filter, not a demonstrated local missing-row or export mismatch. Do not relabel or fill it. See research register Section 12.22 and the VPS snapshot checkpoint. The reason for the exchange's historical `confirm=0` remains unknown; cross-asset alignment is still the next step.


The explicit VPS five-asset timestamp-set audit is complete: 578,021 common timestamps from 2025-10-20 00:00 UTC through 2026-11-25 09:41 UTC; union 578,141; 120 timestamps outside the intersection. Differences are explained by staggered per-asset end times and the single SOL 2026-08-28 08:30 UTC candle that OKX itself returns with `confirm=0`. The common timeline preserves that one-minute hole; do not impute it. See research register Section 12.23 and the VPS snapshot checkpoint. Next source task is OHLCV-level comparison of the separate VPS snapshot with canonical Git data, without overwriting either dataset.


### Canonical Git vs VPS OHLCV reconciliation — 2026-11-25

The five-asset overlap comparison is complete and saved in `docs/research_checkpoints/2026-11-25_phase3_vps_canonical_ohlcv_reconciliation_v1.md` and research register Section 12.24. Every matched timestamp has exact OHLC equality. Canonical Git `vol` equals VPS `volCcy` exactly on all matched timestamps for all five assets; OKX defines `volCcy` as base-currency volume for derivatives and VPS `vol` as contract quantity. The execution-data audit now records this mapping and requires explicit volume units. The only timestamp exception is the known SOL 2026-08-28 08:30 UTC row returned by OKX with `confirm=0`, present in SQLite and canonical Git but excluded from the confirmed-only VPS CSV. The VPS snapshot is a wider, later dataset; preserve both snapshots separately. Gate 0 remains CONDITIONAL HOLD.


### Full-window funding mark-price coverage — 2026-11-25

The full-window public mark-price audit is saved in `docs/research_checkpoints/2026-11-25_phase3_full_window_mark_price_coverage_audit_v1.md` and research register Section 12.25. All 5,940 audited funding timestamps matched exact 4H mark-candle opens; 2,375 candles per asset, all confirmed, no gaps. A 60-point 1M sample matched the 4H open exactly at every point. The 4H mark-open proxy is much closer to trade 1M open (pooled mean absolute 0.650 bps) than trade 1M close (7.514 bps). This is the best-supported public proxy candidate, not an exact settlement mark. No engine mode changed; G0-03/G0-09 remain OPEN and Gate 0 remains CONDITIONAL HOLD.


The full 5,940-row event-time 4H mark-price candidate snapshot is now versioned at `data/funding_mark_price_proxy_candidate_v1/` (CSV SHA-256 `22e2894a8c467777f9ee90d5824deaf243a8b3d6e44ebff7f7d33b3e88c4cc82`, commit `adaf25d7a27c1e01def1a14a011c99be99186c67`). Its manifest explicitly says exact settlement mark is unverified, proxy policy is not accepted, and engine mode is unchanged.


### G0-05 independent source verification — 2026-11-28

Phase 3 G0-05 Step 22 is complete. The independent source verifier passed in GitHub Actions run [46148537294](https://github.com/islamomanpk-boop/okxtester/actions/runs/46148537294), commit `8744a1981237f3aabfe73bacf3cc8bdfa5bb295f`, artifact `15264717673`. It independently reconciles 1,154 rejection physical identities, 2,861 raw breakout crossings and 932 linked failed-breakout identities; recomputes causal dispositions; rebuilds 1,037 breakout 12-hour overlap clusters; and checks the failed-breakout half-open 12-hour lifecycle, including one exact-endpoint exclusion. Full counts and limitations are in research register Section 12.27 and `docs/research_checkpoints/2026-11-28_g0_05_independent_source_verification_closeout_v1.md`.

This does **not** close G0-05 or Gate 0. The source-only disposition ledgers are not canonical candidate records. Real candidate IDs and linked failed-breakout source candidate IDs remain unmaterialized; the 60-field validator has synthetic-only record coverage. G0-05 remains OPEN / CRITICAL and Gate 0 remains CONDITIONAL HOLD. Other funding/settlement-mark, fee/instrument, sizing/rounding/gap-risk and execution-engine acceptance items remain open. No Gate 2+ work, Phase 3 strategy PnL backtest, or live-trading conclusion is authorized.

**Next safe task:** read-only pre-generation gate review, reconciling the older canonical field-mapping matrix with the later frozen field-value decisions and checking family-specific nullability and identity rules. Any real canonical candidate build requires a separate explicit authorization after that review.


### G0-05 pre-generation contract review — 2026-11-28

The pre-generation static review confirms the 60-field canonical serializer has exactly 60 required keys, all 60 are explicitly covered in the field-mapping matrix, and family-specific source reconciliation/cardinality semantics now fail closed. New synthetic checks passed: [workflow 46149074209](https://github.com/islamomanpk-boop/okxtester/actions/runs/46149074209), **193/193**. The validator now requires rejection physical-collapse semantics and BROAD_P40 membership, one raw crossing row for breakout, and exact one-source-breakout linkage for failed breakout.

This is a **pre-generation contract review PASS only**. It is not a G0-05 or Gate 0 pass. No real candidate IDs, canonical candidate rows, orders, fills, execution simulation or PnL were generated. G0-05 remains OPEN / CRITICAL; Gate 0 remains CONDITIONAL HOLD. The next real canonical candidate/disposition build requires separate explicit project-owner authorization, and even that would not authorize Gate 2+ execution comparison or strategy backtesting. See research register Section 12.28 and `docs/research_checkpoints/2026-11-28_g0_05_independent_source_verification_closeout_v1.md`.


### G0-05 real canonical candidate ledger — 2026-11-28

<badge color="success">Real build and validation passed</badge>

Owner-authorized workflow [46149804561](https://github.com/islamomanpk-boop/okxtester/actions/runs/46149804561) generated 4,947 canonical G0-05 records, exactly 60 required fields each. The full row and ledger validators passed; deterministic IDs and unique family/source identities passed; all 932 failed-breakout source-candidate links resolved. Counts: support rejection 558, resistance rejection 596, breakout continuation 2,861, failed-breakout reversal 932. Aggregate dispositions: 2,856 eligible, 1,884 rejected, 207 expired, 0 censored.

Evidence artifact ID `15265550848`, name `phase3-g0-05-canonical-candidate-ledger-46149804561`, ZIP SHA-256 `e66ea4b16811d158a9b86dfb90113be13cc5fccfc89f1c42b5330fba294456da`. Canonical JSONL SHA-256 `202c44f456af021b9ec8cc642e82c349f4858baadb04bcdb2342973cb752db14`; CSV SHA-256 `eca9f326bc44a74ba9631bc6b5d4a6c7b5691fea6b59c7031976f7fd7f5ff1a5`.

The initial real-data attempt stopped on the `NONE` historical-membership sentinel; the source mapper was corrected to emit an empty list for no historical memberships. The successful workflow then reran source audit, independent verification and canonical validation. Full checkpoint: `docs/research_checkpoints/2026-11-28_g0_05_canonical_candidate_ledger_build_v1.md`.

**Next:** read-only post-build evidence review before formally closing G0-05. Gate 0 remains CONDITIONAL HOLD with separate funding/settlement-mark, fee/instrument, sizing/rounding/gap-risk and execution-engine blockers. No orders, fills, execution simulation, PnL, strategy selection, Gate 2+ or live trading is authorized.


### Final G0-05 evidence status — 2026-11-28

<badge color="success">Canonical build and independent review passed</badge>

Authoritative workflow [46150045661](https://github.com/islamomanpk-boop/okxtester/actions/runs/46150045661) completed successfully. The real G0-05 canonical ledger contains 4,947 records with exactly 60 fields each. All deterministic candidate IDs, unique family/source identities, full contract/ledger validation, 932 failed-breakout links and the separate independent post-build review passed. The reviewer confirmed JSONL/CSV equivalence, output hashes, source-manifest identity and exact-once source reconciliation.

Artifact ID `15265023491`; artifact ZIP SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`. Canonical JSONL SHA-256 `387d376bc269587de6fb48686641cd27e885a2d3bd6c6a8ae96a9a9dd61333d8`; CSV SHA-256 `325c714e5923612a711d18a855d1540e1f59b27d26d65636ebabd7578c81bb43`. Detailed evidence is in research register Section 12.30 and `docs/research_checkpoints/2026-11-28_g0_05_independent_source_verification_closeout_v1.md`.

**Current technical status:** G0-04 ACCEPTED. G0-05 implementation, real candidate generation, full validation and independent post-build review are complete and READY FOR FORMAL CLOSEOUT. Formal G0-05 gate acceptance has not yet been recorded. Gate 0 remains CONDITIONAL HOLD due to separate funding/settlement-mark, fee/instrument, standalone sizing, contract rounding, stop-gap risk and execution-engine blockers. No orders, fills, execution simulation, PnL, strategy comparison, Gate 2+ or live trading was performed or authorized.


### G0-05 formal technical disposition — 2026-11-28

<badge color="success">G0-05 ACCEPTED</badge>

G0-05 is **ACCEPTED — TECHNICAL CLOSEOUT COMPLETE** under `docs/research_checkpoints/2026-11-28_g0_05_acceptance_decision_v1.md`. The decision is an assistant technical acceptance based on the owner's explicit authorization to generate the real canonical ledger and the completed source, real-row and independent post-build evidence; it is not a human reviewer sign-off.

The accepted scope includes 4,947 real canonical records with exactly 60 fields each, deterministic candidate IDs, full row/ledger validation, exact source reconciliation, and 932/932 failed-breakout source links and inherited fields. Final evidence: workflow [46150045661](https://github.com/islamomanpk-boop/okxtester/actions/runs/46150045661), artifact ID `15265023491`.

**Gate 0 remains CONDITIONAL HOLD — not passed.** G0-03, G0-07, G0-08 and G0-09 remain separate blockers. Gate 2+, execution-resolution comparison, orders, fills, execution simulation, strategy PnL backtests and live trading remain unauthorized. Phase 3 remains active; continue through the remaining Gate 0 requirements before any Gate 2 work or phase handoff.


### G0-03 funding integration — 2026-11-28

Funding/execution CI [46150715018](https://github.com/islamomanpk-boop/okxtester/actions/runs/46150715018) passed **90/90 tests**, including new standalone/portfolio funding arithmetic parity tests and read-only real-input contract integration harness tests. The new harness exercises the production loader/validator against the actual five local funding CSVs, checking hashes, schedules, common timestamps and settlement boundary rules without simulating trades or calculating PnL.

**G0-03 remains PARTIALLY CLOSED / ACCEPTANCE OPEN** until the harness is run in the user's Termux environment against the local CSVs and its JSON report is reconciled. The local files are not committed. Run instructions: `docs/research_checkpoints/2026-11-28_g0_03_funding_contract_integration_v1.md`. Current funding loader mode remains explicitly `candle_close_proxy`; exact settlement mark-price fidelity and other Gate 0 blockers remain open.


### G0-07 sizing alignment update — 2026-11-28

The standalone engine's risk sizing was aligned with the portfolio allocator. Both now use the same per-unit planned stop-risk formula, including adverse entry/stop-exit slippage and taker fees on both legs. The shared helper is `calculate_cost_adjusted_risk_per_unit` in `src/execution_engine.py`; the portfolio calls it directly. New long/short tests and an end-to-end quantity-parity test passed in workflow [46154849952](https://github.com/islamomanpk-boop/okxtester/actions/runs/46154849952), commit `8bcc79ab32cb24b6647330baf429f97325768b1f`.

**G0-07 remains OPEN:** stop-gap loss quantification and verified exchange lot/tick/minimum-quantity rounding remain outstanding. G0-08 instrument metadata is a prerequisite for contract rounding. Gate 0 remains CONDITIONAL HOLD; no strategy PnL, execution simulation, orders, fills or live trading are authorized.

### G0-03 real Termux funding integration result — 2026-11-28

<badge color="success">Real-input contract integration passed</badge>

The user's local Termux run of `src/audit_funding_contract_integration.py` returned `REAL_FUNDING_INPUT_CONTRACT_INTEGRATION_PASS`: 5,940 real funding rows across BTC, ETH, SOL, DOGE and AVAX; 1,188 common timestamps identical across assets; entry-exclusive/exit-inclusive trade-window boundaries. The saved local JSON report SHA-256 is `557f59fd4c2aa1588ef0716aca4ed3411c6bc1f19b6702a93336a6ace2067e70`. The report and source CSVs remain on the user's device and were not uploaded. Evidence details: `docs/research_checkpoints/2026-11-28_g0_03_real_termux_funding_integration_reconciliation_v1.md`.

**Scope limit:** exact settlement mark price is still unverified (`candle_close_proxy`; `exact_settlement_mark_price_verified=false`). This passes the real-input integration subtask, not all of G0-03 or G0-09. Gate 0 remains CONDITIONAL HOLD; no strategy PnL, trade/execution simulation, orders, fills or live trading are authorized.


### G0-07 historical stop-gap audit — preliminary evidence only — 2026-11-28

The five-asset one-minute OHLCV audit completed successfully in workflow [46157300415](https://github.com/islamomanpk-boop/okxtester/actions/runs/46157300415). It analyzed 2,844,994 active transitions: 48 open-through-stop events at 0.05% hypothetical stop distance, 2 at 0.10%, and none at 0.15% or wider. Largest observed open jump: 13.1281 bps on SOL. The audit also produced separate synthetic extra-gap stress cases and passed 12 focused unit tests. Long and short stop-gap adverse fills passed new standalone and portfolio engine tests.

**Important: preliminary only because full-file provenance and actual execution costs remain unresolved.** The 53.86%–58.47% continuity statistic compares the next candle's open with the previous candle's close, not adjacent opens; 35/35 sampled OHLC rows match OKX V5, so this pattern is not itself evidence of synthetic stitching. The original full-file acquisition/normalization manifest is still absent. The current engine uses last-trade OHLC stop checks plus configured fixed slippage; OKX also supports mark/index triggers, but no trigger-reference policy has been accepted. Historical order-book depth, spread, latency, market impact and actual stop-market slippage remain unmeasured. Corrected audit terminology and reports passed full workflow [46159298047](https://github.com/islamomanpk-boop/okxtester/actions/runs/46159298047), artifact `15268323536`.

Evidence artifact ID `15268555549`; detailed checkpoint: `docs/research_checkpoints/2026-11-28_g0_07_historical_stop_gap_risk_audit_v1.md`.

**G0-07 remains OPEN; Gate 0 remains CONDITIONAL HOLD.** G0-08 contract metadata is still required for lot/tick/minimum-quantity rounding. No strategy PnL, execution simulation, orders, fills, Gate 2+ or live trading is authorized.


### G0-07 source sample verification — 2026-11-28

The public OKX V5 sample check passed: 35/35 sampled OHLC rows and 35/35 CSV volume values matched OKX base-currency volume (volCcy). The CSV vol column is base-currency volume, not contract count; do not use it as exchange contract quantity. Exact adjacent open/previous-close matches are consistent with the sampled OKX candles, although the check does not certify every row or the full acquisition pipeline.

Workflow [46157813117](https://github.com/islamomanpk-boop/okxtester/actions/runs/46157813117), artifact ID `15267999478`. See `docs/research_checkpoints/2026-11-28_g0_07_okx_source_sample_verification_v1.md`.

**G0-07 remains OPEN; Gate 0 remains CONDITIONAL HOLD.** Real stop-order liquidity, trigger reference, latency, slippage/market impact and contract rounding remain unresolved. G0-08 instrument metadata is still required before rounding work. No strategy PnL, execution simulation, orders, fills, Gate 2+ or live trading is authorized.


### G0-08 public instrument metadata snapshot — 2026-11-28

The new read-only public OKX V5 metadata audit passed for all five project USDT perpetuals in workflow [46159574942](https://github.com/islamomanpk-boop/okxtester/actions/runs/46159574942). Current tickSz / lotSz / minSz:
- BTC: 0.1 USDT / 0.01 contracts / 0.01 contracts
- ETH: 0.01 USDT / 0.01 contracts / 0.01 contracts
- SOL: 0.01 USDT / 0.01 contracts / 0.01 contracts
- DOGE: 0.00001 USDT / 0.01 contracts / 0.01 contracts
- AVAX: 0.001 USDT / 0.1 contracts / 0.1 contracts

All five current instruments are live linear USDT swaps with contract multiplier 1 and fee-group ID 4. Artifact 15269286504, ZIP SHA-256 2db7e1ef98469d0ca4a08702c92600d8dfca55e32b606eb8728a6bee3b6ca5f8. Full details: docs/research_checkpoints/2026-11-28_g0_08_public_instrument_metadata_snapshot_v1.md.

**G0-08 remains OPEN:** the snapshot is current-only, not historical metadata coverage; actual account fee rates require the authenticated account fee endpoint and have not been fetched. Do not infer an account fee tier from groupId=4. G0-07 contract rounding remains blocked until historical effective metadata and fee assumptions are verified. Gate 0 remains CONDITIONAL HOLD.


### G0-08 account-fee capture tooling — 2026-11-28

A local-only read-only fee probe is now available at src/inspect_okx_account_fee_rates_readonly.py. It queries only the public server time and authenticated account trade-fee endpoint for BTC, ETH, SOL, DOGE and AVAX USDT swaps. It never places orders and never writes credentials. The offline tests and public metadata workflow passed in [run 46159858988](https://github.com/islamomanpk-boop/okxtester/actions/runs/46159858988); artifact 15269490178.

**Next:** if the owner wants account-specific fees used, run the probe locally with a dedicated API key that has Read permission only and no Trade/Withdraw permission. Never share API secrets in chat. The resulting fee report remains local unless the owner chooses to share it. Historical effective tick/lot/contract-value metadata also remains unresolved, so G0-08 and G0-07 contract rounding remain OPEN. Gate 0 remains CONDITIONAL HOLD.


### G0-08 historical parameter-change evidence review — 2026-11-28

A new exchange rule changes the evidence requirement: OKX announced automatic tick-size and minimum-trade-amount adjustments beginning 2026-01-15, with routine changes no longer individually announced. Advance notices are available through the public instruments endpoint / Instruments WebSocket channel; the current API field upcChg lists upcoming changes only. The 2026-04-24 parameter notification page consolidates upcoming changes and offers filters, but completed-history retrieval for our five contracts is not yet verified.

One pre-sample notice confirms AVAX/USDT perpetual tick size changed from 0.01 to 0.001 effective 2023-08-24, matching the current AVAX tick. No full historical effective-dated parameter archive was found in the repository. G0-08 therefore remains OPEN; do not apply current tick/lot/minimum settings to the 2025-10 to 2026-11 data until completed parameter history or archived Instruments-channel events are obtained.


### 2026-11-30 G0-14 archive audit update — SOL and AVAX evidence (not a gate closure)

The canonical report `reports/g0_14_historical_instrument_metadata_archive_research_v1.json` now contains F14 (AVAX) and F15 (SOL). Both official full-day 400-level L2 archives were streamed without extraction and passed JSON integrity checks: AVAX 1,419,755 records / 0 malformed; SOL 7,328,240 / 0 malformed. Exact-Decimal snapshot analysis empirically corroborates the official tick-grid transitions: AVAX 0.01 → 0.001 and SOL 0.001 → 0.01 within their respective announced 06:00–08:00 UTC windows. Archive SHA-256 values and limitations are in F14/F15.

**Gate mapping:** this is supporting historical tick-grid evidence for G0-08. It does not provide a complete effective-dated metadata timeline for tick/lot/minimum/contract fields, historical fee applicability, or all five instruments, so G0-08 remains OPEN. The archive integrity and snapshot cadence are useful supporting observations for G0-07, but they do not resolve empty-side replay semantics, archive continuity guarantees, or execution-grade replay; G0-07 remains OPEN. G0-03 and G0-09 are unchanged. Gate 0 remains CONDITIONAL HOLD; Gate 1 remains COMPLETE; Gates 2–7 remain blocked/unauthorized pending prerequisites.

Latest G0-14 report commit: `cc09fdb08f0ec605d19b801bdab80bc127afde26`. Report: https://github.com/islamomanpk-boop/okxtester/blob/price-action-v1/reports/g0_14_historical_instrument_metadata_archive_research_v1.json


## User-directed research efficiency decision — 2026-11-30

The project owner explicitly directed that research time should no longer be spent repeatedly investigating already-checked fees or funding, and should instead prioritize progress on the remaining Phase 3 execution/entry/stop/target work. Apply these scope rules:

- Do not repeat the verified five-asset demo fee snapshot or the completed 5,940-event funding integration/candle-coverage checks absent a concrete defect or changed input.
- Keep existing fee and funding evidence and its known limitations documented; do not represent proxy marks as exact settlement marks.
- For historical tick/lot/minimum-size or fee details, investigate only where a bounded materiality test shows a plausible effect on executable quantity, price, risk or fills. Accept and disclose immaterial/unverifiable historical differences rather than indefinitely blocking research.
- Preserve Gate 0's formal status until a separate documented acceptance decision; this efficiency decision does not silently pass Gate 0 or authorize PnL/live trading.
- Gate 2 preflight found that all 2,856 eligible G0-05 candidates have signal availability aligned to 1M/3M/5M/15M bar boundaries, and their first eligible timestamp equals signal availability. The immediate next-open market-entry comparison is therefore redundant under standard resampling. See `docs/research_checkpoints/2026-11-30_gate2_immediate_entry_alignment_preflight_v1.md`.
- Retain 1M as the primary execution/path reference. Use 3M/5M/15M only where completed-bar confirmation, order activation, retest/limit logic, or path-resolution rules can produce a meaningful difference.
- Prioritize a small, predeclared entry-rule comparison using the same eligible candidate cohort and all four Phase 3 families separately. Do not repeat source/candidate generation or reopen accepted Gate 1 lifecycle work without a concrete defect.

This is a scope/prioritization update, not a claim of strategy profitability or a formal Gate 0/Gate 2 pass.


### 2026-11-30 Phase 3 entry-rule protocol frozen (descriptive stage only)

The same 2,856 eligible G0-05 candidates will be compared under four predeclared methods: immediate 1m reference, signal-candle midpoint pullback, frozen range-boundary retest, and completed 3m/5m directional-close confirmation. Immediate-open timeframe comparison is not repeated because the prior alignment preflight established that it is structurally redundant for this cohort.

Pullback/retest maximum wait is fixed at 60 minutes, capped by source expiry and family-aware boundary invalidation. OHLC level touches are recorded as touch opportunities, never asserted as actual fills. Outputs are descriptive entry delay/opportunity, waiting-path movement, touch/confirmation, expiry/invalidation/censoring, and cluster-aware breakdowns. No PnL, stop/target selection, profitability claims or strategy backtest is part of this stage.

Protocol: `docs/research_checkpoints/2026-11-30_phase3_entry_rule_protocol_v1.md`. Research register section 12.72. Formal status unchanged: Gate 0 CONDITIONAL HOLD; no Gate 2/3 closeout.


### 2026-11-30 Phase 3 entry opportunity audit — completed descriptive milestone

GitHub Actions [run 46484355206](https://github.com/islamomanpk-boop/okxtester/actions/runs/46484355206) succeeded. Artifact ID `15408643862` contains the JSON summary and 14,280 candidate/method rows; artifact ZIP SHA-256 `ddc0c789fbc56f7d9343b7a22aa9ea996f42215abb61c1ece348c25df66a00e7`. The exact 2,856 eligible G0-05 candidates were reused; all 4,947 original dispositions were retained in accounting (2,856 eligible / 1,884 rejected / 207 expired).

Opportunity results: E1 signal midpoint 1,883/2,856 touches (65.9%); E2 frozen boundary 1,619/2,856 touches (56.7%); E3 completed 3m confirmation 2,428/2,856 (85.0%); E3 completed 5m confirmation 2,342/2,856 (82.0%). E0 immediate 1m reference is 2,856/2,856. Limit touches are not verified fills. E1 has 813 ambiguity-flagged touches; E2 has 918, including 899 same-candle touch/invalidation cases. Family-specific rates and source provenance are recorded in `docs/research_checkpoints/2026-11-30_phase3_entry_opportunity_results_v1.md`.

Next: descriptive entry-price distance and pre-entry favourable/adverse path analysis, retaining family, asset and overlap-cluster splits. Do not repeat fees/funding checks. No stops/targets, PnL, profitability or strategy selection at this stage. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 are not formally closed.


### 2026-11-30 Entry reference-price and waiting-path analysis completed

The next descriptive pass succeeded in [Actions run 46484843862](https://github.com/islamomanpk-boop/okxtester/actions/runs/46484843862), artifact ID `15408304876`. It adds signed entry-reference distance from signal close and frozen boundary, plus waiting-path favourable/adverse excursion summaries by method/family/asset/status. Median side-adjusted distance versus signal close: E0 0.00 bps; E1 midpoint -7.23 bps; E2 boundary -14.08 bps; E3 3m +7.36 bps; E3 5m +9.22 bps. Positive is adverse; negative favourable. E1/E2 are touch-only reference levels, not fills. See `docs/research_checkpoints/2026-11-30_phase3_entry_price_and_waiting_path_v1.md`.

Next: post-reference adverse path by family, asset, side and overlap cluster, with conditional denominators. No winner chosen, no stop/target/PnL work, no repeated fees/funding. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 remain not formally closed.


### 2026-11-30 Post-reference adverse-path audit completed

GitHub Actions [run 46485273539](https://github.com/islamomanpk-boop/okxtester/actions/runs/46485273539) succeeded; 10/10 synthetic tests passed. The same 2,856 eligible candidates were retained. The artifact now includes 292 method/family/asset/side/boundary/status groups and 150 overlap-cluster adverse-path groups. See `docs/research_checkpoints/2026-11-30_phase3_post_reference_adverse_path_v1.md`.

Interpretation remains descriptive: E1/E2 adverse windows begin after the touch candle and are not post-fill; E0/E3 use bar-open references with different confirmation denominators. Overlap-cluster summaries are retained. Next: review material family/asset/side/cluster outliers, then decide whether entry work is sufficient for a separate stop/target hypothesis protocol. No PnL or profitability claims; Gate 0 remains CONDITIONAL HOLD.


Cluster-level outlier review identified higher 60m adverse-path tails for E2 SOL support/resistance rejection (about 230 bps cluster-median P90), E1 AVAX support rejection (214 bps), E1 SOL resistance rejection (193 bps), and E0 DOGE breakout continuation (185 bps). Preserve these asset/family/side cells for any later structural-stop hypothesis review; do not remove or optimize them away. Detailed counts and 240m tails are in section 6 of the post-reference adverse-path checkpoint. No trade or profitability inference.



### 2026-11-30 Structural stop/target geometry audit completed

GitHub Actions [run 46487993105](https://github.com/islamomanpk-boop/okxtester/actions/runs/46487993105) succeeded; 10/10 synthetic tests passed. Reused the frozen G0-05 cohort (2,856 eligible; all 4,947 dispositions preserved). Artifact ID 15409823711; 46,698 geometry rows and 600 family/asset/side/stop/target groups. See docs/research_checkpoints/2026-11-30_phase3_structural_stop_target_geometry_v1.md.

Stop references are signal extreme, family-aware invalidation boundary, and farther-of-both. Targets are midpoint, opposite range boundary for rejection families, and one-range-width measured move for breakout continuation. Under the farther-of-both stop, pooled geometric R P50 values are E0 3.01/6.89/7.85, E3 3m 2.39/5.66/6.10, and E3 5m 2.26/5.42/5.79 for midpoint/opposite-boundary/measured-move respectively. These are geometric distances only; target reachability, stop survival and actual fills are untested. E3 no-confirmation counts: 428 (3m), 514 (5m).

Next: bounded 1m path feasibility with same-candle ambiguity, gaps, missing data, expiry and cluster dependence. No PnL or profitability claims; Gate 0 remains CONDITIONAL HOLD.



### 2026-11-30 — Conservative 1m stop/target path feasibility completed

GitHub Actions run 46489797496 succeeded; 12/12 synthetic tests passed. Frozen geometry and G0-05 candidate artifacts were checksum-verified. Reused all 2,856 eligible candidates; 46,698 geometry rows / 600 groups. Artifact 15412151006; SHA-256 8dc592fab14c1510fa178ee102d9441c4a1109d7f95b539f04c751735ee0939a.

First-event 1m OHLC accounting over up to 240 minutes: 22,128 stop touches + 59 exact stop-open touches; 3,049 target touches; 12,077 no-touch window ends; 141 expired/no-touch; 9,244 invalid geometry rows. No same-bar ambiguities, strict gap-through events or missing-minute/data-end censors were observed in this cohort. Outer-of-both stop group results: first-stop event 46.8–63.4%; first-target touch 1.4–19.3%; no-touch/expiry 29.0–49.3%, conditional on valid geometry.

This is path feasibility only: stop touches are not verified fills, target touches are not verified limit fills, and repeated candidate variants are dependent. No PnL/profitability or strategy selection. Gate 0 remains CONDITIONAL HOLD. Full checkpoint: docs/research_checkpoints/2026-11-30_phase3_stop_target_1m_path_feasibility_v1.md.



### Family-level path review added

The 1m path checkpoint now includes family-specific first-stop/first-target/no-touch rates and stop-model sensitivity. Measured-move and opposite-boundary targets were rarely the first barrier reached in the 4h window; midpoint targets were touched more often in rejection and failed-breakout families. Family-invalidation stops were touched more frequently in breakout and failed-breakout families than the farther-of-both / signal-extreme references. This is descriptive only: no stop/target choice, fills or profitability claim. See the detailed checkpoint for denominators and caveats.



### Dependence-aware cluster rollup completed

The frozen 1m path output was rolled up by overlap cluster for the OUTER_OF_BOTH stop. 6,140 cluster-combination units were classified; mixed within-cluster outcomes were common (739 E0, 603 E3 3m, 581 E3 5m). This prevents repeated signals from being counted as independent evidence. The rollup is descriptive, not a statistical confidence interval or strategy ranking. Workflow run 46490746983; artifact 15412496635.


### 2026-12-01 Phase 3 target-touch / unfilled-target follow-up completed

GitHub Actions [run 46567367409](https://github.com/islamomanpk-boop/okxtester/actions/runs/46567367409) succeeded; 8/8 synthetic tests passed. The audit reused the frozen 1m path artifact and the original G0-05 candidate ledger. It examined 1,089 valid OUTER_OF_BOTH target-first geometry rows. Starting only after the target-touch candle, 99 rows (9.09%) later touched the stop under the conditional assumption that the target was not filled; 989 (90.82%) did not touch the stop again by window end; 1 had no remaining follow-up window. Median later-stop delay was 100 minutes. Dependence-aware rollup: 885 cluster-combination units (809 no-later-stop, 54 uniform later-stop, 22 mixed).

This is a counterfactual path-state study, not evidence of target non-fill or a post-fill loss. No fills, PnL or profitability were inferred. Full checkpoint: `docs/research_checkpoints/2026-12-01_phase3_target_touch_unfilled_later_stop_v1.md`. Research register section 12.80. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 remain not formally closed.

**Next bounded step:** consolidate existing entry, first-barrier and target-unfilled path outcomes into one frozen execution-state accounting contract. Do not repeat fees/funding checks absent a concrete defect.

### 2026-12-01 Phase 3 execution-state consolidation completed

GitHub Actions [run 46568143241](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568143241) succeeded; 7/7 tests passed. Three frozen source artifacts were checksum-verified and consolidated without regenerating candidates: 14,280 entry-method rows, 46,698 barrier-path geometry rows, and 1,089 target-unfilled follow-up rows. The 2,856-candidate/five-asset cohort is unchanged. Consolidation artifact 15449003004 contains 62,067 rows split into three explicit observation layers.

Key accounting: E1 midpoint opportunities 1,883 (559 expired, 414 invalidated); E2 boundary opportunities 1,619 (1,237 expired); E3 confirmation references 2,428 at 3m and 2,342 at 5m. Barrier rows remain geometry variants, not independent trades; target/stop touches are not fills. Follow-up conditional on target unfilled: 99 later stop touches, 989 no later stop touches by window end, 1 no-follow-up-window row.

Checkpoint: `docs/research_checkpoints/2026-12-01_phase3_execution_state_consolidation_v1.md`; research register section 12.81. This closes the descriptive consolidation task only, not a formal project gate.

**Next:** predeclare an assumption-labelled execution simulation protocol (order activation, fill proxy, stop-gap, target-fill uncertainty, expiry/cancellation, same-bar ambiguity and censoring), validate it synthetically, then decide whether applying it to the frozen cohort is justified. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 not formally closed. Do not reopen fees/funding absent a concrete material defect.
### 2026-12-01 Execution-aware simulation protocol predeclared

After the 62,067-row frozen execution-state ledger was built and verified, protocol V1 was committed at `docs/research_checkpoints/2026-12-01_phase3_execution_aware_simulation_protocol_v1.md` (research register section 12.82). It separates E0/E3 market-reference proxies from E1/E2 passive-limit scenarios, explicitly labels unfilled/touch-upper-bound/penetration proxies, isolates open-through and same-bar ambiguity, specifies stop-gap and target-unfilled handling, and preserves 240m expiry and data-gap censoring.

Protocol is not yet executed. Next task is synthetic contract implementation/validation; only after passing should bounded scenario accounting be run on the frozen cohort. This remains research methodology, not verified exchange execution or profitability. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 remain not formally closed.

### 2026-12-01 Execution-contract primitives passed synthetic validation

The predeclared execution protocol's pure state-classification primitives passed **16/16 tests** in [GitHub Actions run 46568541366](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568541366). Tests cover activation timing, earliest expiry, limit touch/penetration/open-through, same-bar entry invalidation, stop gap/open touch, target touch/open-through, same-bar stop/target ambiguity and data-gap censoring. See docs/research_checkpoints/2026-12-01_phase3_execution_contract_synthetic_validation_v1.md and research register section 12.83.

This is synthetic implementation validation only. The frozen-cohort execution scenario runner has not yet been run. Next: bounded scenario accounting over the same 2,856 candidates with unfilled/touch-upper-bound/penetration assumptions kept separate. No PnL or profitability. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 remain not formally closed.

### 2026-12-01 E1/E2 limit-entry fill-scenario accounting completed

Corrected E1/E2 scenario accounting succeeded in [Actions run 46568913378](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568913378), 10/10 tests; execution primitive regressions passed 18/18 in [run 46568906715](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568906715). Reused frozen 2,856-candidate entry artifact. E1 clean touch upper-bound 1,070 / strict penetration 1,003; E2 clean touch upper-bound 701 / strict penetration 549. E1 open-through 484 and same-bar ambiguous 329; E2 open-through 19 and same-bar ambiguous 899. A 12-row E1 floating-point representation issue was caught and corrected with numerical-noise tolerance plus regression tests.

Checkpoint: docs/research_checkpoints/2026-12-01_phase3_limit_entry_fill_scenarios_v1.md; register section 12.84. This is entry-only sensitivity accounting, not verified fills. No E1/E2 stop/target path yet. Next decision: whether to proceed with separate conditional exit-path scenarios or stop expanding because unresolved entry ambiguity is too large. Gate 0 remains CONDITIONAL HOLD.
### 2026-12-01 E1/E2 conditional exit-path scenarios completed

GitHub Actions [run 46569572159](https://github.com/islamomanpk-boop/okxtester/actions/runs/46569572159) succeeded; 10/10 synthetic tests passed. Reused frozen 2,856-candidate G0-05 cohort and E1/E2 opportunity artifact. Output artifact 15448839765 has 102,816 geometry/path rows across touch-upper-bound, strict-penetration and unfilled-lower-bound scenarios. Paths start strictly after the touch candle; touch candle excluded.

E1 clean proxy entries: 1,070 touch upper / 1,003 strict penetration; E2: 701 / 549. Valid geometry rows: E1 5,295 / 4,970; E2 1,724 / 1,298. E2 family-invalidation stop had zero valid geometry because the stop reference was not beyond the boundary entry (1,402 invalid rows under touch-upper-bound). See docs/research_checkpoints/2026-12-01_phase3_e1_e2_conditional_exit_path_scenarios_v1.md and register section 12.85.

These are conditional OHLC scenarios, not verified fills, trade returns or profitability. Next: combine E0/E3 and E1/E2 into one method/fill-scenario comparison while preserving different denominators. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 not formally closed.
### 2026-12-01 Combined Phase 3 entry/path comparison recorded

Existing E0/E3 and E1/E2 path artifacts are now compared in `docs/research_checkpoints/2026-12-01_phase3_entry_method_fill_scenario_comparison_v1.md` (research register section 12.86). Different path start rules and fill assumptions are explicitly retained; the percentages are not method rankings. E2 family-invalidation stop is structurally invalid at a boundary entry and is not forced into a positive stop distance.

Entry/path variant expansion is paused. Next bounded task: cluster-aware family × asset × side aggregation of the already-produced path states, checking concentration by coin and repeated-event cluster. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 not formally closed.
### 2026-12-01 Family × asset × side cluster review completed

GitHub Actions [run 46570236987](https://github.com/islamomanpk-boop/okxtester/actions/runs/46570236987) succeeded; 8/8 tests passed. Frozen E0/E3 and E1/E2 path artifacts were combined under the fixed OUTER_OF_BOTH stop for dependence review, producing 208 family × asset × side × method/scenario cells. Mixed-within-cluster groups remain material (E0 739/2,174; E3 3m 603/1,999; E3 5m 581/1,967; E1 touch 201/1,207; E1 penetration 183/1,161; E2 touch 50/664; E2 penetration 30/535). Full checkpoint: docs/research_checkpoints/2026-12-01_phase3_family_asset_side_cluster_path_review_v1.md; research register section 12.87.

Entry/path variant expansion is now frozen. Next prepare a Phase 3 evidence-and-readiness matrix: completed work, descriptive-only evidence, material Gate 0 blockers and minimum acceptance requirements. Gate 0 remains CONDITIONAL HOLD; Gate 2/3 remain not formally closed.
### 2026-12-01 Phase 3 evidence/readiness matrix recorded

Checkpoint: docs/research_checkpoints/2026-12-01_phase3_evidence_readiness_matrix_v1.md; research register section 12.88. Descriptive Phase 3 candidate, entry, stop/target geometry, OHLC path, conditional fill-scenario and cluster research is substantially complete. Verified exchange fills / execution-grade replay remain open.

Formal status unchanged: G0-04/G0-05 accepted/closed; G0-03/G0-07/G0-08/G0-09 open; Gate 0 CONDITIONAL HOLD; Gate 1 complete; Gates 2+ not formally closed. Next bounded focus is G0-07 historical L2/replay semantics and G0-09 stop/funding trigger provenance. G0-03 is only a narrow exact settlement mark/time follow-up; G0-08 is materiality-only, with no repeat fee checks.

## 11. Phase 3 research-only acceptance decision — 2026-12-01

The user explicitly approved a **research-only Phase 3 route**, accepting G0-07 and G0-09 as documented limitations rather than continuing open-ended historical provenance searches. The full decision is recorded in `docs/research_checkpoints/2026-12-01_phase3_research_only_acceptance_decision_v1.md`.

- **G0-07:** accepted as a research limitation; historical L2 continuity, empty-side semantics, queue/latency/market-impact and execution-grade replay are not established. No verified-fill or execution-grade claim.
- **G0-09:** accepted as a research limitation; historical account stop-trigger type and exact funding/mark assessment provenance are not established. No inference about an individual historical order's settings.
- **G0-03:** exact funding assessment mark/time remains unresolved; retain existing coverage/integration results and label candle-close values as proxies.
- **G0-08:** historical effective-dated fees/instrument metadata remain incomplete; retain the already verified current demo snapshot and frozen research assumptions. Do not repeat fee probes or broad metadata audits absent a concrete material defect.

**Gate status:** Gate 0 remains CONDITIONAL HOLD / not technically passed; Gate 1 remains COMPLETE. This user-approved research-only route is not a Gate 0 pass. It permits bounded, assumption-labelled OHLC scenario research using the frozen five-asset cohort and existing artifacts. It does not permit claims of historical fills, execution-grade replay, realized PnL, profitability, or live readiness. Do not begin Phases 1, 2, 4 or 5 before Phase 3 is formally closed.

**Next action:** close out the already predeclared execution-contract scenario accounting on the frozen cohort; do not add entry variants or repeat fee/funding/L2/trigger-provenance searches. Keep proxy fills, unfilled bounds, gaps, ambiguity, expiry, missing-data censoring and cluster dependence explicit.


## 12. Phase 3 research-only scenario accounting closeout — 2026-12-01

The frozen-cohort scenario accounting is consolidated in `docs/research_checkpoints/2026-12-01_phase3_research_only_scenario_accounting_closeout_v1.md`. It reuses the already verified entry, path, target-unfilled, E1/E2 conditional-path, execution-state-ledger and cluster-review artifacts; no candidate regeneration or new entry/path variant expansion was performed.

The synthesis retains separate E0/E3 market-reference and E1/E2 conditional limit-fill denominators, stop/target path states, target-unfilled counterfactuals and overlap-cluster dependence. E1/E2 touch/penetration remain unverified fill proxies. Multiple geometry rows per candidate are dependent variants. No method or asset is selected or excluded.

**Disposition:** research-only scenario accounting is sufficiently consolidated; stop expanding entry/stop/target variants absent a material defect. Next prepare the Phase 3 evidence synthesis and completion-scope decision. Gate 0 remains CONDITIONAL HOLD (G0-07/G0-09 accepted as limitations, G0-03/G0-08 still unresolved); Gate 1 COMPLETE; Gates 2+ not formally closed. No verified fills, execution-grade replay, PnL, profitability or live-readiness claims.


## 13. Phase 3 research-only completion-scope assessment — 2026-12-01

Decision-ready synthesis: `docs/research_checkpoints/2026-12-01_phase3_research_only_completion_scope_assessment_v1.md`. The descriptive and bounded OHLC scenario evidence is substantially complete. The full eight-gate trading-system roadmap is not complete: Gate 2 is not a full same-cohort 1M/3M/5M/15M fill-validated comparison; Gates 3–5 remain partial/not accepted; Gates 6–7 have not been run.

The user has accepted G0-07/G0-09 as limitations for research-only work. G0-03 exact funding assessment mark/time and G0-08 historical effective-dated fee/instrument metadata remain unresolved. For a restricted research-only closeout, the recommendation is to retain G0-03/G0-08 as explicit limitations rather than repeat audits; they remain material to executable costs, quantity, funding attribution and any PnL claim.

**No phase handoff is authorized by this assessment.** Explicit user approval is required to accept G0-03/G0-08 as limitations for the restricted scope and close Phase 3 as research-only before Phase 1 begins. Gate 0 remains CONDITIONAL HOLD; no technical gate pass or strategy-performance claim.

## 9. Phase 3 Strategy Discovery — 2026-12-01

**Status: STARTED — exploratory discovery protocol frozen; no family has been selected.**

The pre-analysis contract is `docs/research_checkpoints/2026-12-01_phase3_strategy_discovery_protocol_v1.md` (commit `d84280bb9f4247163c0603713168b757d887c248`). It defines a bounded, family-by-family review using only existing frozen evidence and the 2,856 eligible G0-05 candidate IDs across BTC, ETH, SOL, DOGE and AVAX.

Families are evaluated separately: breakout continuation, failed-breakout reversal, resistance rejection and support rejection. The discovery screen will assess candidate/cluster/asset/side coverage, concentration, existing entry scenarios and existing OHLC path states. It will not regenerate candidates, add entry variants, repeat broad fee/funding/L2 audits, optimize parameters, or claim PnL/profitability. Unverified touch/penetration remains a scenario assumption, not a fill.

**Next action:** implement a reproducible family × asset × side × overlap-cluster synthesis from the already-frozen outputs, archive machine-readable results and a plain-language disposition for each family. Gate 0 remains CONDITIONAL HOLD; Gates 2–7 are not thereby passed. No Phase 1 handoff is authorized by starting this discovery work.

## 14. Phase 3 Strategy Discovery results — 2026-12-01

**Status: bounded exploratory screen complete; one family merits a narrow follow-up. No strategy selected and no phase handoff.**

Results checkpoint: `docs/research_checkpoints/2026-12-01_phase3_strategy_discovery_results_v1.md`. Automated workflow [46575499076](https://github.com/islamomanpk-boop/okxtester/actions/runs/46575499076) succeeded; 7/7 contract tests passed; output artifact ID `15452582200`, ZIP SHA-256 `1ef46a1d48de3c35e18d90ed761f2c3156cd71a4d4118f621639e0d3048c1cad`. The workflow verified SHA-256 for all four frozen input artifacts before synthesis.

Fixed E3-3m / family target / OUTER_OF_BOTH screen:
- Breakout continuation: 871 valid candidates; 56.7% stop-first, 5.5% target-first, 37.8% no barrier; **WEAKENED / DO NOT PROMOTE** under this frozen scenario.
- Failed-breakout reversal: 625; 54.1% stop-first, 15.8% target-first, 30.1% no barrier; **UNRESOLVED**.
- Resistance rejection: 490; 40.8% stop-first, 24.1% target-first, 35.1% no barrier; **FOLLOW-UP CANDIDATE** only. Target-first paths appeared across all five assets, with 34 target-first cluster groups among 219 target-model-specific cluster groups; 88 were mixed.
- Support rejection: 437; 45.5% stop-first, 17.2% target-first, 37.3% no barrier; **UNRESOLVED**.

The next step is a separately predeclared, bounded time-segment and overlap-cluster robustness review of resistance rejection only, keeping candidate IDs, E3 definition, midpoint target and OUTER_OF_BOTH scenario fixed. Define the segmentation and stopping rules before inspecting subgroup results; do not inspect a reserved final OOS set.

All results are descriptive OHLC scenarios, not verified fills, PnL or profitability. Gate 0 remains CONDITIONAL HOLD (G0-03/G0-08 unresolved; G0-07/G0-09 accepted only as limitations); Gate 1 complete; Gates 2+ not thereby closed. Phase 3 remains open pending the user's formal scope decision; no Phase 1 handoff.

## 15. Resistance rejection robustness results — 2026-12-01

**Status: predeclared robustness description complete; descriptive consistency observed in four eligible UTC quarters.**

Checkpoint: `docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_robustness_results_v1.md`. Workflow [46578428895](https://github.com/islamomanpk-boop/okxtester/actions/runs/46578428895) succeeded; 5/5 tests passed; artifact `15453671647`, digest `sha256:e1f04c458d8785298600449e39c96354ca84a3d186f8e94c0bff64864c70e025`. Frozen ledger and E0/E3 path archives were SHA-256 verified.

The unchanged eligible resistance-rejection cohort has 563 candidates / 243 overlap clusters / five assets. Fixed E3-3m / RANGE_MIDPOINT / OUTER_OF_BOTH scenario: 490 valid geometry paths, 200 STOP_FIRST (40.8%), 118 TARGET_FIRST (24.1%), 172 NO_BARRIER (35.1%). Four eligible UTC quarters (2026-Q1 through 2026-Q4 partial) met the protocol's descriptive direction rule; 2025-Q4 was coverage-only. Across 219 valid-path cluster groups: 55 STOP_FIRST, 34 TARGET_FIRST, 42 NO_BARRIER, 88 MIXED (40.2%). Stop-first remained more common than target-first in every eligible quarter; mixed-cluster dependence remains material.

**Disposition:** resistance rejection remains a FOLLOW-UP RESEARCH CANDIDATE ONLY, not a selected strategy. Stop adding robustness variants. Next is a formal Phase 3 scope decision: whether to accept G0-03/G0-08 as limitations for a restricted research-only closeout or keep Phase 3 open. G0-07/G0-09 remain user-accepted limitations. Gate 0 CONDITIONAL HOLD; no technical pass, PnL/profitability claim or Phase 1 handoff.


## 11. Phase 3 restricted research-only closeout — 2026-12-01

**Disposition: RESEARCH-ONLY SCOPE CLOSED; FULL TRADING-SYSTEM PHASE 3 DEFERRED.** Decision record: `docs/research_checkpoints/2026-12-01_phase3_research_only_closeout_decision_v1.md`.

The user delegated the explicit scope decision. G0-03 and G0-08 are accepted as documented limitations for the restricted descriptive/OHLC research scope, alongside previously accepted G0-07/G0-09 limitations. This is not a technical gate pass.

- Gate 0 remains **CONDITIONAL HOLD — NOT PASSED**.
- Gate 1 remains COMPLETE.
- Gates 2–5 remain incomplete/partial; Gates 6–7 have not run.
- Frozen five-asset / 2,856-candidate evidence and all prior artifacts are preserved.
- Resistance rejection remains FOLLOW-UP RESEARCH CANDIDATE ONLY; no strategy is selected.
- No verified fills, execution-grade replay, realized PnL, expectancy, profitability, or live readiness are established.
- Do not repeat broad fee, funding-coverage, L2, trigger-provenance, or entry/stop/target variant searches absent a concrete material defect or genuinely new source evidence.

The full Phase 3 trading-system scope is deferred, not erased. Phase 1 is next in the agreed roadmap, but this closeout does not itself start Phase 1. A separate Phase 1 kickoff must reconcile reusable shared evidence and freeze its protocol.


## 16. Resistance-rejection executable strategy test — 2026-12-01

**Status: FIRST BOUNDED COST-MODELLED BACKTEST COMPLETE; NO VARIANT PROMOTED.** This was explicitly authorized by the user after the restricted descriptive closeout. It is a narrow follow-up, not a reversal of Gate 0 or a declaration that full Phase 3 is complete.

- Protocol: docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_executable_strategy_test_protocol_v1.md.
- Results: docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_strategy_test_results_v1.md.
- Workflow [46581447699](https://github.com/islamomanpk-boop/okxtester/actions/runs/46581447699) SUCCESS; 8/8 simulator tests passed; artifact 15454773066; ZIP SHA-256 e71bc7e0107e92bc6f9ed35c4b76ad9ee25f212b55d00b1b65abe6d381701ac4.
- Exact frozen cohort: 563 eligible resistance-rejection candidates / 243 overlap clusters / five assets. 491 confirmed E3 3m entries; 72 no-confirmation. Common 1m intersection: 569,125 rows, 2025-10-20 08:50 UTC to 2026-11-19 14:14 UTC.
- Seven fixed variants were run. Variant A applied the same 0.75% stop and 1.50% target to all five coins. Structural signal-high, upper-boundary and outer-of-both stops were each tested with 1R and 1.5R targets.
- Combined independent-ledger results were negative for every variant. Common fixed-percentage baseline: 421 trades, -$136.25 across five independent $1,000 ledgers (-2.73%), expectancy -0.0648R, profit factor 0.85. Structural variants ranged from -5.00% to -8.65% combined. No variant was positive across all five assets.
- Costs: 0.05% taker fee per side and 2 bps slippage per side. Funding intentionally excluded; reported returns are before funding. Independent per-asset ledgers, not a shared-capital portfolio. Entries are OHLC reference fills, not verified exchange fills. Drawdown is closed-trade equity only. This is not OOS validation.

**Disposition:** do not promote or further optimize this resistance-rejection specification. Record it as a negative/weak first strategy test. This narrow test supersedes the earlier research-only exclusion of PnL testing only for this protocol; it does not pass Gate 0, Gates 2–7, establish profitability, authorize live trading, or start Phase 1. Gate 0 remains CONDITIONAL HOLD. The next Phase 3 candidate family must have its own fixed entry/exit protocol before outcome inspection.


## 17. Phase 1 handoff — 2026-12-01

The formal Phase 3 restricted research-only closeout authorizes the roadmap handoff to Phase 1 while explicitly deferring the full Phase 3 execution-validated trading-system programme. The Phase 1 source preflight is already passed; no candle audit repetition is needed.

The frozen Phase 1 protocol is `docs/research_checkpoints/2026-12-01_phase1_uptrend_causal_price_structure_protocol_v1.md`. It uses causal confirmed 4H higher-high/higher-low structure as the primary bullish label, with independently measured 1D context. It predeclares episode timing, forward horizons, +1/+2/+5/+7/+10% and adverse first-passage descriptions, tests and stopping rules. It authorizes descriptive research only; no entries, strategy optimization, PnL, or profitability claims.

**Next implementation task:** build and test the causal Phase 1 swing-pivot/regime-label ledger against the frozen five-asset inputs, then run the predeclared descriptive summaries only after synthetic and no-look-ahead tests pass.


## 18. Phase 1 causal structure V1 first descriptive pass — 2026-12-01

Results checkpoint: `docs/research_checkpoints/2026-12-01_phase1_uptrend_causal_structure_results_v1.md`. GitHub Actions [run 46588313620](https://github.com/islamomanpk-boop/okxtester/actions/runs/46588313620) succeeded; 9/9 synthetic tests passed. The run revalidated the frozen five-asset source hashes and produced 408 causal 4H bullish-structure episodes (BTC 83, ETH 91, SOL 78, DOGE 81, AVAX 75), 2,040 forward-path rows, 342 calendar-coverage rows and per-asset daily-context/overlap summaries and 75 daily-context-stratified forward-summary rows.

This is the first descriptive pass under the frozen two-left/two-right 4H pivot definition, not a Phase 1 closeout or strategy test. Median episode duration was 20–24 hours. Most episodes began while daily structure was not bullish. Seven-day +5%/+7%/+10% first-passage rates and adverse excursions are reported separately by asset; median seven-day close returns were negative across all five assets. Cross-asset overlap is material (566 overlapping episode pairs; peak concurrent episodes five).

**Next:** independently review event timing, aggregation and summary formulas; then decide whether this structural label is adequate for Phase 1 descriptive research. Do not optimize pivots or infer executable performance.


## 19. Phase 1 independent detector reconstruction — 2026-12-01

**Status: PASS — 408/408 episodes independently reproduced; zero field mismatches.** Checkpoint: `docs/research_checkpoints/2026-12-01_phase1_independent_detector_reconstruction_v1.md`. Workflow [46590608893](https://github.com/islamomanpk-boop/okxtester/actions/runs/46590608893) succeeded. A separate standard-library implementation rebuilt complete epoch-aligned 4H/1D candles from all five frozen 1M source files and independently recreated the pivot labels and episode ledger. Source hashes and row counts matched the frozen preflight. All 24 event-ledger fields matched: 408 archived and 408 independent episodes; no missing or extra episodes; zero mismatches. Machine report: `reports/phase1_uptrend_research_v1/independent_detector_audit_v1/reconstruction_report_v1.json`.

This closes the independent detector-reconstruction check for the frozen Phase 1 V1 definition. The latest original descriptive workflow is [46588700003](https://github.com/islamomanpk-boop/okxtester/actions/runs/46588700003), 10/10 synthetic tests passed. Phase 1 itself remains open; no strategy or execution validation is implied. Next: continue with the next predeclared descriptive anatomy question, keeping the pivot rule frozen and avoiding repeat source, fee or funding audits absent new evidence.


## 20. Phase 1 closeout and Phase 2 kickoff — 2026-12-01

**Phase 1: CLOSED at restricted descriptive price-structure scope only.** Closeout: `docs/research_checkpoints/2026-12-01_phase1_uptrend_research_only_closeout_v1.md`. The original descriptive run passed 10/10 synthetic tests; separate roll-up checks reproduced summaries; independent detector workflow [46590608893](https://github.com/islamomanpk-boop/okxtester/actions/runs/46590608893) reproduced 408/408 episodes across five assets and all 24 compared fields with zero mismatches. No strategy, execution, profitability or live-readiness conclusion is implied.

**Phase 2 Downtrend: ACTIVE — protocol frozen.** Protocol: `docs/research_checkpoints/2026-12-01_phase2_downtrend_causal_price_structure_protocol_v1.md`. It defines bearish 4H structure as causally confirmed lower-high AND lower-low pivots, keeps 1D context separate, and predeclares directional forward-path metrics where positive means favourable downward movement. It reuses frozen five-asset source files and does not repeat the source/aggregation audit. Next: implement Phase 2 detector, forward-path calculations and synthetic tests; only run the five-asset analysis after tests pass.


## 21. Phase 2 Downtrend first descriptive pass — 2026-12-01

**Status: FIRST FIVE-ASSET DESCRIPTIVE RUN SUCCESSFUL; INDEPENDENT DETECTOR CHECK OPEN.** Results: `docs/research_checkpoints/2026-12-01_phase2_downtrend_causal_structure_results_v1.md`. Workflow [46591595857](https://github.com/islamomanpk-boop/okxtester/actions/runs/46591595857) SUCCESS; 11/11 synthetic tests passed; study and archival completed. Frozen source hashes matched. The causal lower-high/lower-low detector produced 443 episodes (BTC 83, ETH 88, SOL 88, DOGE 91, AVAX 93), 2,215 forward paths and 428 complete / 15 incomplete seven-day horizons. Seven-day median directional close returns: BTC -0.26%, ETH +0.13%, SOL +1.63%, DOGE +1.34%, AVAX 0.00%; positive means favourable downward. Median MFE down 3.59%–6.61%; median MAE up 3.42%–6.83%. Dependence remains material: 641 cross-asset overlapping pairs, peak concurrency five, and all 57 active ISO weeks had multi-asset starts.

**Next:** independently reconstruct the 443-episode ledger from frozen raw 1M inputs and independently reproduce forward summary/first-passage roll-ups. Do not tune pivot widths or interpret MFE as capturable. No strategy, execution, PnL, profitability or live-readiness claim.


## 22. Phase 2 closeout and Phase 4 kickoff — 2026-12-01

**Phase 2: CLOSED at restricted descriptive price-structure scope only.** Closeout: `docs/research_checkpoints/2026-12-01_phase2_downtrend_research_only_closeout_v1.md`. Final workflow [46592172892](https://github.com/islamomanpk-boop/okxtester/actions/runs/46592172892) SUCCESS; 12/12 tests passed. Independent detector workflow [46592421821](https://github.com/islamomanpk-boop/okxtester/actions/runs/46592421821) matched all 443 episodes and 24 event fields with zero mismatches. Independent summary audit matched 324 base/pool and 972 daily-context fields exactly. No trading-system validation is implied.

**Phase 4 Choppy/High Volatility: ACTIVE — protocol frozen.** Protocol: `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_causal_protocol_v1.md`. Primary regime requires neutral confirmed 4H structure, 24-bar efficiency ratio <=0.25, and current 24-return realized volatility at/above the trailing prior-540-observation 75th percentile. All thresholds and windows are frozen before outcome inspection. Daily structure is context only. Next: implement the detector and comprehensive synthetic/no-look-ahead tests, then run the frozen five-asset descriptive study.


## 23. Phase 4 closeout and Phase 5 handoff — 2026-12-01

**Phase 4: CLOSED at restricted descriptive regime-research scope only.** Results: `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_causal_structure_results_v1.md`; closeout: `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_research_only_closeout_v1.md`. Main workflow [46594382478](https://github.com/islamomanpk-boop/okxtester/actions/runs/46594382478) SUCCESS; 9/9 synthetic tests passed; 167 episodes across BTC 31, ETH 28, SOL 30, DOGE 38 and AVAX 40. Independent workflow [46594662982](https://github.com/islamomanpk-boop/okxtester/actions/runs/46594662982) reconstructed all 167/167 episode starts and metrics, all 167 seven-day paths and 324 per-asset/pooled summary fields with zero mismatches. Outputs are archived under `reports/phase4_choppy_high_vol_research_v1/causal_structure_v1/`.

The study remains descriptive: no entries, fills, execution, PnL, profitability or live readiness. Cross-asset overlap and bidirectional excursions are material; pooled results are secondary and dependence-labelled.

**Phase 5 Transition/Expansion: CLOSED at restricted descriptive scope only.** Results: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_causal_structure_results_v1.md`; closeout: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_research_only_closeout_v1.md`. Main workflow [46595731203](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595731203) passed 9/9 tests. Independent workflow [46595866629](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595866629) reconstructed 115/115 episodes and seven-day paths and 324 summary fields with zero mismatches. The five-phase descriptive regime sequence is complete. Any cross-phase synthesis is a separately scoped next task. Phase 3 Gate 0 remains CONDITIONAL HOLD / NOT PASSED.


## 24. Phase 5 closeout — five-phase descriptive sequence complete — 2026-12-01

**Phase 5: CLOSED at restricted descriptive regime-research scope only.** Results: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_causal_structure_results_v1.md`; closeout: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_research_only_closeout_v1.md`. Main workflow [46595731203](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595731203) SUCCESS; 9/9 synthetic tests passed; 115 episodes (41 upward, 74 downward). Independent workflow [46595866629](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595866629) matched all 115 episode starts/metrics, all 115 seven-day paths and 324 per-asset/pooled summary fields with zero mismatches.

The five-phase restricted descriptive regime-research sequence is complete. No strategy, fills, execution, PnL, profitability or live readiness is established. Phase 3's full execution-validated programme remains deferred; Gate 0 remains CONDITIONAL HOLD / NOT PASSED.

**Next optional task:** a bounded cross-phase descriptive synthesis using the frozen Phase 1, Phase 2, Phase 3 restricted-scope, Phase 4 and Phase 5 results. Do not combine overlapping episodes as independent observations or tune thresholds after outcomes.


## 27. Phase 5 closeout and five-phase descriptive programme completion — 2026-12-01

**Phase 5: CLOSED at restricted descriptive regime-research scope only.** Closeout: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_research_only_closeout_v1.md`; results: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_causal_structure_results_v1.md`.

- Main workflow [46595731203](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595731203) SUCCESS; 9/9 synthetic tests passed; 115 episodes (BTC 22, ETH 31, SOL 26, DOGE 18, AVAX 18), 575 forward-path rows and frozen five-asset source hashes matched.
- Independent workflow [46595866629](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595866629) SUCCESS; independently reconstructed 115/115 episode starts and metrics, 115/115 168h paths and 324 summary/first-passage fields with zero mismatches. Report: `reports/phase5_transition_expansion_research_v1/causal_structure_v1/independent_raw_candle_audit_v1.json`.
- Direction counts: 41 upward and 74 downward episodes. Cross-asset dependence: 131 overlapping pairs; peak concurrency five. Seven-day horizons: 104 complete and 11 incomplete.
- All five restricted descriptive regime phases are now closed. The next bounded project task is cross-phase synthesis and research handoff, not a sixth regime phase or automatic strategy selection.
- Phase 3 Gate 0 remains CONDITIONAL HOLD / NOT PASSED; its full execution-validated trading-system programme remains deferred. No strategy, execution, PnL, profitability or live-readiness claim is made.


## 25. Five-phase cross-phase synthesis — 2026-12-01

Synthesis: `docs/research_checkpoints/2026-12-01_five_phase_cross_phase_descriptive_synthesis_v1.md`. The synthesis uses only the frozen Phase 1, 2, 3 restricted-scope, 4 and 5 reports; no new data, thresholds, candidates or backtests were introduced.

Core conclusion: the five descriptive regimes produce asset-specific and overlapping forward paths; no universal daily filter or strategy is established. The five-phase descriptive sequence is complete. Phase 3's full execution-validated programme remains deferred; Gate 0 remains CONDITIONAL HOLD / NOT PASSED and Gates 2–7 retain their incomplete statuses.

**No active phase remains.** Further strategy/execution work requires a separately scoped decision. Do not infer that descriptive completion authorizes trading, profitability claims or live deployment.


## 28. Five-phase descriptive synthesis — 2026-12-01

Cross-phase synthesis completed: `docs/research_checkpoints/2026-12-01_five_phase_descriptive_synthesis_v1.md`. It compares the frozen Phase 1–5 definitions, populations, independent checks, dependence limitations and trading-system boundaries. Event counts are not pooled because each phase uses a different unit. No strategy is selected. The next decision is whether to separately scope any reopening of the deferred Phase 3 execution-validated programme; no automatic reopening is authorized.


## 29. Phase 3 bounded execution-validation reopening — 2026-12-01

The owner explicitly authorized a separately scoped reopening. This does not overwrite the original Phase 3 descriptive closeout and does not pass Gate 0 or any later gate. Work is isolated on branch `phase3-execution-validation-v1` and tracked in draft PR [#5](https://github.com/islamomanpk-boop/okxtester/pull/5).

- Scope and exclusions: `docs/research_checkpoints/2026-12-01_phase3_bounded_execution_validation_reopening_v1.md`.
- Existing implementation audit: `docs/research_checkpoints/2026-12-01_phase3_execution_validation_stage_a_repository_audit_v1.md`.
- Frozen scenario reconciliation workflow [46597779206](https://github.com/islamomanpk-boop/okxtester/actions/runs/46597779206): SUCCESS, 8/8 tests, 149,514 output rows, 2,856 candidate identities in each source layer.
- Independent deterministic audit [46598128678](https://github.com/islamomanpk-boop/okxtester/actions/runs/46598128678): SUCCESS, 6/6 tests, exact source/output key coverage, no missing/extra/duplicate rows.
- Stage C coverage report: `docs/research_checkpoints/2026-12-01_phase3_execution_scenario_coverage_stage_c_v1.md`.
- Evidence/assumption register: `docs/research_checkpoints/2026-12-01_phase3_execution_evidence_assumption_register_v1.md`.

The E1 touch/penetration results remain proxy-entry scenarios, not passive fill probabilities. E0/E3 stop/target contacts remain OHLC path events, not verified exits. E2 conditional path output has a material invalid-geometry share. Queue position, partial fills, trigger source, intrabar order and market impact remain unresolved. No PnL, profitability or strategy ranking is produced.

**Current disposition:** bounded frozen-artifact reconciliation and evidence classification completed; execution-grade validity not established. Gate 0 remains CONDITIONAL HOLD; Gate 1 COMPLETE; Gates 2–7 are not promoted by this work. Do not repeat fees/funding/L2 audits or rerun market-data scans without a material documented defect.


## 30. PR #5 merged — bounded Phase 3 execution-scenario workstream closed — 2026-12-01

The bounded Phase 3 execution-scenario workstream described in Section 29 has been merged into the canonical `price-action-v1` branch. PR [#5](https://github.com/islamomanpk-boop/okxtester/pull/5) is CLOSED and MERGED; merge commit: `735c49bfb545e36361f67ab2ce74218d91be4174`. Section 29 records the original in-progress snapshot; this section is the later merge-status correction.

- Reconciliation workflow [46597779206](https://github.com/islamomanpk-boop/okxtester/actions/runs/46597779206): SUCCESS, 8/8 tests; 149,514 frozen-artifact rows reconciled.
- Independent deterministic audit [46598128678](https://github.com/islamomanpk-boop/okxtester/actions/runs/46598128678): SUCCESS, 6/6 tests; exact source/output key coverage and identity/state preservation.
- Stage C corrected E2 stop-event totals are 1,290 touch-upper-bound and 942 penetration-proxy; four expired-no-barrier rows per scenario remain expiry/no-barrier, not stop events.
- No source candle rescan, candidate regeneration, fee/funding probe or bulk L2 download was performed for this workstream.

**Workstream disposition:** the authorized bounded frozen-artifact reconciliation, independent implementation audit and scenario-coverage decision are complete. Stop expanding OHLC-only execution scenarios. The work does not establish verified exchange fills, execution-grade replay, actual stop-trigger provenance, realized PnL, profitability or live readiness.

**Project boundary:** the five-phase descriptive regime-research sequence and cross-phase synthesis are complete. The full Phase 3 execution-validated trading-system roadmap is NOT complete: Gate 0 remains CONDITIONAL HOLD / NOT PASSED; Gate 1 COMPLETE; Gate 2 NOT FORMALLY COMPLETE; Gates 3–4 PARTIAL; Gate 5 NOT COMPLETE; Gates 6–7 NOT RUN. The unresolved technical limitations remain documented and must not be silently promoted to passed. No new research phase is active. Any future attempt to complete the full trading-system roadmap must begin with a separately scoped, evidence-feasible plan; do not repeat completed audits or infer missing historical execution facts.


## 31. Remaining-gate feasibility decision — 2026-12-01

Final feasibility decision: `docs/research_checkpoints/2026-12-01_remaining_gate_feasibility_decision_v1.md` (commit `1b2cfa5f4bab67bbf14af6e36b643dab0c939430`). This decision separates the completed descriptive research deliverable from the deferred execution-validated trading-system extension.

- **Descriptive research project: COMPLETE.** All five agreed regime phases and cross-phase synthesis are closed at restricted descriptive scope. Phase 3 bounded OHLC scenario reconciliation is merged and closed at its documented evidence level.
- **Full execution-validated trading system: NOT COMPLETE / DEFERRED.** Gate 0 remains CONDITIONAL HOLD / NOT PASSED; Gate 1 COMPLETE; Gate 2 NOT FORMALLY COMPLETE; Gates 3–4 PARTIAL; Gate 5 NOT COMPLETE; Gates 6–7 NOT RUN.
- The feasibility review identifies the specific missing evidence classes for G0-03/G0-07/G0-08/G0-09 and the prerequisites for Gates 2–7. It confirms that existing OHLC/proxy scenarios cannot establish historical exchange fills, actual stop behavior, historical account fees/funding, or profitability.
- No further broad fee/funding/L2/candle audits, candidate regeneration, parameter grids or strategy PnL backtests are justified from the current evidence. Reopen only on genuinely new qualifying evidence or a separately approved prospective validation programme.

**Project decision:** close the current evidence-feasible descriptive research programme as the completed deliverable. Keep the execution-validated trading-system extension deferred; do not silently promote any gate.

## 32. Real five-asset incremental detector warm-start parity — 2026-12-01

The real historical warm-start replay is accepted. Private VPS workflow [46724697742](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46724697742) completed successfully; its derived artifact was downloaded and independently inspected.

- Acceptance record: `docs/research_checkpoints/2026-12-01_real_five_asset_detector_warmstart_replay_acceptance_v1.md`.
- All five assets present; 12,229 complete 4H observations and 2,034 complete daily bars.
- Independent segmented frozen-batch parity: **zero mismatches for BTC, ETH, SOL, DOGE and AVAX**.
- SOL's known confirmed-source gap generated one explicit reset; no synthetic bars or cross-gap rolling/pivot history. SOL post-gap comparison is against confirmed-only segmented frozen definitions.
- Five checkpoint snapshots were produced with per-asset SHA-256 integrity values. Raw market data was not uploaded and source data was not modified.
- No live runtime, orders, fills, PnL, or paper observation was created or authorized.

**Disposition:** incremental detector warm-start parity is accepted for the pinned historical dataset. This is a detector/data-pipeline milestone only; it does not establish strategy profitability, execution-grade fills, paper readiness, or live readiness. It does not promote Phase 3 gates. The next engineering scope is adapter integration with the unified five-phase observation schema and a prerequisite audit. Keep the five phases together for any eventual observation window; runtime and paper observation remain separately gated and unauthorized.


## 33. Phase 3 shared-stream adapter integration — 2026-12-02

Offline Phase 3 candidate-engine integration with the unified canonical stream is accepted at synthetic parity scope. Full evidence and limits: `docs/research_checkpoints/2026-12-02_phase3_shared_stream_adapter_contract_v1.md`.

- CI [46796647494](https://github.com/islamomanpk-boop/okxtester/actions/runs/46796647494): SUCCESS, 34 tests.
- Five-asset portfolio adapter enforces BTC/ETH/SOL/DOGE/AVAX scope and common source-manifest identity; checkpoint/restore and tamper rejection pass.
- Completed 15m/4h candle and source-manifest translation pass parity and the unchanged Phase 3 4h validator. Partial 1d bucket state and gap reset semantics remain preserved.
- Exact candidate-event parity passes for support rejection, resistance rejection, breakout continuation, and failed-breakout reversal across all five assets.
- Breakout/failed-breakout candidate state survives a mid-15m/mid-4h checkpoint and restore; subsequent event output remains identical.
- A missing `component_minute_count=15` field was exposed by observer-level tests and corrected without relaxing validation.

**Disposition:** accept the offline shared-stream adapter integration and synthetic event/restart parity only. No real WebSocket collector/runtime, paper observation, order intent, fill, or PnL was created or authorized. Next: separately audit the unified five-phase observation envelope, atomic multi-route checkpoint/recovery, ledger-bound replay, and combined VPS resource/stop/alert behavior. Existing Phase 3 Gate 0 and downstream execution-gate statuses are unchanged.


## 34. Unified five-phase observation envelope v1 — 2026-12-02

The versioned offline envelope and adapter tests are accepted. Full scope and limitations: `docs/research_checkpoints/2026-12-02_unified_five_phase_observation_envelope_v1.md`.

- CI [46797775532](https://github.com/islamomanpk-boop/okxtester/actions/runs/46797775532): SUCCESS, 41 tests.
- Phase 1/2/4/5 are wrapped together as a causal completed-4H state snapshot with original labels, metrics, daily as-of context and source provenance.
- Phase 3 candidate source-observed/available/disposition events retain distinct lifecycle semantics and original candidate payload.
- Deterministic event identity/order, five-asset validation, exact Phase 3 observation-minute manifest requirement, duplicate rejection and no-mutation behavior are tested.
- Order/fill/PnL flags remain false; no detection or execution is performed by the envelope.

**Disposition:** G4 is PARTIAL, not closed. Schema and offline wrappers are accepted; end-to-end supervisor routing, persistence, cross-route deduplication, reporting and health metrics remain. G5 remains PARTIAL for atomic all-route checkpoint/recovery, ledger-bound replay and combined VPS resource/stop/alert tests. No collector/runtime or paper observation is authorized.


## 35. Unified five-phase atomic checkpoint v1 — 2026-12-02

Offline checkpoint bundle and atomic file-commit tests are accepted. Evidence: `docs/research_checkpoints/2026-12-02_unified_five_phase_atomic_checkpoint_v1.md`.

- CI [46798523188](https://github.com/islamomanpk-boop/okxtester/actions/runs/46798523188): SUCCESS, 51 tests.
- Bundle includes the five-asset Phase 3 portfolio, all five Phase 1/2/4/5 contexts, shared source-manifest identity, global ledger cursor, generation and parent checkpoint hash.
- Per-asset Phase 3 checkpoint now retains last ledger sequence/event ID/event hash; invalid sequence is rejected before aggregator state advances.
- Same-directory temp write, file fsync, atomic replace and directory fsync implemented.
- Crash-before-replace preserves the old checkpoint; crash-after-replace recovers the new checkpoint. Parent/generation, cursor monotonicity, source state, future timestamps and tampering are tested.

**Disposition:** G5 remains PARTIAL. This is a single-writer offline atomic file protocol; the global cursor is not independently verified against a full ledger replay. Concurrent writers, unified supervisor dispatch, exactly-once cross-route replay, VPS power-loss/resource/stop/alert tests remain open. No runtime or paper observation is authorized.


## 36. Unified five-phase offline supervisor — 2026-12-02

The five-phase offline dispatcher and synthetic restart parity are accepted. Evidence: `docs/research_checkpoints/2026-12-02_unified_five_phase_observation_supervisor_v1.md`.

- CI [46798908594](https://github.com/islamomanpk-boop/okxtester/actions/runs/46798908594): SUCCESS, 54 tests.
- Each confirmed 1M record passes once through the asset's canonical Phase 3 shared-stream aggregator.
- Completed 4H/1D bars feed the incremental Phase 1/2/4/5 context; Phase 3 retains its 15m/4H candidate lifecycle.
- The common envelope returns deterministically ordered Phase 3 lifecycle events and Phase 1/2/4/5 state snapshots.
- Five-asset synthetic run: 1,200 confirmed minutes, interrupted at 62 minutes with partial buckets, restored, continued through 4H close; all five final snapshots and route checkpoints matched uninterrupted execution.
- Downstream failure rollback restores both the affected Phase 3 adapter and phase context to their pre-record states.

**Disposition:** offline supervisor integration accepted only. Full hash-chain ledger replay, persisted envelope-event reconciliation, exactly-once cross-route delivery, real collector/reconnect, and VPS resource/power-loss/stop/alert tests remain open. No live collector/runtime or paper observation is authorized.
