# Durable observation cross-mode reconciliation and conflict-policy review v1

Date: 2026-12-02
Branch: detector-warmstart-v1
Stage: D0 — documentation-only contract review
Status: conflict taxonomy and policy options; no policy selected

## 1. Purpose and boundary

This review examines how overlapping confirmed-candle evidence from (a) prospective WebSocket capture recorded in the evidence ledger, (b) historical confirmed CSV artifacts and (c) REST-history bridge artifacts could be compared without silently merging conflicting records, inventing missing timestamps or erasing source provenance.

It is a design-gap review only. It does not select an authoritative source mode, source precedence, normalization contract, conflict policy, overlap window, phase admission rule or verifier implementation. It does not authorize code, tests, fixtures, workflows, collector start, VPS access, runtime writes, paper observation, exchange activity, orders/fills/PnL, cleanup, merge or any change to canonical `price-action-v1`.

## 2. Core distinction: same candle claim is not same evidence

A candidate comparison key may identify the same market interval, but it must not collapse the evidence objects that make the claim.

A future comparison model needs at least three separately retained layers:

1. **Source evidence identity** — the exact WS raw-message/ledger reference, CSV file digest plus row locator, or REST response/page/artifact reference.
2. **Normalized candle claim** — a versioned normalized representation of instrument, interval, timestamp, OHLCV and confirmation semantics.
3. **Comparison result** — the relationship between two independently resolved source records, including normalization versions, differences and policy disposition.

A normalized match does not authorize deletion, replacement or coalescing of either source record. Raw evidence and source-specific identity remain independently addressable.

## 3. Candidate comparison key and unresolved normalization contract

A comparison key could be based on a fully qualified market identity and candle bucket, but the exact tuple is not approved. At minimum, the design must explicitly account for:

- venue and source product family (for example, swap/perpetual versus spot);
- exact instrument identifier and contract identity, not just a base asset ticker;
- candle interval and bucket-boundary convention;
- UTC epoch/bucket start and timestamp unit;
- source schema and normalization version;
- confirmation/finality semantics.

The following must be frozen before records can be compared as equivalent:

- timestamp parsing, units, timezone and inclusive/exclusive range rules;
- instrument aliases and contract mapping, if any;
- interval bucket anchoring and boundary semantics;
- OHLCV decimal parsing, scale, precision and canonical serialization;
- volume unit/meaning and contract multiplier treatment;
- missing/null/zero handling;
- confirmation status mapping and whether a source represents final or provisional data;
- treatment of source revisions and corrections.

No implicit rounding, float conversion, timezone inference, ticker aliasing or volume-unit conversion is acceptable. If two inputs cannot be normalized under an explicitly versioned common comparison contract, their relationship is UNKNOWN/INCOMPARABLE rather than a match.

## 4. Conflict and relationship taxonomy

A verifier should preserve distinctions between at least these cases. This taxonomy is descriptive; it does not choose the final result labels or severity policy.

| Case | Meaning | Evidence that must remain visible |
|---|---|---|
| Exact source duplicate | Same source-mode identity and same immutable source object referenced more than once | Both references/locations and duplicate detection |
| Same normalized candle, different raw evidence | OHLCV and approved normalized fields match, but raw WS bytes, CSV bytes/row or REST response bytes differ | Each raw digest, acquisition lineage, receipt/request times and normalization version |
| Same bucket, changed OHLCV | Resolved records claim the same market bucket but one or more normalized values differ | Both full normalized values and source references; no winner inferred |
| Confirmation disagreement | One record is confirmed/final and another is provisional, unconfirmed or has different finality semantics | Original confirmation fields and source-specific semantics |
| Duplicate rows within one source | Multiple rows resolve to the same instrument/bucket within one file, response set or ledger interval | All row locators and ordering; no automatic last-row-wins |
| Missing interval | Expected bucket absent under a declared coverage grid | Expected grid, actual neighbors, source interval and coverage authority |
| Extra/out-of-range interval | Record falls outside declared acquisition/capture bounds or bucket grid | Original timestamp and declared boundaries |
| Revision/correction | Same source later supplies a changed representation for a previously observed bucket | Both versions, revision linkage and observed/receipt times where available |
| Out-of-order arrival | Source order differs from candle event-time order | Original source order and event/receipt timestamps |
| Instrument/contract mismatch | Similar symbol but different venue product, contract or instrument identity | Exact identifiers; no alias-based merge |
| Timezone/precision mismatch | Timestamp or numeric values differ due to parsing/scale assumptions | Original bytes/strings and parser/normalizer versions |
| Receipt-time mismatch | Event bucket matches but capture/receipt chronology differs | Each original receipt timestamp and clock/provenance limitations |
| Ambiguous row resolution | A reference maps to zero or multiple candidate source rows | Candidate set and exact unresolved reference |
| Source coverage disagreement | Modes claim different coverage intervals or completeness | Per-mode manifests, requested intervals, gaps and boundaries |

