# Durable observation identity and source-binding ambiguity review v1

Date: 2026-12-02
Branch: detector-warmstart-v1
Status: documentation-only source review; no identity contract frozen and no implementation authorization

## 1. Scope and conclusion

Reviewed the current Phase State and Phase 3 envelope identity projections, source-ledger identity/hash fields, canonicalization helpers, and existing B1 review inventory. The current design has several distinct identity layers. They must remain separate, and the current envelope event_id alone is not a sufficient source-provenance proof.

Four concrete ambiguity classes remain: (a) event identity versus full content digest, (b) envelope references versus verified source-row identity, (c) separate canonicalization byte domains, and (d) equal-time ordering and raw JSON parsing. B1 remains OPEN.

## 2. Exact current envelope identity projections

### Phase state snapshot

The current event_id projection is exactly: schema_version, event_kind=PHASE_STATE_SNAPSHOT, asset, available_ts_ms, source_observation_id and source_manifest_hash.

The full envelope event_sha256 covers the complete envelope. Fields such as 4H bar-open time, phase labels, structure/daily context, metrics, status and no-execution flags are not all included in the event_id projection.

Implication: two state envelopes can have the same logical event_id while differing in payload and therefore event_sha256. This is not automatically a hash collision; it is the intended distinction between logical identity and content integrity. The journal must explicitly define whether a repeated logical identity with changed content is a hard conflict, a versioned replacement, or another narrowly specified case. Silent overwrite is unsafe.

### Phase 3 candidate lifecycle

The current event_id projection is exactly: schema_version, event_kind=PHASE3_CANDIDATE_LIFECYCLE, asset, source_event_id, candidate_id, source_ledger_event_id, source_ledger_event_type and event_time_utc.

The full envelope event_sha256 covers the wrapped envelope and payload, including source-minute manifest metadata and original candidate payload.

Implication: source_ledger_event_id is included in logical identity, but source ledger sequence and source ledger event_hash are not fields in this projection. A verifier must resolve that ID against the selected, independently trusted source artifact and compare the exact row's event type, asset/instrument, payload and hash. A matching ID string alone is not sufficient provenance.

## 3. Identity namespaces that must not be conflated

| Field / digest | Meaning | Required treatment |
|---|---|---|
| Envelope event_id | Deterministic logical identity from one event-family projection. | Use only for logical deduplication under the frozen projection. |
| Envelope event_sha256 | Digest of the complete envelope bytes under envelope-v1 canonicalization. | Verify full content; not a source-ledger authenticity proof. |
| Ledger event_id | Identity of one source-ledger record. | Resolve to exactly one row in a verified, trusted ledger. |
| Ledger event_hash | Hash of the source-ledger record excluding its event_hash field, under ledger canonicalization. | Verify ledger chain and exact source row. |
| Candle source_event_id / source_event_hash | Deterministic identity and content hash for the normalized minute candle row. | Compare independently with the enclosing ledger row and raw message evidence. |
| Source manifest hash | Digest binding ordered source constituents under a source-specific manifest projection. | Recompute from resolved rows; do not trust a syntactically valid digest. |
| Checkpoint cursor | Position and row identity in the source ledger. | Bind sequence, event ID, event hash and receipt timestamp to the exact row. |
| Journal digest / chain head | Proposed durable-journal integrity domain. | Still undefined; must not reuse any of the above by assumption. |

Phase 3 has at least three separate references: the lifecycle ledger row (source_ledger_event_id), the underlying candidate source event (payload source_event_id), and the minute observation rows (15 IDs/hashes). The 13 context bars and first-eligible/gap references add further source obligations. Each reference needs its own exact resolution rule.

## 4. Canonicalization boundary

Envelope-v1 currently uses sorted keys, compact separators, allow_nan=False, default ensure_ascii=True and UTF-8 encoding. The source evidence ledger uses sorted keys, compact separators, allow_nan=False, ensure_ascii=False and explicit UTF-8.

These byte contracts differ for non-ASCII values. Existing envelope-v1 hashes must be preserved. A future journal projection must define its own schema version, canonical byte function, encoding and digest projection. Do not silently switch an existing envelope to the ledger canonicalizer.

Raw JSON ingestion is another boundary: the standard Python JSON decoder accepts duplicate object keys by keeping the last value. A verifier that only receives an already-parsed dictionary cannot prove the original raw record had unique keys. Duplicate-key rejection must happen before canonical interpretation at the byte-ingestion boundary.

Required golden vectors include ASCII and non-ASCII payloads, nested key ordering, null/boolean/number edge cases, rejected NaN/infinity, duplicate-key raw JSON, and the exact envelope-v1 compatibility hashes.

## 5. Source-binding tuple — required dimensions, not a frozen schema

For every reference resolved to a source row, the verifier needs enough information to prove exactly one match within an independently trusted source artifact. Candidate dimensions for a ledger-backed WebSocket row include:

