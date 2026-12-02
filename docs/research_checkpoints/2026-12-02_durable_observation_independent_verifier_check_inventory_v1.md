# Durable observation independent-verifier check inventory v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: documentation-only traceability inventory; no verifier implementation or acceptance run

## 1. Purpose

This inventory converts the proposed independent-verifier report outline into stable proof-obligation IDs. Each check names the evidence it consumes, the existing implementation coverage observed in the reviewed source, the missing proof, and its blocker dependency.

A check marked `PARTIAL` or `MISSING` is not a pass. No check in this inventory is acceptance evidence. This document does not authorize source changes, test execution, collector operation, VPS writes or paper observation.

## 2. Check status vocabulary

- `PRESENT_INTERNAL_ONLY`: related validation exists, but does not prove the independent/trusted property.
- `PARTIAL`: some required fields or checks exist; material proof remains absent.
- `MISSING`: no corresponding proof was identified in the reviewed path.
- `POLICY_BLOCKED`: the check cannot be finalized until an explicit contract decision is made.
- `EMPIRICAL_REQUIRED`: implementation/design may be documented, but acceptance requires a real fixture, fault injection or target-environment measurement.

## 3. Input and ledger checks

| Check ID | Required proof | Existing evidence / source fields | Current gap | Blocker |
|---|---|---|---|---|
| IV-LED-001 | Hash exact input bytes and record path, size, schema and digest before parsing. | Ledger path is read by `verify_ledger`; replay report records row count and head hash. | No independent report of exact input byte length/pre-verification digest or complete artifact inventory in the reviewed report. | B6, B7 |
| IV-LED-002 | Reject duplicate JSON object keys before canonical interpretation. | `json.loads(raw_line)` in `src/paper_evidence_ledger_v1.py`. | Default decoder accepts duplicate keys; no object-pairs rejection hook was identified. | B1, B6, B7 |
| IV-LED-003 | Enforce strict JSON types; booleans must not pass integer sequence validation. | Ledger checks `record["sequence"] != expected_sequence`; checkpoint `_cursor` explicitly rejects bool. | Ledger equality check can accept `True` as sequence 1; strict type checks for all ledger fields are incomplete. | B1, B6, B7 |
| IV-LED-004 | Enforce record framing, newline termination and approved maximum byte length. | Ledger verifier requires newline termination. | No frozen maximum record size or measured batch bound in this path. | B4, B6, B7 |
| IV-LED-005 | Validate exact schema, event type, field types, identity formats and timestamp semantics. | Exact top-level key set, schema version, allowed event type, object payload, hash and timezone-aware timestamps are checked. | Several values are not independently type/format constrained (including event ID and instrument); raw duplicate-key issue remains. | B1, B6, B7 |
| IV-LED-006 | Verify sequence continuity, previous hash, event hash and unique event IDs. | `verify_ledger` checks these internal chain properties from `GENESIS_HASH`. | Internal consistency does not establish a trusted genesis/head or prove the ledger is the authoritative source. | B2, B6 |
| IV-LED-007 | Bind ledger genesis and head to independently trusted anchors. | Zero-hash convention and computed head hash exist. | No external trusted head/attestation or approved genesis installation contract was identified. | B2, B6 |

## 4. Source-reference and envelope checks

