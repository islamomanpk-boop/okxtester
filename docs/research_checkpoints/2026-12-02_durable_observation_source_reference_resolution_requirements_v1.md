# Durable observation source-reference resolution requirements v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Status: documentation-only source review; no implementation, tests or runtime activity

## 1. Purpose

This review maps each source reference carried by the current five-phase observation and Phase 3 candidate records to the evidence that an independent verifier would need to resolve it. The central rule is that a syntactically valid identifier or digest is not a source proof: each reference must bind to exactly one row or immutable artifact in an approved, independently trusted source snapshot.

This document does not select a source mode, identity projection, candidate-cluster event scope, canonicalization change, trust anchor or implementation. All seven durable-observation blockers remain OPEN.

## 2. Source-reference resolution rule

For every reference, the verifier must:

1. Identify the approved source mode and immutable source snapshot to which the reference belongs.
2. Resolve the reference against that snapshot, not against an arbitrary path or an untrusted caller-provided dictionary.
3. Require exactly one match. Zero matches, multiple matches, or a match in the wrong source mode are failures.
4. Compare all available dimensions: source type, event family, schema, asset, instrument, timestamp, sequence, source identity, source digest, receipt/availability constraints and expected payload linkage.
5. Recompute the relevant row and manifest digests from the resolved raw evidence using the correct versioned byte contract.
6. Preserve the distinction between logical event identity, content hash, ledger row identity, candle identity, source manifest and checkpoint cursor.
7. Record the exact matched source artifact and row location in the verifier report.

A digest that matches a field inside an untrusted event is not enough. The verifier must independently calculate it from the resolved source constituents.

## 3. Reference inventory

| Reference family | Present representation | Exact resolution obligation | Current gap |
|---|---|---|---|
| Ledger lifecycle row | Phase 3 envelope `source_ledger_event_id` and `source_ledger_event_type` | Resolve to one row in the trusted ledger; compare row event ID, event type, sequence, event hash, asset/instrument, event time, receipt time and candidate payload. | Envelope identity does not carry ledger sequence or event hash; exact row lookup is required. |
| Candidate source identity | Candidate payload `source_event_id`, `source_event_row_ids`, `source_event_type` | Resolve through the correct Phase 3 source artifact and source-identity scheme; compare all source rows and the candidate rule/version. | This is not necessarily a ledger event ID. Rejection, breakout and failed-breakout sources have different identity construction. |
| Observation 15-minute constituents | 15 `observation_15m_source_minute_event_ids` and 15 hashes | Resolve each ID to one confirmed minute source row, verify order/contiguity/instrument/asset and hash, then recompute the 15m manifest. | References omit direct ledger sequence; lookup must bind ID and hash to the same unique verified row. |
| Signal 15-minute constituents | Signal IDs/hashes/manifest, when signal availability is populated | Resolve independently, then verify the current producer's equality rule to observation 15m references, open time and availability. | Same source set is currently required; verifier must enforce it rather than trust equality of supplied lists. |
| First eligible minute | `first_eligible_minute_source_event_id/hash` | Resolve to one minute row at the exact first eligible minute open; check it is the first eligible observed minute after signal availability and that receipt/availability semantics match. | Fields prove an ID/hash pair only; they do not independently prove the absence of an earlier eligible row. |
| First later minute after a gap | `first_later_minute_after_gap_source_event_id/hash` | Resolve to the first later observed minute row after the missing expected minute; prove the gap and that no earlier subsequent row exists in the trusted source sequence. | Same issue: a matching row alone does not prove it was the first later row. |
| Phase 3 13-bar context | 13 timestamps plus `context_source_manifest_sha256` | Resolve all 13 exact 4H context bars, each with unique source constituents and exact order; recompute the context manifest and verify family-specific lag/end-time rules. | Current candidate event retains timestamps and a digest, not a complete per-bar constituent identity list. |
| Phase 3 threshold seed | `source_sha256_manifest_id`, source file paths and Git blob IDs | Resolve exact immutable feature CSVs and G0-04/G0-05 artifacts; verify bytes, expected schema, asset mapping, rule versions and seed outputs. | Paths are descriptive references, not byte proof; prior inventory did not retrieve and verify every historical artifact byte. |
| Phase 1/2/4/5 4H state | Envelope `source_observation_id`, `source_manifest_hash`, bar-open and availability timestamps | Resolve the 4H state to 240 ordered confirmed minute constituents (or an explicitly approved alternative source-mode proof); recompute the manifest and state input. | Envelope carries digest and observation ID, not all 240 constituent references. |
| Daily context | Optional daily manifest and availability timestamp in phase-state payload | When present, resolve 1,440 ordered confirmed minute constituents and recompute the daily manifest; prove it was available before the dependent 4H state. | Current envelope does not independently resolve/recompute daily constituents. |
| Checkpoint global cursor | Sequence, ledger event ID/hash and receipt timestamp | Bind all cursor dimensions to one exact trusted ledger row. | Existing replay does this for the supplied checkpoint cursor, but it does not establish a trusted ledger head or full ancestry. |
| Phase 3 route cursors | Per-asset sequence, event ID/hash and receipt timestamp | Bind each route cursor to exactly one market-candle row for that asset and prove it is not ahead of the global cursor. | Existing replay binds route cursors to rows in the verified ledger; complete checkpoint-prefix reconstruction remains absent. |

