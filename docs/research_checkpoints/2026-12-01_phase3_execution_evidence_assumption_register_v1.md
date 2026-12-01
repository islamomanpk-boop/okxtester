# Phase 3 Execution-Validation — Evidence and Assumption Register V1

**Date:** 2026-12-01  
**Branch:** phase3-execution-validation-v1  
**Purpose:** Make the boundary between measured evidence, explicit proxies and unknowable execution claims auditable. This register is not a strategy evaluation.

## 1. Evidence classification

| Topic | Classification | What is supported | What must not be claimed |
|---|---|---|---|
| Candidate population | VERIFIED WITHIN FROZEN RESEARCH ARTIFACTS | 2,856 eligible candidate IDs carried through the audited source layers | Independent exchange validation or an unbiased trade sample |
| 1m OHLC path | OBSERVED OHLC | Candle-level high/low/open/close barrier contact within the frozen source window | Tick sequence, executable price or intrabar ordering |
| E0 immediate entry | REFERENCE-PRICE PROXY | First 1m open at/after availability is represented by the frozen path source | Market order fill at that open |
| E3 3m/5m confirmation | REFERENCE-PRICE PROXY | Completed confirmation availability and no-reference cases are preserved | Fill at a reference open or a guaranteed confirmation execution |
| E1 touch upper bound | OPTIMISTIC ENTRY PROXY | Limit-price candle touch is represented as a scenario | Passive order fill, queue priority or fill probability |
| E1 penetration proxy | ENTRY PROXY | Strict price penetration is represented as a separate scenario | Guaranteed fill from penetration |
| E1 unfilled lower bound | NO-POSITION BOUND | No trade is assumed for the lower-bound scenario | A zero-return trade or a completed position |
| E2 touch/penetration | ENTRY PROXIES | Boundary touch and penetration scenarios remain separate | Actual passive fill or queue position |
| Entry/invalidation same-bar | UNRESOLVED | 329 E1 and 899 E2 candidate cases remain ambiguous in the frozen entry accounting | Any assumed order between entry and invalidation |
| Open-through-limit | UNRESOLVED | 484 E1 and 19 E2 candidate cases are labelled unresolved | Automatic fill at limit or at open |
| Stop contact | OHLC PATH EVENT ONLY | Stop barrier contact, stop-open contact and stop-gap states are separately labelled | Stop execution, exact stop loss or realized exit price |
| Target contact | OHLC PATH EVENT ONLY | Target barrier contact and target gap/open-through are separately labelled | Guaranteed target limit fill or realized exit price |
| Same-bar stop/target | UNRESOLVED WHEN PRESENT | The path contract retains ambiguity rather than inventing sequence | Intrabar first-hit result |
| Missing-minute censoring | CONTRACTED, NOT PRESENT IN THESE EXPORTED PATH ROWS | Runners stop at a detected gap and do not forward-fill | Claim that no data gaps exist globally |
| Source expiry | OBSERVED/CONTRACTED | Expiry caps and expiry states are preserved | Treating expired observations as full-horizon outcomes |
| Overlap and repeated signals | DEPENDENCE IDENTIFIERS PRESERVED | Candidate, overlap-cluster and repeated-signal IDs survive reconciliation | Treating geometry rows or overlapping candidates as independent observations |
| Fee/funding assumptions | PREVIOUSLY AUDITED, NOT REOPENED | Existing project assumptions remain the agreed research convention | New historical effective-dated cost validation |
| Slippage/market impact | ASSUMPTION / UNRESOLVED | Previously defined slippage assumption can be documented as a convention | Claim that it reproduces historical realized impact |
| Partial fills | UNOBSERVED | No suitable evidence in the frozen OHLC artifacts | Fill quantity or partial-fill probability |
| Queue position | UNOBSERVED | No queue/priority evidence in the frozen OHLC artifacts | Passive fill likelihood or queue rank |
| Actual stop trigger source | UNRESOLVED | OHLC barrier contact is recorded | Exchange trigger behavior or mark/last/index trigger outcome |
| PnL / expectancy / drawdown | NOT ESTABLISHED | None from this scenario accounting | Win rate, realized R, expectancy, drawdown, profitability or strategy ranking |
| Live readiness | NOT ESTABLISHED | No live-readiness evidence from this workstream | Production or live trading approval |

## 2. Research decision

The evidence is sufficient to describe reference-entry paths and explicit limit-entry bounds. It is not sufficient to identify a historically executable fill model. The most important remaining uncertainties—queue priority, partial fills, trigger source, intrabar order and market impact—cannot be recovered from 1m OHLC candles.

Therefore:
1. Keep E0/E3 and E1/E2 as separate scenario families.
2. Keep the unfilled, touch and penetration cases separate.
3. Do not turn barrier contact into filled trades or compute PnL from it.
4. Do not add more historical data collection or broad simulation layers merely to create a more complete-looking result.
5. If later work gains a genuinely new evidence source (e.g. verified order/trade/trigger records), scope it as a separate project with its own integrity and availability audit.

## 3. Gate disposition

- Gate 0: CONDITIONAL HOLD — unchanged.
- Gate 1: COMPLETE — unchanged.
- Gates 2–7: not formally passed by this workstream.
- Phase 3 descriptive research: closed at its prior restricted scope.
- Bounded execution-validation reopening: implementation and deterministic reconciliation completed; execution-grade validity not established.
- Strategy selection, profitability and live-readiness: not authorized by these artifacts.

## 4. Handoff recommendation

Treat the current Phase 3 execution-validation reopening as complete at the level of frozen OHLC scenario reconciliation and evidence classification. Do not describe it as complete execution validation. The remaining gap is an evidence limitation, not a reason to repeat already-completed audits.
