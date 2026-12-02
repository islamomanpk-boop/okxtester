# Durable observation end-to-end evidence-chain provenance review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only source and contract review  
Status: gap inventory; no source authority, identity policy or implementation selected

## 1. Purpose and boundary

This review follows the evidence from an original market-data observation through the source ledger, normalized candle, derived manifests, phase state, candidate lifecycle, checkpoint, durable observation envelope/journal, and independent verifier report.

The central question is whether every transition is independently reproducible and bound to an approved source, rather than merely carrying a plausible ID or self-consistent digest from the previous stage.

This is not a claim that the evidence chain is currently complete or trustworthy. It does not select source modes, event scope, identity projections, trust anchors, canonicalization, checkpoint policy, report schema, or implementation. No code, tests, fixtures, workflow, collector, VPS, runtime, paper observation, exchange, order, fill, PnL or canonical Price Action action is authorized or performed.

## 2. Chain model and proof obligations

| Stage | Evidence object | Required independent proof | Known gap / disposition |
|---|---|---|---|
| 0. Upstream market observation | Raw OKX WebSocket message or admitted historical/REST source artifact | Approved source mode; origin and capture context; exact raw bytes; source timestamp and receipt time; instrument/channel; confirmation status; independently anchored source authority | No source mode or historical-source contract selected. Ledger hash alone cannot prove upstream authenticity. |
| 1. Source ledger | Append-only ledger row, sequence, event ID/hash, previous hash | Strict parse; unique IDs; exact canonical bytes; hash chain; trusted genesis and externally anchored current head; no rollback/fork/substitution | Existing chain validation is internal consistency only. Missing ledger can be interpreted as empty genesis; no trusted latest head. |
| 2. Candle normalization | Confirmed one-minute market_candle payload and raw-message references | Resolve exactly one ledger row; compare event family, instrument/asset, URL/channel, timestamps, receipt-age, confirmation flag, deterministic identity, candle digest and raw-message digest; reparse raw message and recompute normalized candle | Current Phase 3 WS adapter performs important candle checks, but they are not all supplied by generic ledger verification. Source-mode policy remains open. |
| 3. Aggregation/manifests | 15m, 4H and daily bars with ordered constituent identities/hashes | Resolve every constituent against one immutable source snapshot; prove uniqueness, ordering, continuity, same instrument, bucket boundaries and availability; recompute each versioned manifest from raw constituents | Phase 3 15m/4H and unified Phase1/2/4/5 manifest contracts differ. Full independent resolution is not present in current replay. |
| 4. Phase context/state | Phase 3 13-bar context; Phase1/2/4/5 4H and daily structure/ER/RV state | Rebuild from the authoritative source prefix using independently implemented aggregation and state logic; enforce causal availability and exact seed/artifact versions; compare canonical state projection | Phase 3 13-bar context lacks complete per-bar constituent identities in the event. Phase1/2/4/5 checkpoint contexts are not independently rebuilt and compared from genesis. |
| 5. Candidate lifecycle | observed, available, disposition and cluster-finalized lifecycle events; source candidate identity | Resolve each lifecycle row to exactly one source event and candidate rule/version; distinguish ledger row ID from candidate payload source ID; prove transitions, order, asset and source linkage; define cluster-finalized scope | Producer emits four lifecycle event types; current envelope adapter supports three. No scope decision selected. |
| 6. Checkpoint | Generation, parent digest, source manifest identity, global cursor, five route cursors, nested state | Authenticate checkpoint against trusted store/head; traverse complete ancestry to trusted genesis; resolve cursors to exact rows; independently reconstruct prefix state and compare canonical projections | Existing replay validates supplied checkpoint and cursors, restores it, then replays suffix. It does not prove full ancestry or full-prefix state equality. |
| 7. Observation envelope/journal | Envelope ID, event digest, source bindings, journal rows and commit boundary | Freeze envelope-v1 bytes separately from ledger/manifest canonicalization; resolve every source reference; enforce idempotency/conflict rules; reconcile exact committed range with checkpoint and source state | Envelope, ledger and manifest digests are distinct domains. Exact journal digest/projection and source-binding policy remain unresolved. |
| 8. Transaction durability | Journal, immutable checkpoint, manifest, temporary/orphan artifacts | Prove atomic commit boundary, file and directory durability on target filesystem; classify partial writes and ambiguous replace/fsync outcomes; preserve evidence and fail closed | B3 and B5 open. Visibility after replace is not proof of durable commit. No target VPS filesystem evidence. |
| 9. Independent verifier | Captured inputs, trust anchors, pinned verifier build, per-check results | Separate implementation/build; trusted external anchors and scope policy; coherent immutable input snapshot; bounded read-only execution; no common-mode reliance for critical checks | Independence level and authority lifecycle not selected; current producer replay is not an independent verifier. |
| 10. Final report/attestation | Complete report, evidence references, optional signature | Bind exact inputs, source/head anchors, scope, verifier build, run completion, dimension states, check results and final disposition; authenticate report separately if required; independently reproduce | Report schema and attestation policy are not frozen. A report self-hash is not signer or execution authenticity. |

