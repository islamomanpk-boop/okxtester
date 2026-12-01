# Phase 1 Uptrend / Bullish — Causal Structure V1 Results

**Run date:** 2026-12-01  
**Disposition:** FIRST DESCRIPTIVE PASS RECORDED — independent review and interpretation still required; Phase 1 is not closed  
**Protocol:** `docs/research_checkpoints/2026-12-01_phase1_uptrend_causal_price_structure_protocol_v1.md`  
**Code:** `research/phase1_uptrend_causal_structure_v1.py`  
**Tests:** `tests/test_phase1_uptrend_causal_structure_v1.py`  
**Workflow:** [GitHub Actions run 46588700003](https://github.com/islamomanpk-boop/okxtester/actions/runs/46588313620)  
**Code commit:** `771550ccac32d79200c9beeab4107e22213e97cc`

## 1. What was run

The frozen V1 protocol labels a 4H bullish structure only when the two latest *confirmed* swing highs are rising and the two latest *confirmed* swing lows are rising. Each pivot requires two completed candles to its left and two completed candles to its right; it becomes available only after the second right-hand candle closes. The same pivot rule is applied independently to 1D bars for context only.

The five canonical 1M files were rechecked against the archived preflight SHA-256 values. Each asset produced 2,370 complete 4H bars and 394 complete 1D bars. Only complete 4H/1D intervals were retained. Forward paths start from the first 1M open at or after the causal 4H label-availability timestamp.

Ten synthetic tests passed, covering pivot confirmation timing, strict ties, no-look-ahead prefix consistency, complete-bar aggregation, first-passage window boundaries, complete-horizon denominators, calendar coverage, daily context reporting and cross-asset overlap accounting.

## 2. Episode coverage

| Asset | 4H bullish bars / 2,370 | Share of 4H bars | Bullish episodes | Median episode duration |
|---|---:|---:|---:|---:|
| BTC | 634 | 26.8% | 83 | 20 hours |
| ETH | 687 | 29.0% | 91 | 20 hours |
| SOL | 621 | 26.2% | 78 | 20 hours |
| DOGE | 581 | 24.5% | 81 | 24 hours |
| AVAX | 633 | 26.7% | 75 | 24 hours |

Total: **408 episodes** across the five assets. Episodes ranged from one 4H bar to 43 bars. The short median durations show that this specific structural label can switch frequently; it should not yet be treated as a persistent macro trend classification.

## 3. Daily context at the start of each 4H episode

| Asset | Daily bullish | Daily not bullish | Insufficient daily structure |
|---|---:|---:|---:|
| BTC | 30.1% | 65.1% | 4.8% |
| ETH | 33.0% | 63.7% | 3.3% |
| SOL | 26.9% | 70.5% | 2.6% |
| DOGE | 21.0% | 75.3% | 3.7% |
| AVAX | 22.7% | 73.3% | 4.0% |

Most 4H bullish episodes began while the independent daily structure label was not bullish. This is an important distinction: the current 4H definition identifies local bullish structure, not necessarily a daily or macro uptrend. Daily context was recorded, not used as a filter.

## 4. Seven-day forward price-path description

All figures below are gross OHLC path measurements from the causal 1M reference open, not fills or realized trade returns. The first-passage rates use only episodes with a complete 168-hour horizon.

| Asset | Complete 7D paths | Median 7D close return | Median MFE | Median MAE | Hit +5% | Hit +7% | Hit +10% | Hit -5% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BTC | 83 | -0.71% | +3.31% | -3.74% | 26.5% | 16.9% | 1.2% | 34.9% |
| ETH | 90 | -0.72% | +4.53% | -4.81% | 48.9% | 37.8% | 18.9% | 47.8% |
| SOL | 77 | -0.51% | +5.70% | -4.31% | 54.5% | 41.6% | 23.4% | 46.8% |
| DOGE | 80 | -3.22% | +4.65% | -7.03% | 43.8% | 33.8% | 17.5% | 65.0% |
| AVAX | 75 | -2.96% | +5.15% | -6.98% | 50.7% | 29.3% | 16.0% | 69.3% |

**How to read this:** the 5% favourable threshold was reached within seven days in 26.5%–54.5% of complete episodes, depending on the asset. A 10% favourable move was much less frequent, ranging from 1.2% in BTC to 23.4% in SOL. Adverse 5% movement was also common, especially in DOGE and AVAX. Median seven-day close returns were negative for all five assets even though some episodes experienced substantial favourable excursions.

MFE is the best favourable price excursion observed during the window; it is not the return a trader could necessarily capture. MAE is the worst adverse excursion. The independent first-passage measures do not infer which threshold happened first within a 1M candle, and a threshold touch is not an order fill.

## 5. Dependence and chronological concentration

The 408 episode intervals produced **566 overlapping episode pairs across different assets**. Peak simultaneous bullish episodes across the five assets was five. Of 57 UTC ISO weeks with at least one episode start, 55 had starts in two or more assets.

Therefore, the 408 episode rows are not 408 independent observations. Cross-asset market moves and overlapping intervals create substantial dependence. Per-asset results remain primary; pooled percentages must not be interpreted as independent-trade probabilities or statistical significance.

Monthly, quarterly and ISO-week episode coverage is archived in `phase1_uptrend_calendar_coverage_v1.csv`. Per-asset daily-context counts are in `phase1_uptrend_daily_context_summary_v1.csv`. Overlap diagnostics are in `phase1_uptrend_overlap_diagnostics_v1.json`.

## 6. Interpretation and limits

1. The frozen 4H rule produces a measurable set of bullish-structure episodes across all five assets, but median episode duration is only 20–24 hours.
2. Most episodes start without bullish daily structure. The 4H label should be described as local structural upswing context, not automatically as a broad market uptrend.
3. Five- and seven-percent favourable excursions occur in a meaningful minority of episodes, but adverse excursions are also material. Ten-percent moves are less frequent and vary sharply by asset.
4. Median seven-day close returns are negative for all five assets. A favourable MFE does not imply that the move was captured or that the path was tradeable.
5. Overlap and common-calendar clustering are substantial. Do not pool the events as independent samples.
6. No fees, funding, execution, orders, stop/target rules, PnL, win rate, expectancy, drawdown or profitability were tested. No strategy is selected and no live-readiness claim is supported.

## 7. Archived artifacts and provenance

All outputs are permanently archived in `reports/phase1_uptrend_research_v1/causal_structure_v1/`:

- `phase1_uptrend_episode_ledger_v1.csv`
- `phase1_uptrend_forward_paths_v1.csv`
- `phase1_uptrend_forward_summary_v1.csv`
- `phase1_uptrend_calendar_coverage_v1.csv`
- `phase1_uptrend_daily_context_summary_v1.csv`
- `phase1_uptrend_daily_context_forward_summary_v1.csv`
- `phase1_uptrend_overlap_diagnostics_v1.json`
- `run_metadata_v1.json`

The run metadata records all five source SHA-256 hashes, source row counts and time coverage, protocol commit, code commit, preflight-metadata hash and workflow run URL.

## 8. Decision and next step

**Decision: retain this as the first frozen-definition descriptive pass; do not tune the pivot width or convert these labels into trades.** The next step is an independent review of the event construction and summary formulas, followed by a decision on whether this 4H structure definition is adequate as Phase 1's descriptive regime label. If accepted, continue with the next predeclared descriptive anatomy question. If not, record the limitation and amend the protocol before any new outcome analysis.

Phase 1 is not closed by this run. The full Phase 3 execution-validated trading-system programme remains deferred and incomplete under its separate closeout record.


## 9. Post-run independent roll-up review

A separate read-only aggregation of the archived 2,040-row forward-path CSV reproduced the 168-hour per-asset complete-horizon counts, median MFE, median MAE, median close return, and +5%/+7%/+10%/-5% first-passage rates in the summary CSV. A separate recomputation from the 408-row episode ledger also reproduced the overlap diagnostics: 566 cross-asset overlapping episode pairs, peak concurrency of five, 57 UTC ISO weeks with episode starts, and 55 multi-asset weeks.

This is an independent roll-up check of the archived event/path outputs, not an independent re-generation of the original event labels or raw 1M market paths. It confirms summary arithmetic and denominator handling; it does not replace a second implementation review of the detector.


## 10. Forward paths stratified by daily context

The frozen protocol records daily structure separately rather than using it as a hidden filter. The latest rerun therefore also reports 168-hour forward paths separately for episodes that began with **BULLISH_STRUCTURE** on 1D and those that began with **NOT_BULLISH_STRUCTURE** on 1D. Episodes with insufficient daily structure are retained in the output but are too few (2–4 per asset) for meaningful interpretation.

| Asset | Daily bullish episodes / complete paths | +5% | +7% | +10% | -5% | Median 7D close |
|---|---:|---:|---:|---:|---:|---:|
| BTC | 25 / 25 | 20.0% | 20.0% | 4.0% | 32.0% | +0.05% |
| ETH | 30 / 29 | 41.4% | 34.5% | 17.2% | 44.8% | -1.45% |
| SOL | 21 / 21 | 52.4% | 47.6% | 28.6% | 47.6% | -0.76% |
| DOGE | 17 / 17 | 76.5% | 64.7% | 35.3% | 35.3% | +1.77% |
| AVAX | 17 / 17 | 41.2% | 17.6% | 5.9% | 82.4% | -2.64% |

| Asset | Daily not-bullish episodes / complete paths | +5% | +7% | +10% | -5% | Median 7D close |
|---|---:|---:|---:|---:|---:|---:|
| BTC | 54 / 54 | 29.6% | 16.7% | 0.0% | 33.3% | -0.75% |
| ETH | 58 / 58 | 51.7% | 37.9% | 20.7% | 46.6% | -0.07% |
| SOL | 55 / 54 | 55.6% | 40.7% | 22.2% | 44.4% | -0.20% |
| DOGE | 61 / 60 | 35.0% | 26.7% | 13.3% | 71.7% | -4.59% |
| AVAX | 55 / 55 | 54.5% | 32.7% | 20.0% | 63.6% | -2.55% |

**Interpretation:** daily alignment does not produce a consistent improvement across all five assets. DOGE shows a notably stronger favourable path distribution when 1D structure is bullish, while BTC/ETH/AVAX do not show the same pattern; SOL is comparatively similar between contexts. These are small, overlapping descriptive subgroups, not proof that a daily filter works. Keep daily context as a reporting dimension, not a universal entry filter or strategy rule.

The additional output is `phase1_uptrend_daily_context_forward_summary_v1.csv` (75 asset × context × horizon rows). Latest automated run: [46588700003](https://github.com/islamomanpk-boop/okxtester/actions/runs/46588700003), 10/10 synthetic tests passed.


## 11. Independent check of daily-context forward summaries

A separate read-only aggregation of the archived 168-hour forward-path rows was grouped by asset and daily context. It reproduced all 15 context-group complete-horizon denominators and the +5% and +10% first-passage rates in the context-stratified summary. This verifies the subgroup summary arithmetic against the event-level path file. It is not a second implementation of the pivot detector or a second generation of the raw price paths.
