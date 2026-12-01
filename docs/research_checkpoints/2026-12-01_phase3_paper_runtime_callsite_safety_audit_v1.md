# Phase 3 prospective paper runtime call-site safety audit

Date: 2026-12-01  
Branch: `paper-trading-v1`

## Scope inspected

Reviewed the prospective candidate engine, candidate event adapter and recorder,
candidate mapping guard, paper order protocol, risk-policy readiness guard,
portfolio concurrency validator, candidate-to-exposure boundary, public candle
collector, evidence ledger, and legacy research execution/portfolio modules.

## Findings

1. Candidate engine and recorder write only candidate lifecycle evidence. They
   do not import the paper order protocol, risk policy, concurrency validator,
   candidate-to-exposure boundary, or an order-submission client.
2. Candidate evidence schema requires `execution_mode=NONE` and rejects
   exchange/order identifiers. Candle collector uses the public confirmed
   1-minute business WebSocket channel and reports private/order endpoints as
   unused.
3. The paper order protocol is classification-only. Its module defaults keep
   order emission disabled, sizing policy unset, and concurrency cap unset.
   The emission gate requires multiple explicit booleans but remains false
   while the module-level execution defaults remain disabled.
4. Risk and concurrency validators are not called by the candidate engine,
   recorder, collector, or legacy research execution/portfolio modules.
   The candidate-exposure boundary is a separate offline validator, not wired
   into a runtime execution path. It still reports
   `BLOCKED_REQUIRES_SEPARATE_POLICY_APPROVAL`.
5. The evidence ledger previously accepted new `order_intent`,
   `order_state`, and `paper_fill` writes when callers supplied
   `execution_mode=PAPER`. No current caller was found in the inspected
   prospective candidate/runtime modules, but the generic ledger API was a
   potential bypass of the current programme hold.

## Corrective change

The ledger rejects both direct and idempotent writes of `order_intent`,
`order_state`, and `paper_fill` unconditionally with an explicit pending-
approval error. The event names remain recognised by the read/verification
schema for compatibility and audit; new order lifecycle records cannot be
appended through the ledger API, even if the informational module flag is
changed by a caller.

The paper-order protocol emission gate was also hardened to return `False`
unconditionally after validating caller flag types. Setting its module-level
execution defaults to truthy values and passing all three caller approvals
still cannot make the gate return `True`.

The new tests verify all three event types are rejected even when the caller
declares `execution_mode=PAPER`, and verify idempotent append cannot bypass
the same restriction. Existing candle and candidate evidence tests remain in
the workflow.

## Verification

- Paper candle collector / ledger workflow run 46692012998 — SUCCESS.
  - Collector tests: 18 passed.
  - Evidence ledger tests: 9 passed.
  - Candidate event recorder tests: 6 passed.
- Paper-order protocol workflow run 46691831625 — SUCCESS; 20 tests passed.
- Prospective Phase 3 state components workflow run 46692012470 — SUCCESS;
  all 19 workflow steps passed, including candidate evidence ledger, candidate
  engine, replay, checkpoint safety, and four-family observation adapter tests.
- The first state-components run after the unconditional ledger guard failed
  only because the new test patched the wrong import path; the test was fixed
  to patch `src.paper_evidence_ledger_v1` and rerun.
- Ledger guard commits: `bed0a96db749d29baf37da528858b9918dd3547a`,
  `af23c0a42124b6f99613fa02735ac3e5383e0e3f`.
- Paper-order gate commit: `0e394175b31f7f6df730796962a421111c16a472`.
- Final test correction commit: `c31dfbb5f9ce4197c0946458c7a9b8e01d2810e5`.

## Remaining limits

This is a repository call-site and append-API guard review, not a security
sandbox. Python module flags and functions are ordinary application code and
can be changed by future code; any future paper-order lifecycle capability
must therefore receive a separately scoped design, policy approval, explicit
gate review, and dedicated tests. This audit does not authorize Stage 4
capture, Stage 5 paper observation, simulated orders, fills, PnL, or live
trading.

No runtime was started and no exchange interaction occurred.
