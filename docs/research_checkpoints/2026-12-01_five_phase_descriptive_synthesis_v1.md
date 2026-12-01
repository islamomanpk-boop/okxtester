# Five-Phase Descriptive Regime Research — Cross-Phase Synthesis V1

**Date:** 2026-12-01  
**Status:** Descriptive synthesis of five closed restricted-scope phases  
**Canonical branch:** `price-action-v1`

## 1. Purpose and boundary

This document consolidates the completed restricted descriptive research across the five approved OKX market-regime phases. It is a navigation and interpretation aid, not a new outcome study, strategy-selection exercise, causal comparison, or profitability assessment.

The five phases use different event units and definitions. Their raw episode/observation counts must not be added, ranked, or interpreted as directly comparable frequencies. Per-asset results remain primary; pooled event rows are dependent because of cross-asset overlap and common market shocks.

The five-asset universe throughout is BTC, ETH, SOL, DOGE and AVAX. The shared 1M source preflight and aggregation checks are reused; no new source, fee, funding, L2, or account-provenance audit is performed here.

## 2. Phase-by-phase evidence map

| Phase | Frozen descriptive object | Recorded population | Independent review / closeout |
|---|---|---:|---|
| 1 — Uptrend | 4H higher-high AND higher-low structure using strict confirmed pivots; 1D structure context | 408 episodes | 408/408 independently reconstructed; 24 event fields matched; restricted scope closed |
| 2 — Downtrend | 4H lower-high AND lower-low structure using strict confirmed pivots; 1D structure context | 443 episodes | 443/443 independently reconstructed; 24 event fields matched; independent 168h roll-ups matched; restricted scope closed |
| 3 — Sideways / Range | Boundary interaction taxonomy, rejection/retest lifecycle, breakout lifecycle and OHLC scenario evidence | 153,540 candle-level taxonomy observations; 1,992 eligible rejection events; 1,592 breakout events | Lifecycle modules accepted as descriptive evidence; matched-control branch rejected for inadequate balance/common support; restricted OHLC/descriptive scope closed |
| 4 — Choppy / High Volatility | Neutral confirmed 4H structure + ER(24) <=0.25 + current RV(24) >= prior-540 linear Q75 | 569 qualifying 4H bars; 167 episodes | 167/167 independently reconstructed; 167 seven-day paths and 324 summary fields matched; restricted scope closed |
| 5 — Transition / Expansion | ER(24) >=0.50 + current RV(24) >= prior-540 linear Q75; direction from 24-bar displacement | 453 qualifying 4H bars; 115 episodes (41 upward, 74 downward) | 115/115 independently reconstructed; 115 seven-day paths and 324 summary fields matched; restricted scope closed |

