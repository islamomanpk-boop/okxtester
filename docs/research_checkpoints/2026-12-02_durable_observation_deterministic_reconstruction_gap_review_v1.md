# Durable observation deterministic state reconstruction gap review v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: read-only source review; documentation-only findings

## 1. Scope and method

Reviewed the exact source blobs on this branch for the unified candle aggregator, Phase 3 shared-stream adapter and portfolio wrapper, incremental Phase 1/2/4/5 context, candidate event adapter/recorder, atomic checkpoint, unified envelope adapter and read-only replay coordinator.

No source files were changed. No tests, workflows, collector, runtime, VPS, paper observation, exchange or trading actions were run.

This review asks a narrow question: do the currently persisted schemas, by themselves, provide enough evidence for an independent verifier to reconstruct the complete state and prove exact durable observation reconciliation?

## 2. Positive capabilities already present

### 2.1 Canonical confirmed-minute aggregation

`UnifiedCandleAggregator` consumes normalized confirmed 1m records and creates epoch-aligned 15m, 4H and 1D bars only after exactly 15, 240 or 1,440 consecutive minute rows. Each completed bar carries ordered source event IDs, source event hashes, source types, source identities, an asset/timeframe/open-time manifest, OHLCV and explicit completeness/gap fields.

Its checkpoint retains the last minute cursor, gap/discard/completion counters and partial bucket rows. This is useful material for deterministic reconstruction, provided the verifier has the exact authoritative minute prefix and validates every source reference.

### 2.2 Five-asset Phase 3 stream state

The shared-stream adapter checkpoint retains, per asset:
- unified aggregator checkpoint including partial buckets;
- Phase 3 candidate-engine checkpoint;
- last receipt timestamp;
- last ledger sequence, event ID and event hash.

The portfolio checkpoint requires exactly the five frozen assets, a common source-manifest identity and an integrity digest. This gives a defined state container, but its self-hashes do not establish that the contained state is the correct result of replaying the source history.

### 2.3 Phase 1/2/4/5 rolling state

Each incremental phase context checkpoint contains 4H structure state, 1D structure state, ER/RV state, last daily and 4H input bars, and their last outputs. The ER/RV checkpoint includes bounded close/return/prior-RV histories; structure checkpoints retain their internal rolling state.

These fields make a deterministic replay comparison plausible. They do not themselves prove the state was generated from the claimed complete source prefix.

### 2.4 Checkpoint and replay boundary

The atomic checkpoint binds generation, parent hash, source-manifest ID, global ledger cursor, five Phase 3 adapter states, five phase-context states and a checkpoint hash. The current replay coordinator verifies the full source ledger chain, binds global and five asset route cursors to exact ledger rows, restores the checkpoint and replays only subsequent market-candle rows.

The replay report explicitly says `persisted_observation_reconciliation=NOT_PERFORMED`. That is the correct limitation to retain.

## 3. Deterministic reconstruction gaps

### G1 — No currently implemented full-prefix reconstruction

The replay coordinator begins from a supplied checkpoint and processes only ledger rows after its cursor. It does not rebuild state from trusted genesis and compare the reconstructed state at the checkpoint cursor with the saved checkpoint.

Required addition: an independent verifier path that reconstructs all five per-asset aggregators, pending Phase 3 candidate-engine state and all five incremental phase contexts from an authoritative source prefix, then compares canonical state projections at the exact checkpoint cursor.

### G2 — Checkpoint ancestry is not independently proven

The checkpoint validator checks generation-1 parent shape and a non-genesis parent hash's format. Checkpoint creation requires a supplied previous checkpoint and links its hash, but the verifier has no specified durable ancestry index or required complete chain traversal to a trusted root. A self-consistent checkpoint can therefore still lack proof of complete historical lineage.

Required addition: enumerate every generation from a trusted genesis record through the committed generation; require exactly one parent per child, no gaps/forks/rollback/substitution, monotonic cursors and an externally anchored committed head.

### G3 — Phase-state envelopes compress away the source rows

The state envelope retains the 4H manifest hash and observation ID, plus daily context manifest hash/availability where present. It does not carry the 240 ordered minute IDs/hashes/types/identities used by the 4H bar, nor the 1,440 source rows for a daily bar. The aggregator has those rows while constructing the bar, but the phase context input and final envelope reduce them to a manifest digest.

Required addition: the verifier must resolve the manifest against the source ledger and independently recompute the ordered 240/1,440-row manifests. If source rows cannot be resolved uniquely, the report must be BLOCKED/FAIL, not infer correctness from the digest string alone.

### G4 — Phase 3 context references are incomplete for exact resolution

Candidate events retain a context manifest hash and 13 consecutive 4H timestamps, along with source file paths and a feature Git blob ID. They do not retain 13 exact source-ledger event IDs and event hashes for those context bars. A timestamp list plus manifest hash is not enough to uniquely bind the referenced context bars to exact verified source rows without a deterministic, authoritative context-manifest resolver.

Required addition: define and preserve a versioned context-source manifest projection that resolves every one of the 13 bars to exact source identity, timestamp, asset, instrument, timeframe, event ID and event hash, and recompute its digest.

### G5 — Phase 3 lifecycle event-family scope mismatch

The candidate recorder can emit `candidate_source_observed`, `candidate_available`, `candidate_disposition` and `candidate_cluster_finalized`. The current unified envelope adapter allowlists only the first three. Thus the producer's possible lifecycle family is wider than the envelope schema's accepted family.

