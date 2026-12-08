# Paper Trading V1 — Gate Reconciliation
**Date:** 2026-12-07  
**Repository:** `islamomanpk-boop/okxtester`  
**Working branch:** `paper-execution-gateway-v1`  
**Gateway PR:** [#19](https://github.com/islamomanpk-boop/okxtester/pull/19) — Draft / Open / Unmerged  
**Observation PR:** [#18](https://github.com/islamomanpk-boop/okxtester/pull/18) — Draft / Open / Unmerged

## Purpose and scope
This checkpoint reconciles the Paper Trading V1 implementation gates only. It does not change the separate Phase 3 historical execution/backtest Gate 0–7 roadmap. Existing accepted gates are carried forward and are not rerun.

## Gate status

| Stage | Status | Evidence / remaining boundary |
|---|---|---|
| Stage 1 — foundation / initial infrastructure | **VALIDATED** | Previously accepted in the Paper Trading V1 handoff. No repeat run requested. |
| Stage 2 — ledger / account foundation | **TECHNICALLY ACCEPTED** | Persistent SQLite account/event/balance/order/position/trade ledger is implemented. Schema migration, idempotent event handling, balance updates and fill/accounting paths are covered by the current focused suite. |
| Stage 3A — execution/accounting contract | **PASS — 17/17 (prior record)** | Previously reported 17/17. Do not rerun absent a defect. |
| Stage 3B — risk sizing, exposure and policy | **PASS — policy confirmed; code alignment follow-up** | Cost-adjusted risk sizing uses stop distance plus taker fees and slippage; quantity is bounded by risk budget and remaining gross-exposure allowance. Mark-to-market equity, estimated exit fees, gross exposure, remaining exposure, one-open-position-per-asset and non-positive-equity rejection are implemented. The current gateway workflow passed 107 tests (run [47831184972](https://github.com/islamomanpk-boop/okxtester/actions/runs/47831184972)) on gateway head `b95c19d1d00071bcba0b9c25f917aafb37ce434f`; compile and all focused tests succeeded. |
| Stage 4 — paper execution gateway | **IMPLEMENTED / TESTS PASS; integration pending** | Gateway requires risk approval before creating NEW orders, rechecks risk at explicit full entry fill, requires fresh timestamped marks, serializes cooperating local processes, supports cancellation and read-only recovery inspection, and requires explicit full exit/funding values. It does not connect to OKX or infer fills. PR #19 remains Draft. |
| Stage 5 — public market-data adapter and observation | **PARTIAL PASS** | Confirmed-candle/mark parsers and contiguous 1m → 15m/4h/1d aggregation are covered by the 107-test workflow. PR #18 separately records one successful bounded 30-second public capture. Sustained capture, multi-day chain continuity and deployment readiness remain unproven. |
| Stage 6 — market-data-to-gateway integration / runtime orchestration | **PENDING** | The adapter is currently a parser/aggregator, not a socket client or persistent runtime. No end-to-end live-data-to-gateway wiring has been validated. |
| Stage 7 — end-to-end paper dry run and final readiness | **NOT RUN / NOT READY** | No complete integrated paper lifecycle from observed market data through risk decision, explicit simulated fill, exit, reconciliation and restart has been accepted. No strategy activation or live orders. |

## Stage 3B detail and limits
The risk/sizing engine is an engineering PASS at its current tested scope:
- Per-trade risk budget is equity × configured risk fraction.
- Cost-adjusted risk per unit includes stop distance, entry/exit taker fees and adverse slippage.
- Position quantity is the lesser of risk-budget quantity and leverage-limited exposure quantity.
- Portfolio snapshot marks open positions, subtracts estimated exit fees from equity, and computes gross exposure and remaining allowance.
- The gateway blocks a second open position in the same asset and rejects non-positive equity or exhausted exposure.

The user reconfirmed on 2026-12-07 that the approved per-trade risk budget is **0.5% of account equity inclusive of fees and slippage**. This means stop-loss exposure plus entry/exit fees and adverse slippage must fit inside the same 0.5% budget; fees and slippage are not added on top. The agreed baseline assumptions recorded for implementation are 1,000 USDT reference equity, 1x gross leverage, 0.05% taker fee per side and 2 bps adverse slippage per side. The engine must size quantity against the cost-adjusted risk per unit. The 0.5% risk-policy decision is therefore **OWNER-CONFIRMED**; this does not authorize live orders or deployment.

A distinct older readiness guard, `src/phase3_paper_risk_policy_v1.py` on branch `paper-trading-v1`, still hard-codes `RISK_POLICY_APPROVAL_STATUS = "NOT_APPROVED"`. That code/documentation state is now stale relative to the user's explicit 2026-12-07 confirmation of the 0.5% inclusive-cost risk policy. A small, targeted follow-up is required to reconcile that guard with this approved policy and its tests; do not rerun the already-passing risk-engine suite just for this documentation change.

## Remaining blockers before Paper Trading V1 readiness
1. Update the older `NOT_APPROVED` readiness guard on `paper-trading-v1` to reflect the user-confirmed 0.5% inclusive-cost policy, with a targeted test proving the approval gate uses the same risk/fee/slippage contract. This is a code/documentation alignment task, not a request to re-decide the risk percentage.
2. Complete the fill timestamp/provenance and execution/stop semantics audit.
3. Complete market-data adapter → runtime → gateway integration with fail-closed gap/stale-data behaviour.
4. Complete lifecycle edge review, including pending NEW order reconciliation, full-fill-only limitations and restart behaviour in the integrated runtime.
5. Run one bounded end-to-end paper dry run only after the above contracts are reconciled; it must use simulated/local paper state only.
6. Final readiness review. PRs #18/#19 remain Draft and unmerged until separately reviewed; no live trading, strategy activation, persistent capture or deployment is authorized here.

## No-repeat / safety rules
- Preserve Stage 1, Stage 2 and Stage 3A accepted evidence.
- Do not rerun the 107-test workflow merely to reconfirm a green result; rerun only after a relevant code change or concrete defect.
- Do not repeat the 30-second observation capture or VPS health/watchdog checks.
- No PR merge, live order, private account access, persistent collector, service activation or notification enablement is authorized by this checkpoint.

## Validation provenance
- Gateway branch head: `b95c19d1d00071bcba0b9c25f917aafb37ce434f`.
- GitHub Actions: [Paper Execution Gateway Tests #39](https://github.com/islamomanpk-boop/okxtester/actions/runs/47831184972), SUCCESS; compile step passed; **107 tests passed**.
- Gateway implementation: `src/paper_account_risk.py`, `src/paper_account_store.py`, `src/paper_execution_gateway.py`, `src/execution_engine.py`.
- Market-data adapter: `src/okx_paper_market_data_adapter.py`.
- PR #18 bounded observation evidence remains recorded in that PR; its current decision is PARTIAL PASS, not sustained readiness.