- source mode and trusted artifact/head identity;
- ledger sequence, ledger event_id and ledger event_hash;
- ledger event_type and instrument;
- asset and candle interval / event kind;
- candle source_event_id and source_event_hash;
- event_time_utc and received_at_utc;
- confirmed status and source provenance fields;
- raw-message hash / row linkage where the event family requires it.

This list is a proof-obligation inventory, not a decision that every field must be redundantly copied into each journal record. The policy may choose persisted fields or verified lookup, but must specify the exact lookup key, uniqueness proof, cross-field comparisons and failure behavior.

Historical CSV and REST-bridge rows need separate source-mode tuples. They cannot be forced into a ledger sequence/event_hash model they do not possess. Their immutable file/manifest anchor and row identity must be independently specified.

## 6. Required duplicate and conflict semantics

At minimum, the future contract must distinguish:

1. Same event_id, same event_sha256, same resolved source provenance: exact replay/idempotent duplicate candidate.
2. Same event_id, different event_sha256: logical-identity content conflict unless a separately versioned update model is approved.
3. Same event_id and event_sha256, but different resolved source artifact/head or source-row binding: provenance conflict; content hash equality does not cure it.
4. Different event_id, same underlying source row and logical event family: possible duplicate logical observation; require an explicit cross-ID uniqueness rule.
5. One source reference resolving to zero rows or multiple rows: fail closed.
6. One source ID resolving to a row with mismatched event type, asset, instrument, timestamp, sequence, hash or receipt time: fail closed.
7. Equal event timestamps: ordering must use a frozen deterministic tie-breaker; filesystem order or incidental iteration order is not acceptable.

Do not assume these cases are all currently detected. They are requirements for the future contract and independent verifier.

## 7. Strict-type and timestamp edge cases already identified

- Ledger sequence validation currently compares values without explicitly rejecting bool; in Python True compares equal to integer 1.
- Several ledger identity fields are not all strictly type/format validated before use.
- Timestamp parsing checks timezone awareness but does not require a single normalized UTC textual representation.
- Duplicate JSON object keys are not rejected at raw ledger parsing.
- Ledger chain consistency from a zero-hash convention does not authenticate the selected ledger as the authoritative complete source or prevent replacement by another internally valid history.

These are known review findings, not evidence that a particular stored record is corrupt. Fixes require separate implementation authorization and acceptance tests.

## 8. B1 decision register

| ID | Decision / contract item | Dependency | Status |
|---|---|---|---|
| ID-1 | Preserve current envelope-v1 identity and content-hash semantics, including canonicalization compatibility. | Existing format compatibility review | REQUIRED, not newly approved |
| ID-2 | Define per-event-family journal identity and conflict semantics for same ID/same digest, same ID/different digest and same envelope/different provenance. | Source authority and event scope | UNDECIDED |
| ID-3 | Choose exact source-binding tuple or verified lookup contract for each source mode. | Source authority decision | UNDECIDED |
| ID-4 | Define separate journal digest/chain projection, or explicitly state why no journal-level digest is needed. | ID-2 and ID-3 | UNDECIDED |
| ID-5 | Define duplicate-key rejection, strict types, normalized timestamps and deterministic equal-time ordering at raw ingestion. | Journal schema/canonicalization | UNDECIDED |
| ID-6 | Publish independent golden vectors for envelope and journal/source-binding domains. | ID-1 through ID-5 | NOT PRODUCED |

No option is selected by this review. A proposal may preserve existing envelope-v1 bytes while still requiring new journal-level policy decisions.

## 9. Disposition and guardrails

B1 remains OPEN; B2–B7 remain OPEN. This review does not close any blocker or authorize source changes, tests, workflows, collector/runtime activity, VPS writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup, branch merge or Price Action gate changes. Continue documentation-only work on detector-warmstart-v1.

## 10. Source basis

- docs/research_checkpoints/2026-12-02_durable_observation_store_b1_projection_inventory_review_draft_v1.md — blob d6326945e43ac3b20251b09faf058b47479afe1e
- docs/research_checkpoints/2026-12-02_durable_observation_store_b1_source_reference_review_draft_v1.md — blob 528f952310855c9469363ca77db844a42b1a33b5
- docs/research_checkpoints/2026-12-02_durable_observation_source_authority_event_scope_review_v1.md — blob 4c6ef3aca5ad7892ef75a679fd89211fc0022b92
- docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md — blob 89cd72cc0819954e46e90b268482bbe34a693b4c
- src/unified_five_phase_observation_envelope_v1.py — blob 20d88f76c2fa7863436c3ca979afe19c330a038f
- src/phase3_candidate_event_adapter_v1.py — blob 8ae479fbb8329cae2812a454b7a05247ec627f8b
- src/paper_evidence_ledger_v1.py — blob 2513fd4b20b0feb0e517e7a0e213b6c845b91822