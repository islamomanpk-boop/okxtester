# Five-Phase Programme Direction Reconciliation — V1

Date: 2026-12-02  
Repository: `islamomanpk-boop/okxtester`  
Branch: `paper-trading-v1`  
Status: DOCUMENTATION RECONCILIATION; NO RUNTIME AUTHORIZATION

## Authority and scope

The user-agreed target is one unified prospective observation system covering Phases 1–5 concurrently over the same market-data window. The later document `2026-12-01_unified_five_phase_paper_observation_design_v1.md` and its architecture gap map supersede the earlier Phase-3-first implementation sequencing in `2026-12-01_prospective_paper_trading_programme_v1.md`.

The earlier Phase-3-first text remains historical context for why Phase 3 was initially developed first. It must not be interpreted as the current observation scope or as permission to run Phase 3 separately.

## Current work order

1. Continue shared candle aggregation, source continuity, and historical parity verification.
2. Build and test incremental adapters for Phases 1, 2, 4, and 5 against their frozen batch research.
3. Integrate the existing Phase 3 prospective route without changing its accepted detector semantics.
4. Add the common five-phase observation record and phase-specific plus combined reporting.
5. Test unified checkpoint/restart, replay safety, resource bounds, and independent review.
6. Only after those gates pass, prepare a separate request for the bounded technical pilot.

This order is for offline implementation and testing. It does not authorize capture or runtime.

## Boundaries that remain unchanged

- All five phase labels remain independent and may overlap.
- Existing research definitions and accepted Phase 3 behavior are reused; completed descriptive research is not restarted.
- No live trading, private exchange endpoints, credentials, order submission, deposits, or capital deployment.
- No runtime capture, order intents, modeled fills, PnL, sizing, or observation run is authorized by this reconciliation.
- Stage 3B execution/risk policy remains incomplete and must be resolved before any order lifecycle or sizing work.
- The 30–60 minute pilot, 6–12 hour stability test, and maximum seven-day unified observation remain proposed gated stages, not current authorization.
- No branch merge, frozen-source modification, destructive cleanup, or change to hard-off controls.

## Present verified status

At the latest read-only check, `paper-trading-v1` was at `e31ed53a44a675030e5879626946be9f7a7366f4`. The latest unified candle aggregator CI run (46718600900) passed. This verifies the current aggregator test suite only; it does not establish full five-phase integration, warm-start acceptance, runtime readiness, or strategy validity.

The architecture gap map remains the detailed technical worklist. This note resolves the scope conflict only and does not mark any technical gap complete.
