# Durable observation independent-verifier architecture map v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Status: documentation-only architecture map; no implementation or acceptance run

## 1. Purpose and boundary

This map turns the existing source review and verifier check inventory into a proposed independent-verifier architecture. It distinguishes the current read-only replay coordinator from the stronger verifier needed to establish trusted provenance, complete checkpoint reconstruction, persisted-journal reconciliation and non-mutation.

The verifier is a separate, read-only evidence consumer. It must not repair, truncate, rewrite, quarantine, rotate, delete, acknowledge, or advance any store state. It must not start a collector, connect to an exchange, create orders/fills/PnL, or authorize paper observation. Its report is evidence about identified inputs, not a project gate promotion.

No authoritative source mode, genesis authority, digest projection, cluster-finalized scope, filesystem, retention policy, report attestation policy, or implementation choice is selected here.

## 2. Existing components versus missing verifier capabilities

| Component | Existing source responsibility | Independent-verifier status |
|---|---|---|
| Evidence ledger | `paper_evidence_ledger_v1.py` parses JSONL, checks schema/event allowlist, sequence, previous hash, event hash, duplicate event IDs and timezone-aware timestamps. | Internal chain verification only. No duplicate-key rejection, complete strict typing, measured record bounds, trusted genesis/head, or upstream-source authenticity. A missing ledger path is treated as an empty valid chain. |
| Checkpoint bundle | `unified_five_phase_atomic_checkpoint_v1.py` validates checkpoint self-hash, schema, generation/parent shape, global cursor, Phase 3 portfolio and five contexts. Writer links the immediate prior checkpoint and uses temp-file fsync, replace and directory fsync. | Structural/self-hash validation and one-step writer linkage only. No independently supplied trusted root, full ancestry traversal, semantic prefix reconstruction or durability-unknown restart classification. |
| Replay coordinator | `unified_five_phase_read_only_replay_v1.py` verifies the ledger, binds global and five Phase 3 route cursors to ledger rows, restores a supplied checkpoint, and replays later market-candle rows. | Useful suffix replay, not an independent verifier. It explicitly reports `persisted_observation_reconciliation=NOT_PERFORMED`; it does not rebuild the prefix before the checkpoint. |
| Supervisor and adapters | Offline dispatch of confirmed one-minute candles into the shared Phase 3 stream, five incremental contexts and normalized envelopes. | Deterministic producer path to be independently reproduced; using the same producer implementation as its own verifier would not establish independence. |
| Envelope adapter | Produces Phase 1/2/4/5 state snapshots and Phase 3 lifecycle envelopes with `event_id` and `event_sha256`. | Independent canonicalization/golden-vector reproduction is absent. Ledger producer allows `candidate_cluster_finalized`, while envelope adapter currently accepts only three candidate event types. |
| Durable journal/manifest | Design proposals describe an append-only journal and manifest/checkpoint commit boundary. | No frozen, accepted journal digest/manifest contract or empirical recovery proof. Exact store-root artifact inventory must be defined before verification can be complete. |

## 3. Proposed verifier pipeline

The following is a logical architecture, not an implementation plan authorization. A stage may return BLOCKED or NOT_RUN; later stages must not turn missing authority into PASS.

