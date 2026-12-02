# Durable-observation verifier disagreement scope and provenance coverage review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only review  
Status: coverage review; no source or reconciliation policy selected

## Purpose and boundary

Review whether the proposed source-disagreement finding model can retain scope and provenance across the five asset contexts and Phase 3 lifecycle evidence. This identifies representation requirements and open gaps only.

No implementation, tests, fixtures, workflows, collector, VPS/runtime operation, paper observation, exchange/trading action, merge, or canonical `price-action-v1` change is authorized or performed. All B1–B7 remain OPEN.

## Scope must be multidimensional

A finding should not use one overloaded “scope” string. The report model should be able to distinguish, when applicable:

- asset and instrument identity;
- research phase and route/lifecycle family;
- source mode and source-native identity domain;
- timeframe/granularity and interval boundaries;
- event time, receipt time, response time, and store time;
- exact evidence population and snapshot/prefix boundary;
- field path, units, projection/normalization version;
- coverage disposition (observed, absent, excluded under rule, unresolved, incomplete).

A field may be inapplicable to a particular evidence type, but omission should be distinguishable from unknown, unavailable, or not assessed. This review does not select an applicability policy.

## Five-asset coverage

The model must retain separate evidence and findings for BTC, ETH, SOL, DOGE, and AVAX. An aggregate count must be reproducible from asset-level rows and must not conceal:
- an asset with no evidence;
- an asset whose source mode differs;
- asset-specific gaps, revisions, or conflicts;
- instrument identity differences (for example spot versus swap);
- a partial asset population presented as full five-asset coverage.

If evidence is shared or reused, report both the unique evidence identity and the asset-specific use/reference. Do not assume a source object applies to all assets based on a common filename or normalized value.

## Phase/lifecycle coverage

### Phase 1, 2, 4, and 5 contexts
For the unified 4H contexts built from 240 one-minute constituents, retain the constituent set or an independently resolvable immutable reference to it, ordering, interval boundary, instrument, source mode, and projection contract. Daily context requires its 1,440 one-minute constituent scope. An aggregate digest alone cannot explain which constituents disagreed or were absent.

### Phase 3
Represent lifecycle evidence separately rather than collapsing it into a candle-only row. The finding model must be able to refer to:
- candidate identity and lifecycle event family;
- source event identity and source row references;
- event/receipt time domains;
- 15-minute manifest and its 15 one-minute constituents;
- 4H context built from 16 15-minute rows;
- 13-bar context and its currently unresolved constituent-reference gap;
- pending candidate state and downstream projection(s);
- whether `candidate_cluster_finalized` is in or out of approved scope (currently unresolved).

Do not infer that a candle disagreement explains a lifecycle disagreement, or that a matching aggregate proves lifecycle completeness.

## Cross-source and cross-scope representation cases

The model should preserve these distinctions:

1. Same normalized candle, different native records: separate provenance and native IDs; report the projection relation without collapsing evidence.
2. One asset matches while another has a gap: per-asset result and aggregate coverage remain distinguishable.
3. Same timestamp label, different timeframe or clock domain: mark not comparable unless a contract establishes equivalence.
4. A source transition occurs within an aggregate context: retain constituent-level source mode and transition boundary.
5. A Phase 3 event refers to a candle that is present but not uniquely resolvable: report reference resolution failure, not value agreement.
6. A 4H/daily digest differs: expose constituent-level evidence and coverage before attributing cause.
7. Missing 13-bar constituents: report the unresolved mapping rather than treating the context digest as complete provenance.
8. Finalized-cluster event appears: preserve its native evidence and scope while inclusion policy remains unresolved.

## Candidate scope/provenance completeness checks

For each finding and each report summary, a later contract should be able to answer:

- Which exact asset/instrument and phase/route does this apply to?
- Which source-native records and source modes support each side?
- Which interval boundaries, granularity, and clock domains are being compared?
- Which normalization/projection contract makes the comparison valid?
- What population was expected, observed, absent, excluded, or unresolved?
- Which constituents or lifecycle events are implicated?
- Which downstream contexts/checks are affected?
- Can all aggregate counts be recomputed from the detailed records?
- Is the evidence from the same declared snapshot and source prefix?
- Is a field omitted because it is inapplicable, unknown, or unavailable?

These are report proof obligations, not a selected schema or acceptance threshold.

## Open gaps and dependencies

- Exact per-constituent provenance for all context types is not established.
- Phase 3 13-bar constituent references remain unresolved.
- Source-mode admission and cross-mode comparability are not selected.
- Finalized-cluster scope remains unresolved.
- Required asset/phase denominator and permitted exclusions are not approved.
- Report schema and stable finding identifiers are not frozen.
- Source authenticity and independent trust anchors remain unresolved.

## B1–B7 status

- **B1 — OPEN:** distinct source, instrument, event, constituent, and projection identities.
- **B2 — OPEN:** absent asset/source evidence cannot imply verified empty genesis or full coverage.
- **B3 — OPEN:** ambiguous durability must remain distinct from missing source coverage.
- **B4 — OPEN:** truncation/retention loss must be reflected at asset, phase, and constituent scope.
- **B5 — OPEN:** filesystem evidence does not establish source or scope authority.
- **B6 — OPEN:** independent verifier/report must preserve multidimensional scope, provenance, and coverage.
- **B7 — OPEN:** eventual acceptance must exercise cross-asset, lifecycle, and interruption cases; no tests authorized here.

## Disposition

The proposed finding fields can express the needed distinctions only if scope is multidimensional and source-native provenance remains linked at constituent and lifecycle level. Current gaps prevent asserting complete coverage across all five assets and phases. No source winner, normalization, lifecycle inclusion, or reconciliation policy is chosen.

Documentation-only review on `detector-warmstart-v1`; canonical `price-action-v1` remains untouched.
