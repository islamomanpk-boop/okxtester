# Durable observation verifier common-mode failure review v1

Date: 2026-12-02
Branch: detector-warmstart-v1
Stage: D0 — documentation-only verifier-independence review
Status: threat model and proof obligations; no implementation or independence claim

## 1. Purpose and boundary

This review examines whether an independent verifier could reproduce the producer's mistakes because both systems share code, schemas, assumptions, source-selection logic, canonicalization helpers or an incomplete specification.

A verifier is not independent merely because it runs in a separate process, repository directory, workflow or executable. Independence is a property of the evidence path, implementation dependencies, decision authority and failure modes.

This is documentation-only work on `detector-warmstart-v1`. It does not authorize source or verifier implementation, tests, fixtures, workflows, collector start, VPS/runtime access or writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup, merge, policy selection or any change to canonical `price-action-v1`.

## 2. Common-mode failure: the central risk

Suppose the producer incorrectly interprets a source row, omits a lifecycle event, uses a wrong phase transition rule or calculates a derived context with an off-by-one boundary. If the verifier imports the same function, reads the same producer-generated projection as its oracle, or copies the same mistaken rule from an ambiguous specification, it can reproduce the same wrong answer and report PASS.

This can happen even if:
- the verifier has a different command-line entry point;
- the verifier is read-only;
- the verifier is implemented in another module;
- producer and verifier run in separate CI jobs;
- every digest and ledger link validates;
- the verifier's output is deterministic.

Separation of process and agreement of outputs are not proof of independence.

## 3. Independence dimensions

A future acceptance contract should assess each dimension separately:

| Dimension | Common-mode hazard | Evidence needed |
|---|---|---|
| Implementation | Verifier imports producer state-transition or aggregation functions | Dependency inventory and proof that critical calculations are independently implemented |
| Specification | Both sides interpret the same ambiguous or incomplete rule identically | Explicit owner-approved invariants, boundary examples and counterexamples |
| Input selection | Both trust the same producer-selected manifest, cursor or source subset | Independent source inventory and independently resolved prefix |
| Canonicalization | Both use the same defective serializer or digest-domain mapping | Versioned byte contracts and independently checked golden vectors |
| State projection | Verifier compares producer output to a second copy of producer output | Verifier independently builds the expected projection from admitted source evidence |
| Policy | Both silently apply the same undocumented source precedence or gap rule | Separately governed policy version and explicit unresolved/blocked dispositions |
| Runtime environment | Both read a mutable path after a source swap or use stale cached content | Stable input snapshot, path identity, digest-before/after and non-mutation evidence |
| Build/release | Verifier binary or configuration is replaced with the producer's or an unreviewed build | Independently pinned verifier build identity and release provenance |
| Reporting | Verifier marks PASS from a partial or stale result | Complete check inventory, input/build binding and mandatory completion marker |
| Review authority | Same author approves producer assumptions and verifier acceptance without challenge | Independent review and recorded resolution of disagreements |

No single dimension compensates for failure in another.

## 4. Producer/verifier separation requirements

The future design should make explicit which artifacts are producer-owned and which are independently derived.

Producer-owned claims may include:
- checkpoint state and its self-digest;
- producer-generated manifests and source cursors;
- producer-selected source subsets;
- producer-reported phase outputs and lifecycle state;
- producer's own success or reconciliation status.

The verifier must treat these as claims to test, not as the expected answer.

Independent verifier inputs should be obtained through a separately governed route and should include:
- admitted source inventory and exact immutable source objects;
- trusted genesis/head or artifact boundaries;
- independently resolved source references and complete prefix;
- owner-approved source-mode and causal-availability policy;
- versioned phase and aggregation semantics;
- independently pinned verifier build and configuration.

The verifier should independently parse and reconstruct the expected state. It may use shared low-level primitives only where their role and correctness are separately established; sharing the critical transformation under test defeats the independence claim.

## 5. Shared dependencies: what may and may not be shared

A future dependency review should classify every shared component:

1. **Critical semantic logic** — candle normalization, aggregation, phase state transitions, lifecycle evaluation, source selection, cursor advancement and projection construction. Reusing producer implementations here creates direct common-mode risk.
2. **Identity/canonicalization logic** — hashing and serialization. Reuse can cause the same defect to validate itself; independent golden vectors and a separate reference calculation are needed.
3. **Parsing/schema logic** — a shared parser can silently drop or reinterpret the same fields. Independently inspect raw source bytes and validate field preservation.
4. **Transport/storage adapters** — a shared adapter can hide the same truncation, ordering or snapshot problem. The verifier needs its own evidence of what bytes/rows were actually read.
5. **Generic utilities** — libraries such as standard JSON or cryptographic primitives may be shared, but version, configuration, input domain and correctness evidence still need recording.

A blanket requirement that every line of code be different would be impractical and is not the relevant standard. The goal is to prevent one defect in the producer's semantic path from automatically becoming the verifier's answer.

## 6. Independent specification and oracle problem

Independent code can still reproduce a shared specification error. The semantics must therefore be made testable before implementation.

For each state family, an owner-approved contract should define:
- input domain and exact source membership;
- ordering and duplicate/conflict treatment;
- event-time, receipt-time, availability and as-of rules;
- missing, late, revised and unconfirmed input behavior;
- aggregation boundaries and exact constituent counts;
- phase-specific state transition and lifecycle rules;
- numeric precision, rounding and canonical representation;
- expected state projection and equality semantics;
- error, BLOCKED and NOT_APPLICABLE conditions.