1. **Run manifest and immutable input capture** — identify the exact store root, every expected input, path/type/size, raw-byte SHA-256, schema/version and source revision. Capture a stable read-only view or detect any input change during the run. Reject symlink/path escape and incomplete inventory under a future frozen root contract.
2. **Strict parser and resource guard** — bounded byte/record/depth/count parsing; reject duplicate JSON keys, invalid UTF-8, non-finite numbers, booleans in integer fields, malformed timestamps and unknown schema fields where the contract requires exactness. Do not normalize bytes before recording raw digests.
3. **Authority and ledger verifier** — verify the entire ledger chain and bind its genesis and head to independently supplied, approved anchors. Separate ledger self-consistency from source authority: a valid hash chain proves serialized linkage, not that an upstream exchange candle is authentic.
4. **Source-reference resolver** — resolve each referenced row against the verified source snapshot using a frozen, versioned identity tuple; require exactly one match and verify event type, instrument/asset, event ID/hash, event time, receipt constraints and payload-specific source hash.
5. **Envelope verifier** — independently reproduce envelope identity and content digests from frozen canonicalization rules and golden vectors; check source-ledger identity separately from payload source-event identity; enforce complete event-family, route and lifecycle coverage.
6. **Checkpoint ancestry verifier** — verify genesis/init evidence, every checkpoint generation and parent edge to the trusted committed head; reject gaps, forks, substitution, rollback and cursor regression. A checkpoint self-hash alone is not a trust anchor.
7. **Full-prefix state reconstruction** — start from approved genesis and replay the authoritative prefix through the checkpoint cursor using independently reviewed reconstruction logic. Rebuild all five asset aggregators, Phase 3 pending/candidate lifecycle state and all five Phase 1/2/4/5 incremental contexts; compare versioned canonical state projections to the stored checkpoint.
8. **Persisted-journal reconciliation** — deterministically derive the expected complete envelope stream from the authoritative source prefix and compare it one-to-one with the persisted journal and committed manifest range. Classify missing, extra, duplicate, conflicting, reordered or digest-mismatched records separately.
9. **Durability/recovery classifier** — inspect the committed generation, manifest references, tails and orphan artifacts without modifying them. Distinguish confirmed prior generation, confirmed new generation, uncommitted tail, orphan artifact, referenced-artifact corruption and durability-unknown hold. Do not infer a winner from file visibility alone.
10. **Non-mutation audit and report** — compare before/after raw digests, sizes and directory inventory for every inspected artifact; emit a versioned check-by-check report with explicit authority, limitations and run disposition.

The verifier should use separate modules and reviewable code paths for parsing, authority, reference resolution, reconstruction, reconciliation and reporting. Whether reconstruction can reuse narrowly defined pure transformation functions must be decided during contract design; it must not reuse the producer's stored checkpoint as its starting state when proving that checkpoint.

## 4. Required input inventory

Exact filenames and store layout are deliberately not invented here. The following logical inputs must be mapped to approved paths and versions before a verifier contract can be frozen.

| Input group | Required content | Why it is needed | Current status |
|---|---|---|---|
| Run/store descriptor | Store-root identity, expected artifact inventory, schema versions, source commit/blob references, capture method. | Defines exactly what was inspected and prevents a partial directory view being mistaken for a complete store. | No accepted root/inventory contract. |
| Trust anchors | Approved genesis/init record, independently conveyed ledger head, checkpoint committed head/generation, authority metadata and any required signatures/attestations. | Distinguishes a self-consistent but substituted/rebuilt chain from the expected evidence history. | No trust-anchor policy selected. |
| Evidence ledger | Raw append-only JSONL bytes, including all rows from genesis to captured head. | Full hash-chain verification, source-row lookup and prefix reconstruction. | Producer/verifier exists for internal chain checks; strict independent authority proof incomplete. |
| Source-mode evidence | Exact source-mode descriptor and any required confirmed WS, historical CSV, REST-bridge or collector-originated records/manifests. | Establishes what a candle row means and how its upstream provenance is proven. | No authoritative source mode selected. |
| Historical source artifacts | Exact versioned Phase 3 seed inputs and G0-04/G0-05 research artifacts, with byte digests and provenance. | Rebuilds Phase 3 threshold/context seed deterministically where the runtime state depends on those historical inputs. | Source paths were inventoried; exact complete artifact bytes were not verified in this architecture review. |
| Checkpoint generations | Genesis/init evidence and every retained checkpoint generation, raw bytes, parent digest, generation and ledger cursor. | Complete ancestry validation and checkpoint state comparison. | Current code validates a supplied checkpoint and immediate writer transition; retained full lineage/trusted root not established. |
| Observation journal | Raw persisted envelope records, exact committed range and any journal index/manifest. | Reconcile persisted evidence against independently derived expected events. | Journal digest/projection and accepted manifest schema remain unresolved. |
| Commit manifest | Exact manifest bytes, generation, referenced checkpoint/journal artifacts, ranges and commit state. | Determine what the store claims was committed and classify ambiguous transactions. | Proposal only; no frozen/accepted contract. |
| Verifier contract bundle | Frozen canonicalization rules, event-family scope, identity/source-binding tuples, state projections, limits, report schema and versioned golden vectors. | Makes verification deterministic and reviewable. | Several policy decisions remain open. |
| Before/after filesystem view | Read-only metadata and raw digests for every input and directory entry, collected under an approved stable-view method. | Supports no-mutation and moving-input detection. | No accepted target-root or filesystem capture contract. |

