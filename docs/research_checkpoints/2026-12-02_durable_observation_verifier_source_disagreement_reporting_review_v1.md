# Durable-observation verifier source-disagreement reporting review v1

**Review class:** D0 documentation-only source review  
**Scope:** Verifier/report semantics for preserving disagreements among evidence sources  
**Branch:** `detector-warmstart-v1`  
**Status:** Review only; no reconciliation policy selected

## Purpose

Specify the questions a verifier report must keep distinct when source evidence disagrees. This review does not choose source authority, normalization, conflict resolution, or acceptance policy. It does not amend canonical Price Action controls or gate status.

## Core reporting separation

A report should preserve, as distinct objects or fields:

1. Source-native evidence and its stable source identity/reference.
2. Source mode and provenance, including acquisition/receipt context where available.
3. Any normalized or canonical projection, with its contract and version.
4. The comparison relation and whether the compared records are contractually comparable.
5. The observed disagreement category, its scope, and evidence references.
6. Cause attribution, if independently supported; otherwise explicitly unknown.
7. Resolution/policy disposition; unresolved unless an authorized policy exists.
8. Downstream checks and coverage claims affected.

A normalized match must not collapse or replace distinct source-native evidence. A disagreement must not, by itself, be labelled corruption, source failure, or proof that one source is untrustworthy.

## Candidate disagreement categories

These are reporting categories, not a ranking or policy:

- Exact byte duplicate/replay.
- Semantic duplicate under a named, versioned normalization contract.
- Overlap agreement, with compared scope stated.
- Field-value disagreement (for example open/high/low/close/volume).
- Coverage gap or one-sided absence.
- Incompatible granularity, interval boundary, instrument identity, units, or schema.
- Event-time, receipt-time, response-time, or store-time ordering difference.
- Revision/correction or conflicting versions of a record.
- Source-mode transition or overlap disagreement.
- Missing, ambiguous, or unsupported provenance/normalization.
- Incomplete, truncated, or otherwise unusable evidence.
- Unknown/unclassifiable.

Do not silently overwrite, select a winner, average, synthesize, deduplicate semantically, interpolate, or turn missing values into zero. No such operation is authorized by this review.

## Comparability guard

Compare a field only where an approved contract establishes compatible identity, units, granularity, interval boundaries, time domain, and normalization version. Otherwise report **not comparable** with the reason; do not manufacture a mismatch or agreement.

Keep event time, receipt time, REST response time, and durable-store time distinct. Same timestamp labels do not establish the same time domain. Exact-byte equality and semantic equality are separate relations.

Overlap agreement is evidence only for the overlap actually observed. It does not establish source authenticity, completeness, or agreement outside that scope. A mismatch may arise from scope, version, timestamp interpretation, canonicalization, source mode, revision, or differing values; cause remains unknown unless supported.

## Minimum per-disagreement record

The verifier/report design should be able to express:

- Stable disagreement/reference ID.
- Source identities, source modes, and native evidence references or digests.
- Asset/instrument and relevant interval or time range, with time domains named.
- Field path(s), observed values or safe evidence references, and units.
- Comparison/normalization contract and version, if any.
- Comparability status and reason.
- Category and evidence supporting that classification.
- Coverage/scope represented and any missing side or incomplete evidence.
- Cause attribution status (supported / unknown / not assessed).
- Resolution status (unresolved unless an authorized policy governs it), with policy reference if applicable.
- Downstream checks, reconstructed projections, and claims affected.

Reports should retain enough detail to reproduce the comparison without replacing the original evidence. If sensitive or oversized values are omitted, provide stable references and explain the omission.

## Required case coverage for design review

The report design should be reviewed against at least:

- Different raw records yielding the same normalized candle.
- Disagreement in close/high/low/volume or other projected fields.
- Same apparent timestamp but different interval/granularity or time domain.
- Exact-byte duplicate versus semantic duplicate.
- A gap or a record present in only one source.
- Source transition with overlapping and non-overlapping intervals.
- A revision/correction and multiple versions.
- Missing provenance or unsupported normalization.
- Truncated input or incomplete pagination/coverage.
- A source-native record that cannot be mapped to the canonical projection.

For each case, preserve the observed evidence, comparability decision, coverage impact, and unresolved disposition. Do not infer a resolution from the category name.

## Verifier disposition implications

Conflict existence, cause attribution, and policy disposition are separate conclusions. A verifier may report a disagreement without deciding which source is authoritative. If required reconciliation is unresolved, blocked, or not assessed, the overall result must not be represented as PASS. PASS/FAIL/BLOCKED/NOT_RUN and policy-authorized NOT_APPLICABLE remain distinct; a partial report must not imply completed verification.

A report must also distinguish:
- evidence disagreement from verifier/input mutation;
- a missing record from a zero-valued record;
- an observed overlap from complete coverage;
- structural consistency from source authenticity;
- a resolved technical comparison from an approved policy disposition.

## B1–B7 dependency map

All blockers remain **OPEN**; this review closes none.

- **B1 identity, digest and source projections:** disagreement records need separate native identities and projection/version references.
- **B2 empty-store genesis:** a missing source or empty evidence set cannot be treated as proof of valid genesis or complete coverage.
- **B3 durability ambiguity recovery:** preserve disagreement evidence and recovery state; do not infer a winner after ambiguous writes.
- **B4 capacity and retention:** evidence truncation/omission must be explicit and must not appear as complete comparison.
- **B5 VPS filesystem and lock:** operational consistency does not resolve source disagreement or establish authority.
- **B6 independent verifier/report:** primary dependency; preserve comparability, evidence references, scope, coverage, unresolved status, and report completion.
- **B7 reconciliation and crash suite:** eventual cases should test disagreement preservation and interruption/report lifecycle, but this document authorizes no tests.

## Open decisions (not selected here)

- Which source modes are admitted and under what source authority.
- Which normalization/comparability contracts and versions are approved.
- Whether and how any disagreement can be resolved, and by whom.
- What unresolved categories block which claims or checks.
- Report schema, stable identifiers, retention, and evidence-access controls.
- Independent trust anchors and verifier independence requirements.

## Boundary and next step

This is a documentation-only review on `detector-warmstart-v1`. No implementation, tests, workflow, collector, runtime/VPS operation, paper observation, exchange action, gate promotion, or canonical `price-action-v1` change was performed or authorized. The next bounded review may map disagreement records to existing verifier check/report fields and identify representation gaps, without selecting policy.
