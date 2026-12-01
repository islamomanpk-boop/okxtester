# Phase 3 Bounded Execution-Validation — Stage A Repository Audit

**Date:** 2026-12-01  
**Scope branch:** phase3-execution-validation-v1  
**Status:** CODE INVENTORY COMPLETE — NO MARKET-DATA RUN STARTED

## 1. Audit result

The repository already contains most of the scenario logic. A full rewrite or new broad research run is not justified. The existing components are:

| Component | Existing implementation | What it covers |
|---|---|---|
| Execution primitives | research/phase3_execution_contract_primitives_v1.py | Availability timing, limit touch/penetration, stop/target OHLC states, minute continuity |
| Synthetic contract tests | tests/test_phase3_execution_contract_primitives_v1.py | 16 previously passing synthetic cases |
| E0/E3 1m path feasibility | research/phase3_stop_target_path_feasibility_v1.py | Frozen geometry rows, 1m OHLC barrier-path states, gaps and censoring |
| E1/E2 entry scenarios | research/phase3_limit_entry_fill_scenario_accounting_v1.py | Unfilled, touch-upper-bound and penetration-proxy entry states |
| E1/E2 conditional exit paths | research/phase3_e1_e2_conditional_path_scenarios_v1.py | Conditional post-touch paths; touch candle excluded; 240m cap and source expiry |
| Frozen state ledger | research/phase3_execution_state_consolidation_v1.py | Existing entry, E0/E3 path and target-unfilled observations |
| Cluster review | research/phase3_family_asset_cluster_path_review_v1.py | Family/asset/side/method/scenario cluster dependence |

Existing source checkpoints and workflow artifacts document the expected cohort and source hashes. No candidate regeneration is needed.

## 2. Important scope distinction

The current code is an OHLC scenario-accounting system, not a verified execution simulator:
- E0/E3 paths are reference-entry OHLC path feasibility; they do not establish an exchange market fill or realized exit.
- E1/E2 paths are conditional on touch/penetration fill proxies; these are not verified passive fills.
- Stop and target states remain execution-unverified; same-bar ambiguity is not ordered.
- The existing state ledger is descriptive consolidation and does not turn observations into independent trades or PnL.

The reopened programme must preserve these boundaries. The term "execution-validation" here means validation of scenario implementation and accounting against the frozen cohort, not proof of historical exchange execution.

## 3. Integration gaps to resolve before any new full-cohort run

1. The E0/E3 and E1/E2 runners emit different row schemas and path-state vocabularies. A combined report must retain the source-native states and map them to a documented common taxonomy without losing detail.
2. Reconciliation must verify candidate IDs, asset/family/side, entry method, scenario, stop/target model, overlap cluster and repeated-signal group across the frozen source artifacts.
3. E1/E2 UNFILLED_LOWER_BOUND is an explicit no-position scenario. It must not be merged into filled-position path denominators.
4. The E1/E2 path runner excludes the touch candle by design. E0/E3 paths begin at the reference-entry bar. Their denominators and path clocks must remain separate.
5. Existing outputs contain multiple stop/target geometry variants per candidate. Combined summaries must not count those rows as unique trades.
6. The source expiry, no-next-minute, data-gap and source-end states must remain distinguishable in the combined report.

## 4. Stage A disposition

- Existing code is sufficient to avoid rewriting the execution logic.
- The 16/16 synthetic primitive result is accepted as prior evidence, but must be re-run on the new scope branch before integration.
- The next bounded implementation should be a read-only reconciliation/integration layer over the already frozen outputs, with synthetic tests for schema mapping, identity preservation, denominator separation and state preservation.
- Do not rerun the E0/E3 or E1/E2 market-data scans unless the integration audit finds a concrete defect or a required output is missing.
- Do not run PnL or rank strategies.

## 5. Stop / go rule

Proceed to the integration layer only if all frozen source artifacts can be fetched and their recorded hashes verified. If any artifact is unavailable or differs, stop and report the exact mismatch; do not silently substitute a newer artifact.
