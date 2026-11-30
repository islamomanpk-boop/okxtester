# Phase 3 Entry Opportunity Audit Results V1

**Date:** 2026-11-30  
**Status:** Successful descriptive audit; not a fill model, trade simulation, Gate 2/3 closeout, or strategy backtest.

## 1. Reproducibility and population

- GitHub Actions run: [46484346044](https://github.com/islamomanpk-boop/okxtester/actions/runs/46484346044) — SUCCESS.
- Output artifact: [phase3-entry-opportunity-audit-46484346044](https://github.com/islamomanpk-boop/okxtester/actions/runs/46484346044/artifacts/15409711116), artifact ID `15409711116`, ZIP SHA-256 `ae622a591126f63cbb20b324eddc4e43643804ad8b9a2f5dc3463a77f6df8667`.
- Canonical candidate artifact ID `15265023491`; ZIP SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`.
- Canonical ledger: 4,947 rows; CSV SHA-256 `325c714e5923612a711d18a855d1540e1f59b27d26d65636ebabd7578c81bb43`.
- Dispositions preserved: 2,856 eligible, 1,884 rejected, 207 expired. No rejected/expired rows were promoted.
- Eligible cohort: 2,856 unique candidate IDs and 2,856 unique source event IDs; 855 overlap clusters; 1,726 repeated-signal groups.
- Eligible by family: BREAKOUT_CONTINUATION 1,038; FAILED_BREAKOUT_REVERSAL 735; RESISTANCE_REJECTION 563; SUPPORT_REJECTION 520.
- Eligible by asset: BTC 595; ETH 534; SOL 631; DOGE 494; AVAX 602.
- Five 1m sources were hashed and their Git blob IDs recorded in the JSON artifact. Each contains 569,125–569,127 rows. Every tested candidate's 15m signal candle and following entry-observation window passed the required minute-continuity checks; no method returned a data-gap/end censor in this cohort.

Implementation:
- Script: `research/phase3_entry_rule_opportunity_audit_v1.py` (Git blob `ce5f13856f494696428bb714b06ecb09d7793914`).
- Synthetic tests: `tests/test_phase3_entry_rule_opportunity_audit_v1.py` — 7/7 passed.
- Workflow: `.github/workflows/phase3-entry-opportunity-audit.yml`.
- The artifact contains `phase3_entry_opportunity_summary_v1.json` and the 14,280-row `phase3_entry_opportunity_by_candidate_method.csv`.

## 2. Overall results

| Method | Reference / touch opportunities | Rate | Median delay |
|---|---:|---:|---:|
| E0 immediate 1m reference open | 2,856 / 2,856 | 100.0% | 0 min |
| E1 signal-candle midpoint touch | 1,883 / 2,856 | 65.9% | 1 min* |
| E2 frozen range-boundary touch | 1,619 / 2,856 | 56.7% | 6 min* |
| E3 completed 3m directional-close confirmation | 2,428 / 2,856 | 85.0% | 3 min |
| E3 completed 5m directional-close confirmation | 2,342 / 2,856 | 82.0% | 5 min |

* E1/E2 delay is the opening timestamp of the first touch candle, a minute-bucket lower bound. It is not the exact intraminute touch time or a confirmed fill. E1/E2 are touch-opportunity rates, not fill rates. E3 is a completed-bar condition followed by the next 1m open reference.

### Limit-touch ambiguity

- E1 midpoint: 1,883 touch opportunities comprise 1,070 with no OHLC ambiguity flag, 484 open-through/gap-crossed, and 329 where touch and family invalidation occurred in the same 1m candle.
- E2 boundary: 1,619 touch opportunities comprise 701 with no OHLC ambiguity flag, 19 open-through/gap-crossed, and 899 where touch and family invalidation occurred in the same 1m candle.
- Even the no-ambiguity subset is not a verified fill: OHLC does not provide queue position, available size, order-book path, or exchange acknowledgement.

## 3. Results by Phase 3 family

Percentages use each family's unchanged eligible denominator.

| Family | E1 midpoint touch | E2 boundary touch | E3 3m confirm | E3 5m confirm |
|---|---:|---:|---:|---:|
| Breakout continuation (1,038) | 57.2% | 73.4% | 84.0% | 79.4% |
| Failed-breakout reversal (735) | 54.1% | 73.1% | 85.2% | 83.3% |
| Resistance rejection (563) | 81.9% | 28.2% | 87.2% | 85.6% |
| Support rejection (520) | 82.7% | 31.0% | 84.4% | 81.5% |

The boundary retest opportunity behaves differently by family: it is observed more often for breakout/failed-breakout candidates than for support/resistance rejection candidates under the frozen levels and 60-minute window. This is a descriptive result, not evidence that one entry is better.

## 4. Dependence-aware view

Across the 855 overlap clusters, the proportion of clusters containing at least one reference/touch/confirmation opportunity was:
- E1 midpoint touch: 709/855 (82.9%)
- E2 boundary touch: 591/855 (69.1%)
- E3 3m confirmation: 823/855 (96.3%)
- E3 5m confirmation: 815/855 (95.3%)

Equal-weighted means of each cluster's within-cluster opportunity rate were 63.5%, 48.4%, 85.6%, and 82.7%, respectively. These are descriptive dependence summaries, not independent-sample confidence intervals or statistical significance tests.

## 5. Interpretation and next work

1. The immediate 1m reference is retained as the baseline; a separate 1m/3m/5m/15m immediate-open comparison remains unnecessary because the prior alignment preflight showed identical first-eligible timing by construction.
2. Midpoint and boundary touches provide materially different opportunity profiles across the four families. Do not pool them into a single Phase 3 conclusion.
3. Completed 3m/5m confirmation is more frequent than limit-touch opportunity in this cohort, but that does not establish better entry price, lower risk, or better outcomes.
4. The high same-candle ambiguity count on boundary retests is a warning not to convert OHLC touches into fills.
5. Next, inspect entry price relative to signal close/boundary and compare pre-entry favourable/adverse path distributions by family, asset and overlap cluster. Keep this descriptive. Only after that should a separate stop/target hypothesis protocol be considered.

## 6. Scope and limitations

No actual orders or fills, no queue/depth/partial-fill model, no spread or market-impact model, no stop/target simulation, no sizing, no trade PnL, no win rate, no expectancy, no profitability claim. Fees/funding were not re-audited. Historical instrument metadata is not changed by these results.

**Formal status unchanged:** Gate 0 remains CONDITIONAL HOLD. This result is not a formal Gate 0 pass or Gate 2/3 closeout and does not authorize strategy backtesting or live trading.
