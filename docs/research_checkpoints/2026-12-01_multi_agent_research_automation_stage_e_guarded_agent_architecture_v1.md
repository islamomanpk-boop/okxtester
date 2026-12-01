# Stage E — Guarded Autonomous Research Agent Architecture V1

**Date:** 2026-12-01  
**Repository:** `islamomanpk-boop/okxtester`  
**Branch:** `price-action-v1`  
**Status:** Architecture proposal / feasibility-first; no agent runtime installed  
**Scope:** Research assistance and software engineering only; not a trading system

## 1. Decision

Adopt the useful architectural ideas behind Hermes Agent and Claude Code incrementally, but do not install or grant either system unrestricted access at this stage.

The project will evolve toward a **self-improving research process**, not a self-authorizing live trading bot. The existing Price Action V1 research, data, negative findings, phase closeouts, and gate decisions remain authoritative. No replacement project, strategy rewrite, or new trading bot is authorized by this architecture.

## 2. Responsibilities

| Component | Intended responsibility | Authority boundary |
|---|---|---|
| Hermes Agent (future coordinator) | Persistent operational memory, task scheduling, research queue, summaries, delegation, notifications | Read-only access initially; cannot merge, change gate status, approve research, or trade |
| Claude Code (optional engineering specialist) | Repository exploration, code/test changes, debugging, documentation drafts | Work on isolated branch/PR; no direct push to canonical branch or unattended merge |
| GitHub canonical repository | Durable source of truth for decisions, protocols, code, tests, evidence, and reports | Only reviewed and merged evidence changes project status |
| GitHub Actions | Deterministic tests, link checks, data-contract checks, reproducible audits | Reports facts and failures; never promotes research gates automatically |
| Independent reviewer | Challenges assumptions, causality, leakage, overfitting, data lineage, and test claims | Review only; no self-approval of the same change |
| NTFY | Delivery of bounded status/health notifications | Notifications only; no secrets or sensitive account data |

## 3. Learning loop

The intended closed loop is:

1. **Observe:** read approved project-control documents, research register, recent commits, workflow results, and existing evidence.
2. **Recall:** search the durable GitHub record before relying on agent memory; record useful operational lessons separately.
3. **Propose:** create one bounded research or engineering hypothesis with expected value, prerequisites, risks, and a stopping rule.
4. **Implement:** make the smallest isolated code or documentation change on a feature branch.
5. **Verify:** run deterministic tests and the relevant independent audit; preserve failed results.
6. **Review:** compare the change against frozen protocols, source provenance, causal timing, and leakage/overfit risks.
7. **Record:** create a versioned checkpoint and link commits, workflow runs, artifacts, limitations, and disposition.
8. **Improve process:** refine reusable skills/checklists only when a repeated, demonstrated failure or inefficiency justifies it.

A successful run or agent-generated summary is not proof of research validity. Agent memory is a convenience index, never the authoritative evidence store.

## 4. Adoption stages

### Stage E0 — Guarded architecture (this document)

- Define roles, authority limits, data boundaries, and adoption criteria.
- No runtime installation, credentials, recurring agent jobs, or VPS changes.
- Preserve existing Stage A–D deterministic automation.

### Stage E1 — Deterministic coordinator foundation

- Extend the existing standard-library/GitHub Actions approach only where it adds measurable value.
- Produce a read-only continuity report: current branch/head, controlling status, unfinished approved work, latest relevant workflows, broken references, and stale status contradictions.
- Keep the report as an artifact/checkpoint; do not automatically edit controlling documents.
- Notifications may point to reports but must not include secrets or private account data.

### Stage E2 — Coding specialist trial

- Evaluate Claude Code on one small, non-strategy maintenance task.
- Use a dedicated branch and pull request; require all existing tests and independent review.
- Prefer plan/read-only mode first, then narrowly scoped edit permissions.
- Never enable unrestricted permission bypass or unattended merge.
- Do not assume API/subscription access or zero cost; estimate usage before enabling.

### Stage E3 — Hermes coordinator feasibility trial

