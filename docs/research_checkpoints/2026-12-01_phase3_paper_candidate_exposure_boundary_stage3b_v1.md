# Stage 3B — Candidate-to-exposure boundary review

Date: 2026-12-01  
Branch: `paper-trading-v1`

## Finding

The prospective candidate portfolio engine emits observation-only candidate
ledger events. The Stage 3A order protocol and Stage 3B risk/concurrency checks
are separate modules; no approved bridge from candidate events to positions
exists. The new boundary module is an explicit validation seam, not a runtime
integration into the candidate engine.

## Boundary contract

`src/phase3_paper_candidate_exposure_boundary_v1.py` requires each candidate
to pass the frozen candidate-event validator, be ELIGIBLE with its exact
first-minute evidence, and have a FINALIZED overlap cluster. Every candidate
must have exactly one explicit exposure record. Asset, instrument, direction,
and overlap-cluster identity must match the candidate evidence exactly.
Duplicate or missing bindings and mismatches block the complete batch.

The supplied exposure record must already contain explicit risk and gross
exposure fractions and a matching policy version. The boundary does not derive
or size these values. It passes the complete set to the independent concurrency
validator and calls the existing Stage 3B readiness guard.

## Safety and scope

Even a valid candidate/exposure binding remains
`BLOCKED_REQUIRES_SEPARATE_POLICY_APPROVAL`. The current risk guard always
reports NOT_APPROVED; sizing and order emission remain false. The boundary
does not create intents, fills, PnL, network requests, or candidate-engine
side effects. Unit tests mock only the upstream candidate schema validator
where needed to isolate boundary behaviour; a separate test confirms schema
validation is mandatory when not mocked.

No capture runtime, paper observation, or exchange interaction was started.
