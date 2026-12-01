# Stage 3A / 3B Existing-Evidence Decision Assessment

Date: 2026-12-01  
Branch: `paper-trading-v1`  
Status: **REPOSITORY EVIDENCE REVIEW COMPLETE — SOME BOUNDARIES CLARIFIED; NO EXECUTION DECISIONS APPROVED**

## 1. Purpose

This checkpoint assesses the ten open items in
`2026-12-01_phase3_stage3a_protocol_semantics_gap_register_v1.md`
against evidence already present in the repository. It does not collect new
market data, run a capture, create a fill model, select user risk preferences,
or enable any order lifecycle capability.

Status vocabulary:
- **RESOLVED — EVIDENCE BOUNDARY:** repository evidence is sufficient to state
  what can and cannot be claimed, but does not necessarily define an execution
  rule.
- **PARTIALLY RESOLVED:** some relevant safeguards or scenario bounds exist;
  material semantics remain open.
- **OPEN — DECISION / NEW EVIDENCE REQUIRED:** existing artifacts cannot
  defensibly resolve the question.

## 2. Decision-by-decision assessment

| ID | Existing evidence found | Assessment | Remaining boundary |
|---|---|---|---|
| P-01 Entry price/evidence basis | Stage 3A labels E0/E3 as `MARKET_REFERENCE_PROXY_ONLY`; E1/E2 as `LIMIT_HYPOTHESIS_ACTIVE_NO_FILL_CLAIM`. The execution assumption register classifies E0/E3 as reference proxies, E1 touch as optimistic, penetration as a separate proxy, and unfilled as a no-position bound. | **RESOLVED — EVIDENCE BOUNDARY** | No executable price or fill rule is established. Keep the methods/scenarios separate; do not promote a proxy to a fill. |
| P-02 Limit touch / penetration / open-through / queue / partial fills | Existing E1/E2 scenario accounting preserves touch upper bound, strict-penetration proxy and unfilled lower bound. It reports 484 E1 and 19 E2 open-through cases; 329 E1 and 899 E2 same-bar ambiguous cases. Queue, latency and partial fills are unobserved. | **PARTIALLY RESOLVED** | Scenario bounds and ambiguity counts are documented; no defensible selection among them or queue/fill rule can be derived from OHLC. |
| P-03 Same-bar entry / invalidation | Existing frozen accounting explicitly marks 329 E1 and 899 E2 cases ambiguous. Conditional exit scans exclude the touch candle rather than infer intrabar sequence. | **RESOLVED — PRESERVE AS AMBIGUOUS** | Do not resolve these cases using 1m OHLC. A future study would need finer-grained, correctly timestamped evidence; otherwise retain ambiguity/censoring. |
| P-04 Stop trigger source | Historical path evidence is last-trade OHLC. The prior stop-trigger review records that OKX derivatives support last, mark and index trigger references, with last as the documented default; trigger and market-fill prices are distinct. | **PARTIALLY RESOLVED** | Existing evidence identifies venue choices and the historical data basis, but does not authorize a research convention. Mark/index require matching source evidence. User approval of a research convention remains open. |
| P-05 Stop/target execution and intrabar ordering | Existing OHLC path rules distinguish stop touch, exact stop-open touch, strict stop gap, target touch/gap, same-bar stop/target ambiguity, no-touch/expiry and censoring. Target-touch follow-up deliberately excludes the target-touch candle and tests the later path under a target-unfilled counterfactual. | **PARTIALLY RESOLVED** | Barrier-event accounting is specified; execution prices, trigger-to-fill delay, target queue/fill, partial exits, residual quantity, and venue stop behaviour are not. Target touch is never a guaranteed fill. |
| P-06 Stale/missing/out-of-order data | Public collector accepts only confirmed 1m candles; receipt age must be 55–180 seconds from bar open; it rejects stale/future-age violations, conflicting same-identity candles and out-of-order timestamps; exact duplicates are ignored; reconnect is disabled. Candidate engine marks a missing exact first eligible minute and can censor pending candidates at source end. | **PARTIALLY RESOLVED** | These are market-evidence/candidate safeguards, not an order-state policy. Collector does not reconnect or repair gaps. Future order lifecycle treatment for stale feeds, clock disagreement and unknown state remains undefined. |
| P-07 Restart / checkpoint / replay / idempotency | Candidate engine has schema-versioned checkpoint/restore and component identity checks. Candidate recorder uses deterministic event IDs and idempotent append. Evidence ledger validates sequence/hash chain, writes with fsync, and rejects conflicting deterministic replays. | **PARTIALLY RESOLVED** | This validates candidate observation replay and evidence integrity only. No order/position state machine, venue reconciliation, or order-lifecycle restart semantics exist; lifecycle writes are disabled. |
| P-08 Cancellation / expiry / invalidation race | Stage 3A fixes the earliest hypothesis expiry and terminal-cause precedence; expiry is exclusive and invalidation wins a tie when it sets the earliest expiry. | **PARTIALLY RESOLVED** | This is candidate/hypothesis readiness only. It does not order exchange acknowledgements, fills, cancels, partial fills or late venue events. |
| P-09 Permissible paper-venue states/fills | Collector subscribes only to public confirmed `candle1m` for the five approved USDT swaps; no private/account/order endpoint. Candidate schema requires `execution_mode=NONE` and rejects order identifiers. Ledger rejects `order_intent`, `order_state` and `paper_fill` appends unconditionally; protocol emission gate returns false unconditionally. | **RESOLVED — CURRENT CAPABILITY IS NONE** | No paper-venue order/fill evidence is currently collected or recordable through the ledger. Any future capability requires a separate design, approval, safety review and tests. |
| P-10 Stage 3B risk and policy approval | Risk and concurrency validators enforce explicit supplied values but do not choose them. Risk readiness is hard-coded NOT_APPROVED; candidate-exposure boundary remains blocked pending separate policy approval. | **OPEN — USER POLICY DECISIONS REQUIRED** | Equity basis, risk fractions, aggregate exposure, leverage, concurrency, conflict model, cluster cap, fee/slippage assumptions, stop convention, metadata integration and separate approval remain unselected. |