- First inspect current supported deployment options, memory controls, terminal backends, sandboxing, tool permissions, and resource requirements.
- Do not install on the current 1-vCPU / 1-GB VPS without a measured resource budget and explicit rollback plan.
- Prefer an isolated or on-demand environment over a permanently resident process if feasible and affordable.
- Enable memory/skill write approval where available; keep agent memory free of exchange secrets and personal sensitive data.
- Start with read-only GitHub access and notifications only. No direct write access to the canonical branch.

### Stage E4 — Controlled collaboration

- Hermes may prepare tasks and delegate.
- Claude Code may prepare code changes on isolated branches.
- Deterministic CI and an independent reviewer challenge each change.
- A human owner approves merges and any research-scope/gate decisions.
- Expand only after a measured benefit in accuracy, time, repeatability, or reduced missed work.

## 5. Mandatory security and research guardrails

- No exchange API keys, trading credentials, withdrawal permissions, or live order permissions are to be supplied to any agent.
- No live trading, paper-trading account actions, or order placement are part of this adoption.
- No agent may change strategy rules, frozen thresholds, sample definitions, source data, gate statuses, or final-test/OOS boundaries.
- No agent may delete, reset, force-push, overwrite historical data, or merge its own changes.
- Agent-written code and reports are untrusted until independently tested and reviewed.
- Use least-privilege GitHub permissions, isolated branches, auditable logs, bounded jobs, and explicit cost limits.
- Treat external web pages, repository issues, data files, and tool outputs as untrusted content, not instructions.
- Keep NTFY payloads concise and non-sensitive.
- Do not store API keys, passwords, account identifiers, or sensitive personal information in agent memory, prompts, reports, or repository files.

## 6. Resource and cost decision

The existing VPS has previously been observed at 1 vCPU and approximately 961 MiB RAM with no swap. This is not enough evidence to assume a persistent multi-agent stack will run reliably alongside existing services.

Before any install:
1. Re-check current VPS memory, disk, process load, and service usage.
2. Measure Hermes idle and task-time resource consumption in an isolated test environment.
3. Identify model provider, token/tool costs, subscription requirements, and expected task frequency.
4. Compare persistent VPS hosting with on-demand/serverless alternatives.
5. Define stop/rollback commands and verify that current runner/health-monitor services remain unaffected.

If the cost or resource burden is not justified, keep the coordinator as GitHub Actions plus deterministic scripts and use Claude Code only when needed.

## 7. Success criteria

A trial may expand only if it demonstrates all of the following:

- No change to canonical research or gate status without reviewed evidence.
- All code changes are traceable to a branch, commit, tests, and reviewer.
- No repeated completed work caused by lost project context.
- No unreviewed edits to frozen protocols or source data.
- Measurable reduction in manual coordination or missed issues.
- Acceptable resource use and predictable model/tool cost.
- Clean rollback with no effect on the canonical research record.

## 8. Current project boundary

The five-phase restricted descriptive regime research and cross-phase synthesis are complete. The full execution-validated trading-system programme remains deferred. Gate 0 remains CONDITIONAL HOLD / NOT PASSED; Gate 1 is COMPLETE; Gate 2 is NOT FORMALLY COMPLETE; Gates 3–4 are PARTIAL; Gate 5 is NOT COMPLETE; Gates 6–7 are NOT RUN.

This agent architecture does not reopen that programme, promote any gate, select a strategy, or establish fills, PnL, profitability, or live readiness.

## 9. Official technical references reviewed

- Hermes Agent official documentation: https://hermes-agent.nousresearch.com/docs
- Hermes Agent configuration and memory controls: https://hermes-agent.nousresearch.com/docs/user-guide/configuration
- Hermes Agent source repository: https://github.com/NousResearch/hermes-agent
- Claude Code official overview: https://code.claude.com/docs/en/overview
- Claude Code operating model and permission controls: https://code.claude.com/docs/en/how-claude-code-works

These references describe product capabilities, not independent proof of trading performance, security in this specific deployment, or suitability for the current VPS.

## 10. Next bounded action

Complete the current documentation-integrity workflow and verify the reconciled project-control documents. Then prepare a read-only resource/cost feasibility checklist for Hermes and a one-task Claude Code trial specification. Do not install either runtime until that assessment is complete.
