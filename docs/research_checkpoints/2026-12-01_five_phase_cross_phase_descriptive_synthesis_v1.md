# Five-Phase Price Action V1 — Cross-Phase Descriptive Synthesis

**Date:** 2026-12-01  
**Branch:** `price-action-v1`  
**Scope:** synthesis of frozen outputs only; no new candidate generation, thresholds, or backtests

## 1. Purpose and comparability warning

The five-phase restricted descriptive regime-research sequence is complete. This note brings together the frozen Phase 1, Phase 2, Phase 3 restricted-scope, Phase 4 and Phase 5 evidence.

The phases do **not** share one common event population or one common event definition:
- Phase 1 and Phase 2 are confirmed-pivot directional structure episodes.
- Phase 3 is a separate frozen candidate/entry/stop-target OHLC scenario cohort (2,856 eligible candidates), not a regime-label study.
- Phase 4 is neutral structure + low ER + high RV.
- Phase 5 is high ER + high RV, direction-labelled by 24-bar displacement.

Therefore episode counts, path percentages and medians must not be ranked as if they were tested on the same observations. A market timestamp can qualify in more than one phase, and cross-asset episodes overlap. This is a descriptive synthesis, not a combined strategy test.

## 2. Frozen phase summary

| Phase | Frozen definition / scope | Events or cohort | Seven-day complete paths | Main observation |
|---|---|---:|---:|---|
| Phase 1 — Uptrend | Confirmed 4H higher-high AND higher-low structure | 408 episodes | 405/408 | Median 7D close return was negative in all five assets |
| Phase 2 — Downtrend | Confirmed 4H lower-high AND lower-low structure | 443 episodes | 435/443 | Positive favourable-downward median in SOL and DOGE; BTC adverse, ETH near flat, AVAX flat |
| Phase 3 — Sideways / Range | Frozen candidate lifecycle and OHLC scenario accounting | 2,856 eligible candidates | Scenario-specific denominators | Conditional touch proxies and stop/target paths are not verified fills; one bounded resistance-rejection test was negative |
| Phase 4 — Choppy / High Vol | Neutral 4H structure + ER(24) <=0.25 + RV(24) >= prior-540 Q75 | 167 episodes | 163/167 | Bidirectional excursions were material; daily context was not a universal filter |
| Phase 5 — Transition / Expansion | ER(24) >=0.50 + RV(24) >= prior-540 Q75; direction from 24-bar displacement | 115 episodes (41 up, 74 down) | 104/115 | Expansion paths remained asset-specific and bidirectional |

The Phase 1, 2, 4 and 5 detector outputs each passed their frozen synthetic tests and their documented independent reconstruction/roll-up checks. Phase 3 retains its own scenario accounting and limitations; it is not directly comparable to the four regime labels.

## 3. Seven-day median close-return observations

These figures are retained in their original sign conventions. Phase 2 is positive when favourable downward; the other phases below use ordinary signed market close return. They are **not** a common-cohort performance comparison.

| Asset | Phase 1 bullish-structure | Phase 2 bearish-structure* | Phase 4 choppy/high-vol | Phase 5 expansion |
|---|---:|---:|---:|---:|
| BTC | -0.71% | -0.26% | -0.74% | +0.82% |
| ETH | -0.72% | +0.13% | -0.48% | -2.40% |
| SOL | -0.51% | +1.63% | -1.69% | -3.87% |
| DOGE | -3.22% | +1.34% | -4.05% | -1.89% |
| AVAX | -2.96% | 0.00% | -0.40% | -2.02% |

*Phase 2 uses the frozen positive-is-favourable-downward directional sign convention. Thus a positive Phase 2 value represents a downward move; a negative value represents an adverse upward move.

The practical lesson is not that one regime is better than another. It is that a local 4H structure or expansion label does not, by itself, guarantee that the next seven-day close follows the label's direction. In particular, the Phase 1 bullish-structure cohort had negative median seven-day closes across all five assets, while Phase 2 results differed materially by asset.

## 4. Excursions, direction and path ambiguity

Across the four regime studies:
- Phase 1 bullish-structure episodes had favourable upside excursions, but adverse downside movement was also common; the median seven-day close was negative in every asset.
- Phase 2 bearish-structure episodes showed substantial favourable downward MFE, but adverse upward MAE was also material, especially AVAX.
- Phase 4 neutral/high-volatility episodes had sizeable upside and downside excursions. The median seven-day close was negative in all five assets, but this is not a directional short signal.
- Phase 5 directional expansion episodes had 41 upward and 74 downward labels, but seven-day median closes were mixed and both-side threshold touches remained common.

