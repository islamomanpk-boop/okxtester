# Durable observation verifier trust and independence requirements review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation and source review only  
Status: candidate trust requirements; no trust model or implementation selected

## 1. Purpose and boundary

This review asks what would make an eventual independent verifier trustworthy enough to report evidence about the durable-observation store, rather than merely repeating the store producer's own claims.

The key distinction is between:
- **integrity:** bytes and hashes are internally consistent;
- **authenticity:** an independently trusted authority binds the evidence to its origin and expected history;
- **independence:** the verifier's implementation, inputs, execution and report are sufficiently separated from the producer and from untrusted evidence;
- **reproducibility:** another reviewer can reproduce the verifier build and result from pinned inputs;
- **non-mutation:** the verifier cannot modify protected evidence and has evidence to support that claim.

No single self-hash establishes all five properties. A verifier report can be internally consistent and still be false if its program, inputs, trust anchors or execution environment are compromised.

This is a requirements review only. It selects no signature scheme, key custodian, build platform, independent reviewer, source-authority mode, implementation language, or deployment model. No code, tests, fixtures, workflows, collector, VPS, runtime, paper observation, exchange or trading action is authorized or performed.

## 2. Source basis

Reviewed current branch material:
- `docs/research_checkpoints/2026-12-02_durable_observation_verifier_overall_disposition_aggregation_review_v1.md` — blob `8617afa979503bfe8e6a237c43bdaa8723e2fb60`
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_architecture_map_v1.md` — current branch version reviewed
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md` — blob `89cd72cc0819954e46e90e268482bbe34a693b4c`
- `docs/research_checkpoints/2026-12-02_durable_observation_verifier_check_to_report_field_mapping_v1.md` — blob `f835b44a3eed9842482111a2824ccbf6cb0f19fe`
- `docs/research_checkpoints/2026-12-02_durable_observation_trusted_identity_rehashed_state_review_v1.md` — blob `f7e99e80614ca1049fbba38cea3b1a2136587797`

Existing reviews establish that current ledger/checkpoint hashes are self-contained integrity checks, not authenticity signatures; current replay is suffix-only; report self-hash is not external attestation; and the verifier independence model/permissible code reuse remains unresolved.

## 3. Threat model to make explicit

The future contract should state which of these threats it is intended to detect, mitigate, or explicitly exclude:

1. **Accidental corruption:** truncated, malformed, missing or damaged files.
2. **Producer defect:** source collector, ledger writer, checkpoint writer, envelope adapter or supervisor emits incorrect but well-formed data.
3. **Common-mode implementation error:** verifier imports the same faulty helper, canonicalizer, aggregation routine or state serializer as the producer.
4. **Evidence substitution or rewrite:** an actor replaces a ledger, checkpoint, source artifact or entire hash chain and recomputes self-hashes.
5. **Rollback/replay:** a previously valid but stale store generation or report is presented as current.
6. **Input race:** files change between inventory, verification and replay.
7. **Verifier compromise:** verifier code, dependencies, build artifact or runtime is modified.
8. **Trust-anchor compromise:** trusted keys, expected digests or policy references are substituted or controlled by the same party whose evidence is being checked.
9. **Report substitution:** a valid report is replaced, edited, replayed or presented without its exact input and verifier identity.
10. **Insider or operator error:** scope, exclusions, source modes or policy versions are changed without an auditable approval.

A verifier cannot prove protection against every threat merely by running offline. The accepted threat boundary and residual risks must be documented.

## 4. Candidate independence dimensions

### 4.1 Implementation independence

- Critical verification logic should be independently implemented or independently reviewed against a separately authored formal contract.
- Avoid importing producer functions for the very properties being checked: ledger canonicalization/hash calculation, source resolution, manifest construction, envelope identity, checkpoint state serialization, aggregation, replay and disposition calculation.
- Shared low-level libraries may be considered only when their scope is explicit, version-pinned and not the sole source of truth for a critical check.
- Where reuse is unavoidable, use independent golden vectors and a second implementation or hand-calculated reference vectors for critical byte/digest contracts.
- Record all shared modules, dependencies and common code ancestry. “Separate executable” does not mean independent if it calls the producer's validator.
- Full-prefix state reconstruction must not simply restore the checkpoint under review and then replay a suffix.

