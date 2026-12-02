# Durable observation mixed-source checkpoint reconstruction review v1

Date: 2026-12-02
Branch: detector-warmstart-v1
Stage: D0 — documentation-only reconstruction gap review
Status: source-level obligations and unresolved policy; no mixed-mode design approved

## 1. Purpose and boundary

This review asks whether a five-phase checkpoint can be independently reconstructed when the history it summarizes contains more than one source mode, such as historical confirmed CSV, REST-history bridge evidence and prospective WebSocket capture.

It uses the existing checkpoint state inventory, source-data reconstruction map, source-authority comparison, cross-mode reconciliation review and transition-boundary review. It records requirements and gaps only. It does not select admitted source modes, a source precedence rule, a mixed-source checkpoint schema, transition protocol, canonical projection or verifier implementation.

No code, tests, fixtures, workflows, collector, VPS, runtime writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup, merge or canonical `price-action-v1` change is authorized or performed.

## 2. Existing checkpoint shape and present reconstruction limit

The reviewed checkpoint contains:
- schema version, generation and immediate parent checkpoint digest;
- one shared source manifest identity;
- one global ledger cursor (sequence, event ID/hash and receipt timestamp);
- one Phase 3 portfolio checkpoint;
- exactly five Phase 1/2/4/5 per-asset context checkpoints;
- a top-level checkpoint digest.

The Phase 3 portfolio contains one adapter checkpoint per configured asset. The other five contexts contain incremental 4H structure, daily structure, ER/RV and retained last input/output values.

The existing read-only replay verifies the supplied ledger chain, binds the global and Phase 3 route cursors to exact ledger rows, restores the supplied checkpoint and replays the suffix. It does not rebuild the entire prefix from trusted genesis, independently reconstruct all five phase contexts and Phase 3 pending lifecycle state, or compare their canonical semantic projections. Its report marks persisted-observation reconciliation `NOT_PERFORMED`.

A single global ledger cursor and shared manifest identity do not, by themselves, describe a history whose records may originate from several source authorities and artifact types. Whether such a history can be represented safely depends on a future explicit source-binding contract.

## 3. Mixed-source reconstruction is not a simple concatenation

A mixed-source history has multiple independent dimensions:

- source acquisition mode and source authority;
- immutable artifact identity and row/response/ledger locator;
- instrument/product/contract and interval;
- event time, receipt time, request/response time and store-append time;
- source-specific confirmation/finality semantics;
- normalization contract and canonical numeric representation;
- declared coverage, observed rows, gaps, duplicates and revisions;
- transition and overlap relationships.

Concatenating normalized minute rows into one timestamp-sorted list discards important evidence unless every original source reference and every source-specific limitation remains attached. A common timestamp does not prove identical provenance, causal availability or source authority.

A future reconstruction input should therefore be treated as a collection of independently anchored source segments and records, not as one anonymous candle file. Any projection into a unified causal sequence requires an explicit, versioned policy mapping those source records into the sequence.

## 4. Proposed reconstruction layers (descriptive, not approved schema)

For analysis, the proof obligations can be separated into five layers:

1. **Authority and source inventory** — resolve each source mode, trust anchor, immutable artifact, ledger head/genesis and declared interval.
2. **Source-native reconstruction** — independently parse and validate each WS, CSV or REST artifact using its own byte, schema, row-resolution and completeness contract.
3. **Cross-source reconciliation** — compare only compatible records; retain parallel evidence, conflicts, gaps, revisions and mode transitions.
4. **Causal sequence projection** — only under an approved policy, determine which resolved record(s) may contribute to a particular as-of sequence and what availability time is supportable.
5. **State reconstruction** — rebuild aggregations, Phase 3 range/candidate lifecycle, Phase 1/2/4/5 structure and ER/RV contexts, then compare checkpoint projections.

A PASS at one layer must not imply a PASS at the next. For example, successfully hashing a CSV does not prove its rows may be inserted into a live-time sequence.

## 5. State-family source obligations