Primary protocols, results, and closeouts:
- Phase 1: `docs/research_checkpoints/2026-12-01_phase1_uptrend_causal_price_structure_protocol_v1.md`, `docs/research_checkpoints/2026-12-01_phase1_uptrend_causal_structure_results_v1.md`; independent reconstruction run [46590608893](https://github.com/islamomanpk-boop/okxtester/actions/runs/46590608893).
- Phase 2: `docs/research_checkpoints/2026-12-01_phase2_downtrend_causal_price_structure_protocol_v1.md`, `docs/research_checkpoints/2026-12-01_phase2_downtrend_causal_structure_results_v1.md`, `docs/research_checkpoints/2026-12-01_phase2_downtrend_research_only_closeout_v1.md`.
- Phase 3: `docs/research_checkpoints/2026-12-01_phase3_research_only_closeout_decision_v1.md`, `reports/sideways_phase3_research_archive_v1/PHASE3_KNOWLEDGE_SYNTHESIS_V1.md`.
- Phase 4: `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_causal_protocol_v1.md`, `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_causal_structure_results_v1.md`, `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_research_only_closeout_v1.md`.
- Phase 5: `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_causal_protocol_v1.md`, `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_causal_structure_results_v1.md`, `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_research_only_closeout_v1.md`.

## 3. What the five phases collectively establish

### 3.1 Market structure is multi-dimensional

- Phase 1 and Phase 2 show that local 4H confirmed-pivot structure is not equivalent to a matching 1D structure regime. Many 4H bullish or bearish episodes begin under a different daily context.
- Phase 3 shows that a range-boundary interaction must be decomposed into approach, touch, wick penetration, close outside, and re-entry. These are distinct observations.
- Phase 4 and Phase 5 add volatility and efficiency dimensions to structure. The choppy regime requires neutral structure plus low ER and high RV; expansion uses high ER and high RV without a structure-direction filter.
- Daily structure is context in Phases 1, 2, 4 and 5, not a hidden eligibility filter.

### 3.2 Regime labels do not guarantee the same-direction future path

The frozen labels are descriptive classifications at a causal completed-bar timestamp. They are not trade signals. Forward paths vary by asset and horizon; adverse movement can be substantial even when a favourable excursion occurs. Phase 1's median seven-day close returns were negative across all five assets despite some favourable excursions. Phase 2's bearish labels did not yield uniformly favourable downward close paths. Phase 4 paths were bidirectional. Phase 5's mixed-direction expansion cohort also had materially different seven-day close behaviour by asset.

### 3.3 Dependence is a first-order limitation

All five phases contain overlapping events or common-calendar clustering. Examples include 566 cross-asset overlap pairs in Phase 1, 641 in Phase 2, 149 in Phase 4 and 131 in Phase 5. Phase 3's candle observations and selected event cohorts are also serially dependent and overlapping. The event counts are not independent sample sizes. Pooled summaries are secondary and must not be interpreted as independent-trade probabilities or as evidence of statistical significance.

### 3.4 Negative and inconclusive findings are retained

- Phase 3's V6 matched-control branch was stopped because adequate balance and joint common support could not be achieved without discarding most of the cohort or weakening the design.
- Phase 3 resistance-rejection strategy testing did not promote any of the seven bounded variants; that limited test is not a selected strategy.
- Phase 1–5 descriptive paths do not establish a universal directional advantage, asset-invariant regime behaviour, or a profitable trading rule.
- No phase justifies adding EMA, RSI, MACD, volume, or other indicator filters to the price-action research model.

## 4. Comparability cautions

1. Phase 1/2 structure episodes, Phase 3 boundary events, Phase 4 choppy episodes and Phase 5 expansion episodes are different units. Do not combine their counts into a single total.
2. Phase 4 and Phase 5 share the prior-540 RV percentile framework but use different ER/structure conditions; their episode counts are not a head-to-head regime test.
3. Phase 1 and Phase 2 use symmetric confirmed-pivot logic, but their samples and future paths are not a paired comparison.
4. Daily-context subgroup counts are descriptive and often small. They do not establish that daily structure should be a filter.
5. Forward OHLC excursions and first-passage touches are not verified fills, captured returns, realized R, or PnL.
6. Independent reconstructions use the same frozen raw source files. They verify deterministic implementation and arithmetic, not independent exchange-source accuracy.

## 5. Trading-system status — separate from descriptive completion

The five restricted descriptive regime phases are complete. The full Phase 3 execution-validated trading-system programme is not complete and remains deferred.

- Gate 0: CONDITIONAL HOLD — NOT PASSED.
- Gate 1: COMPLETE.
- Gates 2–5: incomplete or partial.
- Gates 6–7: not run.

No verified fills, execution-grade replay, realized PnL, expectancy, profitability, drawdown, selected strategy, or live readiness has been established. Descriptive closeout of Phases 1, 2, 4 and 5 does not change Phase 3 gate status.

## 6. Recommended next project boundary

Stop adding new descriptive regime variants. Preserve the five frozen definitions and all negative findings.

The next substantial trading-system work, if separately authorized, should be a deliberate decision on whether and when to reopen the deferred Phase 3 execution-validated programme. It must begin from the existing roadmap and exact unresolved gates, not by repeating completed fee/funding checks or broad data audits. Any reopening requires a separate scoped protocol and must preserve the current five-asset universe unless explicitly changed.

No strategy is selected by this synthesis.
