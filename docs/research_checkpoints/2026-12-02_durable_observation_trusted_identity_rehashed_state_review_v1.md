# Trusted identity and rehashed-state review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Status: documentation-only, read-only source review

## 1. Question

Can the current checkpoint/ledger path distinguish (a) authentic source and state history from (b) internally consistent data whose hashes have been recomputed after alteration?

**Finding:** current hashes and restore checks provide useful integrity and structural validation, but they do not by themselves establish authenticity or independently prove that persisted state is the deterministic result of the complete source prefix. The existing replay deliberately starts from the supplied checkpoint and reports `persisted_observation_reconciliation=NOT_PERFORMED`.

This is a source-code review, not an exploit demonstration. No tampered files were constructed and no tests were run.

## 2. Exact source versions reviewed

| Source | Blob SHA | Relevant contract |
|---|---|---|
| `src/unified_five_phase_atomic_checkpoint_v1.py` | `43ec56e59f5e105e371a48798699accff4c84841` | Outer checkpoint digest, structural validation, parent/generation transition |
| `src/unified_five_phase_read_only_replay_v1.py` | `a8439d70de92db4767a7b445dd12596890345b2b` | Whole-ledger verification, cursor binding, suffix-only replay and report |
| `src/paper_evidence_ledger_v1.py` | `2513fd4b20b0feb0e517e7a0e213b6c845b91822` | JSONL hash chain and ledger validation |
| `src/unified_five_phase_observation_supervisor_v1.py` | `c52e11ab1da73e0ea211f441cb59c2530bcf82f3` | Restore and dispatch of the five-asset state bundle |
| `src/phase3_unified_shared_stream_adapter_v1.py` | `ddc13852478150bc9a02fcc50239fa49b90d5d42` | Phase 3 adapter checkpoint digest and nested restore |
| `src/phase3_prospective_candidate_engine_v1.py` | `b9291da4555dc969ef4597495a8bba5aa70c5af1` | Candidate engine state serialization and restoration |
| `src/incremental_phase_context_v1.py` | `0c1d8cc6b63a7817952ddb204e51bb64313fcc25` | Phase 1/2/4/5 context restoration |
| `src/incremental_structure_state_v1.py` | `814ffc97370d45d48f16801bbab35961846eb1eb` | Structure state local digest and shape checks |
| `src/incremental_er_rv_state_v1.py` | `e86ad99439715d2a61bc24bdf33468299e5e7d2e` | ER/RV local digest and bounded-history checks |

## 3. What the current hashes prove

### 3.1 Checkpoint digest

The atomic checkpoint computes SHA-256 over canonical bytes of the complete payload, excluding `checkpoint_sha256`. Validation recomputes that digest and then checks schema, generation, parent-hash shape, source-manifest identity, cursor, five asset routes and nested component restore.

This detects accidental changes when the stored digest is not updated. It is **not an authenticity signature**: the digest is stored beside the payload and no independent secret, signature, immutable external head or trusted checkpoint digest is consulted by `validate_checkpoint`.

### 3.2 Nested state digests

The Phase 3 stream adapter, incremental structure state and ER/RV state also validate their own local SHA-256 values. These are valuable corruption checks. They remain self-contained checksums: they do not bind the nested state to an independently reconstructed source prefix.

The candidate engine restore validates component schemas/asset identity and prevents overlap between pending and eligible breakout maps. It restores candidate maps, seen IDs, rejection state and observer checkpoints, but the engine wrapper itself does not independently recompute those collections from the ledger prefix.

### 3.3 Parent link

Checkpoint creation requires generation to advance by one and sets the new parent digest to the immediately previous checkpoint digest. The atomic writer checks that the new checkpoint follows the currently installed checkpoint.

This establishes a local transition rule. A standalone checkpoint carries only its immediate parent hash; validation does not traverse and independently verify a complete immutable ancestry, nor does it establish that the supplied first checkpoint is the uniquely trusted genesis for the store.

## 4. Ledger source identity limitations

The ledger verifier recomputes each row hash, checks the previous-hash chain, sequential numbering, duplicate event IDs, allowed event types, required keys and UTC timestamps.

Two important distinctions remain:

1. A valid hash chain proves internal byte consistency from the configured genesis constant. Without a separately trusted/signed head or independently authenticated source commitment, a complete rewritten chain with recomputed row hashes is not distinguishable solely by this local verification.
2. A ledger row's `event_hash` proves the serialized ledger record. It does not independently prove that the upstream exchange candle, source identity, source type or source-manifest constituent is authentic. Those require a frozen source-authority contract and independently resolvable source evidence.

The verifier uses standard `json.loads` for raw ledger rows. Duplicate JSON object keys are therefore not explicitly rejected before canonical re-hashing. Sequence validation also compares the decoded value to the expected integer without an explicit bool rejection at that point; Python booleans compare equal to integers. These are parser/schema hardening gaps already identified in prior review, not newly executed exploit results.

