# Durable observation verifier D0 decision-dependency consistency audit v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only cross-review  
Status: audit findings; no decisions selected

## 1. Scope and boundary

Cross-reviewed the current terminology-to-field decision-dependency review, check-to-report field mapping, and overall-disposition aggregation review. This audit identifies overlap, ordering dependencies, and wording that could be misread as settled policy. It does not approve vocabulary, schema, source mode, reconciliation, mandatory scope, exclusions, or aggregation precedence.

No implementation, tests, fixtures, workflows, collector, VPS/runtime inspection or writes, paper observation, exchange activity, gate promotion, merge, or canonical project-control changes were performed or authorized. All B1–B7 remain OPEN. Canonical `price-action-v1` remains untouched.

## 2. Findings

### A. Policy-blocked terminology is not yet normalized

The check-to-report mapping lists `POLICY_BLOCKED` among candidate result values; the aggregation review uses `BLOCKED/POLICY_BLOCKED` when mandatory scope cannot be resolved; the terminology review explicitly leaves distinct-status versus reason-subtype unresolved.

**Risk:** a schema draft could accidentally treat these as equivalent in one section and distinct in another.

**Required follow-up:** owner decision on status ownership, distinction and aggregation semantics before enum/schema freeze. Until then, preserve both terms as unresolved vocabulary, not interchangeable approved values.

### B. “Not assessed” has multiple possible owners

The terminology review distinguishes attempted-but-unassessable from not attempted. The aggregation review currently names `NOT_RUN` for skipped checks and separately carries evidence-dimension states such as `NOT_ASSESSED`.

**Risk:** a report could encode the same condition as a check status in one place and a dimension state in another, or imply an attempt occurred when it did not.

**Required follow-up:** define the semantic owner and mapping before schema drafting; keep execution history separate from dimension assessment.

### C. Absence, unavailable evidence, and blocked checks need a shared proof boundary

The terminology review requires bounded authoritative search to support confirmed absence. The mapping also uses presence/limitation fields and source interval/censoring gaps; aggregation treats missing required authority/input as blocked.

**Risk:** “zero matches” could be emitted as confirmed absence without proving the search boundary, or inaccessible data could be mislabeled absent.

**Required follow-up:** specify search boundary, completeness/censoring, access failure, and evidence sufficiency together. This is upstream of status mapping and source coverage fields.

### D. Report completion and verification scope are separate axes but not yet a named contract

The mapping requires interrupted output not to appear as completed PASS. The aggregation review requires a finalization marker and says limited-scope PASS, if allowed, must be explicitly named. The terminology review maps lifecycle, declared scope, integrity and overall disposition separately.

**Risk:** “finalized” could be mistaken for “verified,” or a scoped result could be presented as full-store acceptance.

**Required follow-up:** define report lifecycle states, scope labels, integrity criteria, and the allowed relationship to overall disposition as separate concepts.

### E. Coverage arithmetic and policy satisfaction are distinct

The mapping asks for expected/observed denominators and explicit omissions. The terminology review separates raw counts/exclusions from policy evaluation. The aggregation review leaves optional-scope handling unresolved.

**Risk:** raw coverage could be mistaken for acceptable coverage, or exclusions could silently shrink the denominator.

**Required follow-up:** decide mandatory scope, denominator construction, exclusion authority, and policy version before defining coverage status or overall aggregation.

### F. Aggregation review contains a candidate precedence, not a settled rule

The aggregation document proposes FAIL, then BLOCKED, then NOT_RUN, then PASS for mandatory checks, while explicitly requiring owner approval. The terminology review correctly leaves precedence open.

**Risk:** implementation or schema consumers could treat the illustrative order as normative.

**Required follow-up:** retain explicit “candidate only” labeling; no schema or implementation should encode this precedence before owner approval. No-PASS protections remain candidate invariants pending policy acceptance.

### G. Source comparison and reconciliation must remain separate

The mapping preserves identity, digest, canonicalization and comparison evidence. The terminology review says source disagreement is an observation, while authority selection/reconciliation is a separate policy decision. Prior source-mode reviews leave mode unresolved.

**Risk:** a comparison result could be reported as a reconciliation decision, or an identity match could imply source authenticity.

**Required follow-up:** settle admitted source modes, identity tuple and provenance/authority contract before defining comparison eligibility and resolution fields.

## 3. Dependency order exposed by the cross-review

The documents imply this non-binding ordering:

1. Decide source authority/mode, identity domains, and proof boundaries for absence/completeness.
2. Decide declared/mandatory scope, denominator rules, and exclusion/N/A authority.
3. Decide status ownership and vocabulary across execution, evidence, comparison, finding, lifecycle and overall disposition.
4. Decide aggregation invariants, dependency propagation, and limited-scope semantics.
5. Define report lifecycle/finalization and integrity independently from evidence sufficiency and attestation.
6. Draft and review the field contract, then schema types/enums/cardinality/versioning/canonicalization.

This is an ordering observation only; it does not authorize or select any decision.

## 4. Duplicate decision clusters to consolidate later

For future owner review, these recurring questions can be tracked as clusters rather than repeatedly restated:

- **Authority and comparison:** source modes, source authenticity, identity tuple, digest projections, comparison eligibility, conflict resolution.
- **Scope and coverage:** required checks, expected denominators, exclusions, N/A authority, limited-scope labels.
- **Status semantics:** BLOCKED/POLICY_BLOCKED, NOT_RUN/NOT_ASSESSED, NOT_COMPARABLE, ABSENT/UNAVAILABLE, FAIL versus unknown cause.
- **Aggregation:** mixed-result precedence, dependency propagation, cross-dimension no-PASS conditions, optional checks.
- **Report lifecycle/trust:** partial/finalized distinction, integrity, attestation, policy/version provenance.
- **Evidence capture:** stable snapshot/root boundary, absence proof, non-mutation coverage, durability classification.

Consolidation must preserve each original question and its blocker links; it must not silently close or downgrade any item.

## 5. Blocker status and disposition

No blocker is closed or changed by this audit:

- B1 — OPEN
- B2 — OPEN
- B3 — OPEN
- B4 — OPEN
- B5 — OPEN
- B6 — OPEN
- B7 — OPEN

D0 cross-review only. No tests/workflows/runtime were run. No source mode, enum, scope, exclusion, precedence, schema, or reconciliation policy selected. Canonical `price-action-v1` remains untouched.
