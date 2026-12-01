# Prospective Phase 3 Paper-Order Protocol — Stage 3A

**Date:** 2026-12-01  
**Branch:** `paper-trading-v1`  
**Status:** EXPIRY-PRECEDENCE CORRECTION VALIDATED — 20/20 SYNTHETIC TESTS; ORDER EMISSION DISABLED

## 1. Purpose and boundary

Stage 3A freezes causal activation, expiry and readiness classification for the existing Phase 3 candidate families and E0/E1/E2/E3 research entry arms. It is a protocol implementation checkpoint, not a trading strategy, exchange-order integration, fill model, PnL calculation or formal research-gate promotion.

The implementation:
- classifies when a candidate's hypothetical entry arm becomes eligible;
- prevents activation before signal availability or completed E3 confirmation;
- applies the earliest applicable timeout, source expiry or family invalidation;
- labels E0/E3 as reference-price proxies and E1/E2 as limit hypotheses;
- fails closed and cannot emit order intents or fills.

## 2. Frozen entry activation semantics

| Arm | Activation | Classification |
|---|---|---|
| E0 | At/after signal availability | MARKET_REFERENCE_PROXY_ONLY |
| E3 3m | At/after completed 3m confirmation availability | MARKET_REFERENCE_PROXY_ONLY |
| E3 5m | At/after completed 5m confirmation availability | MARKET_REFERENCE_PROXY_ONLY |
| E1 | At/after signal availability | LIMIT_HYPOTHESIS_ACTIVE_NO_FILL_CLAIM |
| E2 | At/after signal availability | LIMIT_HYPOTHESIS_ACTIVE_NO_FILL_CLAIM |

No arm may activate before its causal availability timestamp. E3 remains WAIT_FOR_COMPLETED_CONFIRMATION until a completed confirmation timestamp is supplied. A confirmation timestamp earlier than signal availability is rejected.

## 3. Expiry and invalidation precedence

The order-hypothesis expiry timestamp is the earliest of:
1. activation + 60 minutes;
2. source expiry, when present;
3. family-aware invalidation, when present.

Expiry is exclusive. The terminal label follows the event that sets the earliest expiry: an earlier source expiry or timeout produces EXPIRED even if a later family invalidation has also occurred by the observation time; family invalidation produces INVALIDATED when it sets the earliest expiry (including a tie). No expired or invalidated candidate is carried forward as an active hypothesis. Missing-minute gaps remain explicit censor states in the upstream candle and candidate pipeline; this protocol does not bridge or repair them.

## 4. Explicit non-decisions

The following are deliberately **not frozen** because available evidence does not justify choosing them:
- position sizing, hypothetical equity, leverage and contract rounding;
- risk-per-position and portfolio exposure caps;
- maximum concurrent positions and conflict/netting policy;
- passive queue/fill probability, partial-fill rules and exchange stop-trigger source;
- target-fill treatment beyond the existing explicitly labelled OHLC proxy scenarios;
- fee, funding or slippage recalibration.

These are blockers to paper-order and paper-fill generation, not values to be guessed. Existing execution research scenarios remain descriptive proxies only. The new Stage 3A module does not select between them.

## 5. Hard safety interlock

The module's `ORDER_EMISSION_ENABLED` constant is false. Position-sizing policy and concurrency cap are unset. The emission gate returns false even when all external approval flags are true. No private OKX endpoint, account credential, demo order, order intent, paper fill or PnL path is invoked.

The evidence ledger's order event types remain reserved for a separately approved later stage. Candidate observations continue to use execution mode NONE.

## 6. Synthetic acceptance coverage

The test suite covers:
- E0/E1/E2 signal-time activation;
- E3 waiting and confirmation-time activation;
- confirmation-before-signal rejection;
- unknown entry method rejection;
- pre-availability blocking;
- earliest expiry among timeout/source expiry/invalidation;
- earliest-expiry terminal-cause precedence, including source-expiry-before-invalidation, timeout-before-invalidation, invalidation-first and exclusive expiry;
- explicit reference-proxy versus limit-hypothesis labels;
- strict timestamp validation;
- order-emission fail-closed behaviour.

Dedicated GitHub Actions workflow [46685088080](https://github.com/islamomanpk-boop/okxtester/actions/runs/46685088080) completed successfully on 2026-12-01. Compile and isolated unit-test steps passed; **17/17 synthetic tests passed**. The tested code/workflow head was `cb2b2b8cc96b7c176b5ad731b2f6256e4b95c35e`.

This validates these code semantics only. It does not validate historical exchange execution, paper fills, profitability, risk policy, or formal Gate 0–7 acceptance.

## 7. Stage 3A disposition and next blockers

Stage 3A is **TECHNICALLY VALIDATED** at the tested code head. The branch subsequently advanced with its checkpoint documentation commit; no protocol code changed after the passing run. Stage 3 as a whole remains **BLOCKED / NOT ACCEPTED** until a defensible, separately reviewed risk-sizing and concurrency policy exists and the fill/exit ambiguities are addressed without inventing evidence.

Only after Stage 3 is formally accepted may Stage 4 bounded public candle-only runtime pilot be considered. Stage 4 itself still requires an explicitly bounded run approval and measured resource/recovery checks. No continuous or scheduled capture is authorized by this checkpoint.


## 8. Corrective review — 2026-12-01

A post-acceptance edge-case review found that the original classifier checked whether family invalidation had occurred by the observation time before checking whether an earlier source expiry or timeout had already ended the hypothesis. That could mislabel an already expired hypothesis as INVALIDATED, contrary to the earliest-expiry rule above.

The classifier now assigns the terminal label from the event that actually sets the earliest expiry; ties are classified as INVALIDATED. Three regression tests cover source-expiry-first, timeout-first and invalidation-first cases. Dedicated GitHub Actions workflow [46687059353](https://github.com/islamomanpk-boop/okxtester/actions/runs/46687059353) passed on 2026-12-01: compile succeeded and **20/20 synthetic tests passed** at test head `74f7037e78ca2d2ed41074b7a8adbaf4dbc9cec4`. The subsequent documentation-only commit records this result; no protocol code changed after the passing run.
