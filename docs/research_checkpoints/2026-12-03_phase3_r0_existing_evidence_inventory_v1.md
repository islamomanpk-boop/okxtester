# Phase 3 R0 — Existing Evidence and Readiness Inventory V1

**Date:** 2026-12-03  
**Status:** Initial read-only inventory; Gate decisions unchanged  
**Parent decision:** `2026-12-03_phase3_execution_validation_reopening_decision_v1.md`

## 1. Purpose

Record what already exists before authorizing any new implementation or data collection. This is an inventory and dependency assessment, not a gate acceptance decision.

## 2. Existing observer evidence

| Work item | Current evidence | Interpretation |
|---|---|---|
| PR #7 — prospective breakout/failure observer | Draft; latest head `df12a98244d1e6aba2aa76626ea0c12560257e7a`; observer test run 46654563985 passed | Synthetic observer tests pass. This alone is not historical or execution validation. |
| PR #11 — warmup/null-metric correction | Draft; head `bcc4797c54a702c8c605cab01323de49c78b396d`; run 47031437858 passed | 22 focused tests passed for the warmup correction. |
| PR #12 — full historical observer replay | Draft; head `18cf925a200be07c561423ae31941df76970c1f9`; run 47036318038 passed; artifact 15686174310, SHA-256 `a1118fbef4fd7f1ea41b62c8346b487a0794ec1e7bd657a13f172777d24b92ab` | Five-asset replay passed against accepted G0-04/G0-05 references. It is a read-only reconstruction check, not candidates, orders, fills, execution, PnL, or a Gate 0 pass. |

The successful replay confirms observer reproduction under its frozen inputs and timing rules. Keep PRs #7, #11 and #12 Draft and unmerged pending independent review and a separate integration decision.

## 3. Existing public-data observation evidence

| Work item | Current evidence | Interpretation |
|---|---|---|
| PR #6 — paper evidence collector and adapter | Draft; head `c78a9001cfb62772497a6f49cc4a63db0a7ec7e6`; causal adapter tests run 46933597634 passed; paper ledger tests run 46933597666 passed | Current branch tests pass. This does not establish collector restart safety or continuous-capture readiness. |
| PR #9 — Paper Observation V1 protocol | Draft; head `ca2d263c3fe1ca6e696c5bcc88a97b0ff3ecef36`; documentation link audit run 46931562947 passed | Public-only observation protocol is frozen. It authorizes no private account access, orders, simulated fills, or strategy activation. Its capture readiness gates still apply. |

The bounded V2 public-data pilot passed ledger integrity and resource checks, but observed raw storage was approximately 1.08 GiB/day. The pilot is not a 30-day observation period. Continuous/scheduled capture remains disabled.

The restart/storage audit identifies unresolved durability issues: pending compacted observations can be lost on abrupt termination; checkpoint helpers are not connected to the collector; cross-session replay/deduplication policy is incomplete; destructive compactor flush plus multi-record append requires a proven idempotent batch-commit boundary. The latest standalone ledger tests passed, but this does not prove end-to-end collector recovery.

## 4. Paper-order boundary

The Stage D readiness record explicitly says the paper-order protocol is not frozen. The Paper Observation V1 protocol is only a market-observation/capture-readiness protocol. It does not authorize candidate-to-order mapping, paper intents, simulated fills, or paper-trade PnL.

Therefore the existing observation work must not be described as paper trading. No paper-order engine or paper fills are authorized by the current reopening decision.

## 5. Gate 0 evidence gap map

| Requirement | Frozen status | What current evidence can establish | Remaining limitation |
|---|---|---|---|
| G0-03 — exact funding assessment mark/time | Open / accepted limitation at 2026-12-01 closeout | Funding input contract and bounded public capture design exist; candle-close mark is explicitly a proxy | Exact assessment mark/time is not established. Prospective observations cannot repair missing historical valuation evidence. |
| G0-07 — historical L2 and execution realism | Open / accepted limitation at closeout | Public capture design includes market-depth channels; bounded ticker/trade/candle pilot proves limited feed/ledger mechanics | Historical L2 continuity, queue position, latency, market impact, and execution-grade replay remain unproven. V2 storage/restart readiness is not complete. |
| G0-08 — historical effective-dated fees/instrument parameters | Open / accepted limitation at closeout | Current/demo fee observations and public instrument metadata checks exist | They do not establish a complete historical effective-dated fee/parameter timeline or account-specific historical rates. |
| G0-09 — account stop/funding trigger provenance | Open / accepted limitation at closeout | Public market-data evidence can inform generic market behaviour | Public feeds cannot establish historical account-specific stop trigger settings or private account assessment provenance. No private account access is authorized. |

