# Phase 5 Transition / Expansion — Causal Descriptive Results V1

**Date:** 2026-12-01  
**Branch:** `price-action-v1`  
**Protocol:** `docs/research_checkpoints/2026-12-01_phase5_transition_expansion_causal_protocol_v1.md`  
**Protocol commit:** `1e2139727980e467e7aa5d076317420d29bda770`

## 1. Scope and fixed definition

This is a descriptive regime study only. A completed 4H bar qualifies as directional expansion when:

1. ER over 24 close-to-close changes is at least 0.50.
2. Population standard deviation of the latest 24 4H log returns is at or above the linear 75th percentile of the previous 540 completed RV observations, excluding current.
3. Direction is the sign of the 24-bar close displacement: UPWARD_EXPANSION or DOWNWARD_EXPANSION.

The four-state 4H confirmed-pivot structure and 1D structure are context only. They do not filter the primary expansion label. Consecutive qualifying bars in the same direction form an episode; a non-expansion bar or direction change ends it.

## 2. Reproducibility and verification

- Main workflow: [46595731203](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595731203) — SUCCESS; 9/9 synthetic tests passed; five-asset outputs archived.
- Independent raw-candle audit: [46595866629](https://github.com/islamomanpk-boop/okxtester/actions/runs/46595866629) — SUCCESS.
- Production code: `research/phase5_transition_expansion_causal_structure_v1.py`.
- Tests: `tests/test_phase5_transition_expansion_causal_structure_v1.py`.
- Independent implementation: `research/phase5_transition_expansion_independent_audit_v1.py`.
- Main archive: `reports/phase5_transition_expansion_research_v1/causal_structure_v1/`.
- Independent report: `reports/phase5_transition_expansion_research_v1/causal_structure_v1/independent_raw_candle_audit_v1.json`.
- Frozen preflight metadata SHA-256: `aa72e75f4b3a770e8595ba46277d3f897e034370b972b3b408d20060a0423049`. All five source hashes and row counts matched. Each asset produced 2,370 complete 4H bars and 394 complete 1D bars.

The independent implementation used integer epoch-bucket aggregation and separately implemented pivot detection, ER, RV, prior-540 percentile, displacement direction, next-1M reference, 168h path arithmetic and summary roll-ups. It reconstructed **115/115 episodes**, **115/115 seven-day paths**, and **324 per-asset/pooled summary fields**, with zero mismatches.

This is a deterministic reconstruction check using the same frozen source files, not an independent exchange-data-source audit or execution validation.

## 3. Expansion frequency and direction

| Asset | Upward expansion bars | Downward expansion bars | Upward episodes | Downward episodes | Total episodes |
|---|---:|---:|---:|---:|---:|
| BTC | 51 | 71 | 9 | 13 | 22 |
| ETH | 53 | 51 | 14 | 17 | 31 |
| SOL | 37 | 54 | 8 | 18 | 26 |
| DOGE | 33 | 31 | 5 | 13 | 18 |
| AVAX | 29 | 43 | 5 | 13 | 18 |
| **Total** | **203** | **250** | **41** | **74** | **115** |

The 453 qualifying 4H bars form 115 episodes. Downward expansion episodes outnumber upward expansion episodes overall, but the mix is asset-specific. These are regime labels based on 24-bar price displacement, not short/long trade signals.

### Episode duration

| Asset | Median duration | P75 duration | Maximum duration | Right-censored episodes |
|---|---:|---:|---:|---:|
| BTC | 3 bars | 4 bars | 27 bars | 0 |
| ETH | 1 bar | 3 bars | 26 bars | 0 |
| SOL | 2 bars | 4 bars | 24 bars | 0 |
| DOGE | 2 bars | 3.75 bars | 22 bars | 0 |
| AVAX | 1 bar | 4 bars | 17 bars | 0 |

All 115 episodes ended before the final complete 4H bar. Duration is a count of consecutive qualifying 4H candles, not a trade duration.

## 4. Episode-start metric distributions

| Asset | Median ER | Median 24-return RV | Median prior-540 RV threshold | Median RV percentile rank |
|---|---:|---:|---:|---:|
| BTC | 0.542 | 0.00792 | 0.00898 | 62.2 |
| ETH | 0.527 | 0.01149 | 0.01260 | 62.2 |
| SOL | 0.544 | 0.01413 | 0.01387 | 81.9 |
| DOGE | 0.525 | 0.01497 | 0.01481 | 70.1 |
| AVAX | 0.542 | 0.01113 | 0.01664 | 35.6 |

The current RV condition is evaluated against the previous 540 completed RV observations only. Episode-start metric distributions are descriptive; they do not imply that high RV or high ER alone predicts future returns.

## 5. Seven-day forward paths

Paths begin at the next 1M open at or after each episode label's availability. Results below combine upward and downward expansion episodes within each asset. Excursions are gross OHLC observations; downside is shown as a negative percentage.

| Asset | Episodes | Complete 168h | Median close return | Median upside excursion | Median downside excursion | Median total high-low range |
|---|---:|---:|---:|---:|---:|---:|
| BTC | 22 | 20 | +0.82% | +2.97% | -2.88% | 8.85% |
| ETH | 31 | 30 | -2.40% | +3.63% | -5.00% | 10.72% |
| SOL | 26 | 23 | -3.87% | +4.53% | -8.88% | 13.14% |
| DOGE | 18 | 17 | -1.89% | +6.69% | -8.04% | 15.65% |
| AVAX | 18 | 14 | -2.02% | +6.17% | -6.72% | 15.45% |

There were 11 incomplete seven-day horizons: AVAX 4, BTC 2, DOGE 1, ETH 1 and SOL 3. One 72h horizon was incomplete (AVAX); all 4h, 12h and 24h horizons were complete.

### 168h first-passage occurrence

Percentages below use complete horizons only and are not win rates.

| Asset | Up +1% | Up +2% | Up +5% | Up +7% | Up +10% | Down -1% | Down -2% | Down -5% | Down -10% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BTC | 80.0% | 75.0% | 45.0% | 30.0% | 10.0% | 85.0% | 70.0% | 45.0% | 30.0% |
| ETH | 86.7% | 76.7% | 33.3% | 13.3% | 6.7% | 93.3% | 90.0% | 50.0% | 33.3% |
| SOL | 87.0% | 69.6% | 34.8% | 30.4% | 17.4% | 100.0% | 95.7% | 69.6% | 39.1% |
| DOGE | 100.0% | 100.0% | 70.6% | 47.1% | 11.8% | 94.1% | 88.2% | 82.4% | 29.4% |
| AVAX | 92.9% | 92.9% | 64.3% | 42.9% | 28.6% | 92.9% | 92.9% | 57.1% | 35.7% |

Upward and downward touches are kept separate; a single 1M candle touching both directions does not reveal intrabar ordering. Threshold touches are not fills.

The secondary pooled summary has 104 complete horizons and median close return -2.48%, median upside excursion +4.50%, median downside excursion -7.19%, and median total high-low range 12.98%. It is not an independent sample: 131 cross-asset overlapping episode pairs were observed. The pooled output carries an explicit dependence warning.

## 6. Daily context and chronology

Daily structure at expansion episode starts:

| Asset | Daily bearish | Daily neutral | Daily bullish |
|---|---:|---:|---:|
| BTC | 12/22 (54.5%) | 5/22 (22.7%) | 5/22 (22.7%) |
| ETH | 16/31 (51.6%) | 4/31 (12.9%) | 11/31 (35.5%) |
| SOL | 15/26 (57.7%) | 9/26 (34.6%) | 2/26 (7.7%) |
| DOGE | 11/18 (61.1%) | 4/18 (22.2%) | 3/18 (16.7%) |
| AVAX | 9/18 (50.0%) | 7/18 (38.9%) | 2/18 (11.1%) |

The same expansion definition occurred under bearish, neutral and bullish daily contexts. Daily context remains descriptive and must not be promoted to a hidden filter.

Episode starts covered 31 ISO weeks; 21 of those weeks had starts in multiple assets. There were 131 cross-asset overlapping episode pairs and peak concurrency of five. Calendar coverage is recorded by UTC month, quarter and ISO week, with source-edge partial periods flagged.

## 7. Data sufficiency and limitations

- The prior-540 RV history was unavailable for the first 564 4H bars per asset, one initial contiguous run each; these bars could not start episodes.
- Daily structure had 16 insufficient bars per asset, one initial run each.
- No bars were forward-filled; only complete epoch-aligned 4H/1D buckets were retained.
- Frozen source hashes and row counts matched preflight. No new source/aggregation audit was performed.
- The ER threshold, RV window and percentile were fixed before outcomes; no threshold variants were tuned.
- Episodes overlap across assets and time. Pooled summaries are secondary and not independent observations.
- Paths are gross OHLC measurements; excursions and threshold touches are not necessarily capturable or executable.
- No entries, orders, fills, stop/target tests, fees/funding changes, PnL, expectancy, drawdown, profitability or live-readiness conclusions are authorized.

## 8. Disposition

The frozen Phase 5 descriptive study is complete and independently reconstructed. It completes the five-phase restricted descriptive regime-research sequence. Close Phase 5 at restricted descriptive scope and record that the five descriptive phases are complete. Any subsequent work must be separately scoped and must not be treated as automatic authorization to reopen the deferred Phase 3 execution-validated programme.

Phase 3 Gate 0 remains CONDITIONAL HOLD / NOT PASSED.
