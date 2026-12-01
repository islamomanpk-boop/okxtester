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

The ledger now exposes `ORDER_LIFECYCLE_RECORDING_ENABLED = False` and rejects
both direct and idempotent writes of `order_intent`, `order_state`, and
`paper_fill` with an explicit pending-approval error. The event names remain
recognised by the read/verification schema for compatibility and audit; no
new order lifecycle records can be appended through the ledger API while the
flag is disabled.

The new tests verify all three event types are rejected even when the caller
declares `execution_mode=PAPER`, and verify idempotent append cannot bypass
the same restriction. Existing candle and candidate evidence tests remain in
the workflow.

## Verification

- Paper candle collector / ledger workflow run 46691453588 — SUCCESS.
  - Collector tests: 18 passed.
  - Evidence ledger tests: 9 passed.
  - Candidate event recorder tests: 6 passed.
- Prospective Phase 3 state components workflow run 46691453916 was triggered
  by the ledger change; its final status is tracked separately.
- Code commit for the ledger guard: `bed0a96db749d29baf37da528858b9918dd3547a`.
- Test commit: `1ae03ab932755caaaa92052797d01e3acf406623`.

## Remaining limits

This is a repository call-site and append-API guard review, not a security
sandbox. Python module flags and functions are ordinary application code and
can be changed by future code; any future paper-order lifecycle capability
must therefore receive a separately scoped design, policy approval, explicit
gate review, and dedicated tests. This audit does not authorize Stage 4
capture, Stage 5 paper observation, simulated orders, fills, PnL, or live
trading.

No runtime was started and no exchange interaction occurred.
