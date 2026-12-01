# Phase 3 Execution-Scenario Coverage — Stage C Evidence Report

**Date:** 2026-12-01  
**Branch:** phase3-execution-validation-v1  
**Status:** DESCRIPTIVE COVERAGE REPORT — NO TRADE OR PROFITABILITY INFERENCE

## 1. Frozen inputs inspected

The report was computed from the exact frozen artifacts already reconciled and independently audited:

- E0/E3 source artifact 15412151006; ZIP SHA-256 `8dc592fab14c1510fa178ee102d9441c4a1109d7f95b539f04c751735ee0939a`.
- E1/E2 source artifact 15448839765; ZIP SHA-256 `c68fab548571cd9ce544b8caac003c25a4f715d01df91e99d15b1a179a942a82`.
- Reconciled output artifact 15462790880; ZIP SHA-256 `1b13c88e96e231fbb8a5fe5025dcc5b5db152ae0a31d9a996101f10980a547bc`.

No 1m source data was rescanned, no cohort was regenerated and no fee/funding/L2 work was repeated.

## 2. E0/E3 reference-entry path coverage

There are 2,856 candidate identities in each method. The path output has multiple stop/target geometry rows per candidate; the following are geometry-row counts, not trade counts.

| Entry method | Geometry rows | Stop-touch states | Target-touch states | No-touch states | Invalid geometry |
|---|---:|---:|---:|---:|---:|
| E0 immediate 1m reference | 17,136 | 8,974 | 963 | 4,001 | 3,172 |
| E3 completed 3m reference | 14,996 | 6,780 | 1,039 | 4,118 | 3,059 |
| E3 completed 5m reference | 14,566 | 6,407 | 1,047 | 4,099 | 3,013 |

Stop-touch states combine ordinary stop touch and exact stop-open touch; they remain execution-unresolved. Target-touch states remain fill-unresolved. No-touch combines no barrier by the window end and source-expiry no-touch.

E3 has no completed confirmation reference for 428 candidates at 3m and 514 at 5m. These are not entries and must not be counted as missed trades or as zero-return trades. E3 valid-geometry candidate counts were 2,427 (3m) and 2,341 (5m); geometry validity is not an execution fill.

## 3. E1/E2 entry-state coverage

The entry state is one row per candidate and method. Each candidate-method scenario is expanded across six stop/target geometry combinations in the path file. The rates below therefore use the 2,856 distinct candidates as denominator, not the expanded path rows.

| Entry method | Scenario | Proxy entry state | Candidates | Share |
|---|---|---|---:|---:|
| E1 signal midpoint | Touch upper bound | Touch proxy | 1,070 | 37.46% |
| E1 signal midpoint | Penetration proxy | Penetration proxy | 1,003 | 35.12% |
| E1 signal midpoint | Unfilled lower bound | No position by definition | 0 filled | — |
| E2 range boundary | Touch upper bound | Touch proxy | 701 | 24.54% |
| E2 range boundary | Penetration proxy | Penetration proxy | 549 | 19.22% |
| E2 range boundary | Unfilled lower bound | No position by definition | 0 filled | — |

The remaining entry states are important and are not silently promoted to fills:

- E1: 559 expired without touch (19.57%), 484 open-through-limit unresolved (16.95%), 414 invalidated without touch (14.50%), and 329 same-bar entry/invalidation ambiguities (11.52%). The penetration proxy additionally leaves 67 touched-but-not-penetrated candidates unfilled (2.35%).
- E2: 1,237 expired without touch (43.31%), 899 same-bar entry/invalidation ambiguities (31.48%), and 19 open-through-limit unresolved (0.67%). The penetration proxy additionally leaves 152 touched-but-not-penetrated candidates unfilled (5.32%).

Touch upper-bound and penetration-proxy rates are scenario definitions, not empirical passive-fill probabilities. The E1/E2 paths deliberately start after the touch candle.

## 4. E1/E2 conditional path states

Counts below are geometry-path rows among proxy-entry states only; each candidate can contribute multiple geometry rows.

| Method / scenario | Proxy-entry path rows | Invalid geometry | Stop events* | Target events* | No barrier / expiry |
|---|---:|---:|---:|---:|---:|
| E1 touch upper bound | 6,420 | 1,125 | 3,784 | 236 | 1,275 |
| E1 penetration proxy | 6,018 | 1,048 | 3,536 | 230 | 1,204 |
| E2 touch upper bound | 4,206 | 2,482 | 1,290 | 64 | 370 |
| E2 penetration proxy | 3,294 | 1,996 | 942 | 56 | 300 |

*Stop events include stop-gap, exact stop-open and ordinary stop-touch states; target events remain fill-unresolved. The E2 expiry totals include four `EXPIRED_NO_BARRIER` rows per scenario; those four rows are counted only under “No barrier / expiry”, not as stop events. The table does not treat these as wins/losses or realized exits.

The high invalid-geometry share in E2 conditional paths is material: 2,482/4,206 touch-upper-bound geometry rows and 1,996/3,294 penetration-proxy geometry rows were not evaluated because their frozen geometry was invalid. Do not repair those geometries after observing path outcomes.

No same-bar stop/target ambiguity or data-gap censor state appeared in these specific exported path rows. This is an observation about this frozen output only, not proof that the underlying data or execution process has no such risk.

## 5. Dependence and interpretation

- E0/E3 contains 855 overlap-cluster identities across the full candidate cohort.
- E1/E2 proxy-entry subsets contain substantially fewer clusters than raw geometry rows suggest; examples include 566 clusters for E1 touch, 548 for E1 penetration, 400 for E2 touch and 354 for E2 penetration.
- Geometry rows, repeated signals, assets and overlap clusters are dependent. Their row totals must not be treated as independent samples.
- The stop-touch counts are not stop-loss fills. The target-touch counts are not target fills. No queue position, partial fill, executable price, market impact or intrabar order is established.
- No PnL, win rate, expectancy, realized R, drawdown, profitability, statistical significance or strategy ranking is calculated.

## 6. Stage C decision

The existing evidence supports a clear decision: **do not add another broad execution simulator or rerun the market-data scans.** The principal unresolved uncertainty is not a missing OHLC path calculation. It is the gap between proxy entry/path states and actual exchange execution.

A further price/PnL sensitivity based only on these OHLC proxies would risk giving false precision, especially with the E2 invalid-geometry share and unresolved stop/target fills. The bounded workstream should therefore stop short of trade-performance accounting at this point.

The only justified next implementation, if useful, is a small assumption register and decision matrix documenting which claims are supported, proxy-only, unresolved or impossible to establish from the available data. That would close the research handoff cleanly without pretending the execution problem has been solved.

## 7. Formal gates

This report does not pass Gate 0 or close Gates 2–7. Gate 0 remains CONDITIONAL HOLD. It is a descriptive decision report over already frozen and reconciled artifacts only.
