# Durable-observation verifier incomplete-evidence disposition and coverage review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only review  
Status: disposition/coverage requirements; no policy selected

## Purpose and boundary

Review how incomplete, unavailable, unsupported, or not-comparable findings should be represented in report-level coverage and disposition. This is a requirements review only; it does not select thresholds, scope rules, source authority, or reconciliation outcomes.

No implementation, tests, fixtures, workflows, collector, VPS/runtime operation, paper observation, exchange/trading action, merge, or canonical `price-action-v1` change is authorized or performed. All B1–B7 remain OPEN.

## Keep distinct dimensions

A finding/report should not compress these independent questions into one status:

1. **Evidence availability:** present, absent, inaccessible, truncated, or unknown.
2. **Input/snapshot integrity:** verified, mismatch, unstable, or not assessed.
3. **Comparability:** comparable under a named contract, not comparable, or not assessed.
4. **Coverage:** complete for declared scope, partial, excluded by an approved rule, or unknown.
5. **Check execution:** completed, not run, interrupted, or blocked.
6. **Observed result:** agreement, disagreement, or no comparison possible.
7. **Cause attribution:** supported, unknown, or not assessed.
8. **Policy disposition:** authorized resolution, unresolved, or no applicable policy established.
9. **Report lifecycle:** complete, partial, stale, or invalid.

These dimensions may inform one another, but must not be substituted for one another. For example, a completed check can correctly report “not comparable”; that is not agreement. An unavailable source is not a zero-valued record. A partial report is not a completed report with fewer findings.

## Candidate evidence/coverage states

The following labels are descriptive candidates, not a frozen enum:

- **PRESENT_AND_USABLE:** evidence resolved and usable for the stated check.
- **ABSENT:** expected evidence not found, with search boundary stated.
- **UNAVAILABLE:** access or retrieval failed; absence is not established.
- **INCOMPLETE/TRUNCATED:** evidence exists but does not cover its declared boundary.
- **NOT_COMPARABLE:** required comparability contract is absent or fields/time domains are incompatible.
- **NOT_ASSESSED:** no check was performed or evidence is insufficient to classify.
- **EXCLUDED:** only with a cited, authorized scope rule and visible excluded count.
- **UNKNOWN:** evidence cannot support a more specific classification.

A later schema may choose different names, but it should preserve these semantic distinctions. “Not applicable” must not be used merely because evidence is missing or difficult to resolve.

## Coverage accounting and aggregation

A report should state its declared required scope and derive coverage from detailed scope-unit dispositions. Candidate accounting:

- Expected population and its authority/contract.
- Observed usable population.
- Missing, unavailable, incomplete, not-comparable, excluded, and unresolved populations separately.
- Unit of count (asset, instrument, row, event, constituent, interval, check, or finding).
- Exact inclusion/exclusion rule and scope boundary.
- Detailed rows sufficient to recompute every summary.
- Snapshot/run identity binding all counts and references.

Do not combine categories into a single “covered” numerator unless a future approved policy defines that aggregation. Do not infer a denominator from records that happened to arrive. Do not treat overlapping evidence references as extra population units, nor silently deduplicate distinct native records.

For the five asset contexts, an aggregate must not hide an asset with absent or incomplete evidence. For phase/lifecycle scope, a candle count cannot stand in for lifecycle event coverage or constituent provenance. A source-mode transition must retain per-constituent provenance and boundary.

## Report-level disposition implications

The verifier can report a precise finding such as “not comparable: clock domains differ” without selecting a winner. It should separately state whether that finding affects required coverage and which checks/claims depend on it.

Until an authorized policy defines aggregation:
- unresolved required evidence or reconciliation must not be represented as overall PASS;
- not-comparable is not agreement and cannot satisfy a comparison obligation;
- unknown or unavailable coverage cannot be silently counted as complete;
- excluded scope cannot be omitted from totals without a cited rule;
- NOT_RUN, BLOCKED, partial, and interrupted states remain visible;
- a report-level disposition must be reproducible from child checks and scope-unit records.

This review does not decide whether any category should yield FAIL, BLOCKED, or another overall status. It records that the rule is unresolved and must not be guessed by the verifier.

## Adversarial cases for later specification

1. One asset's source is unavailable while the other four are complete.
2. A source file exists but is truncated before the declared end.
3. A candle is present but uses a different interval or clock domain.
4. Raw evidence differs while normalized projection agrees.
5. Two source records conflict, but authority policy is absent.
6. Phase 3 lifecycle event evidence is absent while candles are present.
7. A 4H/daily aggregate exists but one or more constituent references are unresolved.
8. A report marks a required check NOT_RUN yet summarizes PASS.
9. An exclusion changes the denominator without a policy reference.
10. The verifier is interrupted after emitting detailed findings but before finalization.
11. Summary counts are copied from a different snapshot.
12. Missing data is encoded as numeric zero or empty success-shaped output.

Expected behavior for these cases must be selected in a future authorized contract; this review only requires the distinctions to remain observable.

## B1–B7 status

- **B1 — OPEN:** identity and projection distinctions underpin comparability and evidence references.
- **B2 — OPEN:** absent evidence must not be confused with initialized empty genesis.
- **B3 — OPEN:** durability ambiguity is distinct from source absence or disagreement.
- **B4 — OPEN:** truncation, retention, and capacity loss must be explicit in coverage.
- **B5 — OPEN:** target filesystem/access limitations may make evidence unavailable, not prove absence.
- **B6 — OPEN:** independent verifier/report needs separate evidence, coverage, execution, and disposition dimensions.
- **B7 — OPEN:** eventual reconciliation/crash acceptance must test incomplete evidence and interrupted reporting; no tests authorized here.

## Disposition

The report requirements need independent evidence-availability, comparability, coverage, execution, observed-result, policy-disposition, and lifecycle dimensions. Their aggregation into an overall status remains an unresolved policy decision. No thresholds, source authority, exclusion rule, or PASS/FAIL mapping is selected.

Documentation-only review on `detector-warmstart-v1`; canonical `price-action-v1` remains untouched.
