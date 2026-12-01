# Phase 2 Downtrend — Restricted Descriptive Research Closeout

**Decision date:** 2026-12-01  
**Disposition:** CLOSED — FROZEN DESCRIPTIVE PRICE-STRUCTURE SCOPE ONLY  
**Branch:** `price-action-v1`

## 1. Decision

Close Phase 2 at the restricted descriptive scope authorized by its frozen protocol. The causal bearish 4H structure ledger, daily context, five forward horizons, 168-hour directional first-passage summaries, calendar coverage, insufficient-structure reporting, overlap diagnostics, synthetic tests, independent detector reconstruction and independent summary arithmetic checks are complete and archived.

This does not establish a short-selling strategy or an execution-validated trading system.

## 2. Evidence accepted

- Frozen protocol: `docs/research_checkpoints/2026-12-01_phase2_downtrend_causal_price_structure_protocol_v1.md`.
- Results: `docs/research_checkpoints/2026-12-01_phase2_downtrend_causal_structure_results_v1.md`.
- Final descriptive workflow [46592172892](https://github.com/islamomanpk-boop/okxtester/actions/runs/46592172892): SUCCESS; 12/12 synthetic tests passed; five-asset study, archive and artifact upload succeeded.
- Independent detector workflow [46592421821](https://github.com/islamomanpk-boop/okxtester/actions/runs/46592421821): SUCCESS. Separate standard-library implementation reproduced 443/443 bearish episodes across all five assets and all 24 event fields, with zero missing/extra episodes and zero mismatches.
- Independent 168h roll-up audit: exact match across six per-asset/pooled groups (324 fields) and 18 asset/pooled × daily-context groups (972 fields), with zero mismatches. Report: `reports/phase2_downtrend_research_v1/independent_rollup_audit_v1/rollup_report_v1.json`.
- All five frozen 1M source hashes and row counts were verified. Existing source/aggregation audits were reused rather than repeated.

## 3. Findings retained

- The frozen 4H lower-high AND lower-low definition produced 443 bearish episodes: BTC 83, ETH 88, SOL 88, DOGE 91 and AVAX 93.
- At 168 hours, 435 horizons were complete and 8 incomplete.
- Median seven-day directional close returns (positive means favourable downward) were BTC -0.26%, ETH +0.13%, SOL +1.63%, DOGE +1.34% and AVAX 0.00%.
- Median downward MFE ranged from 3.59% to 6.61%; median adverse upward MAE ranged from 3.42% to 6.83%.
- Seven-day downward -10% first-passage rates ranged from 13.6% to 30.8%; adverse upward +5% touches were also common, ranging from 34.6% to 61.5%.
- Daily bearish context did not consistently establish a universal improvement across assets; it remains descriptive context, not a filter.
- Dependence is material: 641 cross-asset overlapping episode pairs, peak concurrency five, and all 57 ISO weeks with starts had multi-asset starts.
- Insufficient-structure counts and contiguous runs, complete/incomplete horizons, monthly/quarterly/weekly coverage and secondary pooled summaries are archived.

## 4. Limitations and exclusions

All price-path measurements are gross OHLC descriptions. A threshold touch is not a fill, realized return or stop/target proposal. The independent roll-up audit recomputes summaries from archived forward-path rows; it does not independently regenerate every raw 1M forward-path observation.

No entries, stops, targets, trade management, fees/funding, order-book replay, realized PnL, expectancy, profitability, out-of-sample robustness or live readiness were tested. Pooled results are secondary because overlapping episodes are dependent. No pivot tuning or strategy selection is authorized by this closeout.

## 5. Roadmap handoff

**Phase 2 descriptive scope is CLOSED. Phase 4 Choppy/High-Volatility descriptive research is next** under a separate frozen protocol. Phase 3 remains closed only at restricted descriptive/OHLC scenario scope; its full execution-validated trading-system programme remains deferred and incomplete. Gate 0 remains CONDITIONAL HOLD / NOT PASSED.

No strategy or live-trading decision follows from this record.
