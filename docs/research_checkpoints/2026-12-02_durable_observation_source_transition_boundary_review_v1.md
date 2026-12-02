# Durable observation source-transition boundary review v1

Date: 2026-12-02
Branch: detector-warmstart-v1
Stage: D0 — documentation-only boundary and provenance review
Status: transition requirements and unresolved options; no policy selected

## 1. Purpose and boundary

This review examines how a future durable-observation store could move between historical CSV/REST evidence and prospective WebSocket capture without falsely implying uninterrupted coverage, equivalent provenance or live-time causal availability.

It builds on the source-authority comparison and cross-mode reconciliation review. It does not approve any source mode, choose a transition protocol, define an operational cutover time, set source precedence, authorize backfill or start a collector. No code, tests, fixtures, workflows, collector, VPS, runtime writes, paper observation, exchange actions, orders/fills/PnL, cleanup, merge or canonical `price-action-v1` change is authorized or performed.

## 2. Why a transition is a first-class evidence boundary

A historical artifact and a live capture may contain the same normalized candle but answer different questions:

- Historical CSV may establish that a byte-identified artifact contains a row under a declared schema. It may not establish when the row first became available to a live detector.
- A REST bridge may preserve request/response and pagination evidence if recorded. Response time is not automatically the original market-data receipt time.
- A WebSocket capture may preserve raw message bytes and local receipt metadata. It still needs trusted source/collector authority and interval-completeness evidence.

Therefore, a transition is not merely a change in file path or collector setting. It is a provenance boundary that affects the strongest claims available before and after it.

## 3. Transition identity and boundary record

A future transition contract should require a separately identifiable, immutable transition record. The exact schema is not selected, but the record would need to bind:

- transition ID and schema version;
- store identity and source-mode IDs on both sides;
- source authority/anchor references for each mode;
- instrument/product/contract scope and candle intervals;
- declared historical coverage start/end and its boundary convention;
- declared live-capture start boundary and its event-time/receipt-time semantics;
- exact source artifact/manifest digests and ledger genesis/head references;
- transition creation/approval provenance, if a governance process is adopted;
- overlap and gap accounting references;
- normalization contract versions on both sides;
- explicit causal-claim limitations;
- verifier disposition and unresolved exceptions.

The transition record itself would need an independent trust anchor. A self-hash stored beside the data it describes would prove byte consistency only, not independent approval or authenticity.

## 4. Time domains must remain separate

A future schema must not conflate:

1. candle event/bucket time;
2. exchange publication or message timestamp, if supplied;
3. local WebSocket receipt time;
4. REST request start and response completion time;
5. CSV acquisition/download time, if recorded;
6. durable-store append/commit time;
7. verifier observation time.

Each timestamp needs a named clock/source, unit, timezone, parsing contract and uncertainty/quality statement. Missing values remain missing. Do not derive a live receipt timestamp from a candle timestamp, file modification time, REST response time or store append time.

A historical row can be admitted as historical evidence under a future policy, but it must not be presented as having been observed by the live detector at the candle close. Likewise, a live receipt timestamp cannot be backdated to the exchange candle boundary.

## 5. Coverage boundary and interval accounting

A transition must define exact interval semantics. A possible convention for discussion is half-open ranges `[start, end)`, but that convention is not approved here. The owner must specify whether endpoints refer to candle open times, close times, receipt times or acquisition request bounds.

The verifier should report separate sets:

- historical-declared coverage;
- historical rows actually resolved;
- live-declared capture interval;
- live rows actually resolved;
- overlap buckets with two or more independently resolved records;
- gaps between declared intervals;
- gaps inside each source's declared interval;
- duplicates and out-of-range records;
- ambiguous or incomparable buckets.

No transition may infer completeness from the last historical row being adjacent to the first live row. Expected minute-grid evidence and per-mode completeness proofs are separate requirements. Missing buckets must remain explicit; no forward-fill, interpolation or synthetic candle is allowed.

