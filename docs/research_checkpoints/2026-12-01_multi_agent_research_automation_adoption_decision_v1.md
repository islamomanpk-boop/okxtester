# Multi-Agent Research Automation — Adoption Decision V1

**Decision date:** 2026-12-01  
**Canonical repository:** `islamomanpk-boop/okxtester`  
**Canonical branch:** `price-action-v1`  
**Status:** APPROVED DIRECTION; implementation not yet started  
**Scope:** Reusable research-assistance infrastructure around the existing OKX Price Action V1 project

## 1. Decision

Adopt a gradual, evidence-first multi-agent approach to improve research verification, coordination, documentation, and automation. Do **not** replace, rewrite, or restart the existing OKX strategy/research project. Do **not** build a separate QUANT PILOT application from scratch at this stage.

The existing strategy definitions, five-asset universe (BTC, ETH, SOL, DOGE, AVAX), source datasets, frozen protocols, reports, tests, and negative findings remain authoritative. Agents are assistants operating within those contracts; they are not independent strategy inventors and cannot change frozen definitions.

This decision records the owner's explicit preference to protect time already invested, keep the original project as the foundation, introduce agents only where they produce measurable value, and avoid a large speculative software build.

## 2. Existing project status is preserved

The five-phase restricted descriptive regime-research sequence and cross-phase synthesis are complete. Phase 3's bounded frozen-artifact scenario reconciliation and independent deterministic audit are merged and closed at their documented proxy/reproducibility scope.

The full Phase 3 execution-validated trading-system extension remains deferred:
- Gate 0: CONDITIONAL HOLD / NOT PASSED.
- Gate 1: COMPLETE.
- Gate 2: NOT FORMALLY COMPLETE.
- Gates 3–4: PARTIAL.
- Gate 5: NOT COMPLETE.
- Gates 6–7: NOT RUN.

No strategy has been selected. No verified fills, execution-grade historical replay, realized PnL, profitability, or live readiness have been established. This automation decision does not promote any gate, reopen the deferred Phase 3 roadmap, or authorize strategy PnL backtests using OHLC proxy fills.

## 3. Initial agent roles

Use narrow, auditable roles. These are logical responsibilities and do not require separate LLM instances or expensive model calls.

1. **Coordinator / Research Clerk** — reads the project register and assigned task, checks prerequisites, creates a bounded task plan, and records status. It cannot change research scope.
2. **Data Integrity Auditor** — checks declared source paths, hashes, row counts, timestamp alignment, gaps, and schema contracts. It must reuse existing accepted evidence and avoid repeating audits without a specific trigger.
3. **Protocol & Causality Reviewer** — checks that implementation follows the frozen protocol, causal timestamps, completed-bar rules, no-look-ahead constraints, and declared sample.
4. **Method / Results Reviewer** — independently recomputes selected deterministic metrics from existing artifacts where practical; reports discrepancies and uncertainty without tuning definitions.
5. **Risk & Execution Assumption Reviewer** — checks fees, slippage, funding, stop/target semantics, fill assumptions, and risk calculations; explicitly distinguishes known facts, proxies, and unknowns.
6. **Independent Evidence Auditor** — checks reproducibility, tests, report/code/version links, negative findings, and whether conclusions exceed evidence.
7. **Chronicler / Register Maintainer** — prepares concise reports and updates the project register/control documents after verified work.

The first implementation should use deterministic Python checks and existing GitHub Actions wherever possible. An LLM may help summarize or route work, but it must not be the source of numerical truth.

## 4. Build sequence and stop conditions

### Stage A — Read-only project map
Inspect the current canonical branch, existing workflows, scripts, tests, registers, and supporting-repository boundaries. Produce a map of reusable components and identify one small, high-value automation target. No files or workflows are changed during this inventory.

### Stage B — Minimal research assistant
Implement only the coordinator plus the smallest useful deterministic audit/review steps. Reuse existing scripts and Actions. Require a frozen task specification, explicit inputs/outputs, bounded runtime, clear failure status, and a human-readable report. Do not duplicate existing audits.

### Stage C — Independent verification
Add an independent check for the selected target. It must fail closed on missing inputs, schema drift, hash mismatch, or inconsistent outputs. Archive tests and workflow provenance.

### Stage D — Expand only on demonstrated value
Add further agent roles only when the previous stage measurably reduces manual work or improves error detection. Keep the system compatible with the existing Ubuntu VPS constraints (approximately 1 vCPU / 1 GB RAM at the last recorded check) and Android/Termux-driven operation. Prefer GitHub-hosted or existing self-hosted automation over heavy always-on services.

### Stage E — Optional application layer
A dashboard, live market-data service, paper-trading engine, OKX demo adapter, Binance adapter, Claude integration, and visual 3D interface are separate future decisions. They are not prerequisites for the initial research assistant. No live trading is authorized by this document.

Stop or redesign if the agent system duplicates completed work, increases maintenance burden, consumes disproportionate VPS resources, produces untraceable conclusions, or cannot demonstrate a measurable benefit.

## 5. Non-negotiable governance and safety

- Existing research governance and frozen protocols remain authoritative.
- No look-ahead, post-outcome threshold changes, hidden data substitutions, or selective reporting.
- Preserve all null, adverse, rejected, failed, and inconclusive findings.
- Never describe MFE/MAE, forward OHLC movement, or target touches as realized returns or verified fills.
- Every numeric result must be traceable to deterministic code, inputs, and tests.
- Agent disagreement is recorded; it is not resolved by majority vote. A human-readable evidence review is required.
- Agents cannot approve live trading, access production account credentials, place orders, or bypass risk controls.
- No destructive cleanup, data deletion, force-push, or replacement of established artifacts.
- Secrets must never appear in logs, reports, commits, or notifications.
- Use existing GitHub-first automation and notifications where appropriate; do not require the owner to repeat completed manual steps.

## 6. Success criteria

The initial assistant is successful only if it:
1. Reuses rather than duplicates existing research assets.
2. Runs reproducibly from a bounded GitHub workflow or documented command.
3. Detects at least one meaningful class of inconsistency or saves measurable manual review time.
4. Produces a concise report with exact inputs, code/version, tests, limitations, and provenance.
5. Does not change research conclusions or gate status without explicit evidence and review.
6. Fits the existing low-resource VPS and mobile-first operating constraints.

## 7. Immediate next action

Perform **Stage A only**: read-only inventory of the canonical `price-action-v1` branch and the supporting `okxtester_private` operational repository. Identify existing automation that can be reused and recommend one bounded first agent-assisted task. Do not implement the full seven-agent system, create a new application, start paper/live trading, or modify research gates during Stage A.

## 8. Relationship to controlling project records

This decision supplements, and does not supersede:
- `docs/PROJECT_CONTROL_CENTER_V1.md`
- `docs/PROJECT_RESEARCH_REGISTER_V1.md`
- `docs/RESEARCH_GOVERNANCE_RULES_V1.md`
- `docs/research_checkpoints/2026-12-01_remaining_gate_feasibility_decision_v1.md`

If this work proceeds beyond Stage A, update the control center and research register with exact implementation paths, commit SHAs, workflow run IDs, test results, and the demonstrated benefit. A successful automation run is not a research gate pass.