G0-04 and G0-05 remain accepted/closed. Gate 1 remains complete. No other gate status changes in this inventory.

## 6. Minimal next dependency order

1. Complete an exact source/provenance crosswalk for the four open Gate 0 items using only existing reports, hashes, workflow artifacts and public documentation already archived.
2. Separate historical facts that are permanently unavailable from facts that can be established prospectively. Do not relabel prospective evidence as historical.
3. For the public observation path, close the collector's storage and crash/restart safety blockers with focused tests before considering any capture readiness review. Keep the collector disconnected from automatic continuous operation.
4. Determine whether G0-03/G0-07/G0-08 can be accepted only as explicit limitations for a separately scoped prospective system, or whether new prospective evidence is required for the intended execution claim. Do not change the existing Gate 0 decision without a formal evidence-backed decision.
5. Treat G0-09 as account-specific and unresolved unless an independently authorized, safe source becomes available; do not seek or access credentials as part of this work.

## 7. Stop conditions

- Do not repeat broad historical fee, funding, L2, or trigger-provenance searches without a specific new source or contradiction.
- Do not enable continuous or scheduled capture while the storage/restart blockers remain.
- Do not create candidate rows, paper orders, simulated fills, strategy PnL, or backtests during this inventory stage.
- Do not merge any existing draft PR.
- A green workflow or a successful bounded pilot is engineering evidence only, not a gate pass.

**R0 disposition:** Existing observer reconstruction and bounded public-capture engineering provide useful foundations. The next justified work is a focused, source-linked closure plan for the unresolved Gate 0 evidence and the capture durability blockers—not another broad audit and not paper trading.


## 8. Supporting-repository source crosswalk — read-only review

The canonical 2026-11-30 Gate 0 addendum was checked against the cited supporting-repository reports on `okxtester_private@main`. The following source blobs were readable and their conclusions align with the frozen Gate 0 status:

| Gate item | Supporting source and blob SHA | Confirmed evidence boundary |
|---|---|---|
| G0-03 | `research/G0_03_G0_09_FUNDING_ASSESSMENT_MARK_PRICE_EVIDENCE_UPDATE_2026-11-30.md` — `f0241f8ae99c59aa9c089b81182d69448074cf41` | 5,940/5,940 expected events have one containing 1m mark-price candle, but this is interval availability only. Account Bills `px` is documented as a funding mark-price field; bill `ts` is balance-update completion time, not proven exact per-contract assessment time. A Q3 2026 account-bills archive is a possible stronger source but has not been obtained/reconciled. |
| G0-07 | `research/G0_07_L2_HISTORICAL_ARCHIVE_CONTINUITY_DOCUMENTATION_REVIEW_2026-11-30.md` — `61bbe6afcabd1477c5cadb153807e056c31d44ea` | Downloadable historical L2 files lack usable sequence/checksum continuity fields in the inspected schema; official historical cross-file continuity and empty-side semantics remain undocumented. Do not repeat bulk downloads. |
| G0-08 | `research/G0_08_HISTORICAL_INSTRUMENT_PARAMETER_EVIDENCE_REVIEW_2026-11-30.md` — `ec06b9821783d47433a8139fd270110835db777c`; `research/G0_08_ACTUAL_MAIN_ACCOUNT_FILL_FEE_RECONCILIATION_2026-11-30.md` — `74ab3d99a4efc8e75b05fc9c85a346c5a0f340a7`; `research/G0_08_PARAMETER_PAGE_AND_SOL_TIMELINE_FOLLOWUP_2026-11-30.md` — `4c08dee86263e6c2f8903bc09faa29b3726c4ef5` | Current instrument snapshots and partial SOL/ETH fill-derived effective rates do not establish historical effective-dated contract parameters or a complete historical fee-tier timeline. The SOL lot/minimum-size effective date remains unresolved. |
| G0-09 | `research/G0_07_G0_09_STOP_TRIGGER_PRICE_TYPE_EVIDENCE_REVIEW_2026-11-30.md` — `32775f7162fe05805bc8d531c7b39e30948914aa` | Historical account stop trigger type is not established from available evidence. |