A comparison result must not turn an unproven difference into a harmless normalization artifact. Any tolerated representation difference requires a frozen rule and a reproducible explanation.

## 5. Overlap and coverage are separate from value comparison

A future overlap report should distinguish:

- **Declared overlap** — interval range both source manifests say they cover.
- **Observed overlap** — buckets for which both modes actually resolve records.
- **Comparable overlap** — observed buckets whose instrument, interval, timestamp and normalization contracts are compatible.
- **Value agreement** — comparable buckets whose normalized values agree under the approved equality rule.
- **Conflict set** — comparable buckets with value, confirmation or identity disagreement.
- **Unresolved set** — buckets with missing, duplicate, ambiguous or incomparable records.

Matching a sample of candles does not prove complete coverage. A source may have matching values at every observed overlap point while omitting unobserved minutes. Completeness needs its own expected-grid and acquisition/capture-boundary evidence.

For every claimed interval, a future report needs to expose expected bucket count, observed unique bucket count, missing buckets, duplicate buckets, out-of-range rows, first/last resolved bucket, and the source's declared coverage boundary. The report must identify whether the expected grid is authoritative or merely a derived comparison assumption.

Do not manufacture rows for gaps, forward-fill OHLCV, interpolate prices, infer receipt times or treat absent files/rows as an empty but valid source.

## 6. Conflict-handling policy options — none selected

Potential approaches include:

### Option R1 — fail closed on any conflict

Keep all source evidence and mark the affected comparison scope blocked/failed when a conflict or unresolved mapping occurs. This is simple to audit but can make otherwise usable overlapping evidence unavailable until an owner resolves the discrepancy.

### Option R2 — preserve parallel source observations

Retain each source-mode record as a separate observation and report agreement/conflict without selecting a winner. Downstream consumers would need an explicit policy for whether parallel evidence is sufficient for their claim.

### Option R3 — explicit, versioned authority precedence

An owner could define source precedence by instrument, interval, time range or event family. Such precedence must be versioned, scoped and visible in every report. A precedence rule must never delete or rewrite the losing source evidence, and must state what happens when the preferred source is absent or internally incomplete.

### Option R4 — explicit revision lineage

A source may expose a documented correction/revision chain. The verifier could retain all versions and evaluate the chain under a separately approved rule. It must not infer that a later file or later receipt is authoritative merely because it is newer.

These options are not mutually exclusive in every possible design, but no combination is selected here. In particular, no automatic “WS beats REST”, “REST beats CSV”, latest-arrival-wins, majority-vote or OHLCV-merge policy is approved.

## 7. Source-mode transitions and causal limits

Prospective WebSocket capture can potentially retain both exchange event time and local receipt time. Historical CSV commonly preserves candle timestamps but may not preserve original acquisition or receipt chronology. REST bridge evidence may preserve request/response timing if captured, but those times are not equivalent to live WebSocket receipt time.

Consequently:

- a historical row must not be assigned a fabricated WS receipt timestamp;
- a REST response time must not be relabelled as the original market-event receipt time;
- a backfilled row must remain visibly backfilled, even when its normalized candle matches a live-captured row;
- a source-mode transition must have an explicit boundary and per-mode coverage manifest;
- overlapping rows must remain separately attributable;
- a unified continuous timeline cannot be claimed unless the approved policy defines transition, gap, overlap, conflict and causal-availability semantics.

Historical agreement can corroborate candle values under the admitted contracts; it cannot retroactively prove that a strategy or detector could have observed that candle at a particular live time.

## 8. Resolution and independent-verifier reporting requirements

For each source record, the future verifier would need to report, where applicable:

