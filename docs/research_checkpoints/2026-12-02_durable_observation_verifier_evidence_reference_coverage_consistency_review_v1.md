# Durable observation verifier evidence-reference and coverage-accounting consistency review v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Stage: D0 — documentation-only review
Status: consistency requirements and adversarial cases; no schema selected

## 1. Purpose and boundary

This review examines whether a verifier report's evidence references and coverage counts can be internally consistent, complete for the declared scope, and bound to the same inputs as the reported check outcomes. It complements the report-completion review without selecting a final report schema or policy.

Documentation-only work on `detector-warmstart-v1`. No implementation, tests, fixtures, workflows, collector start, VPS/runtime access or writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup, merge, policy selection, or changes to canonical `price-action-v1` are authorized or performed.

## 2. Distinguish reference validity from evidence sufficiency

A reference that resolves and has a matching digest establishes only that the identified bytes can be retrieved and match that digest. It does not alone establish:
- that the evidence is the correct kind for the check;
- that it belongs to this run's snapshot, source prefix, asset, phase, or time interval;
- that it covers the complete required population;
- that it is independent of the producer or verifier under review;
- that its contents support the claimed result;
- that no required evidence was omitted from the report.

The report contract should distinguish reference resolution, byte-integrity validation, semantic applicability, coverage, and evidentiary sufficiency.

## 3. Candidate evidence-reference record

Subject to future schema approval, each evidence reference should identify:
- stable evidence ID and evidence type/version;
- exact object or artifact identity and digest domain;
- digest algorithm and digest value;
- source/run snapshot identity and applicable source-prefix or checkpoint boundary;
- asset, phase, interval, and population scope where relevant;
- producer/build identity and acquisition mode;
- the check IDs that consume the evidence and the claim it supports;
- validation status, limitations, and any exclusion rationale.

References must not be silently redirected, deduplicated across distinct identity domains, or treated as interchangeable merely because their normalized data match. Missing, unresolved, malformed, or mismatched references must be explicit and cannot satisfy required evidence.

## 4. Coverage accounting invariants

The eventual report should define denominators from the approved inventory and scope—not infer them from whatever evidence happened to be present. Candidate invariants:

1. Expected scope, observed scope, excluded scope, and unresolved scope are separately reported.
2. Every required scope unit has exactly one disposition; duplicates and omissions are surfaced.
3. Counts reconcile across check rows, evidence references, and per-asset/per-phase/per-source breakdowns.
4. Each count names its unit (e.g., rows, events, candles, source objects, checks) and its inclusion rule.
5. A zero count is distinguishable from unavailable, unmeasured, omitted, or not applicable.
6. Coverage of a subset cannot be presented as full coverage without an explicit approved scoped result.
7. Evidence reused by multiple checks is counted according to a declared rule; reference count is not confused with unique-object count.
8. A summary denominator cannot be supplied independently of the detailed inventory that supports it.
9. Any filtering, exclusion, deduplication, gap handling, or source transition is recorded with its governing rule and retained evidence.
10. Counts and references are bound to the same snapshot and report version; stale summaries cannot accompany new evidence.

## 5. Cross-checks between results and evidence

A future independent report validator should verify, at minimum:
- every required check's evidence obligations are enumerated by the versioned contract;
- each required evidence reference resolves and matches its recorded identity;
- each reference's scope is compatible with the consuming check and run;
- evidence coverage meets the contract's required population and boundaries;
- per-check results cite evidence actually used, not merely evidence present in the directory;
- summary counts recompute from detailed rows and agree with declared denominators;
- no evidence row is silently orphaned, and no required check is left without its required evidence;
- exclusions and NOT_APPLICABLE decisions cite an approved rule and remain visible;
- source-mode-specific evidence is not substituted for another mode without an approved mapping;
- a report cannot claim independent verification when evidence or logic shares an unresolved common-mode dependency.

These are proposed proof obligations, not a selected implementation design.

## 6. Relevant domain-specific coverage risks

Coverage needs to preserve the already identified distinctions:
- five asset contexts and their source-specific boundaries;
- Phase 3 candidate lifecycle events, including the unresolved finalized-cluster scope;
- Phase 3 15-minute manifests and 4-hour aggregation from 16 constituent 15-minute rows;
- other phase 4-hour and daily contexts built from their declared 1-minute constituents;
- historical CSV, REST bridge, and WebSocket evidence as distinct source modes;
- event time, receipt time, response time, and store time as distinct clocks;
- ledger cursor, route cursor, source event identity, candle identity, manifest digest, checkpoint digest, and trust-anchor identity as separate domains.

A count of normalized candles alone cannot prove source completeness, causal continuity, or lifecycle coverage. Missing constituents, gaps, revisions, overlaps, and source transitions must remain represented rather than hidden by aggregate totals.

## 7. Adversarial scenarios for later acceptance

The future acceptance contract should define expected outcomes for:
1. A required evidence reference is absent, unresolved, or points to the wrong object.
2. The digest is correct but the evidence belongs to another snapshot or source prefix.
3. A reference resolves but is semantically the wrong evidence type.
4. The same object is counted twice under different aliases.
5. A detailed evidence row is omitted while the summary count remains unchanged.
6. Summary totals disagree with per-check or per-scope rows.
7. A zero is substituted for unavailable or unmeasured coverage.
8. An exclusion is omitted from the denominator without an approved rule.
9. A subset of assets/phases is reported as full-scope coverage.
10. A historical or REST artifact is represented as live WS evidence.
11. Evidence is present but not actually consumed by the claimed check.
12. An evidence item is orphaned or a required check has no evidence mapping.
13. Report references are changed after finalization while summary counts remain intact.
14. A report combines evidence and counts from different snapshots.

These are proposed cases only; no tests or fixtures were created or run.

## 8. Blocker mapping

| Blocker | Evidence-reference and coverage dependency |
|---|---|
| B1 — identity, digest and source projections | Correctly preserve identity domains, digest semantics, and source projections. |
| B2 — genesis/empty-store initialization | Distinguish a verified empty state from absent evidence or an omitted inventory. |
| B3 — durability ambiguity recovery | Evidence counts and references must not imply persistence beyond what was established. |
| B4 — capacity and retention | Missing, pruned, truncated, or excluded evidence must be reflected in coverage. |
| B5 — VPS filesystem and writer lock | Object/path identity and inventory completeness depend on target filesystem behavior. |
| B6 — independent verifier and report | Evidence applicability, coverage recomputation, and report binding are core obligations. |
| B7 — reconciliation and crash acceptance | Later acceptance must cover omissions, inconsistent summaries, and interrupted evidence capture. |

All B1–B7 remain **OPEN**. This review closes none of them.

## 9. Disposition

Evidence-reference integrity, semantic applicability, scope coverage, and support for a claim are separate questions. The report must expose their distinctions and make summary counts reproducible from the detailed evidence inventory. No evidence schema, denominator policy, exclusion rule, source-mode mapping, or acceptance threshold is selected.

No implementation, tests, fixtures, workflows, collector, VPS/runtime action, paper observation, exchange action, order/fill/PnL activity, destructive cleanup, or merge occurred. Canonical `price-action-v1` and its control documents remain untouched.

All B1–B7 remain OPEN.
