# Multi-Agent Research Automation — Stage A Read-Only Inventory V1

**Date:** 2026-12-01  
**Repository reviewed:** `islamomanpk-boop/okxtester`, branch `price-action-v1`  
**Supporting repository reviewed:** `islamomanpk-boop/okxtester_private`, branch `main`  
**Mode:** Read-only inspection; no workflows run and no research code changed

## 1. Purpose and boundary

This inventory implements Stage A of `2026-12-01_multi_agent_research_automation_adoption_decision_v1.md`. It identifies existing assets to reuse and selects one bounded first automation target. It does not reopen the deferred Phase 3 execution-validated programme, alter any research gate, or authorize strategy/PnL work.

## 2. Canonical repository findings

The canonical `price-action-v1` branch already contains substantial reusable research infrastructure:
- A large existing `.github/workflows/` collection with focused workflows for funding contracts, G0-07 contract sizing and historical order-book inspection/reconstruction/availability.
- A `research/` tree containing phase-specific causal studies, data preflights, and bounded G0-07 / demo-readonly inspection scripts.
- A `src/` tree containing reusable audit code, including funding integration, instrument metadata, source samples, price-action data checks, and stop-gap risk checks.
- Existing project control and research register documents, governance rules, frozen phase protocols, closeout decisions, and the remaining-gate feasibility decision.

This is not a blank project. A new generic multi-agent framework, second data pipeline, or replacement backtester would duplicate effort and increase maintenance risk.

## 3. Supporting repository findings

The supporting `okxtester_private@main` repository contains operational GitHub Actions and a small `src/` collection, including G0-03/G0-09 funding/mark-price work and G0-08 public instrument probes. It remains supporting infrastructure, not the canonical home for research strategy, protocols, reports, or durable project decisions.

Do not rerun old workflows merely because they exist. Their outputs and limitations are already reconciled in the canonical register; inspect exact run/artifact provenance only when a concrete question requires it.

## 4. First bounded automation target

**Recommendation: a deterministic Project Continuity & Evidence Index Auditor.**

Its first version should be read-only and should check only repository documentation/index integrity:
1. Required project-control, research-register, governance, and current decision files exist.
2. Internal Markdown links and referenced repository paths resolve on the target branch (with an explicit allowlist for external URLs and intentionally local/private data).
3. The control center and research register do not contradict the latest dated decision on high-level status (five descriptive phases complete; Phase 3 execution-validation deferred; Gate 0 conditional hold; Gate 1 complete; Gates 2–7 retain their recorded incomplete/partial statuses).
4. Every reported workflow/artifact reference in the newly added decision records has a syntactically valid repository path or URL; this is a documentation check, not a claim that a workflow passed.
5. The report lists broken references, stale status text, and intentional exceptions separately; it must never auto-edit source documents.

Why this first: it is low-resource, does not rescan market data, does not depend on API keys, protects project continuity, and catches the kind of stale or contradictory record that can cause repeated work. It creates a useful deterministic foundation for a later Chronicler/Coordinator role without introducing costly LLM agents.

## 5. Proposed implementation constraints

- Implement as a small Python standard-library tool and unit tests, reusing existing repository conventions.
- Run on pull requests and pushes that touch `docs/**` (and optionally on a low-frequency scheduled check); no always-on VPS process.
- Use least-privilege, read-only repository access; no exchange credentials or secrets.
- Fail visibly on broken required references or conflicting controlling status; do not silently repair.
- Emit a concise Markdown/JSON report as a workflow artifact.
- Bound network/API requests and runtime; do not download datasets or large artifacts.
- Preserve all source documents; no automatic commits, merges, cleanup, or gate changes.
- Add an independent test fixture covering valid links, missing paths, intentional exceptions, and conflicting status statements.

## 6. Not selected for the first implementation

- Full seven-agent orchestration or autonomous LLM decision-making.
- Strategy discovery, parameter optimization, or new Phase 3 PnL backtests.
- Historical fee/funding/L2 re-audits.
- OKX/Binance order execution, paper-trading services, or live trading.
- React dashboard, 3D constellation, or QUANT PILOT clone.

## 7. Stage A outcome

**Stage A inventory: COMPLETE at the inspected directory/document scope.** The first bounded target is selected: Project Continuity & Evidence Index Auditor. This is a recommendation for the next implementation stage, not a claim that the auditor already exists or has run.

Before implementation, inspect the repository's existing Markdown/link-checking utilities and workflow conventions to avoid duplicating a tool already present. Then freeze a short protocol and tests before adding the checker.

## 8. Evidence and limitations

This was a targeted read-only inspection of the canonical `.github/workflows/`, `research/`, and `src/` directory listings, the supporting repository's `.github/workflows/` and `src/` listings, and the canonical project control/register/feasibility records. It was not a full recursive tree audit, full source-code review, or execution of any workflow. Exact workflow counts, complete dependency relationships, and current VPS health were not established here.
