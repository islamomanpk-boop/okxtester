# Phase 3 Stage 3B acceptance matrix

Date: 2026-12-01  
Branch: `paper-trading-v1`  
Status: **NOT ACCEPTED — POLICY DECISIONS AND SEPARATE APPROVAL OUTSTANDING**

## Purpose and decision boundary

This matrix separates implementation/test evidence from substantive policy
decisions. A passing validator or synthetic test proves only that the code
rejects malformed or inconsistent inputs. It does not select a risk appetite,
approve policy, enable position sizing, authorize order lifecycle recording,
or permit any runtime.

The user has authorized the prospective research programme, not capital
deployment. No real-money settings, paper-venue order submission, deposits,
credentials, private endpoints, or live trading are authorized here.

## Acceptance matrix

| Gate / control | Technical evidence | Current status | Remaining decision / evidence | Decision owner |
|---|---|---|---|---|
| Stage 3A candidate/order protocol | Causal activation, confirmation, expiry and invalidation precedence implemented; isolated tests pass (20 tests, workflow 46691831625). | PARTIAL — protocol primitives validated | Complete protocol-level review of fill basis, conservative/ambiguous/unfilled outcomes, stop/target handling, gap/intrabar ambiguity, stale data, restart and cancellation semantics. No fill generation. | Technical review; user approval of research assumptions |
| Candidate-to-exposure mapping | Exact one-to-one binding, candidate eligibility, identity and overlap-cluster checks implemented; dedicated tests passed (8 tests, workflow 46690231685). | VALIDATION ONLY | No policy approval or exposure generation. Future position records must be explicitly supplied under an approved policy. | Technical review; policy owner |
| Equity basis | Guard requires currency, source, reset, replenishment and drawdown treatment; fixed hypothetical amount or identified paper-venue equity source. | BLOCKED — no selected basis | Choose fixed hypothetical equity versus a paper-venue source; define amount/source, reset, replenishment and drawdown treatment. Do not copy synthetic test values. | User approval for research basis; technical evidence for venue source |
| Per-position risk | Positive finite fraction, <=100%, and no greater than aggregate open-risk cap enforced. | BLOCKED — no value selected | Select risk budget and define whether measured to rounded stop, cost-adjusted stop, or stress-gap loss. | User approval |
| Aggregate portfolio risk | Aggregate open-risk validator implemented; synthetic tests pass (16 tests, workflow 46690718539). | VALIDATION ONLY | Select aggregate cap and clarify risk aggregation treatment; no historical allocator defaults imported. | User approval |
| Gross leverage / margin | Gross exposure aggregation and cap validation implemented. | BLOCKED — no value selected | Select maximum gross leverage and decide whether/how margin and liquidation buffer are represented in this paper model. | User approval; technical specification |
| Concurrency | Max concurrent positions and max per asset/cluster count checks implemented. | VALIDATION ONLY | Select each cap and define whether pending, partially filled, cancelled, or expired records consume slots and risk. | User approval; technical specification |
| Same-asset conflicts | Validator supports ONE_POSITION_PER_ASSET, NET_BY_ASSET (opposing directions blocked pending netting semantics), and INDEPENDENT_HEDGED_POSITIONS (gross risk summed without offset). | BLOCKED — no policy selected | Choose one conflict model and specify lifecycle/netting semantics if applicable. | User approval |
| Dependence / overlap clusters | Explicit cluster identity and per-cluster count/exposure checks implemented; boundary requires finalized cluster and exact matching. | VALIDATION ONLY | Select cluster exposure cap and specify how repeated signals and correlated cross-asset candidates consume risk budget. | User approval; technical evidence |
| Stop trigger reference | Guard requires explicit last, mark, or index choice. Historical OHLC evidence is last-trade OHLC. | BLOCKED — no model selected | Choose the research trigger reference. Mark/index require matching source evidence; last-price remains a research convention, not a live-order recommendation. | User approval of research convention; evidence review |
| Fees and slippage | Explicit taker fee and slippage stress fields required by policy guard; prior bounded fee/funding work is not repeated here. | BLOCKED — assumptions not frozen into this policy | Select supported fee tier/source and slippage stress assumptions for this prospective paper scope; document effective period and provenance. | Technical evidence review; user approval of assumptions |
| Instrument metadata / contract sizing | Guard requires effective-dated metadata and FLOOR_LOT_REJECT_BELOW_MIN; historical pure sizing helper exists but is not integrated. | PARTIAL — requirements guarded, adapter not integrated | Identify authoritative effective-dated metadata source and test adapter/rounding against instrument constraints before sizing is considered. | Technical implementation and evidence review |
| Approval identity | Policy requires policy ID/version, paper-only scope and approval reference; readiness is hard-coded NOT_APPROVED. | BLOCKED — no approval | Record an actual separately reviewed approval decision and reference. A non-empty string in approval_reference is not itself approval. | User / designated policy approver |
| Order lifecycle recording | Evidence ledger rejects order_intent, order_state and paper_fill writes unconditionally; order-emission gate returns False unconditionally. | DISABLED BY DESIGN | Requires a separately scoped activation design, approval, safety review and dedicated tests; this matrix does not authorize enabling it. | Separate explicit user approval plus technical safety review |
| Stage 4 bounded candle-only pilot | Stage 1 collector and ledger have CI tests; no runtime pilot has been executed. | NOT AUTHORIZED / NOT RUN | Stage 3 acceptance first, then a separately bounded run plan and explicit approval. | User approval after technical readiness |
| Stage 5 controlled paper observation | Candidate lifecycle tests exist; order lifecycle recording and emission remain disabled. | NOT AUTHORIZED / NOT RUN | Stage 3 and Stage 4 acceptance first, plus separate bounded observation approval and frozen sample/duration rule. | User approval after technical readiness |