- source_mode_id and source_schema_version;
- source authority/anchor reference and its verification status;
- immutable artifact digest and raw evidence reference;
- WS ledger event ID/hash, raw-message digest and receipt metadata, where present;
- CSV file digest, exact row locator and acquisition manifest, where present;
- REST bridge-manifest digest, response/page identity, request parameters and pagination lineage, where present;
- exact venue/product/instrument/contract identity;
- original timestamp representation, parsed UTC timestamp and bucket rule version;
- original OHLCV strings/bytes and normalized decimal values;
- confirmation/finality fields and mapping version;
- normalization contract/version and recomputation result;
- expected/observed coverage and gap/duplicate accounting;
- comparison key, peer source reference and match cardinality;
- comparison classification and all differing fields;
- policy reference and disposition, if a policy has been explicitly approved.

Resolution must be exactly-one-match where a contract requires one row. Zero matches, multiple matches, wrong instrument, wrong interval, wrong event family, digest mismatch or incompatible normalization must remain explicit failures/blocks. A verifier must not select the first row, last row, nearest timestamp or most convenient match.

## 9. Prohibited silent transformations

No reconciliation step may silently:

- synthesize a source event ID, ledger sequence, raw-message digest or file/response digest;
- invent receipt/request timestamps or rewrite event time;
- combine OHLCV fields from different source rows into a synthetic candle;
- round or cast values to make conflicting records compare equal;
- discard duplicate or out-of-order records;
- choose a preferred source without a versioned authority rule;
- fill missing minute buckets or extend a source's coverage boundary;
- convert historical evidence into prospective/live evidence;
- erase losing/conflicting source references after a policy decision;
- treat a self-computed hash as an independent source-authority anchor.

All original evidence must remain available for independent review under the applicable retention contract.

## 10. Required future golden vectors and negative fixtures

Before any implementation or policy acceptance, the contract owner would need to define golden vectors for:

1. identical normalized candle from two distinct source modes with different raw bytes;
2. exact same source object referenced twice;
3. changed open, high, low, close and volume, tested independently;
4. confirmation/finality disagreement;
5. duplicate rows within CSV, REST page set and ledger;
6. missing minute, extra minute and interval-boundary inclusion/exclusion;
7. out-of-order event time and receipt time;
8. same symbol but different product/contract identity;
9. timezone, timestamp-unit and decimal-precision mismatch;
10. source revision with preserved earlier version;
11. zero-match and multiple-match resolver outcomes;
12. incomplete REST pagination and incomplete CSV coverage;
13. overlap agreement with a hidden gap outside the overlap;
14. WS-to-historical and historical-to-WS transition boundaries;
15. immutable raw evidence altered while a stale manifest/digest is supplied;
16. canonicalization edge cases including Unicode, decimal formatting and duplicate JSON keys.

Each vector should specify expected resolution, comparison classification, evidence references retained and downstream dependent checks that become BLOCKED. These are requirements for a future decision, not tests run or test approval.

## 11. Blocker mapping

| Blocker | Cross-mode dependency |
|---|---|
| B1 — identity, digest and source projections | Distinct mode-specific identities, common comparison key, normalization versions, canonical bytes and explicit source-reference mapping. |
| B2 — genesis/empty-store initialization | Trusted source snapshot boundary; no absent source artifact may be mistaken for a valid empty source. |
| B3 — ambiguous replace/fsync recovery | Preserve immutable source references and conflict evidence across interrupted journal/manifest commits; do not infer commit from visibility. |
| B4 — capacity and retention | Retain raw evidence, all conflicting versions, indexes, manifests and coverage records for the declared horizon; measure storage requirements. |
| B5 — VPS filesystem and writer lock | Stable read-only source snapshot and path/root identity; no concurrent mutation during verification. |
| B6 — independent verifier and report | Independent mode-specific resolvers, normalization recomputation, conflict classification and per-record report fields. |
| B7 — reconciliation and crash acceptance | Exact expected-vs-persisted observation reconciliation, including duplicate, conflict, gap, revision and interruption cases. |

All seven blockers remain **OPEN**. This review supplies no evidence that any blocker is closed.

## 12. Disposition

This is D0 documentation only. It records the need to preserve parallel source evidence, distinguish normalized-value agreement from provenance identity, and report coverage independently from overlap agreement. It does not select R1–R4, source precedence, normalization rules, admitted source modes or any project policy.

No code, tests, fixtures, workflows, collector, VPS, runtime writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup or merge occurred. The canonical `price-action-v1` branch and its control documents remain untouched.
