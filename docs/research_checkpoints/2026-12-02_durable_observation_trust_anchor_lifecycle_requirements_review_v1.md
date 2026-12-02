# Durable observation trust-anchor lifecycle requirements review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only requirements review  
Status: candidate lifecycle requirements; no authority, key or protocol selected

## 1. Purpose and boundary

This review examines how trust anchors for the durable-observation verifier could be established, protected, used, rotated, revoked and recovered without allowing the evidence store to define its own authority.

It covers store identity, genesis and ledger-head references, verifier release identity, policy versions, optional report signatures and trusted time/freshness. These are separate trust objects and should not be collapsed into one self-asserted digest.

No key type, signature algorithm, custodian, signing service, authority hierarchy, storage location, rotation interval, quorum, timestamp service or operational ceremony is selected. No key is generated, accessed, changed or revoked. No code, tests, fixtures, workflows, collector, VPS, runtime, paper observation, exchange or trading action is authorized or performed.

## 2. Source basis and current gap

This review follows:
- `2026-12-02_durable_observation_verifier_trust_independence_requirements_review_v1.md` — blob `270820dec361ca70b50d1ba3d1dd6855d6b2c4e6`
- `2026-12-02_durable_observation_verifier_overall_disposition_aggregation_review_v1.md` — blob `8617afa979503bfe8e6a237c43bdaa8723e2fb60`
- `2026-12-02_durable_observation_genesis_checkpoint_ancestry_gap_review_v1.md` — blob `3cf2f7983cfb1a26f5a1a3186e4f7f74f2ff73ae`
- `2026-12-02_durable_observation_verifier_check_to_report_field_mapping_v1.md` — blob `f835b44a3eed9842482111a2824ccbf6cb0f19fe`

Current ledger/checkpoint/report hashes are self-consistency checks. The existing missing-ledger convention is not an authenticated empty genesis. The ledger's internally computed head is not an independently trusted latest head. A report self-hash does not authenticate its author, verifier build or inputs. No external trust-anchor lifecycle is currently approved.

## 3. Trust objects must remain distinct

| Trust object | What it should bind | What it must not be confused with |
|---|---|---|
| Store identity | One logical store, schema family and approved root identity | A path name or directory that can be substituted |
| Genesis anchor | Exact approved initial state and initialization event | A missing file interpreted as empty |
| Ledger head anchor | Expected committed sequence/head for a named store and epoch | The head calculated solely from the presented ledger |
| Checkpoint head | Approved latest checkpoint generation/digest and ledger cursor | A self-hash or immediate parent pointer alone |
| Source-authority policy | Admitted source modes and identity-resolution contract | Producer-supplied source labels |
| Verifier release anchor | Approved verifier source/build artifact identity | Version string emitted by the executable itself |
| Scope/contract policy | Approved mandatory checks, exclusions and semantics | Report-selected scope |
| Report attestation | Exact completed report bytes and bound run metadata | Report checksum alone |

Every anchor should have a unique identifier, object type, version, authority, effective period and explicit relationship to the object it authenticates. Cross-domain substitution must fail closed.

## 4. Candidate authority lifecycle

A future authority contract should define each lifecycle stage independently.

### 4.1 Establishment and initial ceremony

Before any anchor is trusted:
1. Identify the authority owner and the people or systems permitted to approve, issue, witness and revoke anchors.
2. Define separation of duties between evidence producer/operator, verifier release approver and trust-anchor custodian.
3. Specify how the authority identity itself is authenticated outside the store being verified.
4. Record the exact object being anchored: store ID, genesis bytes/digest, ledger sequence/head, checkpoint generation/digest, verifier release, or report.
5. Record the canonical representation, digest algorithm/version and signature/attestation scope, if signatures are selected.
6. Define approval evidence, participants/roles, trusted time source and ceremony record.
7. Publish the resulting anchor through a channel independent of the evidence bundle.
8. Verify the published anchor from a second independent retrieval path before accepting it.

The first trust anchor cannot bootstrap itself solely by signing its own public key or by being stored beside the data it authenticates. The root-of-trust establishment procedure and its residual risks must be explicit.

### 4.2 Protection and custody

Potential controls to evaluate (none selected):
- Hardware-backed or managed signing keys with access controls and audit records.
- Offline or separately administered root authority, with limited online subordinate signing.
- Multi-person approval for high-impact issuance, rotation and revocation.
- Least-privilege access; separate signing, verification and storage roles.
- Backup and recovery procedures that do not create an unreviewed duplicate authority.
- Monitoring for unauthorized key use and auditable access to anchor registries.
- No private signing key stored in the evidence store, collector workspace, ordinary report bundle or source repository.