Required decision: either explicitly exclude cluster-finalized records from this journal's declared scope, or approve a new versioned envelope mapping and tests. Do not silently omit them or label the family complete while they remain unsupported.

### G6 — Candidate observation provenance and signal provenance need row-level checks

The candidate adapter validates the 15-minute observation manifest from ordered minute IDs/hashes. Where signal availability is present, it requires the signal 15m provenance to match the observation provenance. The ledger append contract also retains first eligible minute identity/hash, and for missing-minute dispositions a first later minute identity/hash.

Required addition: the verifier must resolve every listed ID/hash to exactly one ledger record, verify instrument/asset/time and confirmed-candle semantics, recompute the 15m manifest, validate the first-minute/gap semantics, and compare signal/observation timestamps. Schema validation alone does not perform those cross-record proofs.

### G7 — Source mode and source authority are not interchangeable

The unified aggregator recognizes three normalized source labels: `OKX_BUSINESS_WS`, `OKX_VPS_CONFIRMED_CSV` and `OKX_REST_HISTORY_CANDLES`. A source label is not proof that the source is an authoritative append-only ledger, that its bytes are immutable, or that its source identity is independently verifiable.

Required decision: freeze allowed authoritative source modes for this store and bind each normalized row to an exact immutable source artifact/ledger identity. Do not mix a historical CSV/REST row and a prospective WebSocket ledger row as equivalent evidence without an explicit policy and provenance bridge.

### G8 — Report digest is not an external trust anchor

The current replay report computes a SHA-256 over its own report payload. This detects later byte changes only if the expected digest is independently retained; it does not authenticate who generated it, when, or whether inputs were authoritative.

Required addition: report verifier commit, input digests, canonicalization ID, and an independently retained report-head/attestation mechanism if trusted report provenance is required. Signature/attestation policy remains undecided.

## 4. Reconstruction proof matrix

| State object | Data retained in checkpoint | What an independent verifier still needs |
|---|---|---|
| 15m/4H/1D partial aggregation | partial minute rows, cursors, counters, bucket state | replayable authoritative source prefix; strict source-row verification; state equality |
| Completed 4H and 1D source provenance | completed bar manifest digests and last phase input bars | exact ordered source-row resolution and manifest recomputation |
| Phase 3 candidate engine | candidate engine checkpoint and pending state | full source prefix replay, exact 13-bar context source resolution, lifecycle completeness |
| Phase 1/2/4/5 contexts | structure/ER-RV rolling state, last inputs/outputs | full source prefix replay and independent state projection equality |
| Global/per-asset ledger cursors | sequence, event ID/hash, receipt time | exact source row match and trusted genesis/head |
| Checkpoint history | generation and parent hash | full ancestry, unique parent/child chain and external root/head binding |
| Persisted observation journal | no proven complete journal-to-source reconstruction in current replay path | deterministic expected stream, exact one-to-one journal reconciliation and commit-manifest binding |

## 5. Recommended next documentation decisions

Before implementation is considered, obtain explicit decisions for:
1. authoritative source mode and source trust root;
2. exact Phase 3 13-bar context manifest projection;
3. whether cluster-finalized is in scope;
4. state projection canonicalization/version for independent comparisons;
5. checkpoint genesis and retained ancestry/trusted-head model;
6. journal-to-source deterministic ordering and exact persisted range;
7. report attestation or trusted report-head requirements.

These decisions should be recorded as policy choices, not guessed from current code.

## 6. Disposition

The schemas contain useful state sufficient to make deterministic reconstruction a realistic design target, but they do not currently prove it. In particular, no implemented full-prefix reconstruction-and-compare or persisted observation-journal reconciliation was identified in the reviewed path.

This review does not close B1 or B6, and does not close B2, B3, B4, B5 or B7. All seven blockers remain OPEN. No implementation, tests, workflow, runtime, collector, VPS write, paper observation, exchange action, trading, or gate-promotion authorization is granted.

## 7. Exact reviewed source blobs

- `src/unified_candle_aggregator_v1.py` — `e3ee23866005ec957841080381e8d4e061f2dddb`
- `src/phase3_unified_shared_stream_adapter_v1.py` — `ddc13852478150bc9a02fcc50239fa49b90d5d42`
- `src/phase3_unified_shared_stream_portfolio_adapter_v1.py` — `2301a53bea54371366a58cf013e96f789db158a5`
- `src/incremental_phase_context_v1.py` — `0c1d8cc6b63a7817952ddb204e51bb64313fcc25`
- `src/phase3_candidate_event_adapter_v1.py` — `8ae479fbb8329cae2812a454b7a05247ec627f8b`
- `src/phase3_candidate_event_recorder_v1.py` — `83c3ed48f1af864d8a800a3959bf210b6c4e29d2`
- `src/unified_five_phase_atomic_checkpoint_v1.py` — `43ec56e59f5e105e371a48798699accff4c84841`
- `src/unified_five_phase_observation_envelope_v1.py` — `20d88f76c2fa7863436c3ca979afe19c330a038f`
- `src/unified_five_phase_read_only_replay_v1.py` — `a8439d70de92db4767a7b445dd12596890345b2b`
- `src/paper_evidence_ledger_v1.py` — `2513fd4b20b0feb0e517e7a0e213b6c845b91822`
