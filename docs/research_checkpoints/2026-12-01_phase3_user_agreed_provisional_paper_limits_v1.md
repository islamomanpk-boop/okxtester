# Phase 3 user-agreed provisional paper limits

Date: 2026-12-01  
Branch: `paper-trading-v1`  
Status: **USER AGREEMENT RECORDED — PROVISIONAL PAPER-RESEARCH LIMITS ONLY; STAGE 3B NOT ACCEPTED**

## Purpose

Record the user's explicit agreement to a conservative initial set of limits for a future simulated paper-observation study. This checkpoint does not activate sizing, order lifecycle recording, order emission, fills, PnL, capture runtime, or any exchange interaction.

## Agreed provisional limits

The user agreed to the following proposed settings for the initial paper-only research design:

| Control | Provisional limit |
|---|---:|
| Planned risk per position | 0.5% |
| Maximum combined open planned risk | 1.0% |
| Maximum simultaneous positions | 2 |
| Maximum positions per asset | 1 |
| Maximum gross leverage | 1.0x |

These limits are conservative initial research constraints, not claims of optimality and not instructions for real-money trading.

## Scope and interpretation

- The settings apply only to a future simulated/paper research policy.
- They do not authorize live trading, real orders, deposits, withdrawals, credential use, private exchange endpoints, or capital deployment.
- They do not enable the current hard-off order-emission gate or ledger order-lifecycle writes.
- No Stage 4 capture pilot or Stage 5 paper observation is authorized by this agreement.
- The 0.5% figure is a planned per-position risk budget; its exact monetary calculation remains undefined until the equity basis and loss measurement convention are frozen.
- The 1.0% aggregate cap is a ceiling on planned open risk; aggregation, rounding and cost/stress treatment must be explicitly specified before sizing.
- The 1.0x gross leverage limit is a research ceiling; margin, liquidation-buffer and exposure calculation semantics still require definition.
- The two-position and one-per-asset caps do not yet define how pending, partially filled, cancelled, expired, or opposing-direction candidates consume slots.

## Still unresolved before Stage 3B acceptance

1. **Equity basis:** fixed hypothetical paper equity versus a paper-venue source; currency, starting amount, reset, replenishment and drawdown treatment.
2. **Risk measurement:** whether planned risk is measured to the rounded stop, cost-adjusted stop, or a conservative stress-gap loss.
3. **Aggregate/concurrency semantics:** treatment of pending and terminal lifecycle states; same-asset conflict rule; overlap-cluster exposure cap and correlated candidates.
4. **Stop convention:** last, mark, or index trigger reference. Historical OHLC evidence is last-trade data; mark/index use would require matching source evidence.
5. **Costs and metadata:** freeze supported fee/slippage assumptions from existing evidence (do not repeat completed fee/funding probes without new evidence); establish effective-dated instrument metadata and sizing/rounding checks.
6. **Execution ambiguity:** preserve unresolved limit-touch, open-through, same-bar, queue, partial-fill, gap and stop/target path cases conservatively. OHLC contacts are not fills.
7. **Separate approval:** once the complete policy is internally consistent and tested, record a distinct Stage 3B approval. This checkpoint alone is not that approval.

## Next bounded work

Prepare a short remaining-decisions worksheet using these agreed limits as fixed provisional inputs. Reuse existing research and validators; do not launch broad scans, repeat fee/funding checks, invent fill probabilities, integrate sizing, weaken hard-off controls, or run a capture/paper-observation process.

## Current safety state

- Stage 3A activation/expiry primitives: prior isolated tests passed.
- Stage 3A execution semantics: partially specified; unresolved cases remain ambiguous/censored.
- Stage 3B: **NOT ACCEPTED**.
- Stage 4 bounded candle-only pilot: **NOT AUTHORIZED / NOT RUN**.
- Stage 5 controlled paper observation: **NOT AUTHORIZED / NOT RUN**.
- Order intents, order states, fills and PnL: **DISABLED / NOT AUTHORIZED**.
- Live trading and capital deployment: **NOT AUTHORIZED**.
