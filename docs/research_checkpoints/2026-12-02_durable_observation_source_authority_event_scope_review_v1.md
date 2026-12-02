# Durable observation source-authority and event-scope decision review v1

Date: 2026-12-02
Branch: detector-warmstart-v1
Status: documentation-only decision review; no policy selected and no implementation authorization

## 1. Purpose

This review separates code-derived facts from policy decisions for (1) which source artifacts/modes may feed durable observations and (2) which Phase 3 candidate lifecycle event families the durable envelope must represent. It does not select an option, infer user approval, change source code, or authorize collector/runtime activity.

## 2. Source modes — facts established by reviewed code

| Mode / artifact | Existing provenance controls observed | Important limitation for a durable journal |
|---|---|---|
| Verified append-only evidence ledger | Ledger verifier checks record schema, sequence continuity, previous-hash linkage, unique event IDs and event hashes. Read-only replay verifies the ledger and binds saved cursors to exact rows. | Internal chain consistency does not establish an independently trusted genesis/head or prove that this is the authoritative complete source. |
| Confirmed WebSocket candle rows within the ledger | Candle validation checks market_candle, exact instrument, confirmed business-WebSocket provenance, candle-row/raw-message hashes, matching raw row, event identity and receipt-time constraints. | Candle source_event_id/source_event_hash differ from enclosing ledger event_id/event_hash. Keep them distinct. |
| Historical confirmed CSV | Historical adapter verifies whole-file SHA-256, exact schema and confirmed rows; source identity may be the VPS file SHA. | It does not inherently provide the same per-minute ledger sequence/event-hash references as WebSocket ledger rows. |
| REST-history bridge | Historical adapter can bind source identity to a verified immutable REST bridge-manifest SHA. | This is a distinct provenance chain; no project-level rule equates it with prospective collector-ledger evidence. |
| Collector-originated confirmed WebSocket capture | Collector is designed for the frozen five-asset universe, confirmed minute candles, deterministic identity, receipt-age checks, deduplication and bounded capture. | Collector existence/tests do not authorize starting it. Its lock/restart/write path does not establish durable-store genesis, crash recovery or general multi-writer guarantees. |

The project-control documents do not select an authoritative source mode for this proposed durable observation store. The modes are not interchangeable merely because they can produce normalized candle rows.

## 3. Source-authority options — all remain unselected

| Option | Meaning | Required policy/evidence before approval |
|---|---|---|
| A. Verified evidence-ledger only | Durable observations reference a fully verified append-only ledger; WebSocket market rows and candidate lifecycle records are resolved within that ledger. | Define trusted ledger genesis/head; source-ledger authority and retention; exact source-row lookup; candidate lifecycle scope; independent full-prefix verification. |
| B. Ledger plus hash-pinned historical sources | Permit verified ledger rows and selected historical CSV/REST bridge inputs, with distinct source-mode identity and binding rules. | Explicitly allow each historical mode; define immutable artifact/manifest authority, file/bridge hash anchoring, row-level identity, time continuity and mode-specific verifier rules. |
| C. Separate versioned contracts by source mode | Maintain distinct source contracts and schema/projection rules for live ledger and historical artifacts. | Decide accepted complexity and schema evolution; require each mode to have independent trusted anchors and no ambiguous cross-mode identity. |

No option is recommended or selected here. A single normalized candle interface is not proof that underlying provenance contracts are equivalent.

## 4. Phase 1/2/4/5 snapshot source obligations

For the ledger-backed route reviewed:
- The aggregator constructs 4H bars from exactly 240 ordered confirmed 1-minute rows.
- Daily context, where supplied, is constructed from exactly 1,440 ordered confirmed 1-minute rows.
- 15-minute aggregation uses 15 confirmed minute rows but is not a substitute for the 4H or daily state-source manifest.
- The 4H manifest binds bar context and ordered constituent identities/hashes/types; the envelope currently carries the manifest digest and observation ID rather than the complete constituent list.
- The daily manifest is optional context carried in the snapshot; it is not independently recomputed by the current envelope adapter.
- Current replay verifies ledger integrity and saved cursor-row bindings, then replays the suffix. It does not reconstruct the complete prefix and compare persisted snapshots/journal entries.

Required future verifier proof:
1. Resolve each constituent to exactly one row in the selected trusted source mode.
2. Verify asset, instrument, event type, confirmed status, expected timestamps, order, continuity and exact count.
3. Recompute the 4H and optional daily manifests under their frozen projections.
4. Compare recomputed values to the stored envelope identity and payload.
5. Fail closed on zero/multiple matches, gaps, duplicates, wrong instrument, unconfirmed rows or digest mismatch.

Whether historical modes can satisfy these same obligations must be specified separately; no equivalence is assumed.

## 5. Phase 3 lifecycle event scope

### Existing producer/adapter facts

| Event family | Ledger producer | Current envelope adapter | Review implication |
|---|---|---|---|
| candidate_source_observed | Supported | Supported | Bind the lifecycle ledger row and resolve candidate underlying source references. |
| candidate_available | Supported for eligible state | Supported | Verify the first eligible minute reference and temporal/gap rule. |
| candidate_disposition | Supported for terminal rejected/expired/censored state | Supported | Verify disposition semantics and referenced missing/later minute evidence. |
| candidate_cluster_finalized | Ledger can emit it | Not accepted by current adapter | Concrete producer/adapter scope mismatch; do not silently omit or add it. |

