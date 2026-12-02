# Durable observation source-authority mode comparative review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only comparison  
Status: comparative evidence matrix; no source mode or policy selected

## 1. Purpose and boundary

This review compares four source-evidence patterns relevant to durable observations:
1. confirmed WebSocket capture represented in the append-only evidence ledger;
2. historical confirmed CSV artifacts;
3. REST-history bridge artifacts;
4. ledger-only evidence.

These are not four interchangeable ways to prove the same thing. In particular, “ledger-only” describes the evidence boundary available to a verifier, while WebSocket/CSV/REST describe source acquisition or artifact modes. A ledger may contain WebSocket rows or lifecycle events, but the ledger's own hash chain does not independently authenticate the upstream market source.

This review records what each mode can potentially establish, what it cannot establish by itself, required anchors and unresolved gaps. It does not choose option A/B/C from the existing source-authority review, approve a historical mode, select a trust anchor, or authorize code, tests, workflows, collector, VPS, runtime, paper observation, exchange or trading activity. Canonical `price-action-v1` remains outside scope.

## 2. Comparison at a glance

| Dimension | Confirmed WebSocket capture + ledger | Historical confirmed CSV | REST-history bridge | Ledger-only evidence |
|---|---|---|---|---|
| Evidence shape | Raw WS message plus normalized confirmed 1m candle in a ledger row | Immutable file containing historical confirmed candle rows | Immutable REST acquisition/bridge artifact plus manifest | Ledger rows, chain and payloads, without independent raw-source proof beyond what rows retain |
| Strongest direct claim | A particular captured message was parsed into a particular confirmed candle row and recorded with event/receipt context | A particular byte-identified file contains rows satisfying its declared schema/confirmation checks | A particular byte-identified bridge artifact records a defined REST acquisition result | Presented ledger rows are internally consistent under the ledger schema/hash-chain contract |
| Identity anchor needed | Trusted ledger row identity + raw-message and candle digests + source/channel/instrument/time checks | File digest + row index/time/instrument + file schema/version + independent file authority | Bridge-manifest digest + response/artifact identities + request/receipt context + independent bridge authority | Externally trusted genesis and latest head, plus exact row/cursor binding |
| Time/provenance strength | Can retain exchange candle timestamp and local receipt timestamp; permits freshness/receipt-age checks | Usually preserves candle timestamps; original capture/receipt timing may be absent or not equivalent | Depends on bridge recording of request time, response time, endpoint/parameters and raw response | Whatever timestamps and provenance fields were retained; hash chain alone adds no upstream time authority |
| Completeness proof | Requires a defined capture interval, expected minute grid, gap accounting and trusted capture boundary | Requires file coverage interval, expected rows, gap/duplicate accounting and file provenance | Requires request-range coverage, pagination/cursor completeness, response accounting and immutable bridge manifest | Requires trusted ledger head and completeness/retention contract; a valid prefix is not proof it is the complete interval |
| Replay suitability | Strong for prospective event-time/receipt-time reconstruction if raw evidence and ledger are retained | Useful for historical reconstruction if exact bytes and row mapping are retained | Useful if the bridge is immutable, fully specified and independently anchored | Suitable for replaying recorded events, but cannot recreate omitted upstream raw evidence |
| Main limitation | Capture can be incomplete or operator/host-controlled; raw WS authenticity is not established by local hashes alone | File hash proves byte identity, not source origin, capture method, completeness or exchange authenticity | Bridge digest proves artifact identity, not that the REST response was authentic, complete or correctly requested | Internal self-consistency can survive full rewrite/re-hash; absent file may be misread as empty genesis |
| Current project status | Code-level validation facts exist; no store-level authority policy or runtime approval | Adapter-level file SHA/schema/confirmed-row checks exist; no project-level admission policy | Adapter can bind to immutable bridge-manifest SHA; no project-level admission policy | Existing verifier checks chain/cursors; no externally trusted genesis/head |
| Present disposition | Candidate evidence mode only | Candidate evidence mode only | Candidate evidence mode only | Integrity input only; not sufficient alone for upstream authenticity |

## 3. Mode-specific proof obligations

### 3.1 Confirmed WebSocket capture plus ledger

**What the current code path can check (as previously reviewed):**
- expected `market_candle` event family and instrument/asset;
- OKX business WebSocket source/channel/URL claims;
- confirmed candle status and confirmation flag;
- UTC one-minute timestamp grid;
- deterministic instrument/time event identity;
- normalized candle-row digest and raw-message digest;
- parse raw message and compare its candle row to normalized payload;
- event time and receipt-age constraints;
- append-only ledger sequence, previous-hash linkage, unique event IDs and row hashes.

