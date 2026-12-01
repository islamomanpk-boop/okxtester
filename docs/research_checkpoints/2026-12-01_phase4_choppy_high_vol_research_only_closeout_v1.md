# Phase 4 Choppy / High-Volatility — Restricted Descriptive Closeout V1

**Decision date:** 2026-12-01  
**Status:** CLOSED AT RESTRICTED DESCRIPTIVE REGIME-RESEARCH SCOPE ONLY  
**Branch:** `price-action-v1`

## 1. Decision

Phase 4 is accepted and closed for the frozen descriptive research scope defined in `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_causal_protocol_v1.md`.

The evidence is sufficient to proceed to Phase 5 Transition/Expansion descriptive protocol design. This is a phase-scope closeout, not a trading-system acceptance or profitability finding.

## 2. Accepted evidence

- Frozen protocol committed before outcome analysis: `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_causal_protocol_v1.md`.
- Main workflow [46594382478](https://github.com/islamomanpk-boop/okxtester/actions/runs/46594382478) SUCCESS; 9/9 synthetic tests passed; five-asset descriptive outputs archived.
- Independent raw-candle and 168h audit workflow [46594662982](https://github.com/islamomanpk-boop/okxtester/actions/runs/46594662982) SUCCESS.
- Independent detector reconstructed all 167/167 episode starts and their ER/RV/threshold/rank metrics across BTC, ETH, SOL, DOGE and AVAX; zero missing/extra episodes and zero compared mismatches.
- Independent path arithmetic reproduced all 167 seven-day paths and all 324 per-asset/pooled 168h summary fields; zero mismatches.
- Main archive: `reports/phase4_choppy_high_vol_research_v1/causal_structure_v1/`.
- Results synthesis: `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_causal_structure_results_v1.md`.

## 3. Findings relevant to the closeout

The frozen regime produced 569 qualifying 4H bars and 167 episodes: BTC 31, ETH 28, SOL 30, DOGE 38 and AVAX 40. Episode duration medians were two to three 4H bars; all episodes ended before the final complete bar. Seven-day forward paths were materially bidirectional: both upward and downward thresholds were frequently touched, with asset-specific excursion magnitudes and four incomplete seven-day horizons. Daily structure varied across bullish, bearish and neutral contexts, confirming that daily context must remain separate rather than become a primary filter.

There were 149 cross-asset overlapping episode pairs and peak concurrency of five. Dependence is material; pooled summaries remain secondary.

## 4. Scope boundary

Accepted:
- Causal 4H four-state confirmed-pivot structure.
- Fixed 24-change efficiency ratio and fixed 24-return population RV.
- Prior-540 RV percentile threshold excluding the current observation.
- Daily structure as separate descriptive context.
- Direction-neutral forward paths, chronology, overlap and insufficiency diagnostics.
- Independent raw-1M detector and 168h path/roll-up reconstruction.

Not accepted or established:
- Any strategy entry or signal-selection rule.
- Orders, fills, execution quality, stop/target management, PnL, expectancy, profitability or live readiness.
- Capturable returns inferred from OHLC excursions or threshold touches.
- Any change to Phase 3 execution gates or Gate 0 status.

No fee, funding, L2, account or historical execution provenance re-audit was performed or required for this descriptive closeout.

## 5. Project handoff

Phase 4 is closed at restricted descriptive scope. The next action is to freeze the Phase 5 Transition/Expansion descriptive protocol before examining its outcomes. Reuse the same five-asset frozen 1M sources and preflight hashes. Do not repeat completed source audits or reopen Phases 1, 2 or 3 absent a concrete material defect.

Phase 3 remains closed only at restricted descriptive/OHLC scenario scope; its full execution-validated trading-system programme remains deferred. Gate 0 remains CONDITIONAL HOLD / NOT PASSED. No phase closeout here upgrades any execution gate.