## 5. Reconstruction scope and exact source dependencies

### 5.1 Five-asset candle stream

The verifier must reconstruct each asset independently from confirmed one-minute `market_candle` ledger records, preserving source order, gaps, confirmation semantics, instrument identity and availability ordering.

- Shared aggregation produces 15-minute bars from 15 one-minute rows, 4H bars from 240 rows and daily bars from 1,440 rows.
- For Phase 1/2/4/5 context snapshots, resolve and recompute the exact ordered 240-row 4H manifest; where daily context is present, resolve and recompute the exact 1,440-row daily manifest.
- Reproduce incomplete buckets, missing-minute gaps, duplicate handling and bar-availability timing exactly; never fill missing rows by inference.
- Rebuild all five per-asset aggregator states and the downstream 4H/daily structure and ER/RV context, including the retained prior-history required by the implementation contract.

Relevant reviewed source dependencies include `unified_candle_aggregator_v1.py`, `phase3_unified_shared_stream_adapter_v1.py`, `incremental_phase_context_v1.py`, `incremental_structure_state_v1.py` and `incremental_er_rv_state_v1.py`. Their exact reviewed blob IDs are recorded in the preceding source-data reconstruction map.

### 5.2 Phase 3 lifecycle and context

The verifier must rebuild the Phase 3 shared-stream adapter and candidate engine from the same approved source prefix, not simply restore its saved state.

- Resolve each candidate's 15 observation-minute IDs and hashes to exactly one verified ledger row and recompute the 15-minute manifest.
- Resolve the 13 context-bar timestamps/source identities and recompute the context manifest under a frozen projection.
- Resolve the candidate source event and its lifecycle ledger rows. Keep `source_ledger_event_id`, payload `source_event_id`, envelope `event_id`, ledger `event_hash`, envelope `event_sha256`, candle hashes and source-manifest hashes distinct.
- Validate first-eligible-minute and first-later-after-gap references, temporal ordering and gap rules.
- Reconstruct pending, eligible, rejected, expired and censored candidate state, overlap/cluster membership, observer state and all other checkpointed candidate-engine fields.
- Explicitly decide whether `candidate_cluster_finalized` is in the durable envelope scope. If included, define and version its mapping and resolve its cluster-member evidence; if excluded, report the exclusion as an explicit contract scope, not silent data loss.

Relevant reviewed source dependencies include `phase3_prospective_candidate_engine_v1.py`, `phase3_candidate_event_adapter_v1.py`, `phase3_range_context_v1.py` and `phase3_unified_shared_stream_portfolio_adapter_v1.py`.

### 5.3 Checkpoint comparison

The reconstruction output must be converted into separately versioned canonical projections for:
- each of the five asset aggregators;
- Phase 3 portfolio/route cursors and each asset's candidate engine, including pending lifecycle state;
- each of the five Phase 1/2/4/5 incremental contexts;
- global ledger cursor and source-manifest identity.

Compare reconstructed and stored projections field-by-field and by canonical digest. A matching self-hash is not a substitute for semantic equality. Report the first differing JSON pointer/path and expected/observed digests without modifying either side.

## 6. Persisted observation reconciliation

The verifier must derive an expected envelope stream from the approved source prefix, apply the frozen event-family scope and canonical ordering, then compare it against the exact persisted journal range referenced by the committed manifest.

Required outcomes are distinct:
- expected and persisted record match;
- expected record missing from journal;
- unexpected journal record;
- duplicate logical identity;
- same identity with conflicting content digest;
- ordering/range mismatch;
- unsupported or out-of-scope event family;
- manifest references missing, uncommitted or mismatched artifacts;
- journal tail or transaction durability cannot be determined.

The verifier must not repair any mismatch. It must report exact record identity, source references, sequence/range and digests where safe. A report of `NOT_PERFORMED` or `BLOCKED` is not a reconciliation pass.

## 7. Report contract requirements

The final report is a deterministic evidence artifact, not an authority by itself. At minimum it should contain:

- report schema/version, verifier source commit and verifier build identity;
- exact run/store descriptor and before/after artifact inventory;
- trusted anchor references and authority status;
- input path, byte size, raw SHA-256 and schema for every artifact;
- check ID/version, status, blocker IDs, input/source references, expected contract, observed result, match count, evidence digest and blocked/not-run reason;
- ledger row count/head and independently trusted anchor comparison;
- checkpoint generation/parent chain and cursor bindings;
- source-reference and event-family coverage;
- reconstructed-versus-stored state comparison results;
- persisted journal versus expected stream reconciliation;
- recovery classification and non-mutation result;
- limitations, policy dependencies and overall disposition.

