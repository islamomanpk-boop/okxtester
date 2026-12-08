# PROJECT START HERE — OKX Research & Paper Trading
**Last reconciled:** 2026-12-08  
**Repository:** `islamomanpk-boop/okxtester`  
**Working branch for Paper Trading V1:** `paper-execution-gateway-v1`  
**Research branch:** `price-action-v1`

This is the entry point for every new contributor or AI assistant. Read this file first. Do not infer status from an old checkpoint, a branch name, or a green workflow alone.

## Two separate workstreams — never merge their gate numbering

### A. Phase 3 historical execution-validation programme
The latest authoritative research status located in the control-center history and the 2026-12-04 blocker reconciliation is:
- Gate 0: **CONDITIONAL HOLD — NOT PASSED**.
- Gate 1: **COMPLETE**.
- Gate 2: **NOT FORMALLY COMPLETE**.
- Gates 3–4: **PARTIAL**.
- Gate 5: **NOT COMPLETE**.
- Gates 6–7: **NOT RUN**.
- G0-04 and G0-05 were accepted/closed.
- G0-03, G0-07, G0-08 and G0-09 were still recorded open in the latest historical Phase 3 reconciliation found.
- Do not repeat completed source, candidate, fee, funding, L2 or prior audit work without a concrete defect, changed source hash, or new qualifying evidence.
- No strategy profitability, verified historical fills, execution-grade replay, or live readiness is established.

**Important:** the December 7 Paper Trading V1 risk-policy confirmation does not automatically close any Phase 3 historical gate. It belongs to workstream B.

### B. Paper Trading V1 implementation stages
Latest dedicated reconciliation located: `docs/paper_trading_v1_gate_reconciliation_2026-12-07.md`.
- Stage 1 foundation: **VALIDATED**.
- Stage 2 ledger/account: **TECHNICALLY ACCEPTED**.
- Stage 3A execution/accounting: **PASS — 17/17 (prior accepted evidence)**.
- Stage 3B risk sizing/exposure/policy: **PASS at tested scope; policy owner-confirmed; a separate older readiness guard still needs alignment**.
- Stage 4 gateway: **IMPLEMENTED / TESTS PASS; integration pending**.
- Stage 5 public market-data adapter/observation: **PARTIAL PASS**.
- Stage 6 adapter → runtime → gateway integration: **PENDING**.
- Stage 7 end-to-end paper dry run/final readiness: **NOT RUN / NOT READY**.
- Gateway PR #19 and observation PR #18 were Draft/Open/Unmerged in the latest reconciliation.
- The December 7 bounded 30-second observation capture passed its narrow checks, but sustained capture, multi-day continuity, deployment/restart recovery and watchdog runtime remain unproven.

**Owner-confirmed risk contract (2026-12-07):** 0.5% of account equity is the complete per-trade risk budget, inclusive of entry/exit taker fees and adverse slippage (not added on top). Baseline assumptions: 1,000 USDT reference equity, 1x gross leverage, 0.05% taker fee per side and 2 bps adverse slippage per side. Do not reinterpret this as permission for live orders.

## Current safe next work
1. Reconcile the older risk approval/readiness guard on `paper-trading-v1` with the confirmed inclusive-cost policy using a targeted test.
2. Complete the timestamp/provenance and execution/stop semantics audit.
3. Integrate market-data adapter → runtime → gateway with fail-closed stale/gap handling.
4. Review lifecycle edge cases, pending NEW reconciliation, full-fill-only limitations and restart behaviour.
5. Only after those pass, run one bounded local/simulated end-to-end paper dry run.
6. Final readiness review. No live orders, strategy activation, persistent collector/service activation, PR merge, or deployment is authorized by this status record.

## Repository navigation
- `docs/PROJECT_CONTROL_CENTER_V1.md` — historical research chronology and status context; large, do not treat old dated sections as current.
- `docs/PROJECT_RESEARCH_REGISTER_V1.md` — detailed research evidence register; reference specific evidence rather than repeating it.
- `docs/paper_trading_v1_gate_reconciliation_2026-12-07.md` — controlling Paper Trading V1 stage reconciliation located for Dec 7.
- `docs/research_checkpoints/2026-12-04_gate0_remaining_blockers_reconciliation_v1.md` — latest Phase 3 historical Gate 0 blocker checkpoint located.
- `docs/research_checkpoints/` — immutable dated checkpoints; historical snapshots, not all current status.
- `docs/assistant_handoff/` — task-specific handoffs; verify date and scope before relying on them.
- `src/`, `research/`, `tests/`, `reports/`, `.github/workflows/` — implementation, audit code, tests, evidence and automation. Do not delete as part of documentation cleanup.

## Branch map and safety
This repository currently contains multiple workstream branches, including `price-action-v1`, `paper-trading-v1`, `paper-observation-v2`, `paper-execution-gateway-v1`, and Phase 3 execution-validation branches. A branch is not automatically authoritative merely because it is newer. Confirm the branch named above for the task before editing. Do not merge or delete branches as part of documentation cleanup.

## No-repeat rules
- Reuse accepted test results and immutable artifacts.
- Rerun only when relevant code changes, evidence changes, or a specific defect requires it.
- Report statuses as PASS / PARTIAL / PENDING / BLOCKED / NOT RUN and cite the exact workflow, commit, artifact or checkpoint.
- Never upgrade a gate based solely on a related workflow passing.
- Keep historical Phase 3 gates separate from Paper Trading V1 stages.

## Cleanup policy
This entry point supersedes stale summaries as the navigation page, but it does not erase historical records. Candidate obsolete summaries should first be listed in a proposed cleanup manifest. Preserve evidence, source code, tests, workflows, audit trails and Git history. No branch or file deletion without explicit approval of exact targets.