## 4. WebSocket ledger-backed minute row

For the current business-WebSocket source mode, `phase3_candle_aggregator_v1.py` normalizes a `market_candle` row only after checking:

- event type is `market_candle`;
- ledger instrument matches the expected asset;
- payload source is OKX business WebSocket and the expected URL/channel;
- candle is confirmed and confirmation flag is `1`;
- the candle row has the expected nine fields and timestamp lies on the UTC one-minute grid;
- enclosing ledger `event_id` matches the deterministic instrument/time candle identity;
- enclosing ledger `event_hash` is a SHA-256 value;
- candle row digest matches `candle_sha256`;
- raw message digest matches `raw_message_sha256`;
- raw WebSocket message parses and its candle row matches the normalized row;
- ledger event time and receipt-age constraints match the candle timestamp.

For this mode, the aggregator's `source_event_id` and `source_event_hash` are copied from the enclosing ledger row's `event_id` and `event_hash`. The verifier must nevertheless check the raw candle/message evidence too; the ledger event hash alone does not prove upstream authenticity.

The ledger verifier currently checks row schema, sequential numbering, previous-hash linkage, unique event IDs, event allowlist, payload object, event hash and timezone-aware timestamps. It does not itself perform all of the candle-specific checks above. Therefore ledger-chain validation and market-candle source validation are separate verifier stages.

## 5. Manifest reconstruction requirements

### 5.1 Phase 3 15-minute observation manifest

The current projection is:

- schema: `PHASE3_15M_SOURCE_MANIFEST_V1`;
- 15m bar open timestamp;
- ordered list of 15 source event IDs;
- ordered list of 15 source event hashes.

The verifier must resolve each ordered pair to a unique trusted minute row, ensure exact 60-second progression and same asset/instrument, confirm the expected 15-minute bucket and confirmation state, and recompute the manifest. A correctly formatted digest with unresolved or reordered IDs is not a pass.

The existing producer's canonical JSON for this manifest uses sorted keys, compact separators, UTF-8 and `ensure_ascii=False`. Preserve that byte contract for existing artifacts; do not substitute the envelope-v1 canonicalizer.

### 5.2 Phase 3 4-hour manifest

The current shared-stream adapter derives a 4H source manifest from 16 ordered 15m manifest IDs, the 4H open timestamp and a 240-minute constituent count. Each 15m manifest in turn binds its 15 ordered minute IDs and hashes.

The verifier must resolve the complete chain down to the 240 minute rows. It must not accept a 4H digest merely because the checkpoint or envelope repeats it.

### 5.3 Unified Phase 1/2/4/5 manifests

The unified aggregator creates source manifests from ordered minute IDs, hashes, source types and source identities, plus asset, timeframe, bar-open timestamp and constituent count. The 4H count is 240; daily is 1,440.

These are not interchangeable with the Phase 3 manifest projections. The verifier must preserve each schema name and field set exactly, including source type and source identity. A source-mode policy is needed because the unified aggregator accepts more than one normalized source type, while the Phase 3 candle-record adapter currently validates the business-WebSocket ledger form.

### 5.4 Phase 3 13-bar context manifest

The candidate validator requires 13 consecutive 4H timestamps and checks the final timestamp against the candidate family's lag rule. The candidate also carries a context manifest digest.

The current event does not expose a complete per-bar list of source minute IDs/hashes. A verifier cannot prove exact 13-bar provenance from timestamps and a digest alone. A future contract must either:
- add a versioned explicit constituent/source-reference projection for each context bar; or
- define a separate immutable context artifact whose trusted content can be resolved and whose digest and row identities are independently anchored.