### 4.2 Build and artifact identity

- Pin verifier source repository, commit, tree/blob digests, dependency lockfile, compiler/interpreter/runtime version and build instructions.
- Produce a verifier build/artifact digest and include it in every report.
- Make the build reproducible or document precisely which build properties cannot be reproduced.
- Verify release artifacts against an independently held expected digest or signed release statement.
- Separate verifier release approval from the party operating the evidence collector, where feasible.
- A source commit string or self-reported version alone is not proof that the running binary corresponds to that source.

### 4.3 Runtime and privilege separation

- Run in a read-only view of the captured evidence; do not grant write access to the protected store.
- Separate output/report destination from the source root. The verifier must not create scratch files, caches, lock files or reports inside the protected evidence tree.
- Prefer a restricted, offline execution environment with explicit resource bounds and no exchange credentials or network requirement.
- Record runtime identity, effective permissions, mount/read-only state and relevant isolation boundary as evidence, not as unsupported assertions.
- If a snapshot or copy is required, its creation authority and source binding must be independently recorded; copying bytes does not itself make them authentic.
- A read-only mount limits accidental writes but does not prove input authenticity or protect against a compromised host/kernel.

### 4.4 Input and trust-anchor separation

- Trust anchors must be obtained through a channel independent of the evidence bundle being verified.
- A ledger cannot nominate its own trusted head; a checkpoint cannot nominate its own trusted root; a report cannot nominate its own verifier digest.
- Bind the run to explicit source-authority policy, genesis/head anchors, approved store identity, scope policy, verifier release identity and freshness/rollback context.
- Record the authority source, version, identity, validity interval, retrieval/approval evidence and any revocation or rotation state.
- If trust-anchor authority is absent, ambiguous, stale or supplied only by the untrusted store, the affected proof must be BLOCKED.
- Keep producer-provided metadata as claims to verify, not as authority.

### 4.5 Report authenticity and independent review

- Report SHA-256 is a content checksum only. It does not prove who produced the report or whether the verifier ran as claimed.
- If signed reports are later required, define signer identity, key custody, signing scope, canonical report bytes, key rotation/revocation, trusted time and independent verification of signatures.
- The report should bind exact input snapshot digests, store identity, source authority, policy/inventory/schema versions, verifier source/build identity, run identity, dimension states, per-check results and finalization state.
- Preserve raw report and evidence bundle immutably after the run under a separately approved retention policy.
- A separate reviewer should be able to reproduce the result from the same captured inputs and pinned verifier release, without relying on the original operator's summary.
- A second run of the same binary is useful repeatability evidence but is not equivalent to an independently implemented verifier.

## 5. Independence levels — candidate vocabulary

The following labels may help prevent overclaiming. They are proposed descriptions, not approved report enums:

| Level | Description | What it does not establish |
|---|---|---|
| L0 — producer self-check | Producer validates its own files and hashes. | Independent verification or authenticity. |
| L1 — separate process, shared logic | A separate command invokes producer validation/helpers. | Protection against common-mode producer defects. |
| L2 — separately implemented verifier | Critical checks are independently implemented against versioned contracts and golden vectors. | Trusted source origin, trusted build or trusted execution by itself. |
| L3 — independently built and anchored | L2 plus pinned/reproducible build, externally supplied trust anchors and independently bound report identity. | Host/kernel compromise or truth of upstream source claims beyond the authority contract. |
| L4 — independently reproduced and reviewed | L3 plus a separate reviewer/environment reproduces results and verifies report/evidence binding. | Threats explicitly outside the approved trust boundary. |

A future acceptance policy must identify which level is required for each claim. Do not describe current replay or current hash validation as L2/L3/L4.

## 6. Required report evidence

At minimum, a future report contract should distinguish:

| Evidence area | Candidate fields / proof |
|---|---|
| Verifier source | Repository, immutable commit/tree digest, source review reference, shared-code inventory |
| Build | Build recipe digest, dependency lock digest, toolchain versions, artifact digest, reproducibility result |
| Runtime | Runtime version, execution identity, effective permissions, read-only boundary evidence, network/credential policy |
| Trust anchors | Anchor IDs, authority/policy versions, source channel, approval evidence, validity/revocation/freshness result |
| Input binding | Store identity, stable snapshot ID, exact input path/size/raw digest inventory, source generation and head |
| Independence | Critical checks independently implemented, reused modules, independent vector/reproduction references, common-mode limitations |
| Report | Schema and policy versions, canonicalization ID, exact report digest, signature/attestation status if approved, finalization marker |
| Review | Independent reviewer identity/role, separate reproduction reference, discrepancies and disposition |

Missing evidence must not be filled with a boolean assertion such as `independent=true` or `trusted=true`.

## 7. Common-mode risks requiring special treatment

1. **Canonicalization:** independently reproduce envelope, ledger, journal and state-projection bytes. Preserve each version's exact Unicode/float/time behavior and golden vectors.
2. **Source resolver:** do not reuse the producer's resolver as the only verifier. Verify unique source rows, type/instrument/time/receipt constraints and constituent ordering independently.
3. **Aggregation:** recompute 15m/4H/daily and Phase 3 manifests from source rows; do not trust producer-supplied manifests or reuse the only aggregation implementation.
4. **Checkpoint restore:** reconstruct from approved genesis; do not rely on checkpoint restore as proof of checkpoint correctness.
5. **Disposition:** independently derive mandatory-scope and overall status from versioned policy; do not accept a producer-supplied overall PASS.
6. **Input capture:** capture one immutable set of bytes and ensure all checks consume that same set; avoid verify-then-reopen path races.
7. **Report generation:** bind check rows and dimensions to exact input/build/policy identities; incomplete or interrupted reports cannot finalize as PASS.

## 8. No-PASS and fail-closed requirements

Candidate rules:
- No trusted anchor or unresolved anchor authority means affected authenticity/genesis/head checks are BLOCKED.
- Verifier source/build identity not established means verifier-trust checks cannot PASS.
- Critical verification logic reused from the producer without an approved independence exception means the corresponding independence claim is BLOCKED.
- Any required input that changes or is read from inconsistent versions invalidates dependent results; no mixed-snapshot PASS.
- A self-hash without an external trust binding must never be reported as authenticity.
- A report checksum without an approved signer/anchor must never be reported as attestation.
- A separate process or separate repository alone must never be reported as implementation independence.
- Any required independent reproduction not performed remains NOT_RUN/BLOCKED, never PASS.
- All unresolved threat exclusions and common-mode risks remain visible in the final report.
- The overall disposition must follow the approved mandatory-scope policy and the no-PASS invariants from the aggregation review.

## 9. Decisions still open

1. Required independence level for each proof claim.
2. Which components must be independently implemented versus may be shared under exception.
3. Independent reviewer/owner and separation from collector operation.
4. Verifier repository, release authority, reproducible build and artifact distribution model.
5. Runtime isolation, read-only mount and network policy.
6. Trust-anchor authority, key custody, genesis/head freshness and rotation/revocation.
7. Whether report signing/attestation is required and who controls signing keys.
8. Threats explicitly excluded from the acceptance boundary.
9. Independent reproduction frequency and required second environment.
10. How legacy evidence/report versions are classified when these controls are absent.

No choice is selected by this review.

## 10. Blocker relationship

- **B1:** independent source and identity resolution; canonicalization and manifest reconstruction.
- **B2:** independently anchored genesis, ledger head and complete checkpoint ancestry.
- **B3:** stable immutable input capture and no-write recovery classification.
- **B4:** bounded verifier resource use and evidence retention.
- **B5:** actual target isolation, filesystem and read-only/lock guarantees.
- **B6:** core blocker: independent implementation, trusted build, authority, report binding and external review.
- **B7:** empirical tests for common-mode tampering, rehashed state, races, report substitution, interruption and non-mutation.

All B1–B7 remain OPEN. No document or self-hash closes a blocker.

## 11. Current disposition

D0 trust/independence requirements review only. No independence level, trust anchor, signing model, reviewer, build system, runtime isolation or implementation decision is approved. No code, tests, fixtures, workflows, collector, VPS, runtime, paper observation, exchange or trading actions were performed. Canonical `price-action-v1` remains untouched.

All B1–B7 remain OPEN.
