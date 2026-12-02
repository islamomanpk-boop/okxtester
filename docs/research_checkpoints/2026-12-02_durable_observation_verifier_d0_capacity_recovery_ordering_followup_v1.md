# Durable observation verifier D0 ordering follow-up: capacity and recovery dependency v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only follow-up  
Status: additional ordering dependency identified; no decisions selected

## 1. Scope and boundary

Follow-up review of the non-binding staged ordering in the decision-ordering circularity audit. This records one further dependency and a refinement; it does not amend the owner decision register or select policy.

No implementation, tests, fixtures, workflows, collector, VPS/runtime inspection or writes, paper observation, exchange activity, gate promotion, merge, or canonical project-control changes were performed or authorized. B1–B7 remain OPEN. Canonical `price-action-v1` remains untouched.

## 2. Finding — D3 needs a preliminary D4 failure envelope

D3 explicitly asks how to classify ambiguous writes and recovery states, including short writes and durability-unknown outcomes. D4 owns capacity limits and failure behavior, including short writes and ENOSPC. Therefore, resolving D3 solely after D5 evidence is insufficient: D3 needs at least a preliminary D4 contract for the relevant resource-exhaustion and partial-write cases.

At the same time, final D4 capacity sizing depends on D6 mandatory scope, expected denominators, D9 report bounds and retention requirements. Treating all of D4 as settled before D6 would be circular.

**Risk:** recovery rules are approved without defining relevant capacity-failure conditions, or final capacity is asserted before the workload/scope is defined.

## 3. Refined staged dependency (non-binding)

1. Establish minimum D1 identity/source-projection questions and minimum D5 target evidence-capture boundary.
2. Establish a preliminary D4 failure envelope for D3—at minimum the classes of partial write, ENOSPC/resource exhaustion, and required evidence/stop behavior—without claiming final sizing or retention.
3. Resolve D3 durability classifications against the D5 evidence boundary and preliminary D4 failure envelope.
4. Resolve D2 genesis, trusted head/ancestry and replay proof using D1 identities and D3 classifications.
5. Resolve D6 mandatory scope, denominators and exclusions; then refine D4 capacity, resource reserves and retention against that scope and D9 report bounds. If constraints cannot support the declared scope, revisit scope or capacity policy explicitly.
6. Resolve D7 status semantics; define the D8/D9 interface separating aggregation from report lifecycle, then settle their remaining semantics and schema details.
7. Define B7 acceptance evidence for the resolved scope. Acceptance findings may reopen upstream decisions; implementation remains separately gated.

This is a sequencing aid only, not a decision, priority, authorization, or blocker-status change.

## 4. Blocker status and disposition

- B1 — OPEN
- B2 — OPEN
- B3 — OPEN
- B4 — OPEN
- B5 — OPEN
- B6 — OPEN
- B7 — OPEN

D0 follow-up only. No owner decisions, schema freeze, tests, workflows, runtime activity, or blocker closure. Canonical `price-action-v1` remains untouched.
