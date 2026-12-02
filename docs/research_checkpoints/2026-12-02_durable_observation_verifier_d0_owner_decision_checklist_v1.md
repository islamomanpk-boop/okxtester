# Durable observation verifier — owner decision checklist v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — decision intake aid  
Status: questions only; no answers or policies selected

## Purpose

A concise intake checklist distilled from the D0 register. These are owner decisions needed before the verifier contract can be frozen. They are not implementation instructions. B1–B7 remain OPEN.

## Decisions to resolve

1. **Source and identity (B1):** Which source modes are allowed (ledger only, ledger plus pinned historical data, or separately versioned contracts)? What proves source authority, and what exact identity/digest domains remain distinct?
2. **Genesis and replay anchor (B2):** What trusted evidence establishes a genuinely empty store and the trusted current head? What full history/context must replay reconstruct?
3. **Ambiguous durability (B3):** What evidence and classifications govern uncertain writes, crashes, short writes and recovery? What actions are prohibited until state is known?
4. **Resource envelope (B4):** What preliminary failure behavior applies to resource exhaustion, and what measured workload/scope, reserve, capacity and retention limits are required before final sizing?
5. **Target evidence boundary (B5):** Which actual filesystem/mount and lock behavior must be evidenced? What inventory/snapshot and before/after proof establish stable inputs and non-mutation?
6. **Verification scope and report (B6):** Which checks/event families/contexts are mandatory, how are denominators and exclusions authorized, and what must the independent verifier/report prove? What report lifecycle and trust/attestation level is required?
7. **Acceptance evidence (B7):** Which conflict, crash, restart, race and capacity cases are required, with what independent expected-result oracles? What evidence binds acceptance to the reviewed code, configuration and inputs?

## Cross-cutting choices that must not be guessed

- Status ownership and meanings (including BLOCKED/POLICY_BLOCKED, NOT_RUN/NOT_ASSESSED, ABSENT/UNAVAILABLE).
- Overall aggregation and scoped-versus-full acceptance rules.
- Canonical byte contracts and approved golden vectors for each artifact type.
- Treatment of unsupported/future event types, source transitions and incomplete evidence.

## Safe ordering note

Minimum source identity and target evidence boundaries → preliminary capacity-failure envelope → durability recovery → trusted genesis/replay → mandatory scope and final capacity/retention → status/report/aggregation contract → acceptance criteria.

This is a non-binding sequence. B7 findings may reopen earlier decisions. No implementation, tests, workflows, runtime activity, blocker closure, or canonical project-control changes are authorized by this checklist. Canonical `price-action-v1` remains untouched.