| Check ID | Required proof | Existing evidence / source fields | Current gap | Blocker |
|---|---|---|---|---|
| IV-SRC-001 | Resolve each source reference to exactly one ledger row using a frozen identity tuple. | Candidate payloads retain source IDs/hashes; Phase 3 route cursors retain sequence, event ID/hash and receipt time. | No complete generic one-to-one resolver across all envelope source references was identified. | B1, B6, B7 |
| IV-SRC-002 | Recompute each 4H manifest from exactly 240 ordered confirmed minute rows. | Aggregator emits source event IDs/hashes/types/identities and manifest hash. | Phase state envelope retains manifest digest and observation ID, not all constituent rows; independent ledger resolution/recomputation is absent. | B1, B6, B7 |
| IV-SRC-003 | Recompute daily context manifest from exactly 1,440 ordered confirmed minute rows where applicable. | Daily context and daily source manifest hash are retained in phase snapshot payload. | No independent exact-row resolver/recomputation is implemented in the reviewed verifier path. | B1, B6, B7 |
| IV-SRC-004 | Resolve Phase 3 observation 15m minute references and recompute manifest. | Candidate adapter validates ordered minute IDs/hashes and signal/observation provenance relationship at adaptation time. | Independent verifier must resolve every ID/hash to exactly one verified ledger record and recompute from the source prefix. | B1, B6, B7 |
| IV-SRC-005 | Resolve signal, first-eligible and first-later-after-gap references with correct asset, instrument, type and temporal rules. | Candidate event payload retains first eligible and gap-related identity/hash metadata where applicable. | No complete independent row-level cross-resolution was identified. | B1, B6, B7 |
| IV-SRC-006 | Resolve all 13 Phase 3 context bars to exact source identities and recompute context digest. | Candidate context retains 13 timestamps and a context manifest digest. | Exact per-bar ledger event IDs/hashes and a frozen authoritative context projection are absent. | B1, B6 |
| IV-ENV-001 | Validate envelope schema, event family, route, identity projection and envelope digest. | `UNIFIED_FIVE_PHASE_OBSERVATION_EVENT_V1`; `event_id` and `event_sha256` are computed by the adapter. | No independent verifier implementation or golden-vector reproduction. Envelope canonicalization uses default `ensure_ascii=True`; ledger canonicalization uses `ensure_ascii=False`. | B1, B6, B7 |
| IV-ENV-002 | Reconcile producer and envelope event-family scope, including cluster-finalized. | Ledger producer allowlists four candidate event types; envelope adapter accepts three. | `candidate_cluster_finalized` is an explicit unresolved scope/version decision; silent omission is not acceptable. | B1, B6 |
| IV-ENV-003 | Prove five-asset, route and lifecycle coverage and detect missing/extra/duplicate/conflicting logical events. | Fixed asset universe and phase routes appear in adapters/checkpoints; replay rejects duplicate generated envelope IDs. | Complete persisted journal-to-expected-stream coverage and lifecycle reconciliation are not performed. | B6, B7 |

## 5. Checkpoint and reconstruction checks

| Check ID | Required proof | Existing evidence / source fields | Current gap | Blocker |
|---|---|---|---|---|
| IV-CKP-001 | Validate checkpoint schema, self-hash, generation, parent shape and all five phase contexts. | `validate_checkpoint` checks schema, generation/parent shape, cursor, portfolio and five contexts. | Self-consistency does not establish correct state or complete ancestry. | B2, B6 |
| IV-CKP-002 | Prove exact empty-store genesis bytes, initialization manifest and first durable generation. | Generation 1 must have null parent; absent ledger path currently verifies as empty with zero head hash. | No complete empty-store initialization/atomic install/recovery contract. | B2, B3 |
| IV-CKP-003 | Traverse every parent generation to trusted root; reject gaps, forks, substitution and rollback. | Checkpoint writer enforces next generation and parent hash against the currently present checkpoint. | Reviewed read/replay path validates one supplied checkpoint, not a retained full ancestry chain to an externally trusted root. | B2, B6, B7 |
| IV-CKP-004 | Bind global and five asset route cursors to exact verified ledger rows. | Replay binds global cursor and each Phase 3 asset route cursor to matching sequence/event ID/hash/receipt row. | This is useful existing coverage, but does not prove the checkpoint's state was generated by the full prefix. | B6 |
| IV-CKP-005 | Reconstruct all five aggregators, pending Phase 3 state and five incremental contexts from trusted genesis through checkpoint cursor. | Checkpoint retains aggregator, candidate-engine and incremental context state; replay restores checkpoint. | Replay begins from checkpoint and replays suffix only; full-prefix reconstruction-and-compare is absent. | B2, B6, B7 |
| IV-CKP-006 | Compare canonical reconstructed state projections with stored checkpoint state. | Checkpoint has a self-hash and structural validators. | No separately versioned state projection/equality report or independent replay comparison was identified. | B1, B6, B7 |

## 6. Durable journal, transaction and non-mutation checks

