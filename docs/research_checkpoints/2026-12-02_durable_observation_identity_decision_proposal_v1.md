# Durable observation identity decision — proposal v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: proposal; requires review before implementation

## Existing envelope identity behavior

Inspection of `src/unified_five_phase_observation_envelope_v1.py` shows that both event families already receive deterministic SHA-256 identities:

- Phase 1/2/4/5 state snapshot identity is derived from schema version, event kind, asset, availability timestamp, source observation ID, and source manifest hash.
- Phase 3 candidate lifecycle identity is derived from schema version, event kind, asset, source event ID, candidate ID, source ledger event ID/type, and event time.
- The envelope includes `event_id` and `event_sha256`; the latter hashes the complete envelope including `event_id`.

## Proposed store rule

The durable observation store should **preserve the envelope's existing `event_id` as its idempotency key** and verify `event_sha256` using the exact envelope-v1 contract. Do not mint a second event identity or derive IDs from journal position, process counters, receipt time, or generation.

On ingest:
1. Validate the envelope with its existing adapter/schema contract.
2. Recompute and verify `event_id` using the envelope's event-family identity projection.
3. Recompute and verify `event_sha256` using its exact v1 canonicalization contract.
4. Compare envelope identity/content by `event_id` and `event_sha256`: equal pair is an envelope-level match; same ID with a different digest is a hard conflict.
5. Separately compare the persisted source-binding tuple (including applicable source ledger/event/manifest identities, hashes, sequence/cursor, and asset routing) against the incoming tuple. A mismatch is a provenance conflict even if the envelope digest is unchanged.
6. Do not describe source provenance as covered by `event_sha256` unless the exact field is actually part of the envelope's hashed projection.

## Digest vocabulary and canonicalization

- `event_id`: existing deterministic envelope-v1 identity.
- `event_sha256`: existing envelope-v1 digest; preserve its current bytes and output.
- `journal_event_digest`: optional proposed digest for a normalized journal record. Its byte projection and covered source-binding fields remain **BLOCKED**. Do not create or rely on it until a reviewed schema and golden vectors define it.
- Source-ledger `event_hash` and journal chain `record_hash` remain separate integrity domains.

The envelope module's private `_canonical` uses `json.dumps(..., sort_keys=True, separators=(",", ":"), allow_nan=False)` with Python's default `ensure_ascii=True`; `paper_evidence_ledger_v1.canonical_bytes` explicitly uses `ensure_ascii=False`. These produce different byte representations for non-ASCII strings. The durable store must not assume journal canonical bytes can be substituted when verifying existing envelope hashes.

Before implementation:
- freeze a versioned envelope canonicalization contract and retain current v1 hash behavior;
- separately define journal-record canonical encoding and source-binding projection;
- reject duplicate JSON keys at parser boundaries before normalization/hashing;
- include Unicode golden vectors and independent reproduction for both envelope families and journal records.

Do not silently change v1 hash outputs. A new envelope schema version with canonicalization migration would require a separate deliberate decision and parity tests.

## Acceptance tests required

- Fixed golden vectors for both event kinds, including Unicode payload values.
- Repeated adaptation of identical inputs yields identical IDs and digests.
- Changes to any identity-projection field change the ID.
- Changes to non-identity payload fields preserve ID but change envelope digest, producing a conflict for an already stored ID.
- Source-binding tuple changes are detected independently, even when envelope ID/digest remain equal.
- Duplicate event IDs in one batch and same-ID/different-digest records fail closed.
- Existing v1 hashes remain byte-for-byte stable.
- Any journal digest has its own explicit golden vectors and cannot be conflated with envelope or source-ledger hashes.

This proposal does not modify code or authorize durable persistence, collectors, paper observation, execution, or gate promotion.
