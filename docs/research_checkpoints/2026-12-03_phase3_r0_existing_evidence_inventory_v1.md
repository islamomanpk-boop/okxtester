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
