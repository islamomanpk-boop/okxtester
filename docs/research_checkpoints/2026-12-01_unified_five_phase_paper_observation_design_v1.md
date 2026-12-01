# Unified five-phase prospective paper-observation design

Date: 2026-12-01  
Branch: `paper-trading-v1`  
Status: **DESIGN DIRECTION AGREED — IMPLEMENTATION AND RUNTIME NOT AUTHORIZED**

## Decision

The user agrees that prospective observation should cover all five completed market-regime research phases together, rather than running Phase 3 for a week and adding other phases sequentially. The design target is one unified system and one shared observation period.

## Scope

Observe and report all five phases concurrently:

1. Phase 1 — Uptrend
2. Phase 2 — Downtrend
3. Phase 3 — Sideways / Range
4. Phase 4 — Choppy / High Volatility
5. Phase 5 — Transition / Expansion

Phase 3 has the most developed execution-validation work, but it is not the only intended observation scope. Existing phase research and strategy definitions must be reused; do not restart completed descriptive research.

## Portfolio-wide provisional paper limits

The previously recorded user-agreed provisional limits apply across the unified portfolio, not separately to each phase:

- 0.5% planned risk per position
- 1.0% maximum combined open planned risk
- Maximum 2 simultaneous positions
- Maximum 1 position per asset
- 1.0x maximum gross leverage

These remain provisional paper-research limits. Their exact equity basis, risk measurement, exposure aggregation, lifecycle slot treatment, conflict/overlap rules and other Stage 3B requirements must be completed and separately approved before sizing or paper-order lifecycle activity.

## Observation design principles

- All five phase detectors/strategy families should observe the same prospective market-data window.
- Phase identity and strategy-family identity must remain visible in every candidate and report.
- Report each phase separately as well as the combined portfolio view.
- Apply the shared portfolio limits across phases; do not grant each phase a separate risk allowance.
- Preserve ambiguity, missing data, censored candidates and unresolved fills; do not manufacture fills or performance.
- Freeze observation duration, sample sufficiency and evaluation criteria before reviewing outcomes.
- A long observation horizon is desirable only with bounded resource use, health monitoring, disk limits, integrity checks, recovery design and explicit stop conditions.
- Long-running collection must not be confused with unattended order execution.

## Current technical boundary

The current collector is a bounded public confirmed-candle collector with a 30–300 second capture duration and reconnect disabled. It is not a continuous daemon. The evidence ledger rejects order intents, order states and paper fills; the order-emission gate remains hard-off.

Therefore this agreement records the target architecture only. It does not authorize:
- continuous or scheduled VPS capture;
- changing collector duration or reconnect policy;
- order/position state recording or modeled fills;
- PnL or strategy profitability accounting;
- Stage 4 runtime pilot or Stage 5 paper observation;
- exchange private endpoints, credentials, live orders or capital deployment.

## Next bounded steps

1. Map the existing five-phase research outputs and candidate definitions into one common observation schema, identifying any genuine integration gaps.
2. Complete the remaining Stage 3 execution and risk-policy decisions without repeating completed broad research or fee/funding probes.
3. Design resource-bounded, restart-safe, observable capture and unified reporting, with a proposed duration and stop/recovery criteria.
4. Run isolated tests and independent safety review.
5. Request separate approval for a short bounded Stage 4 candle-only pilot.
6. Only after acceptance, request separate approval for the unified five-phase paper-observation run.

## Acceptance principle

The goal is one five-phase system and one common observation window, not five sequential week-long pilots. Stage gates still apply: simultaneous scope does not bypass execution validation, resource validation or separate runtime approval.

## User-agreed observation duration ceiling

On 2026-12-01, the user agreed to the staged duration recommendation with **seven calendar days as the hard maximum for the unified paper-observation period**. The programme must not automatically extend beyond that ceiling.

Proposed progression, subject to the relevant gates and separate runtime approvals:

1. **Initial technical pilot: 30–60 minutes.** All five phase routes operate against the same market-data window; this checks basic end-to-end operation and resource behaviour.
2. **Extended stability test: 6–12 hours.** All five phase routes continue observing together; this checks stability, recovery, data integrity and resource bounds.
3. **Unified paper observation: no more than seven calendar days.** All five phases share the same prospective observation window, with phase-level reports and a combined portfolio-risk view.

The pilot and stability test are prerequisites, not sequential strategy trials and not a reason to collect different phase samples in separate weeks. The seven-day ceiling applies to the eventual unified paper-observation period; it is not authorization to start any stage now.

Before any run, freeze its start/end boundary, sample-sufficiency criteria, health thresholds, disk/resource ceilings, recovery behaviour and stop conditions. Stop early on integrity or safety failure. Do not extend the observation beyond seven days by default or infer strategy validity solely from elapsed time.

This duration agreement does not change the existing authorization boundary: no runtime, capture, order lifecycle, modeled fills, PnL, Stage 4 pilot or Stage 5 observation is authorized by this document.
