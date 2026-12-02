# Durable observation store B1 projection inventory — review draft v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: source-inspection inventory only; no projection frozen and no implementation authorization

## Purpose

Record what the existing envelope adapter actually identifies and carries, so B1 can be resolved from code rather than inferred from document summaries. This inventory is not a journal schema or digest specification.

## Existing envelope identity projections observed

From `src/unified_five_phase_observation_envelope_v1.py`:

### Phase state snapshot

The current `event_id` identity projection contains exactly:

- `schema_version`
- `event_kind=PHASE_STATE_SNAPSHOT`
- `asset`
- `available_ts_ms`
- `source_observation_id`
- `source_manifest_hash`

The envelope payload additionally carries the 4H bar-open and availability times, source manifest/observation IDs, phase labels, structure/daily context, metrics, status, and explicit no-execution flags. These payload fields are covered by the envelope's `event_sha256`, but are not all part of its `event_id` projection.

### Phase 3 candidate lifecycle

The current `event_id` identity projection contains exactly:

- `schema_version`
- `event_kind=PHASE3_CANDIDATE_LIFECYCLE`
- `asset`
- `source_event_id`
- `candidate_id`
- `source_ledger_event_id`
- `source_ledger_event_type`
- `event_time_utc`

The wrapped payload carries source-ledger event type/ID, candidate ID/family/state, source event ID, the 15-minute source-minute manifest hash, and the original candidate payload, plus no-execution flags. The envelope's `event_sha256` covers the complete wrapped envelope.

## Canonicalization facts

- Envelope-v1 `_canonical` uses sorted keys, compact separators, `allow_nan=False`, and Python's default `ensure_ascii=True`, then encodes with the default UTF-8 encoding.
- The source evidence ledger's `canonical_bytes` uses sorted keys, compact separators, `ensure_ascii=False`, `allow_nan=False`, and explicit UTF-8.
- These are distinct byte contracts. Preserve existing envelope-v1 hashes; do not reuse the source-ledger canonicalizer for envelope verification.
- The source ledger's `event_hash`, envelope `event_sha256`, and any future journal digest/chain hash are distinct integrity domains.

## B1 decisions still unresolved

1. Define the journal record schema and the exact source-binding tuple per event family, including whether source ledger sequence, source event hash, source manifest hash, and cursor are mandatory or independently verified references.
2. Decide whether a journal-level event digest is necessary. If retained, freeze its exact field projection and canonical bytes; otherwise explicitly specify the integrity linkage that replaces it.
3. Define journal chain/hash fields independently from envelope and source-ledger hashes.
4. Specify duplicate JSON-key rejection at the actual ingestion boundary; the existing envelope adapter accepts Python dictionaries and does not itself parse raw JSON.
5. Publish golden vectors for both envelope families and every approved journal/source-binding projection, including non-ASCII data, and independently reproduce them.

## Required review questions before B1 closure

- Does every persisted source reference resolve uniquely in the verified source ledger, and what exact fields prove that?
- For Phase 1/2/4/5, is the source observation ID plus source manifest hash sufficient, or must the source row's sequence/hash and cursor also be stored?
- For Phase 3, which source ledger row(s) are authoritative: the candidate lifecycle event row, the underlying market observation references, or both?
- Can two envelopes with identical `event_id` and `event_sha256` but different external provenance be constructed? If so, define and test the independent provenance conflict rule.
- Are timestamp normalization and equal-time ordering frozen across both event families?

## Disposition

B1 remains **OPEN**. This inventory narrows the review but does not select a projection, establish golden vectors, or authorize code/runtime changes. Keep the blocker register authoritative.
