# Durable observation B1/B6 source and verifier proof-obligation review v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: docs-only source review; B1 and B6 remain OPEN

## Scope and exact source revisions inspected

Read-only inspection of:
- `src/paper_evidence_ledger_v1.py` — blob `2513fd4b20b0feb0e517e7a0e213b6c845b91822`
- `src/unified_five_phase_read_only_replay_v1.py` — blob `a8439d70de92db4767a7b445dd12596890345b2b`
- `src/unified_five_phase_observation_envelope_v1.py` — blob `20d88f76c2fa7863436c3ca979afe19c330a038f`
- `src/unified_candle_aggregator_v1.py` — blob `e3ee23866005ec957841080381e8d4e061f2dddb`
- `src/phase3_candle_aggregator_v1.py` — blob `0fb7d7c3a36cefb3cabc11b788c81247f2f1f235`
- `src/phase3_candidate_event_adapter_v1.py` — blob `8ae479fbb8329cae2812a454b7a05247ec627f8b`
- `src/phase3_candidate_event_recorder_v1.py` — blob `83c3ed48f1af864d8a800a3959bf210b6c4e29d2`
- `src/okx_confirmed_candle_collector_v1.py` — blob `362ad6afafa21fc769870cf21b325fc402d7270d`

No code was changed. No tests, workflows, collector, or runtime were run.

## 1. What the current source code proves

### 1.1 Evidence-ledger integrity

The ledger verifier checks:
- newline-terminated records and parseable JSON;
- exact top-level key set and schema version;
- contiguous sequence values and previous-hash linkage;
- unique event IDs and allowed event types;
- object payloads and recomputed per-record event hashes;
- timezone-aware event and receipt timestamps.

Ledger canonicalization is sorted-key compact JSON, UTF-8, `ensure_ascii=False`, and `allow_nan=False`. The event hash covers the record without its `event_hash` field.

These checks establish internal consistency of the bytes presented to the verifier. They do not authenticate the ledger head against an independently trusted external commitment, nor prove that a replacement ledger with a newly recomputed valid chain is the historically authoritative one.

### 1.2 Phase 1/2/4/5 market-source path

The shared aggregator accepts normalized confirmed minutes for the five-asset universe. Its allowed source-type set includes:
- `OKX_BUSINESS_WS`
- `OKX_VPS_CONFIRMED_CSV`
- `OKX_REST_HISTORY_CANDLES`

It builds direct 15m, 4h and 1d bars from exactly 15, 240 and 1,440 consecutive minute rows respectively. Each manifest binds ordered source event IDs, source event hashes, source types, source identities, asset, bar-open timestamp, and expected count. Gaps reset partial buckets rather than being forward-filled.

The Phase 1/2/4/5 envelope, however, carries the 4H manifest hash and derived observation ID, not the full 240-row constituent list. An independent verifier therefore needs the authoritative source artifact and must reconstruct the exact ordered constituent set and manifest; validating the envelope's own hash alone is insufficient.

The aggregator allowlist proves that adapters exist, not that all listed modes have been approved as durable-store authorities. CSV and REST bridge provenance are not equivalent to a verified append-only WebSocket ledger chain. The policy remains unselected.

### 1.3 Phase 3 candidate lifecycle join

The Phase 3 recorder writes candidate lifecycle facts into the same evidence ledger as market-candle rows. It can emit:
- `candidate_source_observed`
- `candidate_available`
- `candidate_disposition`
- `candidate_cluster_finalized`

The unified envelope adapter accepts only the first three. This is a real event-scope mismatch requiring a deliberate policy decision; a verifier must not silently ignore or reinterpret the fourth type.

Candidate payloads contain 15-minute source event IDs and hashes plus a source manifest, and a 13-bar context manifest/timestamp set. The ledger append validator recomputes the 15m manifest, but that does not prove that each referenced ID/hash resolves to exactly one verified market-candle record of the correct asset and time. The context's 13 timestamps likewise do not constitute a row-level, independently reproducible source reference by themselves.

The top-level source-ledger `event_id` copied into `source_ledger_event_id` is distinct from payload `source_event_id`. These must remain separate fields in any future projection.

### 1.4 Existing replay boundary

The read-only replay:
1. validates the checkpoint structure;
2. verifies the full source ledger;
3. binds the global checkpoint cursor to an exact ledger row;
4. binds each of the five Phase 3 route cursors to an exact market-candle row;
5. restores checkpointed state and replays only subsequent market-candle rows.

Its report explicitly says `persisted_observation_reconciliation: NOT_PERFORMED`. It reports newly generated observation IDs; it does not compare them one-to-one with a persisted observation journal, reconstruct all saved state from trusted genesis, or establish complete checkpoint parent lineage.

This replay is a useful component, not the B6 independent durable-store verifier.

## 2. Additional verifier hardening gaps confirmed in source