No option is selected here.

## 6. Candidate-source resolution is source-family-specific

The current candidate adapter constructs different source identities:

- **Rejection candidates:** derive a logical source identity from collapsed rejection evidence and retain source row IDs, with the G0-05 rejection physical identity scheme.
- **Breakout candidates:** derive from the raw G0-04 crossing source event identity and crossing row ID, with the G0-04 raw-crossing identity scheme.
- **Failed-breakout candidates:** link a source breakout to confirmation identity and derive a separate candidate source identity; the source breakout must match the failure result's referenced source breakout.

Consequently, `source_event_id` cannot be treated as a universal ledger-row key. The verifier needs a registry of source identity schemes and versioned resolvers. Each resolver must identify the immutable source artifact, exact row(s), expected schema, asset, family, rule version and transformation that produces the candidate identity. Synthetic or derived `source_event_row_ids` must be distinguished from physical row IDs.

The threshold/feature source Git blob IDs and SHA-256 manifest ID are useful version/provenance inputs, but the verifier must retrieve the exact artifact bytes or an independently trusted immutable artifact manifest. A path string or a blob ID copied into a candidate payload is not, by itself, proof that the artifact used for the candidate is the artifact being verified.

## 7. First-minute and gap proof

The candidate producer resolves a pending candidate against subsequent minute records. The verifier must independently establish the temporal sequence, not just validate the final reference fields.

For a candidate with signal availability at (t):
- the expected first eligible minute open is exactly (t);
- if that row is present, its unique source ID/hash must be bound to the corresponding confirmed minute record and its receipt time must satisfy the causal availability contract;
- if it is missing, the disposition's later-minute reference must identify the earliest subsequent observed minute, and the verifier must establish that the expected minute was absent in the authoritative source sequence;
- if the source ends before resolution, the explicit source-end/censoring state must be verified against the trusted source boundary;
- no later row may be substituted for the first row merely because its ID/hash is internally consistent.

This requires a complete ordered source view over the relevant time interval and a declared source-mode gap model. A ledger-only sequence, a historical CSV row index and a REST bridge cursor are not interchangeable.

## 8. Lifecycle ledger row and event-family scope

The evidence ledger allows four Phase 3 lifecycle event types: `candidate_source_observed`, `candidate_available`, `candidate_disposition` and `candidate_cluster_finalized`. The current unified envelope adapter accepts only the first three.

For each included lifecycle event, the verifier must resolve the envelope's `source_ledger_event_id` to exactly one trusted ledger row and compare:
- top-level ledger event ID, event hash, sequence and schema;
- ledger event type and instrument;
- event and receipt timestamps;
- payload asset, candidate ID, source event ID, family and state;
- all source-minute/context/threshold references relevant to that lifecycle event.

The unresolved `candidate_cluster_finalized` mismatch must be decided in a versioned scope contract. Excluding it requires an explicit out-of-scope disposition and retained-ledger treatment. Including it requires a versioned envelope mapping, exact cluster identity, member resolution, deterministic member ordering and reconciliation semantics. Neither behavior is authorized by this review.

## 9. Identity and digest domains must remain distinct

| Field | What it identifies or hashes | What it does not prove |
|---|---|---|
| Ledger `event_id` | One source ledger row's logical identity. | Trusted ledger authority or upstream exchange authenticity. |
| Ledger `event_hash` | Ledger row content excluding its own hash field, under ledger canonicalization. | That the row is the authoritative source or that its candle is genuine. |
| Candle `source_event_id` | Deterministic minute-candle identity in the current WS adapter. | Complete raw-message or source-mode verification without the other fields. |
| Candle `source_event_hash` | Current WS adapter's enclosing ledger event hash. | A separate independent candle digest. |
| Candidate payload `source_event_id` | Candidate's underlying logical source identity. | A universal ledger-row lookup key. |
| Candidate `source_event_row_ids` | Candidate source row references under a source identity scheme. | That each item is a physical ledger row ID. |
| Envelope `event_id` | Logical identity from the envelope-family projection. | Full envelope content integrity or source provenance. |
| Envelope `event_sha256` | Complete envelope content under envelope-v1 canonicalization. | Trusted source history or journal commit authority. |
| Source manifest digest | Ordered constituents under one specific manifest schema. | The identity/authenticity of constituents unless they are resolved. |
| Checkpoint cursor | Ledger position and row identity claimed by a checkpoint. | Full checkpoint ancestry or semantic correctness of saved state. |

