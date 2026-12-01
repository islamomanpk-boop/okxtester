# Phase 3 Research-Only Acceptance Decision V1

**Decision date:** 2026-12-01  
**Authority:** Explicit user approval in the project conversation  
**Scope:** Phase 3 — Sideways / Range only

## Decision

The user approved proceeding with a **research-only Phase 3 route**, accepting the unresolved G0-07 and G0-09 evidence gaps as explicit limitations rather than continuing open-ended attempts to obtain historical evidence that may not exist.

This is a scope/decision acceptance for bounded research. It is **not** a technical pass of G0-07 or G0-09 and does not convert missing evidence into verified facts.

## Accepted limitations

- **G0-07 — historical order-book / execution replay:** the inspected historical L2 samples do not establish complete sequence continuity, empty-side semantics, queue position, latency, market impact, or execution-grade replay. No historical fill claim is permitted.
- **G0-09 — stop/funding trigger provenance:** public documentation describes available trigger semantics, but does not establish the trigger type or exact funding/mark assessment provenance for an individual historical account order. Do not infer an account's historical setting.
- Existing evidence and caveats remain preserved. Do not repeat broad L2 archive searches or trigger-provenance searches unless a concrete new source or material contradiction appears.

## Other open Gate 0 items

- **G0-03:** funding interval coverage and integration work remain accepted as completed; exact assessment mark/time provenance remains unresolved. Keep any candle-close value explicitly labelled as a proxy.
- **G0-08:** the current demo fee snapshot is already verified; historical effective-dated fee/instrument metadata remains incomplete. Do not rerun fee probes or broad metadata searches. Use only the already frozen baseline assumptions for research scenarios, label them as assumptions, and revisit only if a demonstrated material issue changes a result.

The overall Gate 0 status therefore remains **CONDITIONAL HOLD / not technically passed**. Gate 1 remains complete. This decision does not authorize a Gate 0 pass.

## Permitted research

Proceed with bounded, assumption-labelled OHLC scenario analysis using the already frozen five-asset cohort and archived artifacts. Preserve:
- BTC, ETH, SOL, DOGE, AVAX; no asset-scope change.
- Existing 2,856-candidate canonical cohort and source hashes.
- Causal timestamps and 1m execution-resolution boundaries.
- Separate E0/E3 market-reference scenarios from E1/E2 conditional limit-touch scenarios.
- Unfilled lower bounds, touch-upper-bound proxies, penetration proxies, stop gaps, same-bar ambiguity, expiry, and missing-data censoring as distinct states.
- Fees, funding and instrument parameters as frozen assumptions/proxies, not historical account facts.
- Cluster/dependence-aware reporting and all adverse/negative findings.

## Prohibited claims and actions

This decision does not establish or authorize:
- Verified historical fills, queue priority, execution-grade replay, exact account stop-trigger settings, or exact historical funding assessment marks.
- Actual realized PnL, win rate, expectancy, drawdown, profitability, or live readiness from OHLC touch/path scenarios.
- Production account API access, deposits, account exports, order placement, or live trading.
- Reopening completed fee/funding coverage work without a concrete material defect.
- Moving to Phases 1, 2, 4 or 5 before Phase 3 is formally closed under the agreed sequence.

## Next action

Do not expand entry variants or repeat provenance searches. First reconcile this decision into the control center and research register. Then continue with one bounded research-only Phase 3 task: integrate the already frozen execution-state ledger and predeclared execution-contract primitives into a transparent scenario-accounting closeout, with explicit assumption labels and no profitability claim. Keep Gate 0 conditional and do not describe the work as execution-grade validation.

## Audit trail

This decision records the user's approval to accept G0-07 and G0-09 as limitations for research-only Phase 3. The approval is a project-scope decision, not evidence that the underlying technical uncertainties have been resolved.