## Technical evidence references

- Risk policy completeness and equity-basis guard: workflow 46690707231
  (17 tests) and workflow 46688266910 (15 tests).
- Portfolio concurrency validator: workflow 46690718539 (16 tests).
- Candidate-to-exposure boundary: workflow 46690231685 (8 tests).
- Paper-order protocol: workflow 46691831625 (20 tests).
- Ledger / collector / recorder regression: workflow 46692012998
  (18 collector, 9 ledger and 6 recorder tests).
- Prospective Phase 3 state regression: workflow 46692012470; all 19 workflow
  steps passed, including candidate engine, replay, checkpoint safety and
  four-family observation adapter.
- Runtime call-site safety review:
  `docs/research_checkpoints/2026-12-01_phase3_paper_runtime_callsite_safety_audit_v1.md`.

All values used in synthetic fixtures are test-only. Historical allocator
settings (including 0.5% per-position risk and 1x gross leverage) are not
adopted or recommended for this programme.

## Acceptance rule

Stage 3B remains **NOT ACCEPTED** until:
1. Each policy decision above has an explicit, internally consistent value or
   documented source rule, with no silent defaults.
2. The complete policy record passes the risk-policy and concurrency
   validators and all candidate/exposure bindings pass the boundary validator.
3. The policy has a distinct recorded approval; validator completeness is not
   approval.
4. Any proposed sizing integration receives separate design review and
   synthetic tests, including effective-dated metadata, lot/tick/minimum
   constraints, conservative rounding and post-rounding risk checks.
5. The Stage 3A protocol review resolves the required order lifecycle,
   fill/ambiguity, stop/target, restart and cancellation semantics without
   claiming OHLC proxies are actual fills.
6. Any later order lifecycle recording or paper-order emission is separately
   designed, reviewed and explicitly authorized. Current hard-off guards are
   not to be weakened as part of this matrix.

A policy can be complete for validation and still remain unapproved. No
position sizing, order intents, fills, PnL, Stage 4 capture, Stage 5
observation, or exchange interaction is authorized by this document.

## Next bounded step

Do not add more validators or choose numerical risk settings by default.
Prepare a policy-decision worksheet only if/when the user wants to make the
substantive research-policy choices. Until then, preserve the current
NOT_APPROVED and hard-off execution state.