A missing ledger path is treated by `verify_ledger` as a valid zero-row ledger at `GENESIS_HASH`. That is not evidence that an operator intentionally initialized a genesis store or that an external party trusts it.

## 5. Why current replay cannot detect altered checkpoint state

The replay coordinator:
1. validates the supplied checkpoint;
2. verifies the complete ledger;
3. finds and binds the exact global cursor row and five Phase 3 route cursor rows;
4. restores the supplied checkpoint;
5. replays only ledger records after that cursor.

It does not reconstruct the prefix before the checkpoint from genesis, recompute all checkpoint state from that prefix, or compare the reconstructed state with the persisted checkpoint. Its report explicitly sets `persisted_observation_reconciliation` to `NOT_PERFORMED`.

Therefore a checkpoint whose fields have been altered and whose enclosing/local self-hashes have also been recomputed may still be structurally acceptable if the modified values satisfy existing restore invariants. This review does not claim every alteration will pass; it establishes that no independent prefix-state equality check currently rules out all semantically altered-but-validly-rehashed states.

The report's own SHA-256 is likewise a self-hash, not an independent attestation of the report producer or inputs.

## 6. Required independent proof layers

These are acceptance requirements, not selected implementation decisions:

| Layer | Required proof | Failure condition |
|---|---|---|
| Trusted source head | Independently anchored genesis and ledger head; stable snapshot identity | Missing, substituted, rewritten or moving source snapshot |
| Source authority | Frozen source modes and resolvable source identity for every candle/manifest constituent | Unknown source mode, ambiguous identity, unresolved row or hash mismatch |
| Checkpoint ancestry | Full parent traversal with generation continuity, no fork, gap, rollback or substitution | Any missing or conflicting ancestor |
| Full-prefix state rebuild | Rebuild five Phase 3 engines and five Phase 1/2/4/5 contexts from genesis through checkpoint cursor | Any canonical projection mismatch |
| Canonical projections | Versioned, complete projections including pending candidate maps, seen IDs, observers, rejection state, partial aggregation buckets, counters, pivots and ER/RV histories | Omitted state field or unversioned serialization difference |
| Independent report | Verifier identity/version, immutable input digests, trusted head, checkpoint ancestry, per-state parity and explicit check outcomes | Self-hash alone, missing evidence or unperformed reconciliation |
| Parser/resource hardening | Reject duplicate keys, bool-as-int, invalid types, oversized records and path/symlink races | Ambiguous decoding, resource exhaustion or mutable inputs |

## 7. Important acceptance scenarios

1. Change a semantically meaningful checkpoint field, recompute all applicable nested and outer digests, and confirm full-prefix reconstruction detects the mismatch.
2. Change a ledger candle and recompute the entire downstream hash chain; confirm the independent trusted-head/source-authority layer rejects it.
3. Supply a checkpoint with a valid immediate parent hash but missing, forked, substituted or generation-gapped ancestry.
4. Replace source bytes between verification and replay; confirm replay uses one stable snapshot or fails closed.
5. Duplicate a JSON key, use boolean sequence values, malformed timestamp precision or weakly typed nested fields; confirm strict parsing rejects them.
6. Alter pending candidate, observer, context, pivot, ER/RV or partial-bucket state while retaining internally valid shapes; confirm deterministic reconstruction detects each mismatch.
7. Verify that reports distinguish `PASS`, `FAIL`, `BLOCKED`, `NOT_RUN` and `NOT_PERFORMED`, and that an independent trust anchor authenticates the report.

## 8. Decisions still open

- No source-authority mode or historical-source bridge has been selected.
- No external genesis/head trust anchor or checkpoint attestation authority has been selected.
- No complete state-projection schema or verifier report schema has been frozen.
- No target filesystem, snapshot mechanism, or source-lock protocol has been accepted.
- No implementation or test authorization is implied by this review.

## 9. Blocker impact

- **B1 OPEN:** source authority, event identity, source bindings and canonical state projections.
- **B2 OPEN:** trusted genesis and complete checkpoint ancestry.
- **B3 OPEN:** stable source snapshot and ambiguity/recovery handling.
- **B4 OPEN:** bounded full-prefix verification workload and storage.
- **B5 OPEN:** target filesystem, path/symlink and lock guarantees.
- **B6 OPEN:** genuinely independent verifier, trust anchors and state reconstruction.
- **B7 OPEN:** rehash-tamper, ancestry, snapshot-race and full parity acceptance suite.

No code or tests were run. No collector, runtime write, VPS inspection/change, paper observation, exchange action, order/fill/PnL operation or Price Action gate promotion occurred. Documentation-only work on `detector-warmstart-v1`; `price-action-v1` remains untouched.
