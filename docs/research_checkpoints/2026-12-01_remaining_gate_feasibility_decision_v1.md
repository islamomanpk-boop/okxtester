# Remaining Gate Feasibility Decision — 2026-12-01

**Canonical branch:** `price-action-v1`  
**Scope:** Final feasibility assessment of the deferred full Phase 3 execution/backtest roadmap after the five-phase descriptive programme and bounded OHLC execution-scenario work were completed.  
**Decision type:** Evidence feasibility and project-control decision; not a technical gate pass.

## 1. Executive decision

The five restricted descriptive regime phases (Phase 3 Sideways/Range, Phase 1 Uptrend, Phase 2 Downtrend, Phase 4 Choppy/High Volatility, Phase 5 Transition/Expansion) and the five-phase descriptive synthesis are complete.

The bounded Phase 3 OHLC scenario reconciliation and deterministic audit are also complete and merged into `price-action-v1` (PR #5, merge commit `735c49bfb545e36361f67ab2ce74218d91be4174`).

**The full execution-validated trading-system roadmap is not complete and cannot honestly be declared complete from the currently archived evidence.** Gate 0 remains CONDITIONAL HOLD / NOT PASSED. Gate 1 is complete. Gate 2 is not formally complete; Gates 3–4 are partial; Gate 5 is not complete; Gates 6–7 have not run.

The shortest defensible route is not another broad audit or an OHLC-only simulator. It is to freeze the completed descriptive programme as the delivered research product, retain the full trading-system roadmap as deferred, and reopen only if the specific new evidence listed below becomes available.

## 2. Gate-by-gate feasibility

| Gate / item | Current status | What blocks a technical pass | Feasibility decision |
|---|---|---|---|
| G0-03 funding assessment mark/time | Partial / unresolved | Public 1m interval coverage and funding integration do not identify the exact mark and instant used for each historical funding assessment. | Not recoverable from the current candle/funding files alone. Requires a trustworthy historical account bill/assessment record with unambiguous instrument, amount, mark and timestamp semantics. Do not rerun coverage. |
| G0-04 causal event reconstruction | Accepted / closed | No known remaining blocker. | Complete; reopen only for a concrete defect. |
| G0-05 canonical candidate ledger | Accepted / closed | No known remaining blocker. | Complete; preserve the frozen 2,856 eligible candidates. |
| G0-07 historical L2 / execution realism | Open technically; accepted as limitation for restricted research | Bounded archive samples do not prove complete sequence continuity, authoritative empty-side semantics, queue position, latency, market impact or historical execution-grade replay. | Existing OHLC and sampled L2 cannot establish these facts. Do not bulk-download more archives without a documented source guarantee and a specific test that could change the decision. |
| G0-08 historical fees/instrument rules | Open technically; accepted as limitation for restricted research | Demo/current fees and prospective instrument captures do not reconstruct historical account fee tiers or all effective-dated tick, lot, minimum-size, contract-value/multiplier and fee-group changes. | Current values cannot be backdated. Only dated official notices or immutable historical account/instrument records can close relevant intervals. No repeat fee probe. |
| G0-09 historical stop/funding provenance | Unresolved; accepted as limitation for restricted research | Individual historical stop trigger settings/source and exact funding assessment provenance are not established by public schemas or generic current settings. | Requires order-level history/configuration and assessment records tied to the historical account event. Do not infer from candle paths. |
| Gate 1 descriptive lifecycle | Complete | None for its accepted descriptive scope. | Closed. |
| Gate 2 1M/3M/5M/15M execution-resolution comparison | Not formally complete | Controlling protocol requires the same completed 15M signal cohort and execution semantics; current E0/E3/E1/E2 OHLC scenarios are not verified fills and do not satisfy execution-grade comparison. | Blocked until Gate 0 is formally accepted and the execution evidence contract is defined. A proxy-only comparison may be descriptive but must not be called Gate 2 pass. |
| Gate 3 candidate entry definitions | Partial / scenario research | Touch and penetration are not passive fills; queue, partial fill and cancellation behavior remain unknown. | Existing scenario evidence is sufficient for restricted research. Technical completion requires verified order/fill evidence or a separately approved prospective paper/live capture design (no live orders implied). |
| Gate 4 stops/targets/management | Partial / OHLC feasibility | OHLC barrier contact does not establish stop trigger source, intrabar ordering, target fill, partial exits or management execution. | Existing OHLC feasibility is complete at its stated scope. Execution-grade completion requires event-level order/trigger/fill records or a validated prospective capture system. |
| Gate 5 execution engine acceptance | Not complete | No accepted end-to-end engine consuming validated signals, instrument metadata, fees/funding, order states, fills, stop/target management and risk constraints has passed the controlling integration tests. | Potentially buildable, but acceptance depends on explicit input contracts and evidence availability. Do not claim accepted based on reusable primitives alone. |
| Gate 6 family-by-family strategy backtests | Not run | Depends on Gate 0 and accepted Gates 2–5. PnL would be misleading if fills, costs, funding, sizing or exits are proxies presented as facts. | Keep blocked. Do not run strategy PnL or rank families on current OHLC scenarios. |
| Gate 7 chronological untouched OOS validation | Not run | Requires a frozen strategy/engine after Gate 6 and an untouched chronological evaluation window. | Cannot begin before Gates 0–6 are legitimately accepted. Preserve an untouched period; do not use it for tuning. |

## 3. What is already complete and must not be repeated

- Five-asset descriptive research across BTC, ETH, SOL, DOGE and AVAX, in the agreed order of phases.
- Five-phase descriptive synthesis and its dependence/interpretation caveats.
- G0-04/G0-05 accepted causal reconstruction and canonical candidate ledger.
- Funding integration and 5,940-event candle-interval coverage checks; exact assessment mark/time remains a limitation.
- Five-asset demo fee snapshot and bounded fee/instrument research; historical effective-dated gaps remain.
- Existing bounded historical L2 and stop-gap evidence; it is not execution-grade replay.
- Phase 3 E0/E3 reference-entry and E1/E2 conditional proxy scenarios, 149,514-row reconciliation, independent deterministic audit and Stage C evidence report.
- PR #5 merge and canonical control-record updates.

No broad repeat of candle scans, fee probes, funding coverage audits, L2 bulk downloads, candidate regeneration, entry grids or stop/target grids is justified without a concrete material defect or genuinely new source.

## 4. Evidence that could change the decision

Only these categories justify reopening the deferred full trading-system programme:

1. **Historical funding:** an immutable account assessment/bill record whose documented fields unambiguously identify the relevant funding mark and event time for each instrument.
2. **Historical order/fill/stop records:** order IDs linked to fills, execution type, trigger configuration/source, trigger and fill timestamps/prices, partial fills and cancellations.
3. **Historical instrument/fee rules:** effective-dated official instrument metadata and account fee-tier history covering the actual research interval, or a justified bounded interval map with unknown periods retained.
4. **Execution replay source:** documented historical L2 sequence/update semantics and sufficient continuity/sequence evidence, or a prospective capture protocol that records the required order-book and execution events without claiming it reconstructs the past.
5. **Prospective engine validation:** if historical account evidence is unavailable, a separately approved paper-trading or controlled forward-observation programme with immutable event capture, no capital deployment by default, and explicit risk controls. This is a new prospective evidence stream, not a retroactive historical backtest.

Do not request credentials, deposits, production account access, account exports or live orders as an automatic next step. Any account-specific data route requires a separate explicit decision and secure supported workflow.

## 5. Project completion definition

There are two different completion targets; they must not be conflated.

**A. Descriptive research project — COMPLETE.** All five agreed regime phases and cross-phase synthesis are closed at restricted descriptive scope. Phase 3's bounded OHLC scenario reconciliation work is merged and closed at its stated evidence level.

**B. Execution-validated trading system — NOT COMPLETE / DEFERRED.** Gate 0 is not passed; Gate 1 is complete; Gates 2–5 remain incomplete/partial; Gates 6–7 have not run. No verified historical fills, accepted end-to-end execution engine, realized PnL, profitability, untouched OOS result or live readiness is established.

This is not a failure of the descriptive research. It is an explicit evidence boundary: the archived data supports market-behaviour research and OHLC scenario analysis, but does not contain all the historical account/execution facts required to validate a real trading system.

## 6. Recommended project-control action

1. Keep all five descriptive phases and the Phase 3 bounded scenario workstream closed at their documented scopes.
2. Keep Gate 0 conditional hold and Gates 2–7 statuses unchanged.
3. Do not start another exploratory audit or strategy PnL backtest on the existing proxy evidence.
4. Treat the current descriptive research programme as the completed deliverable.
5. Reopen the full trading-system roadmap only when one of the evidence categories in Section 4 is actually available, or when a separately approved prospective validation programme is justified.

**Final decision:** the current evidence-feasible research project is complete. The execution-validated trading-system extension remains deferred pending new evidence; no gate is silently passed.
