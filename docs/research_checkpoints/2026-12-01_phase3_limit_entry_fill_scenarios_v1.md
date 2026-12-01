# Phase 3 E1/E2 Limit-Entry Fill Scenario Accounting — 2026-12-01

**Status:** SUCCESS — bounded entry-only scenario accounting. No stop/target path, PnL or profitability was simulated for E1/E2.

## 1. Reproducibility

- GitHub Actions [run 46568913378](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568913378) — SUCCESS; **10/10 scenario tests passed**.
- Execution primitive regression workflow [run 46568906715](https://github.com/islamomanpk-boop/okxtester/actions/runs/46568906715) — SUCCESS; **18/18 tests passed**.
- Frozen source: entry opportunity artifact 15408643862, ZIP SHA-256 ddc0c789fbc56f7d9343b7a22aa9ea996f42215abb61c1ece348c25df66a00e7.
- Source rows: 5,712 (2,856 E1 and 2,856 E2); candidate cohort unchanged.
- Output artifact: 15449541051, ZIP SHA-256 bf52dad9298df5ec8c393d885119a30da038c68b3f3592d4e416cebfd9ef56cb.
- Output: 17,136 candidate × method × scenario rows.
- Script: research/phase3_limit_entry_fill_scenario_accounting_v1.py.
- Tests: tests/test_phase3_limit_entry_fill_scenario_accounting_v1.py.
- Workflow: .github/workflows/phase3-limit-entry-fill-scenario-accounting.yml.

## 2. Corrected scenario counts

| Method | Scenario | Proxy fills | Open-through unresolved | Same-bar ambiguous | Other dispositions |
|---|---|---:|---:|---:|---:|
| E1 midpoint | Touch upper bound | 1,070 | 484 | 329 | 559 expired; 414 invalidated |
| E1 midpoint | Strict penetration | 1,003 | 484 | 329 | 67 no strict penetration; 559 expired; 414 invalidated |
| E1 midpoint | Unfilled lower bound | 0 | 484 | 329 | 1,070 unfilled; 559 expired; 414 invalidated |
| E2 boundary | Touch upper bound | 701 | 19 | 899 | 1,237 expired |
| E2 boundary | Strict penetration | 549 | 19 | 899 | 152 no strict penetration; 1,237 expired |
| E2 boundary | Unfilled lower bound | 0 | 19 | 899 | 701 unfilled; 1,237 expired |

These rows preserve the 2,856 candidate denominator for each method. A proxy fill is not a verified exchange fill.

## 3. Numerical precision correction

The first scenario pass counted 1,015 E1 strict penetrations. Review showed 12 cases where serialized decimal reference levels carried tiny floating-point representation tails (for example, 13.998000000000001 versus a candle low of 13.998). These differences are not meaningful price penetration.

The comparison now uses decimal parsing plus a numerical-noise tolerance of 1e-12 × max(abs(level), 1). This is only a floating-point representation tolerance, **not** a tick-size assumption or an execution buffer. Regression tests were added to protect both touch and strict-penetration classification. Corrected E1 penetration count is **1,003**. E2 remains 549.

## 4. Dependence-aware overlap clusters

Out of 855 overlap clusters:
- E1: 566 clusters had at least one clean touch-upper-bound proxy fill; 550 had at least one strict-penetration proxy fill.
- E2: 400 clusters had at least one clean touch-upper-bound proxy fill; 354 had at least one strict-penetration proxy fill.
- The unfilled lower-bound scenario assigns zero proxy fills by construction.

These are clusters containing at least one candidate with the relevant proxy state, not independent trade counts or confidence intervals.

## 5. Interpretation and limits

- The midpoint method has more clean OHLC touch opportunities than the range-boundary method in this cohort.
- Requiring strict penetration reduces the proxy-fill count for both methods.
- E1 open-through and same-candle touch/invalidation cases remain unresolved; E2 has a particularly large same-candle ambiguity count.
- No E1/E2 stop/target path was simulated because the entry fill itself remains unverified. The next step must not silently attach E0/E3 path outcomes to E1/E2 candidates.
- No PnL, win rate, expectancy, drawdown, profitability or strategy selection.
- Gate 0 remains **CONDITIONAL HOLD**; Gate 2/3 are not formally closed.

**Next:** decide whether E1/E2 entry uncertainty is sufficiently bounded to justify a separate conditional exit-path simulation, or whether the large ambiguity/open-through fractions make that exercise too assumption-sensitive. Keep all three fill scenarios side by side; do not select the favourable one.