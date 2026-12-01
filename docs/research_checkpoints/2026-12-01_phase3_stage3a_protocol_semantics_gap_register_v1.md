# Stage 3A protocol semantics gap register

Date: 2026-12-01  
Branch: `paper-trading-v1`  
Status: **REVIEW RECORDED — FILL / EXIT / LIFECYCLE SEMANTICS UNRESOLVED; EXECUTION DISABLED**

## 1. Purpose and scope

This register reviews the implemented Stage 3A protocol against the Stage 3B acceptance matrix. It distinguishes (a) rules already implemented and tested, (b) labels that are explicitly proxies rather than execution claims, and (c) decisions/evidence still required before any paper-order lifecycle could be considered.

This is a documentation-only review. It does not add a fill model, select a stop or target convention, choose risk settings, generate order intents, record fills, calculate PnL, or authorize runtime activity.

## 2. Implemented and tested semantics

| Topic | Implemented rule | Interpretation / boundary |
|---|---|---|
| Entry methods | E0, E1, E2, E3 3m and E3 5m are the only accepted method identifiers. | Unknown methods fail closed. |
| E0/E1/E2 activation | Activates no earlier than signal availability. | This is a causal readiness timestamp, not proof that an order was sent or executable. |
| E3 activation | Waits for completed confirmation; activation is no earlier than confirmation availability, which cannot precede signal availability. | A missing confirmation remains WAIT_FOR_COMPLETED_CONFIRMATION. |
| Expiry | Earliest of activation + 60 minutes, source expiry, and family invalidation. | No later event extends the hypothesis. |
| Expiry boundary | Expiry is exclusive; observation at or after expiry is terminal. | The hypothesis is no longer active at the expiry timestamp. |
| Terminal cause | The event setting the earliest expiry determines EXPIRED versus INVALIDATED; invalidation wins a tie. | Later invalidation does not relabel an already earlier timeout/source expiry. |
| E0/E3 result | MARKET_REFERENCE_PROXY_ONLY. | Reference-price proxy only; no order or fill claim. |
| E1/E2 result | LIMIT_HYPOTHESIS_ACTIVE_NO_FILL_CLAIM. | Active limit hypothesis only; no queue, execution or fill claim. |
| Emission | Gate returns false unconditionally, even if caller approval flags and mutable module defaults are set true. | No caller-supplied flags can enable order emission through this gate. |

The dedicated protocol workflow recorded in the Stage 3B matrix is 46691831625 (20 tests). This review does not rerun or reinterpret that workflow.

## 3. Semantics explicitly not defined

### 3.1 Entry execution and fills

| Question | Current state | Required before any future fill recording |
|---|---|---|
| E0/E3 executable price | Reference proxy only. No executable price convention is frozen here. | Define the paper venue/order type and timestamped price basis; keep proxy scenarios distinct from venue-reported fills. |
| E1/E2 limit fill | Limit hypothesis only. | Define touch versus trade-through evidence, queue priority, available liquidity, latency and partial-fill handling. Candle OHLC touch alone cannot establish a fill. |
| Open-through limit | Not specified. | Define whether a gap/open beyond the limit is fillable, at what price and under what evidence; otherwise classify as ambiguous/unfilled. |
| Same-bar entry and invalidation | Not specified by Stage 3A. | Define causal ordering using finer-grained evidence or preserve an explicit ambiguous/censored outcome. Do not infer event order from a single OHLC bar. |
| No fill / unknown fill | Not specified. | Define distinct states for not submitted, acknowledged, working, partially filled, rejected, expired, cancelled and unknown/reconciliation-required, if a separately approved lifecycle is ever designed. |
| Queue, latency and liquidity | Not represented. | Require source evidence or conservative explicit modelling assumptions. Do not treat candle volume or a price touch as queue position. |

### 3.2 Stop, target and position exits

The current protocol does not specify:
- whether a stop is triggered by last, mark or index price;
- whether a stop is a stop-market, stop-limit or other paper-venue instruction;
- trigger-to-execution delay, gap-through price or partial exit behaviour;
- whether a target touch implies any fill, and how target queue position is treated;
- ordering when stop and target are both touched within one candle;
- treatment of a candle that opens beyond a stop or target;
- whether exits are reduce-only, how residual quantity is managed, or how simultaneous exit instructions are reconciled.