The current envelope canonicalizer defaults to `ensure_ascii=True`; the ledger canonicalizer uses `ensure_ascii=False`. The Phase 3 candidate manifest helper explicitly uses UTF-8/`ensure_ascii=False`. Preserve each existing contract and require golden vectors. Duplicate JSON object keys must be rejected at raw-byte ingestion, before parsing into a dictionary.

## 10. Fail-closed resolution cases

The independent verifier must reject or block:
- no source-mode authority or source artifact anchor;
- zero or multiple matches for any referenced ID;
- one ID with conflicting content hashes or provenance;
- correct ID but wrong event type, asset, instrument, source schema or timestamp;
- duplicate, missing, reordered or non-contiguous minute constituents;
- a manifest digest that does not recompute from resolved rows;
- a first-minute/gap reference that is not the first row required by the causal rule;
- incomplete 13-bar context constituent proof;
- missing or byte-mismatched historical feature/threshold artifacts;
- unsupported lifecycle event family or silently dropped cluster-finalized record;
- same envelope logical ID with different content digest;
- same envelope content digest with different source artifact/head binding;
- source snapshot movement or incomplete inventory during verification.

No mismatch is repaired or overwritten. Report the exact failed reference and leave all inputs unchanged.

## 11. Blocker mapping and unresolved decisions

| Blocker | Reference-resolution dependency |
|---|---|
| B1 — identity, digest and source projections | Distinct identity domains, source-mode-specific tuples, manifest schemas, duplicate-key/type rules and golden vectors. |
| B2 — empty-store genesis | Trusted source snapshot start and independently anchored ledger/checkpoint roots. |
| B3 — durability ambiguity recovery | Exact source/journal/manifest range and artifact reference resolution. |
| B4 — capacity and retention | Bounded raw inputs, indexes and resolver working set; retained source artifacts must remain available for the declared horizon. |
| B5 — VPS filesystem and lock | Stable, complete, read-only source snapshot and path/root identity. |
| B6 — independent verifier/report | Independent resolvers for each source mode and event family, plus auditable per-reference results. |
| B7 — reconciliation and crash suite | Exact expected-envelope source references and one-to-one persisted-journal comparison. |

Still unresolved: authoritative source mode; whether historical CSV/REST modes are allowed; exact candidate source artifact anchors and identity resolver registry; 13-bar context constituent projection; cluster-finalized scope; journal source cursor/hash projection; first-minute/source-end boundary semantics; trusted head/genesis; canonicalization and strict-parser contract.

## 12. Source basis and limitations

Reviewed source blobs on `detector-warmstart-v1`:
- `src/paper_evidence_ledger_v1.py` — `2513fd4b20b0feb0e517e7a0e213b6c845b91822`
- `src/phase3_candle_aggregator_v1.py` — `0fb7d7c3a36cefb3cabc11b788c81247f2f1f235`
- `src/phase3_unified_shared_stream_adapter_v1.py` — `ddc13852478150bc9a02fcc50239fa49b90d5d42`
- `src/unified_candle_aggregator_v1.py` — `e3ee23866005ec957841080381e8d4e061f2dddb`
- `src/phase3_candidate_event_adapter_v1.py` — `8ae479fbb8329cae2812a454b7a05247ec627f8b`
- `src/phase3_prospective_candidate_engine_v1.py` — `b9291da4555dc969ef4597495a8bba5aa70c5af1`
- `src/unified_five_phase_observation_envelope_v1.py` — `20d88f76c2fa7863436c3ca979afe19c330a038f`
- `docs/research_checkpoints/2026-12-02_durable_observation_source_authority_event_scope_review_v1.md` — `4c6ef3aca5ad7892ef75a679fd89211fc0022b92`
- `docs/research_checkpoints/2026-12-02_durable_observation_identity_source_binding_ambiguity_review_v1.md` — `a749de45d829a334193a182cdb190b1ce88731eb`

This is a source-text review only. No code or tests were run, no artifacts were resolved against a live store, and no source-mode or policy decision was made. The review does not prove current runtime data completeness or filesystem durability.

## 13. Disposition

Documentation only. No blocker is closed; no policy is selected; no implementation, test, collector, VPS, paper-observation or exchange action is authorized. B1–B7 remain OPEN and canonical `price-action-v1` remains untouched.