The verifier should normally need only public verification material or a pinned expected digest, not signing secrets. If the authority service is unavailable, verification must report the authority dependency as BLOCKED rather than silently trust store-local metadata.

### 4.3 Binding and freshness

An anchor should bind at least:
- trust-object type and stable object ID;
- store identity and environment;
- exact digest/sequence/generation/cursor as appropriate;
- source and contract/policy version;
- authority/key ID and authority epoch;
- issued-at and effective-from values;
- expiry or review-by value where applicable;
- monotonic version or anti-rollback counter;
- supersedes/revokes relationship, if any.

Freshness must be judged against an independently trusted time or monotonic authority. A valid old signature is not proof that the signed head is still current. The verifier must distinguish:
- authentic but stale anchor;
- current anchor;
- anchor whose freshness cannot be established;
- revoked or superseded anchor;
- conflicting anchors for the same trust object.

A missing or stale latest-head reference must not allow a previously valid checkpoint to be reported as the current store head.

## 5. Rotation, succession and revocation

### 5.1 Planned rotation

A future rotation contract should specify:
1. How a successor key/authority is independently approved.
2. How the old authority authenticates the successor without circular self-approval.
3. Whether a separate root or quorum countersigns the transition.
4. Exact effective time/epoch and monotonic sequence.
5. Which objects remain verifiable under the old key and which require the new key.
6. How public verification material and transition evidence are distributed and retained.
7. How verifiers validate historical signatures after routine key expiry.
8. How simultaneous old/new authority windows and conflicting transitions are handled.

Rotation must not rewrite old ledger rows, checkpoint digests or report bytes. It adds a separately verifiable authority-transition record.

### 5.2 Emergency revocation

Revocation reasons should be classified, for example:
- suspected/confirmed private-key compromise;
- custodian or authority compromise;
- incorrect issuance or wrong object binding;
- algorithm or implementation weakness;
- key expiry or planned retirement;
- authority supersession.

A revocation record should identify the key/authority, affected validity interval, known compromise time if established, affected object types and required re-verification scope. It must be distributed independently and retained immutably.

The verifier must not infer that every historical signature is invalid or valid merely from a current revoked flag. It needs a policy for whether the signature was created before or after the earliest credible compromise time and whether trusted timestamp evidence exists. If timing or scope is unresolved, the affected authenticity result is BLOCKED.

### 5.3 Lost or unavailable authority

The contract must distinguish:
- temporary authority service outage;
- lost public verification material with independently recoverable copies;
- lost private signing key;
- lost root authority;
- suspected compromise;
- conflicting or unrecoverable anchor registry.

No fallback may promote an unanchored self-hash to trusted status. Recovery of a lost root authority requires a separately approved succession procedure; it cannot be improvised by the store operator.

## 6. Genesis, ledger head and checkpoint head lifecycle

A future store authority process should define:
- one uniquely identified store initialization;
- exact genesis artifacts and their byte digests;
- an externally retained genesis anchor;
- how the first ledger event and first operational checkpoint relate to genesis;
- how each committed ledger head is advanced and externally anchored;
- how each checkpoint generation is linked to the trusted head and source cursor;
- how the latest head is made rollback-resistant;
- how to detect forked, stale, missing, substituted or conflicting heads;
- how authority transitions are represented without mutating prior evidence.

An anchor that only records the latest head after the fact may be insufficient if an attacker can replace both the store and its anchor. The storage and authority channels must be separated, and the trust contract must explain the assumed independence between them.

If a store has no externally established genesis/head, source authenticity and ancestry checks remain BLOCKED. A locally valid zero-row ledger is not a substitute.

## 7. Verifier release and report attestation lifecycle

### 7.1 Verifier release

For each approved verifier release, preserve:
- immutable source commit/tree identity;
- dependency lock and toolchain identity;
- build recipe and build artifact digest;
- independent release approval;
- signature/attestation or pinned expected digest;
- supported input/report schema versions;
- known limitations and revocation status.

A compromised or withdrawn verifier release must be identifiable. Reports created by a revoked release require an explicit policy: reject, re-run with a trusted release, or retain as historical but untrusted evidence. No automatic retrospective promotion is allowed.

### 7.2 Report attestation