| State family | Evidence needed for independent reconstruction | Mixed-source hazard |
|---|---|---|
| Global source position | Trusted source inventory, per-mode coverage and exact final source position for every admitted segment; trusted ledger head where ledger rows are used | A single ledger cursor cannot represent unledgered historical rows or establish a complete cross-mode boundary by itself |
| Shared 1m→15m/4H/1D aggregation | Exact confirmed 1m constituents, source-mode identity, row locator/digest, normalization version, timestamp and availability semantics | Same timestamp from multiple modes may be duplicate, conflict or parallel evidence; no implicit dedupe |
| Phase 3 15m bars | Exactly 15 ordered, uniquely resolved minute constituents and the Phase 3 manifest contract | WS ledger identity and CSV/REST row identity are not interchangeable; manifest must retain each mode-specific reference |
| Phase 3 4H bars | Exactly 240 ordered confirmed minutes represented through the required 16×15m manifests under the current contract | A 4H bar crossing a source transition needs per-constituent provenance and approved availability semantics |
| Phase 3 range context | Exact 4H bars, 13-bar context history, threshold seed and prior feature snapshot | Historical threshold seed files are separate source artifacts from runtime candle evidence; their binding must remain explicit |
| Phase 3 candidate lifecycle | Candidate source identity, lifecycle ledger rows, observation bars, first eligible minute and later disposition rows | A candidate observed in one mode and evaluated in another needs explicit policy; missing first-eligible minute cannot be replaced by a later source |
| Phase 1/2/4/5 4H structure | Causal 4H bars, availability timestamps, exact 240 minute constituents and gap semantics | A mixed-mode bar cannot inherit live availability if some constituents are historical-only or have unknown availability |
| Phase 1/2/4/5 daily structure | Causal daily bars, availability and exact 1,440 minute constituents | Same mixed-constituent and interval-boundary risks as 4H, at a longer horizon |
| Phase 1/2/4/5 ER/RV | Exact causal 4H close prefix, availability timestamps and prior-only history | A source switch can alter prior history, window maturity and as-of availability even when current close values match |
| Retained last inputs/outputs | Exact source references and recomputation for each retained 4H/daily input/output | Retained values may point into different source modes; a timestamp alone is insufficient |
| Five-asset synchronization | Per-asset source coverage, transition boundaries and common as-of rules | Assets may transition at different times; a global checkpoint generation must not imply synchronized source completeness |
| Phase 3 pending/finalized lifecycle | Full event ordering and exact source references through the checkpoint boundary | Historical backfill can change apparent eligibility or disposition unless causal ordering is preserved |
| Checkpoint ancestry | Trusted genesis, every parent checkpoint and source snapshot/head binding | Self-consistent parent digests do not prove an authentic mixed-source history |
| Observation journal | Exact expected envelope sequence, source bindings and committed range | Journal row equality cannot establish that mixed-source inputs were admitted correctly |

The existing source map's 240-minute 4H and 1,440-minute daily constituent requirements remain relevant. Its Phase 3 13-bar context and historical threshold seed dependencies also remain separate obligations; bounded checkpoint state cannot replace full-prefix reconstruction.

## 6. The central unresolved question: what is the canonical prefix?

An independent verifier cannot reconstruct a checkpoint until the project defines what sequence the checkpoint is supposed to summarize.

Potential definitions include:
- the ordered ledger prefix only;
- a ledger prefix plus separately pinned historical artifacts;
- a source-mode-tagged ordered event stream;
- a policy-projected causal sequence with parallel evidence retained outside the selected sequence.

These are materially different contracts. This review does not choose among them.

Whichever definition is approved must answer:
- How are records ordered when event times match but receipt/acquisition times differ?
- What happens when a historical row overlaps a later live row?
- Are conflicts fatal, retained in parallel or resolved by explicit authority precedence?
- Can a derived bar include constituents from more than one source mode?
- What availability time is assigned to a mixed-source derived bar?
- How are per-asset transition boundaries synchronized?
- How are source revisions represented without rewriting earlier history?
- What exactly does the checkpoint cursor point to: ledger row, source-segment position, projected sequence position, or multiple coordinates?

A checkpoint must bind the exact policy version and source inventory that define its prefix. A bare timestamp or one global ledger cursor is insufficient for this purpose.

## 7. Required checkpoint binding and ancestry evidence

A future design should evaluate whether a checkpoint needs explicit bindings to:
- source-inventory manifest digest and external anchor;
- every admitted source segment ID, mode and schema version;
- exact artifact digests and row/response/ledger locators;
- per-segment start/end positions and coverage results;
- transition records and overlap/conflict reports;
- normalization and aggregation contract versions;
- causal-sequence projection policy/version;
- global and per-asset source positions;
- per-phase source dependency projections;
- trusted ledger genesis/head and checkpoint parent chain;
- canonical state projection schema/version.

This is a requirements inventory, not a recommended field schema. Exact field names, ordering, digest domains and canonical bytes remain unselected. The existing ledger, manifest, checkpoint and envelope digest contracts must not be collapsed into one digest or silently migrated.

## 8. Fail-closed reconstruction outcomes

The verifier should be designed to distinguish at least:

- **PASS** — all required source and state proof obligations for the scoped checkpoint were independently completed under an approved policy.
- **FAIL** — evidence contradicts a frozen requirement, such as conflicting content where policy requires equality, wrong instrument, bad digest or incorrect reconstructed state.
- **BLOCKED** — required authority, policy, source artifact, coverage, transition semantics or trust anchor is unavailable or undecided.
- **NOT_RUN** — a check was not executed; it is not a zero-row or empty-state success.
- **NOT_APPLICABLE** — only when a frozen policy explicitly excludes the check with a recorded rationale.

