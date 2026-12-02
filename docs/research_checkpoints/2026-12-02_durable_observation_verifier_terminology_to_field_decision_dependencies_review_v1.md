# Durable observation verifier terminology-to-field and decision-dependency review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only review  
Status: candidate mapping; no terminology, schema or aggregation policy selected

## 1. Purpose and boundary

This pass traces the terminology inconsistencies identified by the prior consistency review to candidate report field groups and the owner decisions needed before schema work. Field names are illustrative semantic labels only; they are not a proposed frozen schema.

This review does not select source mode, reconciliation policy, status enums, aggregation precedence, mandatory scope, exclusions, or schema policy. It authorizes no implementation, tests, fixtures, workflows, collector, VPS/runtime inspection or writes, paper observation, exchange activity, gate promotion, merge, or canonical project-control changes.

All B1–B7 remain OPEN. The `detector-warmstart-v1` branch remains isolated; canonical `price-action-v1` is untouched.

## 2. Field ownership principle

Avoid one overloaded `status` field. Keep at least these semantic dimensions separate:

- **Check execution/result:** whether a named check ran and what it established.
- **Evidence availability/completeness:** whether required inputs or evidence exist and are complete.
- **Comparison outcome:** whether two identified things could be compared and what comparison found.
- **Finding/cause:** what discrepancy or limitation was observed, without asserting unsupported attribution.
- **Scope and coverage:** what was included, excluded, expected and observed.
- **Report lifecycle/integrity:** whether output is complete and internally consistent.
- **Overall disposition:** a derived summary under a named, approved policy—not an independently authored status.

The report outline, check-to-field mapping, and aggregation review already distinguish individual results, evidence dimensions and overall disposition. This pass makes that ownership explicit but does not freeze it.

## 3. Terminology-to-field mapping

| Terminology gap | Candidate field owner(s) | Meaning to preserve | Decision required before schema freeze |
|---|---|---|---|
| `POLICY_BLOCKED` vs `BLOCKED` | `check.execution_status`; `check.reason_code`; possibly `policy.evaluation_status` | Separate unavailable evidence/prerequisite from inability to determine obligations because policy is absent, conflicting or untrusted. | Decide whether policy-blocked is a distinct status or a reason subtype; define valid transitions and aggregation treatment. |
| `NOT_ASSESSED` vs `NOT_RUN` | `check.execution_status`; `check.assessment_coverage` | “Not attempted” differs from “attempted but could not assess a dimension.” | Define whether NOT_ASSESSED belongs to check status, dimension state, or reason; define when each is emitted. |
| `NOT_COMPARABLE` as finding vs check status | `comparison.status`; `finding.code`; `check.execution_status` | A comparison may be inapplicable/infeasible while the check itself did run and report that limitation. | Define comparison outcome vocabulary and its mapping to check result; avoid treating it as a global execution status by default. |
| `ABSENT` vs `UNAVAILABLE` | `evidence.availability`; `evidence.observation_method`; `evidence.reason` | “Confirmed absent” requires a bounded authoritative search; “unavailable” means absence was not established. | Define admissible proof of absence, search boundary/censoring, and whether missing access is unavailable or blocked. |
| Partial report vs finalized limited-scope verification | `report.lifecycle_status`; `report.declared_scope`; `report.overall_disposition` | Incomplete/interrupted output is not the same as a completed report whose scope is explicitly limited. | Approve finalization marker/protocol and allowed labels for limited-scope results; define whether any scoped PASS is permitted. |
| Raw coverage vs policy evaluation/exclusions | `scope.expected_counts`, `scope.observed_counts`, `scope.exclusions[]`; `policy.scope_evaluation` | Preserve raw numerator/denominator and exclusions separately from whether coverage satisfies policy. | Define mandatory scope, denominator construction, exclusion authority and policy versioning. |
| Report finalization vs evidence sufficiency | `report.lifecycle_status`; `report.integrity_status`; evidence/check fields; `report.overall_disposition` | A syntactically complete, finalized report can still be blocked, failed, or evidence-incomplete. | Define finalization/integrity criteria independently from evidence sufficiency and overall aggregation. |
| `FAIL` vs unresolved/unknown cause | `check.execution_status`; `finding.cause_attribution`; `finding.resolution_status` | A detected contradiction can be a failure while its cause remains unknown; lack of evidence is not itself proof of violation. | Define failure criteria, attribution vocabulary and treatment of concurrent external changes. |
| `NOT_APPLICABLE` vs excluded/omitted scope | `scope.exclusions[]`; `check.execution_status`; `policy.reference` | A valid policy-authorized N/A result differs from a missing row or silently omitted obligation. | Define who/what authorizes N/A, exact scope rule, and report requirements. |
| Agreement/disagreement vs reconciliation decision | `comparison.status`; `finding.code`; `reconciliation.policy_ref`; `finding.resolution_status` | Observed source conflict is evidence; choosing authority or resolving it is a separate policy action. | Define source-mode contract, identity tuple, conflict classes and permitted disposition; do not infer reconciliation from comparison alone. |