## 3. Supporting repository evidence

The assessment used existing artifacts and source only:

- `src/phase3_paper_order_protocol_v1.py` and
  `tests/test_phase3_paper_order_protocol_v1.py`: causal activation,
  completed E3 confirmation, 60-minute maximum hypothesis wait, source-expiry
  and family-invalidation precedence, proxy-only labels, unconditional
  emission-off gate.
- `docs/research_checkpoints/2026-12-01_phase3_limit_entry_fill_scenarios_v1.md`:
  touch/penetration/unfilled scenarios and exact ambiguity/open-through counts.
- `docs/research_checkpoints/2026-12-01_phase3_entry_method_fill_scenario_comparison_v1.md`:
  method denominators, proxy classifications and geometry limitations.
- `docs/research_checkpoints/2026-12-01_phase3_e1_e2_conditional_exit_path_scenarios_v1.md`:
  conditional post-touch path rules and invalid E2 stop geometry.
- `docs/research_checkpoints/2026-12-01_phase3_target_touch_unfilled_later_stop_v1.md`:
  target-touch candle exclusion and later-stop counterfactual.
- `docs/research_checkpoints/2026-11-30_phase3_stop_target_1m_path_feasibility_v1.md`:
  OHLC barrier event, gap, same-bar ambiguity and missing-minute censor rules.
- `docs/research_checkpoints/2026-11-28_g0_07_historical_stop_gap_risk_audit_v1.md`:
  last-trade OHLC basis, OKX trigger choices, and distinction between trigger
  and market-fill prices; historical gap observations remain preliminary.
- `src/okx_confirmed_candle_collector_v1.py`:
  public-only confirmed candle capture, receipt-age guard, duplicate/conflict/
  ordering checks, no reconnect.
- `src/phase3_prospective_candidate_engine_v1.py`,
  `src/phase3_candidate_event_recorder_v1.py`, and
  `src/paper_evidence_ledger_v1.py`: candidate-only checkpoint/replay,
  deterministic idempotent append, hash-chain integrity and hard rejection of
  order lifecycle writes.
- `docs/research_checkpoints/2026-12-01_phase3_paper_runtime_callsite_safety_audit_v1.md`:
  runtime call-site separation and hard-off interlocks.
- `docs/research_checkpoints/2026-12-01_phase3_stage3b_acceptance_matrix_v1.md`:
  outstanding policy and approval gates.

## 4. What this review resolves

The repository is already sufficient to freeze the following conservative
research interpretations without further policy choice:

1. E0/E3 remain reference-price proxies; E1/E2 remain unfilled/limit
   hypotheses unless independent execution evidence is introduced.
2. Keep E1/E2 touch, strict-penetration and unfilled scenarios separate.
3. Keep the 329 E1 and 899 E2 same-bar entry/invalidation cases ambiguous.
4. Keep 484 E1 and 19 E2 open-through cases unresolved.
5. Keep OHLC stop/target contact as path events only; target contact is not a
   target fill.
6. Apply existing missing-minute censoring and collector fail-closed rules to
   market/candidate evidence; do not infer missing events.
7. Keep candidate checkpoint/replay guarantees scoped to candidate evidence,
   not hypothetical orders or positions.
8. Keep all order lifecycle recording and emission disabled.

These are evidence boundaries, not trading policy decisions.

## 5. What cannot be resolved from existing evidence

No existing repository artifact justifies selecting:
- a market or limit execution price/fill model;
- queue priority, fill probability, partial-fill or liquidity rules;
- a last/mark/index stop trigger convention for a new paper model;
- stop/target gap-through execution prices or intrabar ordering;
- order acknowledgement/cancel/fill race semantics;
- order/position restart reconciliation;
- equity basis, risk budget, leverage, concurrency or same-asset conflict policy;
- Stage 3B approval or permission to enable order lifecycle recording.

Do not reopen broad historical scans or add another OHLC simulator to manufacture
answers to these evidence gaps. A genuinely new source, such as verified
timestamped paper-venue order/fill/trigger records, would need a separate
availability, integrity and scope review before it could change this assessment.

## 6. Gate disposition and recommendation

- Stage 3A activation/expiry primitives: technically validated at their recorded
  test head.
- Stage 3A execution semantics: only evidence boundaries are clarified;
  fill/exit/lifecycle semantics remain incomplete.
- Stage 3B: **NOT ACCEPTED / NOT APPROVED**.
- Stage 4 bounded candle-only pilot: **NOT AUTHORIZED / NOT RUN**.
- Stage 5 controlled paper observation: **NOT AUTHORIZED / NOT RUN**.
- Order lifecycle recording, order emission, fills and PnL:
  **DISABLED / NOT AUTHORIZED**.
- No live OKX orders, credentials, private endpoints or capital deployment.

**Recommendation:** stop technical implementation at this boundary. The useful
repository-only questions have been answered. The remaining items require
either explicit user-selected research conventions/policy or genuinely new
execution evidence. No numerical risk setting is proposed or presumed.
