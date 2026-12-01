# Phase 2 Downtrend — First Descriptive Results V1

**Run date:** 2026-12-01  
**Status:** FIRST FROZEN FIVE-ASSET DESCRIPTIVE PASS COMPLETE; INDEPENDENT DETECTOR REVIEW REMAINS OPEN  
**Workflow:** [GitHub Actions run 46591595857](https://github.com/islamomanpk-boop/okxtester/actions/runs/46591595857)  
**Branch:** `price-action-v1`

## 1. Protocol and run validation

Frozen pre-analysis protocol: `docs/research_checkpoints/2026-12-01_phase2_downtrend_causal_price_structure_protocol_v1.md`.

The workflow passed compilation and **11/11 synthetic tests**, then completed the five-asset study and archived its outputs. It reused the five frozen Phase 1 canonical 1M inputs and preflight metadata. All five SHA-256 values and row counts were verified by the study before processing. No source or aggregation audit was repeated.

The first attempts exposed two fixture/assertion issues and one episode-boundary variable typo. These were corrected before the successful run. The successful run used the corrected code and test fixture. Earlier failed attempts are not evidence of a market-data or detector mismatch.

## 2. Frozen bearish structure definition

The primary 4H label uses strict confirmed five-candle pivots, with two completed bars on each side. A pivot is available only after the second right-hand candle closes. BEARISH_STRUCTURE requires both the latest confirmed swing high to be lower than the preceding confirmed swing high AND the latest confirmed swing low to be lower than the preceding confirmed swing low.

Daily structure uses the same rule independently and is reported only as context. No indicator filters, entry rules, stops, targets, execution assumptions, fees/funding or PnL are included.

Directional sign convention: positive close return and MFE mean favourable downward movement; positive MAE means adverse upward movement.

## 3. Episode population

| Asset | Complete 4H bars | Insufficient-structure 4H bars / episodes | Bearish episodes |
|---|---:|---:|---:|
| BTC | 2,370 | 14 / 1 | 83 |
| ETH | 2,370 | 21 / 1 | 88 |
| SOL | 2,370 | 15 / 1 | 88 |
| DOGE | 2,370 | 21 / 1 | 91 |
| AVAX | 2,370 | 16 / 1 | 93 |
| **Total** | **11,850** | **87 / 5** | **443** |

There are 2,215 forward-path rows (five horizons per episode with a valid 1M reference). At 168 hours, 443 episodes have **435 complete horizons and 8 incomplete horizons**.

## 4. Seven-day forward-path description

All figures below use complete 168-hour horizons only. Thresholds are first-passage touches from the reference price, not trade fills.

| Asset | Complete / episodes | Median 7D directional close | Median MFE down | Median MAE up | Down -5% hit | Down -7% hit | Down -10% hit | Up +5% hit | Up +10% hit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BTC | 81 / 83 | -0.26% | 3.59% | 3.42% | 37.0% | 23.5% | 13.6% | 34.6% | 7.4% |
| ETH | 86 / 88 | +0.13% | 4.75% | 4.90% | 46.5% | 31.4% | 22.1% | 46.5% | 19.8% |
| SOL | 88 / 88 | +1.63% | 6.13% | 4.34% | 59.1% | 43.2% | 26.1% | 45.5% | 14.8% |
| DOGE | 89 / 91 | +1.34% | 6.61% | 4.31% | 58.4% | 43.8% | 29.2% | 44.9% | 23.6% |
| AVAX | 91 / 93 | 0.00% | 6.13% | 6.83% | 56.0% | 41.8% | 30.8% | 61.5% | 25.3% |

**Interpretation:** the frozen bearish label does not imply a persistent downward path over the following week. BTC's median directional close is slightly adverse; ETH is nearly flat; SOL and DOGE show positive median downward-direction returns; AVAX is flat. Downward favourable excursions can be substantial, but upward adverse excursions are also material—especially AVAX. The 10% downward first-passage rate ranges from 13.6% to 30.8%, not a typical outcome. These are gross OHLC paths, not captured returns.


## 6.1 Secondary pooled summary

The archived summary also includes an explicitly secondary `ALL_ASSETS_POOLED` row. Across 435 complete seven-day horizons, the pooled median directional close is +0.66%, median downward MFE is 5.33%, median adverse upward MAE is 4.69%, favourable downward -5% first passage is 51.7%, and adverse upward +5% first passage is 46.9%. This pooled view is not an independent-observation estimate: cross-asset episodes overlap materially, so the five per-asset results remain primary.

## 5. Daily context — descriptive only

Bearish 1D context episode counts were BTC 31, ETH 22, SOL 35, DOGE 41 and AVAX 24. Most 4H bearish episodes still began while daily structure was NOT_BEARISH_STRUCTURE: BTC 49, ETH 64, SOL 48, DOGE 46 and AVAX 64. Insufficient daily context ranged from 2 to 5 episodes per asset.

For the 168-hour path, daily-bearish-context downward -5% first-passage rates ranged from 48.3% (BTC) to 76.9% (DOGE); adverse +5% upward touches ranged from 24.1% to 50.0%. The non-bearish daily-context groups also showed meaningful downward moves and adverse reversals. Small subgroup counts, incomplete horizons and overlapping events prevent a universal daily filter conclusion. Keep daily structure as context, not a hidden filter.

Detailed asset/context/horizon denominators and hit rates are archived in `phase2_downtrend_daily_context_forward_summary_v1.csv`.

## 6. Dependence and coverage

- 443 episode intervals compared.
- 641 overlapping episode pairs across different assets.
- Peak simultaneous bearish episodes: five.
- 57 UTC ISO weeks had bearish episode starts; all 57 had starts in multiple assets.

The episodes are dependent observations, not independent trades. Per-asset results remain primary; pooled rates must not be interpreted as statistical significance.

## 7. Archived artifacts and provenance

All results are archived under `reports/phase2_downtrend_research_v1/causal_structure_v1/`:
- `phase2_downtrend_episode_ledger_v1.csv`
- `phase2_downtrend_forward_paths_v1.csv`
- `phase2_downtrend_forward_summary_v1.csv`
- `phase2_downtrend_daily_context_forward_summary_v1.csv`
- `phase2_downtrend_calendar_coverage_v1.csv`
- `phase2_downtrend_daily_context_summary_v1.csv`
- `phase2_downtrend_overlap_diagnostics_v1.json`
- `run_metadata_v1.json`

Run metadata records protocol/code commits, preflight metadata hash, all five source hashes, workflow URL and output counts.

## 8. Decision and next step

Accept this as the first frozen-definition Phase 2 descriptive pass only. Do not tune pivots, infer executable performance, or select a strategy.

**Next required check:** independently reconstruct the 443 bearish episode labels from the frozen raw 1M inputs with a separate implementation and compare the complete event ledger. Independently reproduce the 168-hour summary/first-passage roll-ups. Phase 2 remains OPEN until these checks and the formal descriptive closeout are complete.

No strategy entries, stop/target rules, fees/funding re-audits, execution replay, PnL, profitability or live-readiness claims are supported.

## 9. Independent verification and completion of frozen reporting

- Final descriptive workflow: [46592172892](https://github.com/islamomanpk-boop/okxtester/actions/runs/46592172892) SUCCESS; **12/12 synthetic tests passed**; five-asset run and archival succeeded.
- Independent detector workflow: [46592421821](https://github.com/islamomanpk-boop/okxtester/actions/runs/46592421821) SUCCESS. A separate Python-standard-library implementation rebuilt epoch-aligned 4H/1D bars and bearish pivots from all five frozen 1M inputs without importing the production detector. It reproduced **443/443 episodes** and all **24 event-ledger fields**: zero missing episodes, zero extra episodes, zero field mismatches. Report: `reports/phase2_downtrend_research_v1/independent_detector_audit_v1/reconstruction_report_v1.json`.
- Independent 168h roll-up audit used a separate standard-library CSV implementation, including the pooled secondary rows. It exactly reproduced all six asset/pool groups (324 fields) and all 18 asset/pool × daily-context groups (972 fields), including complete/incomplete denominators, medians, p75 values, partial medians, first-passage counts and hit rates. Zero mismatches. Report: `reports/phase2_downtrend_research_v1/independent_rollup_audit_v1/rollup_report_v1.json`.
- Final outputs include 30 primary/secondary forward-summary rows and 90 daily-context rows. Insufficient-structure runs are recorded per asset (one initial contiguous 4H insufficient run and one daily insufficient run per asset) alongside the 4H/daily insufficient-bar counts.

The independent checks establish reproducibility of the frozen labels and summary arithmetic. They do not independently regenerate every raw 1M forward-path observation, and they do not establish tradability or strategy performance.

## 10. Final Phase 2 descriptive disposition

The frozen Phase 2 descriptive deliverables are complete and reproducible. This supports a restricted descriptive closeout only; no strategy, execution or profitability conclusion follows. See the formal closeout decision record `docs/research_checkpoints/2026-12-01_phase2_downtrend_research_only_closeout_v1.md`.