Use at least `PASS`, `FAIL`, `BLOCKED` and `NOT_RUN` as distinct statuses. Missing authority/input is BLOCKED; a check not attempted is NOT_RUN; observed contradiction is FAIL. Overall PASS must be impossible while a required check is blocked, not run or failed. Report self-hashing may detect accidental report alteration, but any trusted attestation/head mechanism remains a separate policy decision.

## 8. Fail-closed conditions

At minimum, no overall PASS is possible if:
- the store snapshot is incomplete or changes during inspection;
- there is no approved trusted genesis/head authority;
- strict parsing, record bounds or required schemas fail;
- source mode or a required source reference is unresolved or has zero/multiple matches;
- a source manifest cannot be recomputed exactly;
- event-family scope is ambiguous or lifecycle coverage is incomplete;
- checkpoint ancestry is incomplete, forked, substituted or regressed;
- full-prefix reconstructed state differs from stored checkpoint state;
- persisted journal differs from the expected stream;
- manifest/transaction state is missing, uncommitted or durability-unknown;
- non-mutation cannot be demonstrated for the complete inspected artifact set.

A fail-closed result must preserve all inputs and report the reason. No automated recovery action is part of the verifier.

## 9. Dependency and blocker mapping

| Blocker | Verifier architecture dependency |
|---|---|
| B1 — identity, digest and source projections | Strict parser, frozen identity/canonicalization, source resolver, envelope and journal projections, golden vectors. |
| B2 — empty-store genesis | Approved genesis/init evidence, trusted head, complete checkpoint ancestry. |
| B3 — durability ambiguity recovery | Commit manifest contract, recovery classifier, no-repair crash-state evidence. |
| B4 — capacity and retention | Frozen record/batch limits, bounded parser, measured store growth and storage-exhaustion policy. |
| B5 — VPS filesystem and lock | Approved target root/mount/lock contract and empirical filesystem durability evidence. |
| B6 — independent verifier/report | Independent pipeline, authority model, report schema and independently reviewed reproduction. |
| B7 — reconciliation and crash suite | Full-prefix reconstruction, journal equality, complete non-mutation proof and fault/restart acceptance evidence. |

All seven blockers remain OPEN. The architecture can be documented before policy decisions are made, but it cannot be accepted or implemented as a frozen contract until the prerequisite decisions and evidence are resolved.

## 10. Source basis and limitations

Reviewed on `detector-warmstart-v1`:
- `src/paper_evidence_ledger_v1.py` — `2513fd4b20b0feb0e517e7a0e213b6c845b91822`
- `src/unified_five_phase_read_only_replay_v1.py` — `a8439d70de92db4767a7b445dd12596890345b2b`
- `src/unified_five_phase_atomic_checkpoint_v1.py` — `43ec56e59f5e105e371a48798699accff4c84841`
- `src/unified_five_phase_observation_supervisor_v1.py` — `c52e11ab1da73e0ea211f441cb59c2530bcf82f3`
- `src/unified_five_phase_observation_envelope_v1.py` — `20d88f76c2fa7863436c3ca979afe19c330a038f`
- `src/phase3_candidate_event_adapter_v1.py` — `8ae479fbb8329cae2812a454b7a05247ec627f8b`
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_report_outline_v1.md` — `29b2b618f991370262b40f51c02aab9cf1998f54`
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md` — `89cd72cc0819954e46e90e268482bbe34a693b4c`
- `docs/research_checkpoints/2026-12-02_durable_observation_checkpoint_source_data_reconstruction_map_v1.md` — prior reviewed map on this branch.

This review reads source text only. It does not establish that any test passes, that any filesystem behavior is durable, that historical source artifacts are available/verified, or that a live store currently exists in the expected layout. It does not run code, tests, workflows, a collector, VPS commands or paper observation.

## 11. Disposition

This document is an architecture map only. It closes no blocker, freezes no policy, authorizes no implementation or empirical acceptance, and does not alter canonical Price Action control. All B1–B7 remain OPEN; `price-action-v1` remains outside this workstream.