- Python `json.loads` accepts duplicate object keys by default. The ledger verifier and collector/raw-message parsing do not install a duplicate-key rejection hook. A signed/hash-protected canonical projection must not silently accept ambiguous raw JSON.
- The ledger sequence check compares values to the expected integer but does not explicitly reject booleans; in Python, `True == 1`. Strict schema typing is required.
- Several ledger identity and format fields receive limited type/format validation beyond their use in hashing or set membership.
- A missing ledger path is treated as a valid empty ledger with the zero genesis hash. That is not a defined atomic empty-store genesis protocol.
- The append path's single-write/short-write and fsync failure cases do not establish a recovery protocol for partial or durability-unknown tails.
- The read-only replay's report hash is self-consistency metadata, not an external signature or trusted commitment to report authenticity.

These are code-review observations only; no exploit or failure test was run in this review.

## 3. B1 field/proof obligations — still unselected

Before freezing any journal projection, a separately reviewed contract must specify:

1. **Source authority:** whether only a fully verified WebSocket evidence ledger is authoritative, or whether hash-pinned CSV/REST artifacts are also allowed under distinct source-mode contracts.
2. **State snapshot resolution:** exact asset, timeframe, bar-open time, availability time, source mode, and exact ordered 240/1,440 constituent lookup rules; define gap and duplicate behavior.
3. **Candidate resolution:** exact source-row joins for each candidate event type, including the 15 source-minute IDs/hashes and 13 context bars; decide whether `candidate_cluster_finalized` is in scope.
4. **Reference representation:** decide whether source sequence/hash/receipt cursor are duplicated in the journal or resolved from the verified source artifact. Require exactly one match; zero, multiple, wrong-asset, wrong-type, wrong-time, wrong-hash, or wrong-manifest matches fail closed.
5. **Integrity-domain separation:** retain envelope `event_id`/`event_sha256`, source-ledger `event_id`/`event_hash`, candle/source-manifest hashes, and any future journal digest as distinct named domains.
6. **Canonicalization:** freeze journal canonical bytes, Unicode behavior, numeric restrictions, duplicate-key policy, digest projection and chain semantics only after decisions 1–5. Preserve existing envelope-v1 and ledger-v1 hash bytes; do not normalize old bytes under a new rule.
7. **Golden vectors:** include ASCII and Unicode, integer/bool distinctions, reordered keys, duplicate-key raw inputs, null/optional fields, event-family variants, and tampered source references.

No choice is made by this review.

## 4. B6 independent verifier/report obligations

A future versioned verifier should be a separate read-only path and report distinct outcomes for:

- source-ledger syntax/schema/hash-chain verification and trusted source-head binding;
- source-mode authority and exact source-reference resolution;
- envelope identity and full-envelope digest;
- journal canonical bytes, digest projection and any journal chain;
- committed manifest generation and exact committed journal range;
- checkpoint self-hash, parent lineage, cursor binding and source-prefix reconstruction;
- expected-versus-persisted event reconciliation (missing, extra, duplicate, conflicting identity, conflicting digest);
- five-asset routing and event-family coverage;
- byte-for-byte pre/post non-mutation of source ledger, checkpoint, journal, manifest and existing artifacts;
- recovery classification: confirmed prior generation, confirmed new generation, uncommitted tail, orphan checkpoint, referenced-artifact corruption, or durability-unknown hold.

The report should record schema version, verifier version, exact source commit SHA, source artifact identifiers/hashes, input byte hashes, counts by event family/asset, failure codes, and a deterministic report digest. A report digest must not be presented as an external authenticity signature.

The verifier must not repair, truncate, rewrite, quarantine, or auto-accept artifacts. A separate approved recovery procedure would own any state-changing action.

## 5. B1/B6 dispositions

| Item | Disposition |
|---|---|
| Ledger internal hash-chain checks | Existing capability; not external source authenticity |
| WebSocket 4H/1D manifest reconstruction | Mechanically supported; not yet integrated as accepted durable-store verifier evidence |
| Historical CSV/REST source modes | Implemented adapter modes; durable-store authority unapproved |
| Phase 3 candidate source joins | Partial manifest evidence; exact all-reference resolution not proven |
| Candidate cluster-finalized envelope handling | Scope mismatch; decision open |
| Duplicate JSON-key rejection and strict schema typing | Missing hardening/test evidence |
| Full prefix reconstruction and checkpoint lineage | Not performed by current read-only replay |
| Persisted journal reconciliation | Explicitly not performed |
| Stable independent verifier/report | Not accepted or produced |

**B1 remains OPEN. B6 remains OPEN.** B2, B3, B4, B5 and B7 also remain OPEN. This document closes no blocker and grants no implementation, runtime, collector, paper-observation, exchange, trading, or gate-promotion authorization.

## 6. Next bounded review

The next documentation-only step is to map the current checkpoint and event-family schemas into a proposed verifier report outline, clearly separating facts already validated by existing code from checks that require new independent logic or fixtures. Do not select source authority, digest projection, genesis, or recovery policy on the user's behalf.
