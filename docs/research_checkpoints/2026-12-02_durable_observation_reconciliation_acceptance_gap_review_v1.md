# Durable observation reconciliation acceptance-criteria gap review v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: docs-only review; no implementation authorization

## Reviewed artifacts

- `2026-12-02_durable_observation_event_reconciliation_spec_v1.md`
- `2026-12-02_durable_observation_store_authoritative_implementation_contract_proposal_v1.md`
- `2026-12-02_durable_observation_store_consistency_review_v1.md`

## Findings

1. **Crash outcome wording needs narrowing.** The reconciliation spec says a crash during commit must recover either the complete prior or complete new generation, and asks checkpoint/store-ahead cases to recover deterministically. The implementation-contract proposal correctly places manifest replacement as the logical commit pointer, but identifies replace-success plus directory-fsync failure as durability-unknown and requires recovery hold. Amend the spec so deterministic recovery is promised only for crash points with a known durable commit state; ambiguous durability enters hold and is not auto-resolved.
2. **Post-commit/pre-ack retry depends on durability.** The spec expects retry to recognize a committed duplicate after commit-before-ack. This is valid only when the manifest generation is confirmed durable. If the prior attempt ended in durability-unknown, retry must first complete approved recovery; it must not infer commit from visible files alone.
3. **“Checkpoint ahead / store ahead” needs precise classification.** A checkpoint is generation-specific and referenced by the manifest in the candidate layout. A checkpoint not referenced by the authoritative manifest is an orphan, not a committed checkpoint-ahead state. A manifest whose referenced journal/checkpoint is inconsistent is corruption or recovery hold, not a repair opportunity. Define these categories in the report and test expectations.
4. **Single-writer control must be one contract.** The spec allows a lease/guard; the filesystem proposal selects advisory `flock` as a candidate. The implementation contract should select one mechanism after VPS verification and test lock exclusion, process death, and release. Do not combine independent lease and flock semantics without specifying ownership and recovery.
5. **Independent verifier scope is incomplete.** Specify that it verifies source ledger and manifest, envelope IDs/hashes, journal canonical bytes and digest projection, committed journal range and chain, checkpoint hash/cursors, and reconciliation counts; it must be read-only and emit a stable report schema.
6. **CI criterion needs reproducibility metadata.** “CI passes on exact commit” should record commit SHA, workflow/run identifier, test suite/version, and artifact/report hashes. A pass does not replace VPS filesystem/lock or power-loss tests.
7. **Source bounds and five-asset routing need fixtures.** Include source-head, per-asset cursor, equal-timestamp ordering, missing/duplicate source references, simultaneous phase/candidate records, and all five configured assets. Fixtures must be synthetic and contain no credentials or exchange actions.
8. **No-mutation criterion needs byte-level evidence.** Capture pre/post hashes for source ledger, raw data, existing checkpoint, and all previously committed journal/checkpoint bytes; assert equality. Ensure failure paths preserve evidence and do not truncate or delete tails/orphans.

## Proposed acceptance-criteria amendments

Before implementation approval, revise the reconciliation spec to state:

- Crash recovery yields prior or new generation only where durability state is unambiguous. Manifest-replace/directory-fsync ambiguity enters a non-writing recovery hold until a separately approved resolution.
- Duplicate retry is allowed only after the commit generation is confirmed durable.
- Distinguish committed manifest references, uncommitted journal tails, orphan checkpoints, corrupt referenced artifacts, and durability-unknown generations.
- Select and empirically verify one writer-lock mechanism on the target VPS.
- Define a versioned independent-verifier report schema and include its exact read-only checks.
- Record CI commit/run identity and artifact hashes; keep environment-specific durability tests separate.
- Add deterministic fixtures for cursor boundaries, source ordering, five-asset routing, simultaneous events, and duplicate/missing references.
- Prove byte-for-byte non-mutation of source evidence and prior committed state on both success and failure.

## Disposition

The existing acceptance criteria are directionally sound but not yet internally complete. The above amendments and the blocked protocol decisions in the authoritative contract must be resolved before implementation. This review does not authorize source changes, runtime, paper observation, execution, or gate promotion.


## Follow-up cross-check against reconciliation spec (2026-12-02)

The current reconciliation spec now explicitly incorporates the proposed wording and coverage for findings 1–8:

- It limits prior/new generation selection to unambiguous durability and mandates non-writing recovery hold for manifest-replace/directory-fsync ambiguity.
- It permits duplicate retry only after confirmed durable commit.
- It classifies unreferenced tails/orphan checkpoints separately from inconsistent manifest-referenced artifacts.
- It keeps one candidate lock mechanism (stable-file `flock`) subject to target-VPS verification; no second lease is introduced.
- It specifies read-only verifier checks and requires a versioned stable report schema.
- It requires exact-commit CI metadata and keeps VPS/power-loss evidence separate.
- It includes five-asset, cursor/order, and missing/duplicate-reference fixtures.
- It requires pre/post byte hashes for source evidence and previously committed state on success and failure.

**Disposition:** the documentation-level acceptance wording is aligned; this does not close any acceptance evidence or blocker. The verifier schema, fixtures, crash tests, byte-level evidence, CI artifacts, and VPS checks remain unproduced/unverified. The blocker register remains authoritative and all seven blockers remain OPEN. Design only; no implementation or paper observation authorization.
