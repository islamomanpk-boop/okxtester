# G0-03 421-trade proxy reconciliation readiness — V1

**Recorded:** 2026-12-04  
**Status:** READINESS AUDIT COMPLETE; TRADE-LEVEL RECONCILIATION BLOCKED BY UNCOMMITTED INPUT ARTIFACTS  
**Branch:** `g003-account-bill-mark-price-validation-v1`

## 1. Purpose

Prepare the independent reconciliation of the user's already completed 421-trade funding audit against the newly implemented `mark_candle_open_proxy` mode. This checkpoint deliberately does not claim that reconciliation has run.

## 2. Repository evidence checked

Available on this branch:
- Five synchronized 1m market files under `data/market_1m/` (BTC, ETH, SOL, DOGE, AVAX).
- Canonical 4H mark-price candidate: `data/funding_mark_price_proxy_candidate_v1/mark_price_at_funding_4h.csv`.
- Candidate CSV SHA-256: `22e2894a8c467777f9ee90d5824deaf243a8b3d6e44ebff7f7d33b3e88c4cc82`.
- Candidate rows: 5,940 (1,188 per asset); exact funding-timestamp coverage is recorded in the manifest.
- New engine mode and selected regression tests are present.

Not found in the repository branch:
- `phase3_resistance_rejection_strategy_trades_v1.csv` (the 3,063-row source export from which 421 completed primary trades were selected).
- `phase3_funding_adjusted_trades_v1.csv` (the user's 421-row completed local audit output).
- `phase3_funding_adjustment_audit_v1.py` (the local audit runner).

These are user-side Termux artifacts from the completed run; they are not present in this branch. The absence was checked by exact repository search and directory inspection. The raw 421 trade rows therefore cannot be reconstructed from the aggregate summary without inventing entry/exit times, quantities, and event boundaries.

## 3. Frozen reference results from the completed user-side audit

| Asset | Trades | Pre-funding net PnL | Definite interior funding PnL | Post-funding net PnL | Exit-boundary uncertain |
|---|---:|---:|---:|---:|---:|
| BTC | 78 | -63.9827775 | +0.6445561 | -63.3382214 | +0.03332356 (2 events) |
| ETH | 84 | -60.2303362 | +0.3888637 | -59.8414725 | 0 |
| SOL | 77 | -34.1842864 | +0.8024879 | -33.3817984 | 0 |
| DOGE | 78 | +9.6750514 | +0.7009647 | +10.3760162 | 0 |
| AVAX | 104 | +12.4699313 | +0.8672537 | +13.3371850 | 0 |
| **TOTAL** | **421** | **-136.2524173** | **+3.4041261** | **-132.8482912** | **+0.03332356 (2 events)** |

Additional frozen facts:
- 137 definite interior settlement events.
- No entry-boundary events.
- Two uncertain exit-boundary events; including both gives funding PnL +3.4374497 and post-funding net PnL -132.8149676.
- The completed user-side audit reported `AUDIT_PASS`.
- The 4H mark-open source is a proxy; this does not prove exact exchange settlement assessment prices.

## 4. Why a new 421-trade engine reconciliation is not claimed

The engine requires, for each trade, its asset, entry candle/time, side, stop/target, equity path/position sizing, exit behavior, and the exact funding event window. Aggregate per-asset PnL cannot recover those inputs. The original trade export and completed adjusted trade-level CSV are absent from the repository branch, and raw user files must not be fabricated or silently replaced.

The 70-test CI run validates selected deterministic contracts and regression suites. It does not constitute a replay of the 421 historical trades.

## 5. Reconciliation acceptance criteria

When the already-generated trade-level artifact is made available to the controlled runner, the reconciliation must:
1. Verify the 421 selected trade IDs/rows and source trade CSV hash.
2. Verify the canonical mark CSV SHA-256 and the five funding-source hashes.
3. Match each trade's entry/exit boundaries and selected funding events; preserve entry-exclusive / exit-inclusive rules.
4. Recompute each funding cashflow using the same SHORT direction, contract quantity, and mark-open proxy price.
5. Compare per-trade funding PnL and settlement count, then aggregate by asset and overall.
6. Preserve the two exit-boundary events as a separate uncertainty bucket; do not fold them into definite totals.
7. Fail on missing, duplicate, or mismatched trade IDs/events. No imputation, forward-fill, or silent fallback.
8. Emit a machine-readable reconciliation report and hashes of all inputs/outputs.

Pass criteria: all 421 trade rows matched; all 137 definite events matched; the two exit-boundary cases remain separately identified; all per-trade and aggregate differences are exactly zero within an explicitly documented decimal tolerance. If the new engine uses a different quantity or equity-sizing path than the local audit, the result is NOT comparable and must be reported as such rather than adjusted to force a match.

## 6. Gate status

- Proxy policy: user-approved as approximate research mode.
- Engine mode: implemented; selected 70-test regression suite passed.
- 421-trade independent engine replay: **NOT RUN — source trade-level files are not present in this repository branch**.
- Exact OKX settlement mark: not established.
- G0-03/G0-09: OPEN.
- Gate 0: CONDITIONAL HOLD.
- No strategy selection, profitability claim, or phase handoff is authorized.
