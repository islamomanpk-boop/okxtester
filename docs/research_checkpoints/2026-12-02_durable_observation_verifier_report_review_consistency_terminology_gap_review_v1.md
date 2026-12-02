# Durable-observation verifier report-review consistency and terminology gap review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only consistency review  
Status: wording/contract gaps identified; no policy selected

## Purpose and boundary

Cross-check the report-completion, overall-disposition aggregation, incomplete-evidence, and source-disagreement reviews for terminology or wording that could accidentally imply a settled policy. This review records consistency and clarification needs only.

No implementation, tests, fixtures, workflows, collector, VPS/runtime operation, paper observation, exchange/trading action, merge, or canonical `price-action-v1` change is authorized or performed. All B1–B7 remain OPEN.

## Consistent principles

The reviewed documents consistently require:
- report lifecycle/completeness to remain distinct from verification disposition;
- per-check results and evidence dimensions to remain visible;
- no overall PASS when required evidence/checks are unresolved or incomplete;
- NOT_APPLICABLE only when explicitly authorized by a frozen policy;
- coverage counts to be reproducible from detailed scope/evidence records;
- source disagreement, cause attribution, and resolution policy to remain separate;
- no source authority, normalization, or reconciliation rule selected in these reviews.

The overall-disposition document labels its precedence and no-PASS conditions as candidate proposals, and explicitly leaves mandatory scope, precedence, and policy to owner approval. The incomplete-evidence and disagreement reviews do not contradict that: they require unresolved states to remain visible and prohibit guessing an aggregation rule.

## Terminology and representation gaps

### 1. Primary check status versus evidence/finding state
The check-to-report mapping lists candidate statuses including `POLICY_BLOCKED`, while the overall-disposition review's primary result set is PASS / FAIL / BLOCKED / NOT_RUN / NOT_APPLICABLE. The report outline uses PASS / FAIL / BLOCKED / NOT_RUN and policy-authorized NOT_APPLICABLE.

**Gap:** `POLICY_BLOCKED` is not consistently defined as a distinct primary status versus a reason/subtype of BLOCKED. No choice is made here.

### 2. NOT_RUN versus NOT_ASSESSED
The incomplete-evidence review uses NOT_ASSESSED for evidence/finding classification; the aggregation review uses NOT_RUN for a check that was not attempted.

**Clarification needed:** Keep these on separate dimensions. “Not assessed” may describe a particular evidence or cause-attribution question even if a check ran; “not run” describes execution. Do not merge them into one status.

### 3. ABSENT versus UNAVAILABLE
The incomplete-evidence review distinguishes ABSENT (not found within a stated search boundary) from UNAVAILABLE (retrieval/access failed, so absence is not established).

**Clarification needed:** A report must state the search boundary and avoid converting access failure into an absence finding. No denominator or disposition rule is selected.

### 4. NOT_COMPARABLE versus check status
The disagreement and incomplete-evidence reviews treat NOT_COMPARABLE as a comparison/finding state, not proof of agreement. The aggregation review has no explicit primary check status for a completed comparison that is not contractually comparable.

**Gap:** The future schema must say whether this is a finding/result dimension, a check outcome, or both under distinct fields. It must not be silently encoded as PASS, FAIL, NOT_RUN, or NOT_APPLICABLE.

### 5. Partial report versus partial-scope verification
The report-completion review uses partial/incomplete for lifecycle state; the aggregation review allows a hypothetical limited-scope PASS only if explicitly named and approved.

**Clarification needed:** Distinguish an incomplete report from a finalized report that verifies an explicitly authorized subset. Neither should be mislabeled as full-scope PASS. No limited-scope acceptance is approved.

### 6. Candidate aggregation language
The aggregation review proposes a candidate precedence for mixed mandatory outcomes and candidate no-PASS invariants. Other reviews say overall mapping remains unresolved.

**Consistency disposition:** These are compatible only while the precedence remains clearly marked as a proposal, not an operative rule. Future summaries must not present the candidate order as approved policy. The hard safety invariant common to the documents is: unresolved required obligations cannot yield PASS.

### 7. “Complete coverage” versus “all required obligations satisfied”
The coverage review prohibits combining categories into a covered numerator without approved policy. The aggregation review allows valid policy-authorized NOT_APPLICABLE to satisfy an obligation.

**Clarification needed:** Report raw coverage categories separately from policy evaluation. A policy-authorized exclusion may satisfy an obligation for a declared scope, but must not be counted as observed evidence or erase excluded-scope totals.

### 8. Report integrity, evidence sufficiency, and finalization
The report-completion review requires durable finalization and binding to exact inputs; the coverage review requires semantic applicability and coverage; the disagreement review requires evidence references and unresolved disposition.

**Clarification needed:** These are separate validation layers. A report checksum/finalization marker cannot substitute for evidence sufficiency, and complete evidence cannot substitute for successful report finalization.

## Suggested neutral terminology matrix

This matrix is descriptive and does not define enums:

| Question | Keep it separate from |
|---|---|
| Did the check execute? | Evidence availability, comparison result, report lifecycle |
| Was evidence found/retrieved? | Whether it is complete or usable |
| Is the evidence comparable? | Whether values agree |
| What relation was observed? | Cause attribution or resolution |
| Is scope covered? | Whether an exclusion is authorized |
| Is the report finalized? | Whether checks passed |
| What is the overall disposition? | Individual findings and evidence-dimension states |

## B1–B7 status

- **B1 — OPEN:** identity and projection distinctions remain prerequisites for status/evidence interpretation.
- **B2 — OPEN:** absent evidence remains distinct from verified empty genesis.
- **B3 — OPEN:** durability ambiguity remains distinct from report lifecycle and source evidence state.
- **B4 — OPEN:** incomplete/truncated evidence must remain visible in coverage and report status.
- **B5 — OPEN:** filesystem/access limitations can affect availability/finalization, not establish absence or source authority.
- **B6 — OPEN:** status vocabulary, report schema, coverage accounting, and aggregation need a consistent approved contract.
- **B7 — OPEN:** eventual acceptance must cover terminology edge cases and interrupted reports; no tests authorized here.

## Disposition

The reviewed documents are substantively aligned on non-PASS for unresolved required obligations and on separating lifecycle, execution, evidence, comparability, coverage, cause, and policy. The remaining consistency work is chiefly vocabulary/schema alignment: `POLICY_BLOCKED`, `NOT_ASSESSED`, `NOT_RUN`, `NOT_COMPARABLE`, absence/unavailability, and partial-scope versus partial-report need distinct definitions.

No status enum, precedence, mandatory scope, exclusion rule, or source/reconciliation policy is selected. Documentation-only review on `detector-warmstart-v1`; canonical `price-action-v1` remains untouched.