Examples should include boundary cases where two plausible interpretations produce different outcomes. The owner must resolve those examples before a verifier's PASS can carry acceptance meaning.

The specification itself must be versioned and separately approved. A verifier must not silently promote an implementation convention into policy.

## 7. Differential and adversarial evidence obligations

Before any future acceptance claim, the evidence plan should include:

- **Independent golden vectors:** small hand-derived input histories with expected outputs and byte-level identity results.
- **Boundary vectors:** exact interval edges, first eligible minute, incomplete windows, daylight/time-zone irrelevance, duplicate timestamps, late arrivals and source transitions.
- **Mutation vectors:** re-hashed semantic tampering, omitted rows/events, cursor relocation, substituted manifests and altered per-asset context.
- **Metamorphic checks:** transformations that should preserve a projection and transformations that must change it, as defined by policy.
- **Differential comparison:** compare independently produced results while recognizing that agreement is not proof if both implementations share the same faulty rule.
- **Independent review:** a reviewer challenges the specification, source inventory, dependency graph and expected outputs rather than merely rerunning the same code.
- **Failure injection:** missing, truncated, reordered, stale, conflicting and changing inputs; interrupted verifier and incomplete report.
- **Build/configuration checks:** demonstrate that the verifier identity and configuration used in the report match the independently pinned release.

These are proposed evidence obligations. No tests, fixtures, vectors, code or workflows were created or run as part of this review.

## 8. Five-phase and mixed-source coverage

The verifier-independence argument must cover the full intended state, not only the Phase 3 path most recently inspected.

It must independently reconstruct:
- Phase 3 range/context history, threshold seed binding and candidate lifecycle;
- Phase 1/2/4/5 per-asset 4H and daily structure contexts;
- ER/RV history and retained prior inputs/outputs;
- shared 1m→15m/4H/1D aggregation and exact constituent membership;
- all five assets with asset-specific source coverage and transition boundaries;
- global and per-asset cursors, checkpoint ancestry and observation journal reconciliation.

Where historical CSV, REST bridge and WebSocket sources are considered, each source must retain its native evidence and admission contract. A shared normalized-candle function or a single merged manifest must not erase source authority, availability or transition provenance.

A single global cursor or common manifest identity does not prove a complete mixed-source prefix.

## 9. Independence evidence package

A future verifier acceptance package should contain:

1. Producer/verifier dependency graph with critical shared components identified.
2. Specification version, owner approval and resolved semantic examples.
3. Independent source-inventory and anchor resolution record.
4. Verifier source/build/configuration identity and release provenance.
5. Input snapshot identity and non-mutation evidence.
6. Golden-vector provenance and expected-output derivation.
7. Adversarial and failure-injection results.
8. Field-by-field producer-claim versus independently reconstructed projection comparison.
9. Explicit common-mode limitations and residual risks.
10. Complete report inventory, completion marker and any separately governed signature metadata.

A statement that the verifier is “independent” without this evidence package is an assertion, not a demonstrated property.

## 10. Result classification

- **PASS** — all required independence dimensions and semantic checks have evidence under an approved acceptance contract.
- **FAIL** — an executed check identifies a mismatch, forbidden dependency, incorrect reconstruction or other contradiction.
- **BLOCKED** — the specification, source authority, independent prefix, verifier build pin or required independence evidence is absent or unresolved.
- **NOT_RUN** — the check was not executed.
- **NOT_APPLICABLE** — only under an explicit approved policy and recorded rationale.

If producer and verifier share critical semantic logic and no independent oracle exists, semantic verification is BLOCKED; matching outputs must not be reported as PASS. If a known mismatch is observed, the relevant check is FAIL. Missing evidence must not be converted into a green status.

## 11. Blocker mapping

| Blocker | Common-mode verifier dependency |
|---|---|
| B1 — identity, digest and source projections | Independent identity-domain interpretation, canonicalization vectors and source-reference resolution. |
| B2 — genesis/empty-store initialization | Verifier must not accept producer-declared genesis or empty prefix without independent evidence. |
| B3 — ambiguous replace/fsync recovery | Recovery verification must not reuse the writer's unverified commit-state assumption. |
| B4 — capacity and retention | Independent coverage accounting must detect producer-side omissions or pruning. |
| B5 — VPS filesystem and writer lock | Verifier needs its own stable-snapshot and non-mutation evidence, not only producer lock claims. |
| B6 — independent verifier and report | Directly depends on semantic, input, specification, build and reporting independence. |
| B7 — reconciliation and crash acceptance | Failure vectors must expose shared assumptions, crash ambiguity and incomplete reports. |

All seven blockers remain **OPEN**. This review closes none of them.

## 12. Disposition

The key finding is that a verifier can be separate in deployment yet dependent in reasoning. If it shares the producer's critical transformations, selected inputs, undocumented policy or expected outputs, it may faithfully reproduce the same defect and validate a false checkpoint.

A defensible independence claim requires an independently admitted source prefix, independently governed semantics, independent reconstruction of all required phase/asset state, controlled shared dependencies, pinned verifier identity and explicit evidence of common-mode challenge. Until those conditions and their acceptance criteria are owner-approved, verifier independence remains unproven.

No source mode, trust anchor, implementation architecture or acceptance policy is selected here. No code/tests/fixtures/workflows, collector, VPS/runtime writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup or merge occurred. Canonical `price-action-v1` and its control documents remain untouched.