These are unresolved semantics, not safe defaults. Historical last-trade OHLC does not establish mark/index triggers or actual executable fills. A target contact must not be counted as a target fill without independent execution evidence.

### 3.3 Data quality, time and interruptions

The upstream pipeline preserves missing-minute gaps as explicit censor states; the Stage 3A protocol itself does not define order-state behaviour during:
- missing, delayed, duplicated, conflicting or stale market data;
- out-of-order event arrival or timestamp disagreement;
- collector disconnects or clock drift;
- process restart, checkpoint restore or replay;
- a cancellation racing with fill, expiry or invalidation;
- uncertain submission acknowledgement or an unknown venue state.

A future lifecycle design would need monotonic event identity, deterministic replay/idempotency rules, authoritative event-time precedence, reconciliation after restart, and explicit unresolved states. It must not silently convert missing evidence into a fill, cancellation, expiry or flat position.

## 4. Decision register

| ID | Decision / evidence required | Owner | Current disposition |
|---|---|---|---|
| P-01 | Define the permissible entry price/evidence basis separately for market-reference proxies and limit hypotheses. | Technical review; user approval of research assumptions | OPEN |
| P-02 | Define limit touch, trade-through, open-through, queue and partial-fill treatment, or explicitly retain no-fill/ambiguous outcomes. | Technical review; evidence review | OPEN |
| P-03 | Define same-bar entry/invalidation ambiguity policy. | Technical review | OPEN |
| P-04 | Define stop trigger source (last/mark/index) and provide matching source evidence. | User approval of research convention; evidence review | OPEN |
| P-05 | Define stop/target execution, gap-through, intrabar ordering, partial exit and residual-position semantics. | Technical review; user approval of research assumptions | OPEN |
| P-06 | Define stale-data, missing-data, out-of-order and clock-disagreement handling for any future order state. | Technical review | OPEN |
| P-07 | Define restart, checkpoint, replay, idempotency and reconciliation behaviour for any future lifecycle recorder. | Technical implementation and safety review | OPEN |
| P-08 | Define cancellation/expiry/invalidation race precedence relative to venue acknowledgements and fills. | Technical review; venue evidence | OPEN |
| P-09 | Define which externally reported paper-venue states/fills, if any, may be recorded and their provenance requirements. | Separate explicit user approval plus technical safety review | OPEN |
| P-10 | Complete Stage 3B risk/equity/leverage/concurrency/conflict/fee/slippage/metadata decisions and record separate policy approval. | User / designated policy approver; technical evidence review | OPEN |

No row is resolved by this document. No numerical risk setting is proposed.

## 5. Prohibited inferences

Until the corresponding decisions and evidence exist:
1. Do not call an OHLC touch, penetration or reference price an actual or modelled fill.
2. Do not infer queue priority, partial fills, market impact, latency or available liquidity from candle data.
3. Do not resolve same-bar stop/target or entry/invalidation ordering by assuming a favourable intrabar path.
4. Do not calculate trade PnL, win rate, expectancy, realized R, drawdown or profitability from these readiness labels.
5. Do not convert an unknown, stale or missing event into a terminal order/position state.
6. Do not treat a complete policy record, passing validator, non-empty approval reference or caller-supplied boolean as approval.
7. Do not weaken the unconditional order-emission gate or ledger lifecycle-write rejection as part of this review.

## 6. Gate impact and next step

- Stage 3A: causal activation and expiry primitives remain technically validated at their recorded test head.
- Stage 3 protocol: **NOT ACCEPTED**; the fill, exit, data interruption and lifecycle semantics above remain unresolved.
- Stage 3B: **NOT ACCEPTED**; substantive policy decisions and separate approval remain outstanding.
- Stage 4 bounded candle-only pilot: **NOT AUTHORIZED / NOT RUN**.
- Stage 5 controlled paper observation: **NOT AUTHORIZED / NOT RUN**.
- Order lifecycle recording, paper-order emission, fills and PnL: **DISABLED / NOT AUTHORIZED**.

The next safe step is review of the decision register and source-evidence availability. Implementation should wait until the required research conventions are explicitly selected and documented. Any later lifecycle recorder or paper-venue integration requires a separate design, approval, safety review and dedicated tests. No live trading, capital deployment, private exchange endpoints or credentials are in scope.