If report signing is approved, the signature should bind the exact canonical report bytes and include references to:
- run ID and finalization marker;
- exact input snapshot/inventory digest;
- store identity and trusted ledger/checkpoint head;
- source-authority and scope-policy versions;
- verifier release/build digest;
- check inventory and report schema versions;
- dimension states and all per-check results;
- overall derived disposition.

The signer must not sign a report before the run is finalized. A partial report must be clearly incomplete and cannot receive the same attestation as a completed report. A valid signature authenticates the signer’s attestation to those bytes; it does not prove that the underlying source claims are true unless the verifier's proof obligations also pass.

## 8. Required failure classifications

At minimum, the future report should distinguish:
- `ANCHOR_MISSING`
- `ANCHOR_UNTRUSTED`
- `ANCHOR_STALE`
- `ANCHOR_REVOKED`
- `ANCHOR_SUPERSEDED`
- `ANCHOR_CONFLICT`
- `AUTHORITY_UNAVAILABLE`
- `FRESHNESS_UNPROVEN`
- `ROLLBACK_SUSPECTED`
- `SUCCESSION_UNPROVEN`
- `VERIFIER_RELEASE_UNTRUSTED`
- `REPORT_ATTESTATION_ABSENT`
- `REPORT_SIGNATURE_INVALID`

These are descriptive candidates, not frozen enum values. Missing/unavailable/untrusted authority normally means BLOCKED; a verified mismatch, invalid signature or forbidden rollback under a frozen contract means FAIL. The report must retain exact evidence and avoid collapsing all cases into a generic signature failure.

## 9. No-PASS invariants

Candidate requirements:
1. No genesis or head authenticity PASS without an independently sourced, current trust anchor.
2. No empty-store PASS from absence of a ledger file alone.
3. No current-head PASS from a self-computed ledger head alone.
4. No checkpoint ancestry PASS from an immediate parent hash alone.
5. No verifier-trust PASS from a self-reported version string or source commit alone.
6. No report-authenticity PASS from report SHA-256 alone.
7. No acceptance PASS when the anchor is stale, revoked, conflicting or freshness-unproven and the affected anchor is mandatory.
8. No trust-anchor transition accepted without its required independent approval and monotonic version proof.
9. No revoked verifier release can produce a new trusted acceptance report.
10. Missing or unavailable authority remains BLOCKED; it must never be converted to NOT_APPLICABLE simply because verification is inconvenient.
11. Historical verification after key rotation must retain the original signature/anchor and the verifiable transition/revocation history.
12. The overall disposition remains subject to mandatory-scope aggregation and the three independent snapshot/non-mutation/durability dimensions.

## 10. Decisions still requiring owner approval

1. Authority owner, custodian roles and separation of duties.
2. Root-of-trust establishment and independent publication channel.
3. Anchor object types and exact signed/pinned payload formats.
4. Key/signature algorithms, hardware/service custody and quorum requirements.
5. Genesis, ledger-head and checkpoint-head anchoring frequency.
6. Freshness, trusted-time and anti-rollback mechanism.
7. Rotation and succession protocol.
8. Revocation semantics, compromise-time treatment and historical verification.
9. Verifier release signing/approval and revoked-release handling.
10. Whether report signatures are required, who signs and who independently verifies.
11. Anchor backup, disaster recovery and authority outage policy.
12. Retention and audit requirements for historical anchors and transition records.

No policy decision is selected by this review.

## 11. Blocker relationship

- **B1:** source authority and identity claims must bind to independently approved source-mode policy.
- **B2:** trusted genesis, ledger head and checkpoint ancestry require an external anchor lifecycle.
- **B3:** snapshot and durability decisions must be bound to the exact authorized store generation.
- **B4:** anchor registries, historical transitions and reports add measurable storage/retention requirements.
- **B5:** separation of anchor authority from the VPS/store and actual filesystem/permission evidence.
- **B6:** verifier release trust, authority separation, report binding and independent review.
- **B7:** acceptance tests for stale/revoked/conflicting anchors, rollback, substitution, interrupted signing and report replay.

All B1–B7 remain OPEN. Documentation does not close a blocker.

## 12. Current disposition

D0 trust-anchor lifecycle requirements review only. No authority, key, signature, custody, rotation, revocation, freshness, report attestation or recovery policy has been approved. No keys were created or accessed. No code, tests, fixtures, workflows, collector, VPS, runtime, paper observation, exchange or trading actions were performed. Canonical `price-action-v1` remains untouched.

All B1–B7 remain OPEN.
