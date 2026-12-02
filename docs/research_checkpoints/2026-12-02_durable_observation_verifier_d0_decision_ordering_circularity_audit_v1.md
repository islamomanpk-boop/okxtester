# Durable observation verifier D0 decision-ordering circularity audit v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only cross-review  
Status: ordering risks identified; no decisions selected

## 1. Scope and boundary

Reviewed the current D0 owner decision register's non-binding ordering against its nine clusters, supplemental questions, and the dependency-consistency audit. This records missing or potentially circular prerequisites; it does not replace or amend the register.

No implementation, tests, fixtures, workflows, collector, VPS/runtime inspection or writes, paper observation, exchange activity, gate promotion, merge, or canonical project-control changes were performed or authorized. B1–B7 remain OPEN. Canonical `price-action-v1` remains untouched.

## 2. Findings

### O1 — D3/D5 prerequisite is not explicit
D3 recovery classification relies on target filesystem, lock, rename/fsync and inventory evidence described by D5. D5 in turn references D3 durability and B3. This is a legitimate mutual dependency unless split into:
- a minimum D5 evidence-capture contract needed to evaluate D3; then
- D3 recovery classifications and the remaining D5 acceptance criteria.

**Risk:** neither cluster appears resolvable first, or a generic filesystem assumption is mistaken for target evidence.

### O2 — D2 trusted head depends on D3 durable-state classification
D2 asks for trusted current head and complete ancestry. D3 asks whether a commit is confirmed, orphaned, corrupt or durability-unknown. The ordering lists D2 before later unresolved recovery decisions, although an ambiguous durable head cannot safely serve as replay anchor.

**Risk:** replay/genesis acceptance is decided against an unclassified or uncertain store head.

### O3 — D1 source authority and D5 evidence boundary need a staged dependency
D1 asks which source modes and provenance are admissible; D5 asks what stable inventory/snapshot proves the verifier's input boundary. These affect each other, but the register's step 1 groups D1 with D2/D5 without distinguishing the minimum source identity contract from the later target capture proof.

**Risk:** source-mode policy is conflated with the mechanics/evidence of capturing a stable verifier input.

### O4 — D4 capacity is a prerequisite to D6 completeness and D9 report bounds
D6 asks for mandatory scope and denominator completeness; D9 asks for report bounds. Both depend on measured capacity, retained evidence and resource reserves from D4. The register mentions D4 dependencies but its numbered order does not place D4 before scope/report decisions.

**Risk:** a completeness or report contract is approved that cannot be fulfilled within the accepted resource envelope.

### O5 — D6/D7/D8/D9 sequencing is broadly sound, but status semantics and lifecycle need an interface
D7 status ownership precedes D8 aggregation, which is appropriate. D9 lifecycle/finalization is listed after aggregation, while D8's no-PASS invariants depend on report completeness and scoped-result semantics in D9.

**Risk:** circular definition of overall disposition versus report finalization. The owner decision should distinguish report lifecycle/integrity states from check aggregation and define their interface before either is frozen.

### O6 — B7 acceptance cannot be treated as a single terminal step
D7/D8/D9 candidate contracts and the D1–D6 evidence boundaries are inputs to B7 test expectations; B7 also provides feedback that may expose unresolved policy. Keep B7 acceptance after owner decisions for a given scope, but allow findings to reopen the relevant decision rather than treating the ordering as irreversible.

**Risk:** tests encode provisional rules, or the sequence is interpreted as forbidding feedback to earlier decisions.

## 3. Suggested staged ordering (non-binding)

1. Establish minimum D1 source identity/provenance questions and minimum D5 target evidence-capture boundary; do not yet claim source authenticity or target behavior.
2. Resolve D3 durability classifications using the D5 evidence boundary.
3. Resolve D2 genesis, trusted head/ancestry and replay proof using D1 identities and D3 durable-state classifications.
4. Resolve D4 workload/resource bounds and retention constraints.
5. Resolve D6 mandatory scope, denominators, exclusions and scoped-result labels against the accepted evidence and capacity boundaries.
6. Resolve D7 status ownership/vocabulary.
7. Define D9 report lifecycle/integrity interface with D8; then resolve D8 aggregation/dependency propagation and scoped-result semantics. Revisit D9 schema details after those semantics are stable.
8. Define B7 acceptance evidence for the resolved scope; allow test findings to reopen upstream decisions. Implementation remains separately gated.

This is a sequencing aid only, not a decision, priority, authorization, or blocker-status change.

## 4. Blocker status and disposition

- B1 — OPEN
- B2 — OPEN
- B3 — OPEN
- B4 — OPEN
- B5 — OPEN
- B6 — OPEN
- B7 — OPEN

D0 ordering audit only. No owner decisions, schema freeze, tests, workflows, runtime activity, or blocker closure. Canonical `price-action-v1` remains untouched.
