# Checkpoint source-data reconstruction map v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: documentation-only, read-only source inspection

## 1. Scope

This map follows the checkpoint state inventory one level down: which source records, manifests and derived inputs would be required to independently rebuild each persisted state family. It records source-code contracts, not proof that the source data currently exists, is immutable, or is sufficient for a full historical rebuild.

## 2. Reviewed implementation files

| File | Blob SHA | Relevance |
|---|---|---|
| `src/unified_candle_aggregator_v1.py` | `e3ee23866005ec957841080381e8d4e061f2dddb` | Confirmed 1m ledger-row normalization, direct 15m/4H/1D aggregation, partial buckets and source identity |
| `src/phase3_unified_shared_stream_adapter_v1.py` | `ddc13852478150bc9a02fcc50239fa49b90d5d42` | Phase 3 conversion of shared-stream bars and 15m/4H provenance manifests |
| `src/phase3_prospective_candidate_engine_v1.py` | `b9291da4555dc969ef4597495a8bba5aa70c5af1` | Candidate lifecycle, pending resolution, range/breakout/rejection state |
| `src/phase3_range_context_v1.py` | `f3eb0879917df7e199081f5d71445b4c1a77070d` | Historical threshold seed, 13-bar context, prior feature snapshots and pending calibration context |
| `src/incremental_structure_state_v1.py` | `814ffc97370d45d48f16801bbab35961846eb1eb` | 4H/daily five-bar pivot state and bounded pivot/window history |
| `src/incremental_er_rv_state_v1.py` | `e86ad99439715d2a61bc24bdf33468299e5e7d2e` | 4H ER(24), population RV(24), prior-only linear Q75(540) state |

Previously reviewed coordinator files remain unchanged for this map: atomic checkpoint `43ec56e59f5e105e371a48798699accff4c84841`, supervisor `c52e11ab1da73e0ea211f441cb59c2530bcf82f3`, context `0c1d8cc6b63a7817952ddb204e51bb64313fcc25`, and replay `a8439d70de92db4767a7b445baeefdbfb9ad9448`.

## 3. Canonical input stream

The shared aggregator accepts confirmed 1m `market_candle` ledger records for the frozen five-asset universe. Each normalized minute carries asset/instrument, timestamp, OHLCV, confirmed status, source type, source event ID, source event hash and source identity. The aggregator requires confirmed rows, checks instrument/asset identity, timestamp order, OHLC geometry and allowed source type, and tracks gaps.

Direct timeframe definitions in the aggregator are 15m = 15 minutes, 4H = 240 minutes and 1D = 1,440 minutes. Each completed bar retains constituent minute event IDs, event hashes, source types and source identities. Incomplete buckets and gap-discarded rows are separately counted; a reconstructed state must reproduce those counters and bucket boundaries, not silently fill missing minutes.

**Required source package:** the complete immutable verified ledger prefix from a trusted genesis through the checkpoint's global cursor, plus the exact source contract and source identity resolution for every `market_candle` row. A source ledger hash chain alone proves byte linkage, not that an upstream candle is authoritative or that the source identity points to the intended exchange observation.

## 4. State-family input map

| Persisted state | Inputs required for independent rebuild | Important source-level detail |
|---|---|---|
| Shared 1m→15m/4H/1D aggregator | Every confirmed 1m row in the prefix for each asset, including source identity/type/ID/hash | 15m, 4H and 1D are aggregated directly; preserve gap handling, partial buckets, per-timeframe discarded-minute and completed-bar counts |
| Phase 3 15m bars | Exactly 15 ordered 1m constituents per completed 15m bar | Manifest hashes bar-open timestamp plus 15 source IDs and hashes |
| Phase 3 4H bars | Exactly 240 ordered confirmed 1m constituents, represented as 16 15m manifests | 4H manifest hashes 16 ordered 15m manifest IDs and minute count; resulting bar includes OHLCV and source manifest fields |
| Phase 3 range context | Phase 3 4H bars with minute-manifest provenance, threshold seed, 13-bar rolling history and prior feature snapshot | Current builder requires complete 4H bars, validates 240-minute/16×15m provenance, tracks gaps, pending calibration and context counters |
| Phase 3 threshold seed | Five `{asset}_features_original_v1.csv` files plus G0-04 artifact ZIP, threshold CSV and G0-05 source manifest identities | Seed builder expects 2,178 lagged contexts per asset, 2,177 selected threshold rows, 2,177 matured priors and a fixed final coverage-exception snapshot |
| Phase 3 candidate lifecycle | Ordered Phase 3 15m bars, corresponding 4H context, source-observation ledger rows, exact first-eligible minute and subsequent observation minutes | Pending candidates are resolved against the first eligible minute; source-end finalization is a distinct disposition path |
| Phase 3 failed-breakout observer | Original breakout candidate source plus each later 15m bar in its observation horizon | Engine persists breakout candidate source records and observer state; verifier must reproduce both source registry and derived observer state |
| Phase 3 rejection state | Historical rejection boundary snapshot, active rejection context, per-boundary incremental state and subsequent 15m bars | Engine persists `current_context_wrapper`, `active_rejection_context` and `active_rejection_states`; these must be rebuilt from their exact context windows |
| 4H structure per asset | Causal 4H bars with bar timestamp, availability timestamp, high, low and close | Five-bar strict pivot confirmation; gaps clear rolling window and pivot histories; checkpoint keeps max-five window and up to two high/low pivots |
| Daily structure per asset | Causal daily bars with timestamp, availability, high, low and close | Same incremental structure algorithm with 1D interval; exact daily source rows and as-of availability must be proven |
| ER/RV per asset | Causal 4H close series and exact availability timestamps | ER window 24, RV window 24, prior RV history 540; checkpoint stores bounded close/return/prior-RV deques and last bar/output |

