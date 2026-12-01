# Phase 1 Uptrend — Restricted Descriptive Research Closeout

**Decision date:** 2026-12-01  
**Disposition:** CLOSED — FROZEN DESCRIPTIVE PRICE-STRUCTURE SCOPE ONLY  
**Branch:** `price-action-v1`

## 1. Decision

Close Phase 1 at the scope authorized by its frozen descriptive protocol. The causal 4H bullish-structure definition, daily-context reporting, episode ledger, predeclared forward-path summaries, dependence/coverage reporting, automated synthetic tests, independent summary checks, and independent detector reconstruction have been completed and archived.

This is a research-scope closeout. It is not a claim that an uptrend trading system has been built or validated.

## 2. Evidence accepted

- Frozen protocol: `docs/research_checkpoints/2026-12-01_phase1_uptrend_causal_price_structure_protocol_v1.md`.
- Main descriptive results: `docs/research_checkpoints/2026-12-01_phase1_uptrend_causal_structure_results_v1.md`.
- Latest original descriptive workflow: [46588700003](https://github.com/islamomanpk-boop/okxtester/actions/runs/46588700003), successful; 10/10 synthetic tests passed.
- Independent detector reconstruction: `docs/research_checkpoints/2026-12-01_phase1_independent_detector_reconstruction_v1.md`; [workflow 46590608893](https://github.com/islamomanpk-boop/okxtester/actions/runs/46590608893), successful.
- Independent reconstruction exactly matched 408/408 episodes across BTC, ETH, SOL, DOGE and AVAX, comparing 24 event fields: zero missing, zero extra, zero mismatches.
- All five frozen source hashes and row counts matched the Phase 1 preflight. Existing independent aggregation audit passed all ten 1M-to-15M/4H comparisons.
- Archived event ledger, forward paths, summaries, daily-context reports, calendar coverage, overlap diagnostics and run metadata remain preserved in `reports/phase1_uptrend_research_v1/`.

## 3. Findings retained

- The frozen two-left/two-right strict confirmed-pivot rule produced 408 4H bullish-structure episodes: BTC 83, ETH 91, SOL 78, DOGE 81 and AVAX 75.
- Median episode duration was 20–24 hours.
- Most 4H episodes began while daily structure was not bullish. Daily alignment did not consistently improve the forward-path description across all five assets and remains context only.
- Seven-day favourable and adverse excursions were materially asset-specific. Median seven-day close returns were negative for all five assets; +10% favourable threshold touches were less common and varied substantially.
- Cross-asset dependence is material: 566 overlapping episode pairs, peak simultaneous concurrency five, and 55 of 57 active ISO weeks had starts in multiple assets.
- MFE/MAE and first-passage touches are gross OHLC path descriptions, not captured returns, verified fills or executable outcomes.

## 4. Limitations and exclusions

The closeout does not establish:
- a strategy, entry signal, stop, target, position-management rule or preferred asset;
- executable fills, realistic order-book replay, net PnL, expectancy, win rate, drawdown or profitability;
- out-of-sample robustness or live readiness;
- that a 4H bullish structural episode is necessarily a broad or sustained market uptrend.

No pivot-width tuning, indicator filters, strategy variants, fee/funding re-audits or execution studies are authorized by this closeout. Those are outside the frozen descriptive scope.

## 5. Roadmap handoff

**Phase 1 descriptive scope is closed. Phase 2 Downtrend descriptive research is next** under a separate frozen protocol. Phase 2 must reuse the same five canonical 1M sources and causal confirmation discipline, while defining bearish structure and directional forward-path measurements before outcome inspection.

Phase 3 remains closed only at its restricted descriptive/OHLC scenario scope. Its full execution-validated trading-system programme remains deferred and incomplete. This Phase 1 closeout does not change Gate 0: CONDITIONAL HOLD / NOT PASSED.

No live trading or strategy-selection decision follows from this record.