### Candidate report field groups

These groups are a traceability aid only:

- `check.execution_status`, `check.reason_code`, `check.dependencies[]`
- `evidence.availability`, `evidence.completeness`, `evidence.reference`, `evidence.search_boundary`
- `comparison.status`, `comparison.contract_ref`, `comparison.expected`, `comparison.observed`
- `finding.code`, `finding.cause_attribution`, `finding.resolution_status`, `finding.policy_ref`
- `scope.expected_counts`, `scope.observed_counts`, `scope.exclusions[]`, `scope.coverage_status`
- `report.lifecycle_status`, `report.integrity_status`, `report.overall_disposition`, `report.policy_version`

No exact field names, types, cardinalities or enum values are approved here.

## 4. Minimum decisions before schema work

The minimum semantic decisions to unblock a meaningful schema draft are:

1. **Obligation scope:** required check set, declared scope, denominator rules, and authority for exclusions/N/A.
2. **Status ownership and vocabulary:** which states belong to check execution, evidence availability, comparison, finding resolution, report lifecycle and overall disposition; define BLOCKED/POLICY_BLOCKED and NOT_RUN/NOT_ASSESSED.
3. **Absence and incompleteness proof:** authoritative search boundaries, source-end/censoring semantics, and how unavailable evidence differs from confirmed absence.
4. **Aggregation invariants:** mandatory-check treatment, mixed outcomes precedence, dependency propagation, and explicit no-PASS conditions. Preserve all child results regardless of summary.
5. **Limited-scope semantics:** whether a scoped acceptance is allowed, its exact label, and guardrails preventing it from being represented as full-store/durable-store acceptance.
6. **Report lifecycle/integrity:** what makes a report finalized, how interrupted output is marked, and how report integrity is distinguished from evidence sufficiency and attestation.
7. **Comparison/reconciliation contract:** admitted source modes, identity/digest domains, comparison eligibility, conflict categories and whether/how a separate policy resolves them.
8. **Policy authority/versioning:** policy identifiers, versions, provenance and what happens when policy is absent, conflicting or untrusted.

These are decision dependencies, not decisions made by this document.

## 5. Recommended sequence (non-binding)

1. Owner resolves the semantic questions above, without drafting implementation.
2. Document the vocabulary and field ownership in a reviewed contract.
3. Only then draft schema types, requiredness, cardinalities, enum values, versioning and canonical serialization.
4. Independently review schema-to-check inventory and no-PASS invariants.
5. Implementation and acceptance work remain separately gated; this review does not authorize them.

## 6. Blocker relationship

- **B1:** source identity, digest projections and comparison eligibility affect comparison and reconciliation fields.
- **B2:** genesis and trusted ancestry affect evidence availability and ancestry-check results.
- **B3:** durability ambiguity affects evidence/dimension states and cannot be normalized into confirmed commit.
- **B4:** capacity limits affect completeness, unavailable evidence and coverage denominators.
- **B5:** target filesystem/lock proof affects durability evidence.
- **B6:** independent verifier, report lifecycle, schema and aggregation contract remain unaccepted.
- **B7:** reconciliation and crash-suite evidence remain unaccepted.

All B1–B7 remain OPEN.

## 7. Disposition

D0 terminology-to-field traceability review only. No enum, source mode, reconciliation policy, mandatory scope, exclusion rule, aggregation precedence or schema policy selected. No implementation, tests, fixtures, workflows, collector, VPS/runtime activity, paper observation, exchange/orders/fills/PnL, gate promotion or merge performed. Canonical `price-action-v1` remains untouched.