### Source-specific constraints

- The G0-03 account-bills route is a possible stronger account-specific source, but the account's Q3 2026 archive has not been supplied or inspected. This reopening does not request credentials or a new account export.
- The G0-07 source explicitly recommends against more large archive downloads solely to increase the number of boundary samples. Preserve the unresolved continuity limitation.
- The G0-08 current-state monitoring and official notices cannot be backdated to periods before observation. Historical intervals without contemporaneous evidence remain unknown.
- The G0-09 public documentation of available trigger types does not identify the trigger selected for a particular historical account stop.

This source crosswalk confirms that the open Gate 0 items are evidence/provenance limitations, not missing work that can be solved by rerunning the same broad audits. The next plan must distinguish (a) evidence that can only be improved prospectively, (b) historical/account-specific evidence that is unavailable without a separately authorized source, and (c) limitations that may remain accepted for a narrower prospective system. No Gate status changes.


## 9. Collector recovery implementation readiness — 2026-12-03

A later source/CI check resolves one validation item that was still pending in the 2026-12-02 audit:

- `PaperEvidenceLedger.append_idempotent()` exists as a separate ledger primitive.
- Tests cover exact same-process replay, changed-content conflict without file mutation, and replay after reopening the ledger.
- GitHub Actions run [46933579617](https://github.com/islamomanpk-boop/okxtester/actions/runs/46933579617) passed the `ledger-tests` job, including compilation and the paper-evidence unittest discovery.
- This validates the isolated ledger primitive only. It does not establish compactor batch recovery because the collector still uses ordinary append and compactor outputs do not yet carry deterministic stable IDs.

A design-only implementation plan is now recorded at:
`docs/research_checkpoints/2026-12-03_paper_evidence_batch_commit_implementation_plan_v1.md`.

The smallest next code change, if started on a separately reviewed branch, is a pure non-destructive deterministic batch-preparation API with tests. Keep existing `flush()` unchanged. Do not connect checkpoint writes to the collector until the later idempotent batch-commit and crash-injection suite is complete.

**R0 disposition:** initial evidence and provenance reconciliation is complete. The next justified engineering work is the isolated batch-preparation slice described above. Continuous capture remains blocked, all Gate 0 statuses remain unchanged, and paper-order/strategy testing remains unauthorized.


## 10. First isolated engineering slice — CI verified

The smallest next slice from the batch-commit plan was implemented on a separate dependent branch, without touching the canonical `price-action-v1` branch or modifying the existing `paper-evidence-v1` branch:

- Draft PR [#14 — deterministic non-destructive compaction batches](https://github.com/islamomanpk-boop/okxtester/pull/14), based on `paper-evidence-v1`.
- Adds `prepare_batch()`: deterministic event IDs and batch identity, without clearing pending state or advancing committed counters.
- Adds `commit_batch()`: clears only the prepared state once and advances counters once.
- Freezes ingestion and legacy `flush()` while a batch is outstanding.
- Preserves the legacy `flush()` output contract for existing callers.
- No collector wiring, checkpoint automation, network capture, schedule, observation clock, paper orders, or simulated fills.

Final exact-head CI: [run 47039693290](https://github.com/islamomanpk-boop/okxtester/actions/runs/47039693290) — SUCCESS.
- 20 compactor tests passed.
- 2 checkpoint helper tests passed.
- 17 ledger tests passed, including idempotent replay/conflict/reopen coverage.
- Compilation passed.
- A pre-existing test-only file-handle warning seen in the first run was fixed by explicitly closing the router; the final run log has no ResourceWarning.

**Important:** this is an isolated pure compactor API validation, not an end-to-end crash/restart or storage-recovery pass. The prepared batch is not yet connected to idempotent ledger writes or durable checkpoint advancement. PR #14 remains Draft and unmerged pending review. The next stage is to design and test the idempotent ledger batch-commit/recovery coordinator with injected failure at every persistence boundary; only after that may collector integration be considered.
