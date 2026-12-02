# Durable observation work — project-control decision cross-check v1

Date: 2026-12-02
Repository: `islamomanpk-boop/okxtester`
Working branch: `detector-warmstart-v1`
Scope: separately scoped documentation-only engineering investigation
Status: cross-check recorded; no implementation authorization

## 1. Scope decision

The user agreed that durable-observation-store work should remain separate from the canonical Price Action research branch. Accordingly:

- Continue this work only on `detector-warmstart-v1` as a separately scoped documentation/design investigation.
- Do not merge, cherry-pick, or copy these documents into `price-action-v1` without a separate explicit decision.
- Do not describe this branch as the canonical Price Action research record.
- Do not modify the canonical project-control center or research register from this workstream.
- This agreement authorizes continuation of the bounded documentation review only. It does not authorize source changes, tests, runtime, collector operation, paper observation, exchange interaction, orders/fills/PnL, or any gate promotion.

## 2. Project-control cross-check

Reviewed on this branch:
- `docs/PROJECT_CONTROL_CENTER_V1.md`
- `docs/PROJECT_RESEARCH_REGISTER_V1.md`
- `docs/research_checkpoints/2026-12-02_durable_observation_store_blocker_resolution_register_v1.md`
- `docs/research_checkpoints/2026-12-02_durable_observation_store_authoritative_implementation_contract_proposal_v1.md`
- `docs/research_checkpoints/2026-12-02_durable_observation_reconciliation_acceptance_gap_review_v1.md`
- `docs/research_checkpoints/2026-12-02_durable_observation_store_filesystem_lock_contract_proposal_v1.md`

The project-control center identifies `price-action-v1` as the canonical Price Action research branch. It records all five restricted descriptive phases as complete, while the full Phase 3 execution-validated programme remains deferred. It explicitly keeps Gate 0 at conditional hold, Gate 1 complete, Gate 2 not formally complete, Gates 3–4 partial, Gate 5 incomplete, and Gates 6–7 not run. It prohibits starting execution-resolution comparisons or strategy PnL backtests until the controlling prerequisites are formally satisfied.

The research register likewise treats `price-action-v1` as canonical and `okxtester_private@main` as supporting operational infrastructure. It does not establish a durable observation store as an approved Phase 3 execution prerequisite or grant authority to reopen the deferred programme.

**Cross-check result:** no project-level authorization for a durable observation store, collector, paper-observation period, or Phase 3 gate promotion was found. Treating this investigation as a route to bypass the Phase 3 hold would conflict with the project-control center.

## 3. Branch and authority boundary

The durable-observation design documents and audit trail currently exist on `detector-warmstart-v1`. The blocker register was not found on `price-action-v1` during the branch check. This is an intentional separation for now, not a reason to backfill or merge automatically.

The following distinction is mandatory in future summaries:
- **Price Action project status:** governed by `price-action-v1` and its project-control documents.
- **Durable-observation design status:** governed only as a separate docs-only investigation on `detector-warmstart-v1`.
- A document commit, branch CI success, or proposal does not change the status of either project's gates.

## 4. Decision cross-check against the seven blockers

| Blocker | What existing project-control / design documents establish | Cross-check disposition |
|---|---|---|
| B1 — identity, digest and source projections | Existing envelope-v1 and source-ledger hash contracts must be preserved; journal digest and exact source-binding projection remain explicitly blocked. The source-reference reviews identify distinct envelope IDs/hashes, ledger event IDs/hashes, source event IDs/hashes, and aggregate manifest references. | **OPEN.** No project-level approved complete projection or golden-vector set found. |
| B2 — empty-store genesis | Current checkpoint lineage review shows generation-one checkpoint is not a defined empty-store genesis protocol; initialization bytes and crash recovery remain unspecified. | **OPEN.** No approved genesis contract found. |
| B3 — durability ambiguity | Candidate contract requires a non-writing recovery hold after manifest replacement with unconfirmed directory fsync; the actual mechanism that resolves the unknown durable generation is not defined. | **OPEN.** No project-level recovery authorization or tested resolution found. |
| B4 — capacity and retention | Design proposals require measured event growth, hard ceiling, reserve, batch/record limits and an archive process; no approved measured values were found. | **OPEN.** No measured capacity decision found. |
| B5 — VPS filesystem and lock | Environment notes establish Ubuntu version but not the target store path's filesystem, mount options, fsync/rename behavior, or tested lock lifecycle. | **OPEN.** No deployment evidence found; `flock` remains a candidate, not a frozen deployment decision. |
| B6 — verifier and report schema | Existing replay/verifier work checks source-ledger integrity and cursor bindings, but reports explicitly do not perform persisted reconciliation or reconstruct all checkpoint state from trusted genesis. | **OPEN.** No accepted complete report schema or independent verifier evidence found. |
| B7 — reconciliation and crash suite | Existing tests cover selected checkpoint, replay, ledger and collector behaviors, but the prior audit identified missing genesis, lineage, crash-boundary, durability-ambiguity, persisted-journal reconciliation, and byte-preservation cases. | **OPEN.** Existing tests are useful inputs, not closure evidence. |

No blocker is closed by this cross-check.

## 5. Source authority and provenance findings

The inspected project-control documents establish the five-asset Price Action universe and strong general provenance/governance requirements, but they do not select a durable-store source authority policy.

The source-reference audit work on this branch identifies materially different source modes:
- verified append-only evidence-ledger events;
- historical CSV files validated by full-file hash and schema;
- REST-bridge manifests with their own provenance;
- collector-originated confirmed WebSocket candles.

These modes are not interchangeable. No existing project-level decision was found that authorizes treating historical CSV or REST-bridge data as equivalent to the prospective collector ledger for durable observation. A future source contract must name permitted source modes and bind each mode to its own verifiable provenance; do not silently mix them.

## 6. Explicitly settled versus still proposed

**Settled by existing project control:**
- `price-action-v1` remains the canonical Price Action research branch.
- The five descriptive phases are complete; the full Phase 3 execution-validation extension remains deferred.
- Gate status cannot be advanced by a successful workflow or engineering artifact alone.
- Preserve source data and prior evidence; no destructive cleanup or blind repository merge.
- This workstream remains separate unless a future explicit decision changes that boundary.

**Candidate design statements only, not approved deployment decisions:**
- journal plus manifest as transaction layout;
- manifest as logical commit pointer;
- local POSIX filesystem and stable-file `flock`;
- append-only journal, proposed record maximum and retention model;
- specific genesis/checkpoint representation;
- any proposed journal digest or source-binding projection.

**Still unresolved:** all B1–B7 closure evidence listed above.

## 7. Operating boundary and next review

Continue with read-only documentation/source review on `detector-warmstart-v1` only. The next useful review should map the existing source modes and verifier/replay artifacts to the exact fields and proof obligations needed for B1 and B6, without choosing unresolved policy on the user's behalf.

Stop before:
- editing application or test code;
- running tests or workflows as acceptance evidence;
- starting or restarting the collector;
- writing to the VPS or changing its filesystem;
- beginning paper observation;
- creating orders, fills, PnL, or exchange actions;
- changing Price Action project gates or reopening the deferred Phase 3 programme.

## 8. Final disposition

The separate documentation-only workstream is acknowledged. Project authority remains unchanged. All seven durable-observation blockers remain **OPEN**. No implementation, runtime, collector, paper-observation, exchange, trading, or gate-promotion authorization is granted.