**What this still does not prove by itself:**
- that the capture host or producer was uncompromised;
- that the raw message truly originated from the claimed exchange endpoint rather than being fabricated before recording;
- that no messages/minutes were omitted during the interval;
- that the presented ledger is the authoritative latest ledger rather than a stale or rewritten copy;
- that the local filesystem commit was durable through power loss or ambiguous fsync;
- that a locally computed digest is anchored outside the store.

**Additional evidence required:** independently trusted source/collector identity, immutable raw-message retention, trusted ledger genesis/head, capture interval and gap manifest, receipt-time semantics, anti-rollback head publication, plus target filesystem durability evidence. The WebSocket route is prospective evidence; it should not silently be treated as equivalent to historical backfill.

### 3.2 Historical confirmed CSV

**What the current adapter path can check (as previously reviewed):**
- whole-file SHA-256;
- expected schema;
- confirmed-row filtering/validation;
- source identity can be tied to the VPS file SHA.

**What this still does not prove by itself:**
- who created or downloaded the file;
- which exchange endpoint, product, instrument and query parameters produced it;
- whether the file covers the complete requested interval;
- whether duplicate, missing, revised or reordered rows were handled correctly;
- original receipt time or live availability ordering;
- that the file was not replaced together with its locally stored digest.

**Additional evidence required:** external file digest anchor, acquisition record, endpoint/product/instrument/interval metadata, exact row schema/version, row-count and coverage manifest, duplicate/gap accounting, immutable retention and a source-specific verifier. If receipt-time causality is required, historical candle timestamps alone may be insufficient.

### 3.3 REST-history bridge

**What the current adapter path can check (as previously reviewed):**
- source identity can bind to a verified immutable REST bridge-manifest SHA.

**What this still does not prove by itself:**
- that the REST response actually came from the claimed endpoint;
- that request parameters, pagination, time range and instrument were correct;
- that every page/response was retained and assembled without omission or duplication;
- that the bridge manifest is anchored independently of the artifact;
- that historical REST data has the same temporal/receipt semantics as prospective WebSocket capture.

**Additional evidence required:** raw response bytes, endpoint and request parameter record, request/response timestamps, pagination/cursor chain, response status/headers where retained, instrument/product identity, row normalization version, full coverage accounting, externally anchored manifest and independent recomputation. This must remain a separate provenance contract unless an explicit policy proves a particular equivalence.

### 3.4 Ledger-only evidence

**What it can establish:**
- internal ledger schema, sequential numbering, unique event IDs, previous-hash linkage and event hashes;
- exact cursor-to-row binding within the supplied ledger;
- replay of events that are actually present.

**What it cannot establish alone:**
- upstream exchange authenticity if raw-source proof is absent;
- completeness of the ledger interval without a trusted external head and retention boundary;
- authenticity of genesis or latest head when both are inferred from the presented ledger;
- semantic correctness of candle normalization or derived state unless those are independently recomputed;
- durability of a commit after filesystem failure.

**Additional evidence required:** externally anchored genesis and current head, trusted store identity, strict parser, raw source references or an explicit statement that only ledger-internal integrity is being claimed, plus complete-prefix reconciliation. Ledger-only may be an input boundary for narrow integrity checks, but must not be labelled as full source authenticity.

## 4. Claims matrix: what each mode may honestly claim

| Claim | WebSocket + ledger | Historical CSV | REST bridge | Ledger-only |
|---|---|---|---|---|
| Internal byte/hash consistency | Yes, if all raw and normalized bytes are retained and recomputed | Yes, for exact file bytes and rows | Yes, for exact bridge bytes and manifest | Yes, for supplied ledger bytes and chain |
| Upstream origin authenticity | Not from local hashes alone; needs external source/collector trust | Not from file SHA alone; needs acquisition authority | Not from bridge SHA alone; needs acquisition/endpoint authority | No, unless upstream proof is separately included and resolved |
| Source interval completeness | Requires capture-boundary and gap evidence | Requires file coverage manifest and acquisition proof | Requires request/pagination completeness evidence | Requires externally anchored head and interval/retention contract |
| Receipt-time causality | Potentially, if receipt metadata is trustworthy and retained | Usually not inherent; cannot infer missing receipt time | Only if request/response timing is retained; not equal to live WS receipt | Only if original receipt evidence exists in ledger |
| Deterministic aggregation | Yes, after unique constituent resolution | Yes, after row-level file resolution | Yes, after response/row resolution | Yes, only for all required source rows present and resolved |
| Five-phase state authenticity | Not by source mode alone; requires full-prefix independent reconstruction | Same | Same | No; replaying stored state or suffix is insufficient |
| Crash durability | No; separate transaction/filesystem acceptance | No; source file immutability/retention separate | No; bridge artifact retention separate | No; B3/B5 required |
| Independent verifier PASS | No, not by itself | No, not by itself | No, not by itself | No, not by itself |