## 6. Overlap is a comparison window, not an automatic handoff

A future transition may include an overlap interval to compare historical and live sources. That interval should be declared before comparison and bounded by exact instrument, interval and bucket rules.

For each overlap bucket, retain:
- all source-specific immutable references;
- original raw bytes or retained raw artifact references;
- original timestamps and provenance;
- normalized values under each versioned normalizer;
- comparison classification (agreement, conflict, incomparable, duplicate or unresolved);
- any approved policy reference and disposition.

Agreement in overlap can show that two sources produced matching values for the compared buckets under the declared normalization contract. It does not prove historical or live completeness outside the overlap, establish source authenticity, or justify deleting one source's evidence.

No overlap duration, required match percentage, tolerance or conflict threshold is selected in this review.

## 7. Transition states and failure cases

A future state model could distinguish the following descriptive states. These are not approved runtime states or an implementation mandate:

| State | Meaning | Safe evidentiary interpretation |
|---|---|---|
| Historical-only | Only admitted historical artifacts cover the declared interval | Historical provenance only; no live receipt-time claim |
| Live-capture-started | Live capture has begun but boundary/head/completeness proof is pending | Capture activity alone is not accepted complete coverage |
| Overlap-review-pending | Both modes have records in a declared comparison window | Preserve both; do not select a winner |
| Transition-verified | Required boundary, source anchors, resolution and coverage checks have independently passed under an approved policy | Only the exact scoped claims authorized by that policy may be made |
| Gap-detected | One or more expected buckets are absent or unresolved | Affected interval is incomplete; no synthetic fill |
| Conflict-detected | Sources disagree or are incomparable | Preserve both; apply no implicit precedence |
| Authority-unverified | One side lacks a required trusted source/anchor | Dependent provenance claim remains BLOCKED |
| Snapshot-unstable | Inputs changed or could not be captured as one coherent read-only snapshot | No combined-generation PASS |
| Transition-aborted | Required evidence is missing or a required check fails | Retain evidence and report; no automatic repair or rollback write |

The final state names and semantics require owner approval. A state must never imply that a collector was run or that a runtime transition has occurred when only documentation exists.

## 8. Historical backfill after live capture begins

Late historical backfill is particularly hazardous. It may overlap already captured live rows, fill apparent gaps, contain revisions or reflect a different source acquisition path.

A future policy must explicitly decide whether such backfill is:
- rejected after live capture starts;
- retained as parallel historical evidence only;
- admitted through a versioned reconciliation/revision process; or
- handled by another explicitly specified approach.

No option is selected. If backfill is admitted, it must not rewrite the live ledger, replace a previously observed candle, fabricate an earlier receipt time or erase the original gap report. The record should preserve when the backfill artifact was acquired and when it entered the store, distinct from candle event time.

## 9. Causal availability and downstream phase claims

The strongest safe interpretation depends on evidence mode and time:

- Historical-only rows may support historical descriptive reconstruction if source admission and completeness are proven, but not a claim that a live detector received them at the historical moment.
- Live WebSocket rows may support prospective receipt-time reconstruction only if raw message, receipt clock, source authority, capture boundary and completeness are adequately anchored.
- Mixed-mode intervals require an explicit policy describing which claims are permitted on each side of the transition.
- A phase context or candidate that spans a transition must retain per-constituent source modes and availability semantics. It must not inherit the strongest timing claim from only one constituent.
- If any required constituent has unknown or incompatible availability, the dependent causal claim should be BLOCKED under the eventual report policy.

This review does not approve mixed-mode phase contexts or any detector warm-start behavior.

## 10. Independent-verifier checks and report fields

A future independent verifier should be able to report:

- transition record identity, digest and external anchor status;
- source mode and schema on each side;
- source authority and trusted head/genesis status;
- exact instrument/product/contract and interval scope;
- declared and observed coverage per mode;
- endpoint convention and expected bucket-grid version;
- first/last resolved event-time bucket and receipt/acquisition times, separately;
- exact overlap set, agreement set, conflict set, incomparable set and unresolved set;
- gap, duplicate, revision, out-of-range and ambiguous-reference inventories;
- normalizer versions and canonicalization contract IDs;
- late-backfill references and admission disposition;
- transition state and policy reference;
- causal-availability claim by interval/constituent;
- immutable input snapshot and non-mutation result;
- per-check PASS/FAIL/BLOCKED/NOT_RUN with evidence references.

A missing required field must not be silently populated from another clock or source mode. A report must distinguish unavailable evidence from a verified negative result.

## 11. Future negative fixtures and review vectors

Before any implementation or policy acceptance, an owner-defined fixture set should cover:

1. adjacent historical/live intervals with exact boundary agreement;
2. one-minute gap at the transition;
3. one-minute overlap with identical normalized candle but different raw evidence;
4. one-minute overlap with changed OHLCV;
5. live receipt after event time with delayed arrival;
6. REST response time mistaken for WS receipt time;
7. CSV acquisition time absent or only file mtime available;
8. source clock skew or timezone/unit mismatch;
9. historical backfill arriving after live capture;
10. backfill that conflicts with an already recorded live candle;
11. duplicate and revised historical rows;
12. source authority missing on one side;
13. stale or rolled-back ledger head;
14. transition manifest modified with stale digest;
15. source snapshot changes during verification;
16. apparent adjacency despite an incomplete internal interval;
17. a multi-bar phase context whose constituents straddle the transition;
18. interrupted transition-record/journal commit with ambiguous durability.

Each fixture must define exact expected per-source retention, transition classification, coverage result, causal claim and downstream BLOCKED dependencies. No fixtures or tests were created or run as part of this review.

## 12. Unresolved owner decisions

Still unselected:
- admitted source modes and source authority per mode;
- transition record authority, schema and approval process;
- endpoint and bucket-boundary convention;
- required overlap interval and comparison criteria;
- source precedence or parallel-observation policy;
- late-backfill admission and revision handling;
- clock trust, uncertainty and receipt-time semantics;
- mixed-mode context and causal-availability rules;
- transition failure and recovery policy;
- retention of superseded/conflicting evidence;
- report mandatory fields and overall disposition semantics.

Documentation cannot substitute for these decisions, and no option should be inferred from a successful commit.

## 13. Blocker mapping and disposition

| Blocker | Transition-boundary dependency |
|---|---|
| B1 — identity, digest and source projections | Transition identity, mode-specific source references, clock domains, normalized comparison keys and versioned projections. |
| B2 — genesis/empty-store initialization | Trusted initial boundary and source snapshot; historical absence cannot be interpreted as valid empty genesis. |
| B3 — ambiguous replace/fsync recovery | Transition manifest/journal commit ambiguity and preservation of both pre- and post-transition evidence. |
| B4 — capacity and retention | Retention of historical artifacts, live raw messages, overlaps, conflicts, revisions and transition manifests. |
| B5 — VPS filesystem and writer lock | Stable source snapshot, root identity, lock and target filesystem behavior during cutover/verification. |
| B6 — independent verifier and report | Independent validation of both source modes, transition boundary, coverage, overlap and causal claims. |
| B7 — reconciliation and crash acceptance | Crash/interruption cases around transition, exact expected/persisted records and no partial transition presented as complete. |

All seven blockers remain **OPEN**. No blocker is closed or promoted by this review.

This is D0 documentation only on `detector-warmstart-v1`. No source mode, transition protocol, source precedence, overlap policy, backfill policy or causal rule is selected. No code/tests/fixtures/workflows, collector, VPS, runtime writes, paper observation, exchange actions, orders/fills/PnL, cleanup or merge occurred. Canonical `price-action-v1` and its control documents remain untouched.