OHLC excursions and first-passage touches are path descriptions. They do not establish intrabar order where one 1M candle touches both sides, executable fills, captured returns, or a trade outcome. The phase-specific sign conventions and denominators must be preserved when reading the original reports.

## 5. Daily context did not become a universal filter

Each regime study kept daily structure separate from the 4H primary label:
- Phase 1: most 4H bullish episodes began without bullish daily structure.
- Phase 2: daily bearish context did not universally improve the downward path across all assets.
- Phase 4: choppy/high-vol episodes appeared under bearish, neutral and bullish daily contexts.
- Phase 5: directional expansion also appeared under all three daily contexts.

No single daily-structure filter is supported across the five assets and all frozen definitions. Daily context remains descriptive metadata, not an eligibility rule.

## 6. Dependence and sample-size discipline

Cross-asset overlap was material in every regime study:

| Phase | Cross-asset overlapping episode pairs | Peak concurrency | Active ISO weeks with multi-asset starts |
|---|---:|---:|---:|
| Phase 1 | 566 | 5 | 55 of 57 |
| Phase 2 | 641 | 5 | 57 of 57 |
| Phase 4 | 149 | 5 | 17 of 32 |
| Phase 5 | 131 | 5 | 21 of 31 |

These episode rows are not independent trades or independent market events. Common-calendar moves and overlapping windows create dependence. Per-asset results remain primary. Pooled summaries are secondary descriptive views only and must not be used as independent-observation probabilities or significance claims.

## 7. Phase 3 remains a separate execution-readiness limitation

Phase 3 restricted research preserved a 2,856-candidate cohort across breakout continuation, failed-breakout reversal, resistance rejection and support rejection. Entry references E0/E1/E2/E3 remain separate because their timing and conditional fill assumptions differ. E1/E2 touch and penetration events are not verified passive fills.

The frozen OHLC scenario accounting found stop-first outcomes more common than target-first across the fixed geometry scenarios, but denominators differ and multiple geometries per candidate are dependent variants. The bounded resistance-rejection strategy test produced negative combined five-asset results across all seven tested variants; the common fixed baseline was 421 trades, -$136.25 on $5,000 ring-fenced starting equity, expectancy -0.0648R and profit factor 0.85, before funding. This is one bounded negative test, not a proof that every possible Phase 3 method is unprofitable.

The closeout deliberately accepts unresolved historical funding assessment mark/time, effective-dated fee/instrument metadata, L2 execution realism and account trigger provenance as limitations for restricted research only. Gate 0 remains CONDITIONAL HOLD / NOT PASSED.

## 8. What the five-phase programme establishes

It establishes:
- Five frozen descriptive research scopes with versioned protocols, reproducible code, synthetic tests, archived outputs and independent reconstruction/roll-up evidence.
- Asset-specific frequencies, durations, price-path descriptions, daily context, chronological coverage, insufficient-history diagnostics and cross-asset dependence.
- Several important negative findings: local bullish structure did not produce positive median seven-day closes in Phase 1; daily context was not a universal filter; adverse movement and overlapping events are material; the bounded Phase 3 resistance-rejection strategy test was negative.

It does **not** establish:
- A selected or profitable strategy.
- Verified historical fills, queue position, execution-grade order-book replay, trigger behaviour or realized trading performance.
- A complete execution engine acceptance, portfolio-level risk validation or untouched chronological out-of-sample validation.
- Live readiness.

## 9. Project decision and next work

**Decision:** the five-phase restricted descriptive regime-research programme is complete. Preserve the frozen definitions and results; do not reopen or tune the descriptive thresholds merely to search for a favourable result.

The full Phase 3 execution-validated trading-system programme remains deferred. Its technical gate status is unchanged:
- Gate 0: CONDITIONAL HOLD / NOT PASSED.
- Gate 1: COMPLETE.
- Gate 2: NOT FORMALLY COMPLETE.
- Gate 3: PARTIAL.
- Gate 4: PARTIAL.
- Gate 5: NOT COMPLETE.
- Gates 6–7: NOT RUN.

Any move from descriptive research into execution-validated strategy development requires a separately scoped decision. No further broad fee/funding/L2/account-provenance audits or entry/stop/target variant expansion are justified absent material new evidence. This synthesis itself does not authorize trading, PnL claims or live deployment.
