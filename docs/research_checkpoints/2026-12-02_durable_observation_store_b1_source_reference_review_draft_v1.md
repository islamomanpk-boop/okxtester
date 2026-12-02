# Durable observation store B1 source-reference review — draft v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: source-contract review draft; B1 remains open

## Scope reviewed

- `src/unified_five_phase_observation_envelope_v1.py`
- `src/paper_evidence_ledger_v1.py`
- Existing B1 projection inventory draft

This review distinguishes fields carried by the envelope from the evidence needed to independently resolve and verify source references. It does not freeze a journal schema.

## Phase 1/2/4/5 state snapshots

The adapter's identity projection binds the event to the asset, availability time, source observation ID, and source manifest hash. The wrapped envelope carries those source identifiers again, along with phase labels/context/metrics.

For durable source verification, the source observation ID and manifest hash must be resolved against the authoritative phase-state source artifact. The adapter code alone does not establish whether a source ledger sequence, row hash, or cursor is available or required for that artifact. Do not assume these values exist or invent them. B1 must name the authoritative source record and specify its exact resolution rule.

## Phase 3 candidate lifecycle

The adapter wraps an existing candidate ledger event and preserves its ledger event ID/type, candidate ID, source event ID, family/state, and source-minute manifest hash plus original payload. The underlying evidence ledger uses its own sequence and hash-chain fields.

Code-level detail confirmed in the reviewed source:
- The wrapper's `source_ledger_event_id` is copied from the source record's top-level `event_id`; `source_event_id` is a distinct payload field and must not be conflated with it.
- The source ledger verifier checks contiguous sequence, previous-hash linkage, unique event IDs, event schema/type, and each record's event hash.
- Candidate source-minute provenance contains 15 minute event IDs and 15 hashes, bound by a manifest computed from the bar-open timestamp and ordered ID/hash lists.
- Candidate context provenance currently exposes a context manifest and 13 source-bar timestamps; this code excerpt does not establish a row-level context source lookup contract.
- Some candidate event types have additional first-eligible/later-minute provenance requirements. The adapter accepts only three candidate event types, while the source ledger also defines `candidate_cluster_finalized`; scope/handling of that fourth type needs an explicit decision rather than an assumption.

At minimum, a verifier must independently resolve the wrapped candidate's source ledger event ID to exactly one verified ledger row and check event type, asset/instrument, candidate identity, and source-minute manifest reference against that row. Whether the journal duplicates the source row's sequence/hash or instead relies on a verified lookup must be an explicit schema decision; the current proposal does not settle it.

## Integrity domains (keep separate)

- Envelope `event_id` / `event_sha256`: deterministic envelope identity and full-envelope digest.
- Source-ledger `event_id` / `event_hash` (and sequence/previous hash): source evidence identity and chain.
- Source manifest hashes: binding to the relevant source dataset/manifest.
- Future journal record/chain digest: not defined; must have its own explicit projection and golden vectors.

A journal record should preserve references to these domains, not substitute one hash for another.

## B1 decisions still required

1. Identify the authoritative source artifact for Phase 1/2/4/5 snapshots and the exact source-row lookup contract.
2. Specify source-binding fields per event family and, where needed, per Phase 3 event type, including whether `candidate_cluster_finalized` is in scope.
3. Define behavior for zero matches, multiple matches, a valid ID with mismatched asset/type/payload, and a source manifest mismatch. All should fail closed unless a separately reviewed rule says otherwise.
4. Decide whether source sequence/hash/cursor are stored redundantly in journal records or resolved from the verified source ledger during verification.
5. Freeze journal canonicalization, digest projection (if any), chain linkage, and golden vectors only after the preceding source-binding decisions.
6. Add fixtures proving same-envelope/different-provenance conflicts are detected independently of `event_sha256`.

## Disposition

The code review narrows Phase 3 source-reference requirements but does not identify the authoritative Phase 1/2/4/5 source artifact or settle journal-level redundancy. B1 remains **OPEN**; no journal projection or digest is frozen, and no implementation/runtime authorization is granted.