The recorder writes lifecycle facts into the same evidence ledger used for market evidence. The envelope source_ledger_event_id is the ledger row's top-level event_id; payload source_event_id is a separate candidate source identity. Neither is the envelope's own event_id. Ledger event_hash, envelope event_sha256, candle source hash and source-manifest hash are separate integrity domains.

### Scope options — all remain unselected

1. Three-family envelope scope: explicitly exclude candidate_cluster_finalized from durable observation envelopes, while documenting how the ledger event is treated, retained and reported as out-of-scope without silently implying complete lifecycle coverage.
2. Four-family envelope scope: define a separately versioned envelope mapping for candidate_cluster_finalized, including exact cluster identity, member resolution, ordering, finalization semantics and reconciliation rules.
3. Separate auxiliary record: retain the three-family observation envelope and define a distinct, versioned cluster-finalization artifact with its own verifier and coverage accounting.

These options have different completeness semantics. The choice must be explicit and reflected consistently in producer, envelope, verifier, report and acceptance fixtures. This review does not choose among them.

### Required Phase 3 source resolution regardless of scope

- Resolve the lifecycle envelope source_ledger_event_id to exactly one verified ledger row and compare type, asset/instrument, candidate identity and payload/source-manifest linkage.
- Resolve the candidate underlying source_event_id independently; do not treat it as the lifecycle ledger row ID.
- Resolve all 15 observation-minute IDs/hashes to unique verified market-candle rows and recompute the manifest.
- Resolve all 13 context bars to exact source rows; timestamps plus a digest alone are insufficient.
- Resolve first-eligible and first-later-after-gap references where present, checking exact identity, event type and temporal/gap semantics.
- Decide whether sequence/hash/cursor values are persisted in the journal or obtained through an independently verified lookup; either way, the verifier must prove unique binding.
- Treat zero match, multiple matches, wrong type/asset/instrument, conflicting hash or invalid temporal relation as fail-closed.

## 6. Decision register — unresolved owner decisions

| ID | Decision required | Related blockers / checks | Current status |
|---|---|---|---|
| SA-1 | Choose authoritative source mode(s) and trusted source artifact/head for each. | B1/B2/B6; IV-LED-006/007, IV-SRC-001 | UNDECIDED |
| SA-2 | If historical inputs are allowed, approve each CSV/REST mode and its separate binding/anchor contract. | B1/B6; IV-SRC-001–003 | UNDECIDED |
| SA-3 | Freeze exact source-row identity tuple and zero/multiple-match behavior. | B1/B6/B7; IV-SRC-001–006 | UNDECIDED |
| SA-4 | Decide whether cluster-finalized is excluded, mapped as a fourth envelope family, or represented by a separate artifact. | B1/B6/B7; IV-ENV-002 | UNDECIDED |
| SA-5 | Decide authoritative handling of candidate source event, 15 observation minutes, 13 context bars and eligible/gap references. | B1/B6/B7; IV-SRC-004–006 | UNDECIDED |
| SA-6 | Decide whether journal records carry source sequence/hash/cursor projections or rely on verified lookup, and define required proof either way. | B1/B6; IV-SRC-001, IV-JRN-001 | UNDECIDED |

An item remains UNDECIDED until an authorized policy decision is recorded. “Continue” authorizes this bounded documentation review only; it does not select any row in this table.

## 7. Disposition and guardrails

No source-authority option or Phase 3 event-family option is selected. All seven blockers remain OPEN.

This document is a source review, not an acceptance result. No source/test changes, workflow runs, collector starts, runtime/VPS writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup, branch merge or Price Action gate changes are authorized. Continue this separate documentation-only investigation on detector-warmstart-v1.

## 8. Source basis

- 2026-12-02_durable_observation_store_b1_source_reference_review_draft_v1.md — blob 528f952310855c9469363ca77db844a42b1a33b5
- 2026-12-02_durable_observation_store_b1_projection_inventory_review_draft_v1.md — blob d6326945e43ac3b20251b09faf058b47479afe1e
- 2026-12-02_durable_observation_project_control_decision_crosscheck_v1.md — blob c7a2354e178c3e9f26352e774ae75a03e32d22a0
- 2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md — blob 89cd72cc0819954e46e90b268482bbe34a693b4c
- src/paper_evidence_ledger_v1.py — previously reviewed blob 2513fd4b20b0feb0e517e7a0e213b6c845b91822
- src/phase3_candidate_event_adapter_v1.py — previously reviewed blob 8ae479fbb8329cae2812a454b7a05247ec627f8b
- src/phase3_candidate_event_recorder_v1.py — previously reviewed source; no runtime activity
- src/unified_five_phase_observation_envelope_v1.py — previously reviewed blob 20d88f76c2fa7863436c3ca979afe19c330a038f
- src/unified_five_phase_read_only_replay_v1.py — previously reviewed blob a8439d70de92db4767a7b445dd12596890345b2b