## 5. Phase 3 seed and context dependency

The Phase 3 range builder is not seeded from the live 1m stream alone. It initializes its expanding prior threshold state by replaying five historical feature CSVs and checking pinned G0-04/G0-05 source identities. Its manifest records policy/population IDs, artifact hashes, feature Git blob IDs, per-asset counts and the fixed coverage exception. Independent reconstruction therefore needs those exact historical feature files and artifacts, not merely the live ledger.

At runtime the Phase 3 range builder retains up to 13 4H bars. Once mature, it derives a 12-bar channel from the most recent 12 bars, computes efficiency and overlap across the retained window, hashes a context manifest, and holds a pending context/calibration width until the next contiguous 4H bar confirms completion. A gap marks pending context incomplete and clears the context bar buffer/previous snapshot. The checkpoint must be compared against a replay of these exact transitions.

## 6. Five Phase 1/2/4/5 contexts

Each asset's context processes a matching daily close before its 4H close when their availability timestamps tie. Its state consists of separate 4H and 1D structure detectors, one 4H ER/RV detector, and last input/output records for both timeframes.

Structure state stores a five-bar window, pivot histories and last output. ER/RV stores 25 closes, 24 returns and up to 540 prior RV values (bounded deques), plus last bar/output. These bounded states are sufficient for continuing the incremental algorithm only if the prior prefix and algorithm version have independently been proven; they do not themselves prove how the state was reached.

## 7. Phase 3 lifecycle source-reference requirements

For each candidate, the verifier needs to resolve the candidate source event and its identity separately from the ledger lifecycle row identity. It must also resolve the exact observation-bar provenance, the first eligible minute source and the later observation rows used to determine disposition. Pending candidates must remain pending if their first eligible minute is absent; a later row must not be substituted. Source-end censoring must be reconstructed only from an explicitly bounded source end.

The engine checkpoint includes `pending_candidates`, `breakout_candidates`, sorted `seen_candidate_ids`, `active_rejection_states`, current/active context wrappers, breakout and failed-breakout observer checkpoints, and nested range-context/aggregator state. A verifier must rebuild these maps/sets and observer internals from source records, then compare deterministic canonical projections. Checking only that the candidate maps are well-formed or that their enclosing digest matches is insufficient.

## 8. Known limitations and unresolved inputs

1. The checkpoint's `source_file_paths` are path strings, not content-addressed proof that the referenced source files still exist or are unchanged. A verifier needs pinned file identities/content hashes and a source-mode policy.
2. The live shared stream uses source IDs/hashes and 1m constituent manifests; the historical threshold seed uses feature CSV Git blob IDs and G0-04/G0-05 artifacts. These are distinct source domains and need an explicit binding between policy/version and runtime seed.
3. The Phase 3 candidate engine's legacy candle aggregator is checkpointed but required to remain pristine/unused on the shared-stream route. Verifier should assert this invariant, not accidentally replay through both aggregators.
4. The bounded 13-bar range context, five-bar structure windows and ER/RV deques cannot replace a full-prefix independent rebuild. They are continuation state only.
5. This source review did not retrieve or verify the actual historical CSV/artifact bytes, the complete runtime ledger, any source manifests on disk, or any checkpoint instance. Presence and completeness remain unknown.
6. Source-mode distinctions (verified evidence ledger, confirmed WS rows, historical CSV, REST bridge, collector-originated WS) remain policy decisions. No mode is selected here.
7. The current checkpoint/replay code does not expose a complete independent prefix reconstruction comparator or persisted-observation-journal reconciliation.

## 9. Minimum independent reconstruction bundle

Before an independent verifier can claim state parity, it needs: (a) trusted genesis and ledger head; (b) a stable byte snapshot of the complete ledger prefix; (c) frozen source-mode and source-identity contracts; (d) the exact historical threshold-seed CSV/artifact package with verified hashes; (e) versioned aggregation and state projection specifications; (f) all five asset streams without silent gaps; (g) candidate lifecycle source records and first-minute references; (h) canonical state projections for every nested component; and (i) a report that distinguishes unavailable, blocked, not-run, failed and passed checks.

## 10. Blockers and guardrails

- **B1 OPEN:** source modes, identities, historical seed binding, constituent manifests, candidate lifecycle references and canonical projections.
- **B2 OPEN:** trusted genesis and full prefix ancestry.
- **B3 OPEN:** stable ledger snapshot and ambiguity/recovery semantics.
- **B4 OPEN:** full-prefix replay workload, memory and storage bounds.
- **B5 OPEN:** actual target filesystem, store-root inventory, lock and path-race proof.
- **B6 OPEN:** independent verifier, input provenance, full-prefix reconstruction and report.
- **B7 OPEN:** parity, source tamper, gap, lifecycle, replay and fault acceptance.

No source code or tests were run. No collector, runtime write, VPS inspection/change, paper observation, exchange action, order/fill/PnL operation or Price Action gate promotion occurred. This is documentation-only on `detector-warmstart-v1`; `price-action-v1` remains untouched.