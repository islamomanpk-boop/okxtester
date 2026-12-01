# Phase 4 Choppy / High-Volatility — Causal Descriptive Results V1

**Date:** 2026-12-01  
**Branch:** `price-action-v1`  
**Protocol:** `docs/research_checkpoints/2026-12-01_phase4_choppy_high_vol_causal_protocol_v1.md`  
**Protocol commit:** `93a0d41aba6eb7d95ca42ee67f47ed09253ac7f9`

## 1. Scope and fixed definition

This is a descriptive market-regime study only. The frozen Phase 4 label requires all three conditions at a completed 4H close:

1. Confirmed-pivot structure is `NEUTRAL_STRUCTURE` (strict two-left/two-right pivots; four-state bullish/bearish/neutral/insufficient classification).
2. Efficiency ratio over 24 close-to-close changes is `ER <= 0.25`.
3. Population standard deviation of the latest 24 4H log returns is at or above the linear 75th percentile of the previous 540 completed RV observations, excluding the current observation.

Daily confirmed-pivot structure is attached only as context. It is not a filter. Forward paths start at the next 1M open at or after label availability and are direction-neutral.

## 2. Reproducibility and verification

- Main descriptive workflow: [46594382478](https://github.com/islamomanpk-boop/okxtester/actions/runs/46594382478) — SUCCESS; 9/9 synthetic tests passed; all five assets processed and results archived.
- Independent raw-candle audit workflow: [46594662982](https://github.com/islamomanpk-boop/okxtester/actions/runs/46594662982) — SUCCESS.
- Production code: `research/phase4_choppy_high_vol_causal_structure_v1.py`.
- Synthetic tests: `tests/test_phase4_choppy_high_vol_causal_structure_v1.py`.
- Independent implementation: `research/phase4_choppy_high_vol_independent_audit_v1.py`.
- Main output archive: `reports/phase4_choppy_high_vol_research_v1/causal_structure_v1/`.
- Independent report: `reports/phase4_choppy_high_vol_research_v1/causal_structure_v1/independent_raw_candle_audit_v1.json`.
- The frozen Phase 1 preflight metadata SHA-256 is `aa72e75f4b3a770e8595ba46277d3f897e034370b972b3b408d20060a0423049`. All five 1M source hashes and row counts matched the frozen preflight; each asset produced 2,370 complete 4H bars and 394 complete 1D bars.

The independent audit used separate integer-bucket aggregation and separately implemented pivot, ER, RV, prior-540 percentile, next-1M reference, 168h path, and roll-up calculations. It reconstructed all **167/167 episode starts** and episode metrics, all **167/167 168h paths**, and **324 summary fields**, with zero mismatches.

This is a deterministic reconstruction check using the same frozen source files. It is not an independent exchange-data-source audit or an execution validation.

## 3. Regime frequency and duration

| Asset | CHOPPY_HIGH_VOL 4H bars | Episodes | Median duration | P75 duration | Maximum duration |
|---|---:|---:|---:|---:|---:|
| BTC | 97 | 31 | 2 bars | 5 bars | 10 bars |
| ETH | 106 | 28 | 3 bars | 5 bars | 13 bars |
| SOL | 95 | 30 | 2 bars | 4.75 bars | 8 bars |
| DOGE | 138 | 38 | 3 bars | 5 bars | 13 bars |
| AVAX | 133 | 40 | 3 bars | 5 bars | 10 bars |
| **Total** | **569** | **167** | — | — | — |

All 167 episodes ended before the final complete 4H bar; none was right-censored. Episode duration is a count of consecutive qualifying 4H bars, not a trade duration.

At each episode start, median ER ranged from 0.131 (AVAX) to 0.171 (BTC). Median 24-return RV ranged from 0.01076 (BTC) to 0.01983 (AVAX). Median RV percentile rank within the prior 540-observation history ranged from 80.8 (ETH) to 89.3 (SOL). The episode-level metric summary is archived as `phase4_choppy_high_vol_episode_metric_summary_v1.csv`.

## 4. Seven-day direction-neutral forward paths

All returns and excursions below are gross OHLC descriptions from the next-1M-open reference. Downside excursion is shown as a negative percentage. First-passage percentages use complete 168h horizons only.

| Asset | Episodes | Complete 168h | Median close return | Median upside excursion | Median downside excursion | Median total high-low range |
|---|---:|---:|---:|---:|---:|---:|
| BTC | 31 | 31 | -0.74% | +3.84% | -4.40% | 8.42% |
| ETH | 28 | 28 | -0.48% | +4.71% | -4.63% | 10.95% |
| SOL | 30 | 28 | -1.69% | +4.08% | -6.29% | 14.51% |
| DOGE | 38 | 36 | -4.05% | +4.10% | -7.98% | 12.32% |
| AVAX | 40 | 40 | -0.40% | +6.07% | -7.57% | 14.01% |

Four of 167 seven-day horizons were incomplete: two SOL and two DOGE. The 4h, 12h and 24h horizons were complete for all episode references; the 72h horizon had the same four incomplete cases.

### 168h first-passage occurrence

Percentages below are occurrence rates among complete horizons, not trade win rates.

| Asset | Up +1% | Up +2% | Up +5% | Up +7% | Up +10% | Down -1% | Down -2% | Down -5% | Down -10% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BTC | 87.1% | 71.0% | 25.8% | 19.4% | 6.5% | 93.5% | 83.9% | 35.5% | 6.5% |
| ETH | 92.9% | 67.9% | 46.4% | 42.9% | 21.4% | 96.4% | 85.7% | 42.9% | 10.7% |
| SOL | 92.9% | 82.1% | 39.3% | 35.7% | 32.1% | 100.0% | 89.3% | 57.1% | 28.6% |
| DOGE | 88.9% | 83.3% | 36.1% | 30.6% | 19.4% | 97.2% | 94.4% | 83.3% | 30.6% |
| AVAX | 90.0% | 85.0% | 57.5% | 35.0% | 17.5% | 100.0% | 95.0% | 72.5% | 30.0% |

Upward and downward thresholds are reported separately. A 1M candle can touch both sides; this study does not infer intrabar ordering. Threshold touches are not fills.

The pooled secondary seven-day summary has 163 complete horizons and median close return -1.09%, median upside excursion +4.16%, median downside excursion -6.34%, and median total high-low range 11.95%. It is secondary only: pooled episodes overlap across assets and time and are not independent observations. The pooled file includes an explicit dependence warning.

## 5. Daily context and chronology

Daily context at episode starts:

| Asset | Daily bearish | Daily neutral | Daily bullish |
|---|---:|---:|---:|
| BTC | 19/31 (61.3%) | 8/31 (25.8%) | 4/31 (12.9%) |
| ETH | 13/28 (46.4%) | 6/28 (21.4%) | 9/28 (32.1%) |
| SOL | 19/30 (63.3%) | 7/30 (23.3%) | 4/30 (13.3%) |
| DOGE | 21/38 (55.3%) | 12/38 (31.6%) | 5/38 (13.2%) |
| AVAX | 12/40 (30.0%) | 18/40 (45.0%) | 10/40 (25.0%) |

The same Phase 4 regime occurred under all three daily structure contexts. Daily structure is therefore retained as descriptive context, not promoted to a hidden eligibility filter.

Episode starts covered 32 ISO weeks; 17 of those weeks had starts in multiple assets. There were 149 cross-asset overlapping episode pairs, with peak concurrent episodes across the five assets of five. Calendar coverage is recorded by UTC month, quarter and ISO week, with source-edge partial periods explicitly flagged.

## 6. Data sufficiency and limitations

- The 4H detector recorded 87 insufficient-structure bars across the five assets, all in one initial contiguous run per asset.
- The prior-540 RV history was unavailable for the first 564 4H bars per asset, one initial run each; these bars could not start episodes.
- Daily structure had 16 insufficient bars per asset, one initial run each.
- No bars were forward-filled; only complete epoch-aligned 4H/1D buckets were retained.
- Source hashes and row counts were checked against the frozen preflight. No new source or aggregation audit was performed.
- This is a single frozen descriptive regime definition. No ER, RV window, percentile or threshold variants were tuned after observing outcomes.
- Episodes overlap across assets and calendar time. Pooled values are not independent samples.
- Forward paths are gross OHLC measurements. Excursions and threshold touches are not necessarily capturable, executable or correctly ordered intrabar.
- No entries, orders, stop/target tests, fee/funding changes, PnL, expectancy, drawdown, profitability or live-readiness conclusions are authorized by this study.

## 7. Disposition

The frozen Phase 4 descriptive study is complete and independently reconstructed. The four-state structure + fixed ER/RV definition is adequate for this bounded descriptive question. Close Phase 4 at restricted descriptive regime-research scope and proceed to freeze the Phase 5 Transition/Expansion descriptive protocol.

This disposition does not select a strategy and does not change the Phase 3 Gate 0 CONDITIONAL HOLD / NOT PASSED status.
