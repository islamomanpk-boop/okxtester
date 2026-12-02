# Durable observation verifier D1 ledger source and identity contract — draft v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D1 — documentation-only, owner-review draft  
Status: PROPOSED; not approved as a frozen contract

## 1. Purpose and boundary

This draft translates the recorded B1 decision into a narrow initial source contract: the initial verifier considers ledger evidence only. Historical-file and REST modes are deferred, not rejected. This draft does not close B1 or B6 and does not authorize implementation, tests, fixtures, workflows, collector/VPS/runtime activity, paper observation, exchange activity, gate promotion, merge, or canonical project-control changes.

The B2 decision also applies: an empty store is valid only when explicitly initialized with a recorded genesis marker; missing or damaged storage is BLOCKED, never treated as empty. A trusted, independently preserved anchor is required, and PASS requires complete-history reconstruction. Ambiguous history is not automatically repaired or recovered.

## 2. Initial source mode

**Admitted for this initial scope:** the durable observation ledger, subject to the identity, provenance, integrity, and completeness requirements below.

**Deferred:** historical CSV/file inputs and REST-derived observations. Their deferral does not imply invalidity. They require separately reviewed identity, provenance, temporal semantics, and comparison contracts before admission.

A verifier run must declare its source mode and scope. It must not silently substitute a deferred source, combine source modes, or describe ledger-only results as full cross-source reconciliation.

## 3. Observation identity — proposed dimensions

A ledger observation should have a stable identity derived from explicit, canonical fields rather than its filename or storage position. Candidate identity dimensions:

- source mode and source/venue identity;
- instrument identity, including the exact instrument identifier and product type;
- observation/event family and event type;
- source event time, with its declared time basis and precision;
- source sequence/cursor or other source-provided discriminator, when available;
- producer/schema version needed to interpret the record;
- a deterministic disambiguator for otherwise indistinguishable events.

These are candidate dimensions, not a finalized tuple. The exact required fields, treatment of absent source sequence, timestamp normalization, duplicate semantics, and canonical encoding remain unresolved. Receipt/collection time, durable-write time, and verification time must remain distinct from source event time; none may be substituted for another.

Identity must be distinct from content integrity: two records may share identity but differ in content, which is a conflict/finding rather than grounds to silently overwrite or deduplicate. Content digests, chain/checkpoint digests, report digests, and identity keys are separate domains and must not be conflated.

## 4. Minimum provenance envelope — proposed

Each admitted ledger record should be traceable to:

- declared source mode and source/venue;
- exact instrument and event family/type;
- source event timestamp and time basis, if supplied;
- receipt/collection timestamp and clock basis;
- producer/build and record-schema version;
- source-provided sequence/cursor or an explicit indication that it is unavailable;
- durable ledger location/reference and append/commit linkage;
- integrity evidence linking the record to its ledger ancestry;
- any transformation/aggregation lineage, with constituent references where applicable.

This list is a minimum proposal for review, not an approved schema. The verifier must not infer upstream source authenticity merely from a matching hash, internally consistent chain, or successful replay.

## 5. Completeness and comparison boundaries

- A supplied checkpoint or internally consistent suffix is insufficient by itself to establish complete history.
- Verification must establish trusted genesis/current-head anchors and reconstruct the complete declared ledger history before PASS.
- Missing, damaged, inaccessible, ambiguous, or unanchored history is BLOCKED/INCOMPLETE, not an empty ledger and not PASS.
- A source disagreement, duplicate identity with differing content, missing constituent, or unsupported event type must remain visible as a finding or blocked condition; it must not be silently normalized away.
- Ledger-only verification does not establish agreement with historical files, REST responses, or upstream exchange truth.

The precise mandatory coverage denominator, lifecycle event inventory, cross-context constituent rules, status vocabulary, aggregation, and report fields remain B6 decisions.

## 6. Open owner/review questions

1. What exact identity tuple and canonicalization apply to each ledger event family?
2. What is the policy when source sequence/cursor is absent or reused?
3. Which source timestamps and clock-basis fields are mandatory, and how are late/backfilled events represented?
4. What provenance fields and lineage are mandatory for derived 15m/4H/daily contexts?
5. Which event families, including lifecycle/finalization events, are in the initial declared scope?
6. What independently preserved mechanism establishes trusted genesis and current head?
7. What is the accepted behavior for duplicate identity, conflicting content, unknown event types, and unsupported versions?
8. What independent evidence distinguishes ledger integrity from upstream source authenticity?

## 7. Explicit non-decisions

This draft does not freeze a schema, digest/canonicalization algorithm, enum, identity tuple, source-authenticity claim, reconciliation authority, report format, or acceptance suite. It does not authorize implementation or tests. B1–B7 remain OPEN, and `price-action-v1` remains untouched.