Examples:
- An absent historical artifact is BLOCKED, not an empty historical prefix.
- A missing minute in a declared complete interval is a coverage failure under the eventual policy, not a synthesized candle.
- A mixed-mode bar with no approved availability rule cannot support a causal PASS.
- A missing trusted ledger head blocks complete-prefix authenticity even if the supplied chain is internally valid.
- A changed input snapshot during verification blocks claims that require one coherent generation.
- A semantic checkpoint mismatch after independent rebuild is FAIL even if every nested and outer self-hash recomputes.

No automatic repair, precedence selection, gap fill or checkpoint rewrite is implied by any outcome.

## 9. Minimum independent mixed-source checkpoint matrix

A future acceptance design should include:

1. Historical-only checkpoint reconstructed from its exact admitted artifact set.
2. Live-only checkpoint reconstructed from trusted ledger genesis and head.
3. Historical-to-live transition checkpoint with explicit boundary and overlap.
4. Checkpoint with a gap exactly at the transition.
5. Checkpoint with identical normalized overlap but different raw evidence.
6. Checkpoint with conflicting overlap OHLCV or confirmation status.
7. Late historical backfill after live capture, preserving prior live record and gap evidence.
8. Mixed-source 4H bar and daily bar with per-constituent source references.
9. Phase 3 13-bar context crossing a source transition.
10. Candidate whose first eligible minute is historical, live or absent.
11. Each of the five assets transitioning at a different time.
12. A source revision after a checkpoint, without silently rewriting checkpoint ancestry.
13. Missing/duplicate/ambiguous source row references.
14. Tampered historical artifact or REST response with stale manifest digest.
15. Rehashed but semantically altered checkpoint state.
16. Trusted-head rollback, fork or missing genesis.
17. Snapshot mutation, short read and path substitution during verifier execution.
18. Crash around transition manifest/checkpoint/journal commit.

Every vector must define the exact source inventory, expected canonical prefix, per-state projection, conflict/gap report, causal availability and downstream dependencies. No tests or fixtures were run or created in this review.

## 10. Independent verifier report obligations

At minimum, a future report should expose separate results for:
- trust anchors, genesis/head and checkpoint ancestry;
- immutable source inventory and per-mode artifact resolution;
- source-native schema, digest and confirmation checks;
- per-mode coverage, gap, duplicate and revision accounting;
- transition and overlap reconciliation;
- canonical prefix definition and projection-policy version;
- global and per-asset cursor/position resolution;
- 1m-to-15m/4H/daily constituent resolution;
- Phase 3 range context, threshold seed and pending lifecycle reconstruction;
- all five Phase 1/2/4/5 4H, daily and ER/RV contexts;
- cross-asset synchronization;
- canonical state-projection equality;
- persisted observation journal reconciliation;
- snapshot stability, non-mutation and durability dimensions;
- verifier build identity, report completion and final disposition.

Each result must bind exact input references and dependencies. A single overall PASS must be impossible if a required source mode, transition, state family or prefix boundary remains unresolved.

## 11. Blocker mapping

| Blocker | Mixed-source checkpoint dependency |
|---|---|
| B1 — identity, digest and source projections | Source-mode-tagged identity, per-segment references, canonical prefix/cursor projection, constituent manifests and state projections. |
| B2 — genesis/empty-store initialization | Trusted initial source inventory, ledger genesis/head and complete checkpoint ancestry across admitted segments. |
| B3 — ambiguous replace/fsync recovery | Atomic binding of transition/source-inventory/checkpoint/journal references and recovery classification without guessing commit state. |
| B4 — capacity and retention | Retention of all source artifacts, overlap/conflict/revision evidence, manifests, checkpoint ancestry and reconstruction working set. |
| B5 — VPS filesystem and writer lock | Stable read-only multi-artifact snapshot, path/root identity, lock and target filesystem proof. |
| B6 — independent verifier and report | Independent source-native resolvers, causal-prefix projection, full-prefix five-phase reconstruction and complete report. |
| B7 — reconciliation and crash acceptance | Mixed-source prefix parity, source transition, conflict/gap, tamper, crash and persisted-journal reconciliation cases. |

All seven blockers remain **OPEN**.

## 12. Disposition

The checkpoint can only be meaningfully independently reconstructed after an owner-approved definition of the canonical source prefix exists. The existing one-ledger-cursor/shared-manifest checkpoint fields do not, by themselves, prove the completeness or causal meaning of a multi-mode history. The actual sufficiency of any proposed mixed-source extension remains untested and undecided.

This is D0 documentation only on `detector-warmstart-v1`. No source mode, canonical prefix, mixed-mode schema, precedence rule, transition protocol or causal rule is selected. No code/tests/fixtures/workflows, collector, VPS, runtime writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup or merge occurred. Canonical `price-action-v1` and its control documents remain untouched.