“YES” in the internal-consistency row is conditional on complete immutable bytes being available and the relevant contract being frozen. It is not a claim that the current durable-observation system has passed these checks.

## 5. Cross-mode identity and migration hazards

A future design must not silently normalize away provenance distinctions.

- A WS ledger row has ledger event ID/hash, raw-message hash, candle-row hash, instrument/channel and receipt metadata.
- A CSV row may have file digest plus row locator/time/instrument but no equivalent ledger sequence or original receipt timestamp.
- A REST bridge row may have response/page identity and bridge-manifest digest; it must retain request and pagination lineage.
- A ledger-only row has only the source evidence actually retained in the ledger; absent raw-source fields cannot be reconstructed from its hash.

Therefore:
1. Use separate versioned source-mode schemas or a rigorously specified tagged union.
2. Keep source-mode identity in every manifest and report.
3. Define mode-specific unique row resolution and completeness rules.
4. Reject cross-mode ID collisions or ambiguous matches.
5. Do not synthesize receipt times, ledger sequence numbers or raw-message hashes for modes that never possessed them.
6. Do not combine modes into one uninterrupted interval unless policy defines precedence, overlap reconciliation, gap handling and provenance transitions.
7. Keep historical backfill and prospective live capture distinguishable in downstream causal claims.

## 6. Decision implications — options remain unselected

The existing source-authority review describes three project-level options:

- **A — ledger-only authority:** use a fully verified ledger as the durable-observation source boundary. This still requires external genesis/head authority and explicit limits on upstream authenticity claims.
- **B — ledger plus hash-pinned historical sources:** permit selected historical CSV/REST artifacts alongside ledger evidence, with a separately approved anchor and row-resolution contract for each.
- **C — separate versioned contracts per source mode:** keep each mode's identity, provenance and completeness semantics explicit, accepting greater schema/verifier complexity.

This comparison does not recommend or choose A, B or C. Nor does it approve WS, CSV or REST for any specific phase. An authorized decision must state:
- admitted modes and phase/event families;
- trusted authority and anchor source for each;
- required raw artifacts and retention;
- identity/manifest schema and canonical bytes;
- interval completeness and gap/overlap semantics;
- causal claims permitted for each mode;
- cross-mode transition rules;
- exclusions and how they appear in verifier reports.

## 7. Minimum evidence checklist before a mode can be admitted

For every proposed mode, require:
1. stable source-mode ID and schema version;
2. named authority and independently retrievable trust anchor;
3. exact raw artifact bytes or a justified retained representation;
4. acquisition provenance, instrument/product and time interval;
5. unique row-resolution rule and collision handling;
6. content-digest and canonicalization contract with golden vectors;
7. completeness, gaps, duplicates and overlap accounting;
8. event-time, receipt-time and availability semantics;
9. retention and anti-rollback policy;
10. independent verifier implementation and report fields;
11. negative fixtures for missing, substituted, stale, duplicate and conflicting evidence;
12. explicit allowed claims and known limitations.

If a required item is absent or policy is undecided, that mode's affected provenance claim is BLOCKED, not silently downgraded to PASS or NOT_APPLICABLE.

## 8. Blocker disposition and guardrails

All seven blockers remain **OPEN**:

- B1 — identity, digest and source-binding projections.
- B2 — genesis/empty-store initialization.
- B3 — manifest-replace/directory-fsync ambiguity recovery.
- B4 — capacity and retention.
- B5 — target VPS filesystem and writer lock.
- B6 — independent verifier and report schema.
- B7 — reconciliation and crash acceptance.

This is a D0 documentation comparison only. No source mode, project option A/B/C, lifecycle scope, trust anchor, schema, policy, implementation or test plan is approved. No code/tests/workflows, collector, VPS, runtime writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup, branch merge or canonical `price-action-v1` change occurred.