## 3. Identity and digest domains must not collapse

The chain contains several identities that answer different questions:

- Ledger `event_id`: logical identity of a ledger row.
- Ledger `event_hash`: digest of that ledger row under its own byte contract.
- Candle `source_event_id/hash`: in the current WS mode, copied from the enclosing ledger row; candle and raw-message hashes are separate payload evidence.
- Candidate payload `source_event_id` and `source_event_row_ids`: family-specific candidate-source identity, not necessarily a ledger event ID.
- Envelope `event_id`: logical durable-observation identity.
- Envelope `event_sha256`: complete envelope-content digest under envelope-v1 canonicalization.
- Source-manifest digest: digest of an ordered constituent projection for a particular manifest schema.
- Checkpoint digest and parent digest: checkpoint integrity and immediate ancestry references.
- External trust-anchor identity/head: authority evidence independent of the store.
- Verifier build digest and report digest/signature: verifier artifact identity and report-byte integrity/authenticity.

A matching string across two fields does not establish that they share the same semantic domain. Every mapping between domains must be explicit, versioned and checked against the resolved source row or artifact.

Existing canonicalization differences must be preserved until a separately approved migration exists: envelope-v1 uses its established `ensure_ascii=True` contract; ledger and Phase 3 manifest helpers use UTF-8 with `ensure_ascii=False` in their respective projections. Golden vectors, including Unicode and duplicate-key rejection, are required before any contract freeze.

## 4. Cross-stage breaks that prevent an end-to-end PASS

1. **Origin to ledger:** source authority, raw-source provenance and externally trusted ledger head are not established. A valid internal hash chain can still be replaced and rehashed.
2. **Ledger to candle:** generic ledger verification does not by itself prove raw WebSocket message/candle consistency, channel, confirmation and receipt-age semantics.
3. **Candle to aggregate:** constituent IDs must resolve to exact rows in one stable snapshot; a supplied manifest hash is not enough. Phase-specific manifest formats cannot be mixed.
4. **Aggregate to state:** context and state must be independently recomputed from source prefix, with exact seed artifacts and causal availability. Current checkpoint restore is not this proof.
5. **Candidate to lifecycle envelope:** candidate source IDs and ledger lifecycle IDs are distinct; three-vs-four event-family coverage remains a policy gap.
6. **State to checkpoint:** self-hashes and immediate parent checks do not establish trusted genesis, complete ancestry, or semantic state correctness.
7. **Checkpoint to journal:** source references, exact committed range, idempotency and persisted journal reconciliation are not yet frozen or independently demonstrated.
8. **Journal to durable commit:** ambiguous manifest replace/directory-fsync outcomes and target filesystem semantics remain unproven.
9. **Evidence to verifier:** no approved immutable input capture, independent build anchor, source/head trust channel or complete non-mutation proof exists.
10. **Verifier to report:** report authenticity, mandatory-scope policy, finalization and integrated suite-level acceptance remain unresolved.

## 5. Required end-to-end acceptance structure

A future acceptance package should include all of the following, each tied to frozen versioned contracts and exact immutable inputs:

- **Authority package:** store identity, source-mode policy, trusted genesis, independently anchored ledger head, checkpoint head, scope policy, verifier release anchor and authority succession/revocation evidence.
- **Raw-source package:** exact raw message/source artifact bytes, capture metadata, instrument/channel, event and receipt timestamps, confirmation and source authenticity evidence.
- **Resolution package:** exactly-one-match resolution for every ledger, candidate, minute, aggregate, context, cursor and checkpoint reference; explicit zero/multiple/wrong-family failures.
- **Reconstruction package:** independently recomputed candle rows, 15m/4H/daily manifests, five phase contexts, Phase 3 pending/candidate lifecycle state, checkpoint ancestry and full-prefix canonical state.
- **Persistence package:** envelope and journal byte vectors, committed-range reconciliation, idempotency/conflict evidence, genesis and crash matrix, durability classification, filesystem/lock/capacity results.
- **Verifier package:** independently pinned source/build/dependencies, trust-anchor retrieval record, immutable input snapshot, strict parser/resource limits, read-only execution evidence and independent reproduction.
- **Report package:** per-check evidence and dependencies, snapshot/non-mutation/durability dimensions, explicit NOT_RUN/BLOCKED reasons, completion marker, overall disposition, exact report digest and any separately approved attestation.
- **Non-mutation package:** before/after inventory and byte digests over the approved protected scope, with changes and attribution separated; report outputs and scratch artifacts kept outside that scope.

A successful local check or a green documentation-only commit cannot substitute for this integrated package. No single stage may self-certify the preceding stage's authenticity.

## 6. Fail-closed propagation

- If source authority or the trusted head is absent, all dependent provenance/authenticity claims are BLOCKED; internal hash-consistency checks may still be reported separately.
- If the input snapshot is incomplete or unstable, no dependent check may claim it consumed one coherent generation. Independent checks that do not depend on those inputs may still run.
- If a reference has zero or multiple matches, wrong type/instrument/schema, conflicting digest, reordered/missing constituents or invalid availability, the relevant frozen requirement is FAIL; downstream dependent checks are BLOCKED where their inputs are no longer trustworthy.
- If checkpoint ancestry or prefix reconstruction is unavailable, checkpoint semantic correctness and downstream state/journal reconciliation cannot PASS.
- If commit durability is unknown, acknowledgement/committed-state claims remain BLOCKED; no recovery write or cleanup is implied.
- If verifier build identity, scope policy or report finalization is unproven, the overall result cannot PASS.
- Keep FAIL and BLOCKED as distinct findings. A composite overall label, if needed, requires owner approval; do not hide blockers behind a single severity ranking.
- NOT_APPLICABLE requires an explicit policy reference and rationale. Missing evidence is not a basis for NOT_APPLICABLE.

## 7. Open policy decisions — none selected

Still requiring explicit owner decisions include:
- admitted source modes and authority for each mode;
- historical CSV and REST bridge contracts;
- candidate-cluster-finalized event scope;
- exact source-binding projections and whether a journal event digest is required;
- genesis/head authority and rollback-resistant publication;
- checkpoint and full-prefix reconstruction contract;
- snapshot boundary and non-mutation metadata scope;
- verifier independence level, code-reuse boundary and build/release authority;
- report mandatory-scope, NOT_APPLICABLE and composite-result semantics;
- signing/attestation, custody, freshness, rotation, revocation and recovery;
- target filesystem/lock, capacity, retention and archive policy.

## 8. Blocker disposition and guardrails

All seven blockers remain **OPEN**:

- B1 — identity, digest and source-binding projections.
- B2 — genesis/empty-store initialization.
- B3 — ambiguous manifest-replace/directory-fsync recovery.
- B4 — capacity and retention.
- B5 — target VPS filesystem and writer lock.
- B6 — independent verifier and report schema.
- B7 — reconciliation and crash acceptance suite.

This review does not close or promote any blocker. It is documentation-only on `detector-warmstart-v1`; it does not authorize implementation, tests, workflows, collector start, VPS access, runtime writes, paper observation, exchange interaction, orders/fills/PnL, or any change to canonical `price-action-v1`.