| Check ID | Required proof | Existing evidence / source fields | Current gap | Blocker |
|---|---|---|---|---|
| IV-JRN-001 | Verify journal record canonicalization, identity/digest projection and committed range. | Envelope identity/digest and ledger event hash have separate canonicalization helpers. | No approved journal-event digest/projection or complete persisted-journal verification contract. | B1, B6 |
| IV-JRN-002 | Reconstruct expected envelope stream and compare one-to-one with persisted journal. | Replay can generate suffix observation envelopes from market-candle rows. | Replay report explicitly states `persisted_observation_reconciliation=NOT_PERFORMED`; no full-prefix expected stream comparison. | B6, B7 |
| IV-JRN-003 | Verify manifest references exact journal/checkpoint generation and committed range. | Candidate transaction/manifest boundary is described in design docs. | No frozen manifest schema/commit protocol or acceptance proof. | B2, B3, B6, B7 |
| IV-DUR-001 | Classify uncommitted tails, orphan checkpoints and durability-unknown manifest state without repair. | Atomic checkpoint writer fsyncs temp file, replaces target and fsyncs parent directory. | A failure after replace can leave durability uncertain; no approved restart classifier or no-repair acceptance suite was identified. | B3, B5, B7 |
| IV-DUR-002 | Prove target filesystem rename, file/directory fsync and lock semantics. | Same-directory temp/replace/fsync pattern exists. | No target VPS filesystem/mount evidence, cross-process lock proof or reboot test. | B5, B7 |
| IV-DUR-003 | Enforce measured capacity, reserve, maximum record/batch and safe full-disk behavior. | No complete durable-store capacity/retention contract in reviewed verifier path. | Limits and response policy require measured workload and explicit approval; ENOSPC/short-write evidence absent. | B4, B7 |
| IV-NON-001 | Prove every inspected source artifact is byte-for-byte unchanged and no files were created/deleted. | Replay report asserts source ledger/checkpoint not modified. | Current booleans are not a complete before/after inventory of all inputs and directory contents. | B6, B7 |
| IV-RPT-001 | Bind report to verifier version/commit, inputs, canonicalization and trusted report head/attestation policy. | Current replay report contains schema and self SHA-256. | Self-hash is not an external trust anchor; attestation/head policy remains undecided. | B6 |

## 7. Minimum report row for every check

The eventual verifier report should emit one stable row per check ID with at least:
- `check_id`, `check_version`, `status`;
- `blocker_ids`, `input_refs`, `source_blob_or_commit_refs`;
- `expected_contract`, `observed_result`, `match_count`;
- `evidence_digest`, `finding_codes`;
- `not_run_or_blocked_reason`, `verifier_version`.

A status of `PASS` is valid only when the check actually ran against identified inputs and all required authority was available. Missing inputs/authority must be `BLOCKED`; work not attempted must be `NOT_RUN`. Internal consistency alone must not be reported as trusted-source verification.

## 8. Blocker closure mapping

- **B1:** IV-LED-002/003/005, IV-SRC-001–006, IV-ENV-001/002, IV-JRN-001; additionally golden vectors and independent reproduction are empirical requirements.
- **B2:** IV-LED-007, IV-CKP-002/003; genesis fixtures and crash classification are required.
- **B3:** IV-JRN-003 and IV-DUR-001; fault-injection/restart evidence is required.
- **B4:** IV-LED-004 and IV-DUR-003; measured growth, approved bounds and ENOSPC/short-write evidence are required.
- **B5:** IV-DUR-002; target VPS filesystem/mount and lock/reboot evidence are required.
- **B6:** all reportable checks plus IV-RPT-001; stable schema, trusted authority and independent reproduction are required.
- **B7:** IV-ENV-003, IV-CKP-005/006, IV-JRN-002, IV-NON-001 and the crash/fault fixtures across all preceding contracts.

No blocker is closed by creating this inventory.

## 9. Source and document basis

Reviewed on `detector-warmstart-v1`:
- `src/paper_evidence_ledger_v1.py` — blob `2513fd4b20b0feb0e517e7a0e213b6c845b91822`
- `src/unified_five_phase_observation_envelope_v1.py` — blob `20d88f76c2fa7863436c3ca979afe19c330a038f`
- `src/unified_five_phase_atomic_checkpoint_v1.py` — blob `43ec56e59f5e105e371a48798699accff4c84841`
- `src/unified_five_phase_read_only_replay_v1.py` — blob `a8439d70de92db4767a7b445dd12596890345b2b`
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_report_outline_v1.md` — blob `29b2b618f991370262b40f51c02aab9cf1998f54`
- `docs/research_checkpoints/2026-12-02_durable_observation_blocker_decision_triage_v1.md` — blob `5fd27646bd6e2cf5a5f0ce7b26bda40235109c17`

No source files were changed. No tests, workflows, collector, runtime, VPS, paper observation, exchange or trading actions were run. All seven blockers remain OPEN. The canonical `price-action-v1` branch remains outside this workstream.
