# Phase 3 Resistance-Rejection Strategy Test V1 — Results

**Date:** 2026-12-01  
**Status:** SUCCESSFUL EXPLORATORY COST-MODELLED BACKTEST — NO VARIANT PROMOTED  
**Branch:** `price-action-v1`  
**Workflow:** [46581447699](https://github.com/islamomanpk-boop/okxtester/actions/runs/46581447699)  
**Artifact:** [15454773066](https://github.com/islamomanpk-boop/okxtester/actions/runs/46581447699/artifacts/15454773066)  
**Artifact ZIP SHA-256:** `e71bc7e0107e92bc6f9ed35c4b76ad9ee25f212b55d00b1b65abe6d381701ac4`  
**Code commit:** `16784c3bbe3f61600883d43cda402074edfe909c`

## 1. Reproducibility and source population

- Strategy protocol: `docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_executable_strategy_test_protocol_v1.md`.
- Eight simulator contract tests passed.
- Frozen G0-05 ledger artifact `15265023491`; ZIP SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`.
- Exactly 563 eligible `RESISTANCE_REJECTION` candidates across BTC, ETH, SOL, DOGE and AVAX; 243 frozen overlap clusters.
- Exactly 491 candidates received the predeclared E3 3-minute confirmation; 72 had no confirmation within the 60-minute window.
- The five source files were trimmed in memory to the frozen common intersection: 569,125 consecutive 1-minute bars, 2025-10-20 08:50 UTC through 2026-11-19 14:14 UTC. Original files were not modified.
- Source SHA-256 values are recorded in the machine-readable artifact report.

## 2. Fixed entry and exit rules

**Entry:** A completed 3-minute close below the completed 15-minute signal-candle close, within 60 minutes after signal availability. Enter at the next 1-minute open. This is a market-style reference, not a verified exchange fill.

**Maximum holding time:** 240 minutes. Stop wins if stop and target are both touched in one minute. Stop gaps use the worse open; target gaps receive no better than the target; time exits use the 240-minute boundary close. Data gaps censor rather than being bridged.

**Seven fixed variants, applied with identical rules across all five assets:**

| Variant | Stop | Target |
|---|---|---|
| A | 0.75% above entry | 1.50% below entry |
| B | Signal-candle high | 1R |
| C | Signal-candle high | 1.5R |
| D | Frozen upper range boundary | 1R |
| E | Frozen upper range boundary | 1.5R |
| F | Farther adverse of signal high and upper boundary | 1R |
| G | Farther adverse of signal high and upper boundary | 1.5R |

Variant A is the direct identical-percentage SL/TP comparison across all five coins. Structural stop/target formulas were also held constant across coins, while their actual price distances naturally differed by each coin's range and signal candle.

## 3. Combined results

Each asset had its own independent USD 1,000 test ledger. The combined line sums five independent ledgers; it is not a shared-capital portfolio. Returns are after 0.05% taker fee per side and 2 bps adverse slippage per side, but **before funding**.

| Variant | Trades | Win rate | Net PnL before funding | Return on $5,000 | Expectancy (R) | Profit factor |
|---|---:|---:|---:|---:|---:|---:|
| A — fixed 0.75% / 1.50% | 421 | 41.81% | -$136.25 | -2.73% | -0.0648 | 0.85 |
| B — signal high / 1R | 471 | 46.71% | -$432.71 | -8.65% | -0.2580 | 0.54 |
| C — signal high / 1.5R | 460 | 39.13% | -$420.21 | -8.40% | -0.2574 | 0.60 |
| D — upper boundary / 1R | 433 | 48.04% | -$261.15 | -5.22% | -0.1349 | 0.70 |
| E — upper boundary / 1.5R | 423 | 40.90% | -$262.14 | -5.24% | -0.1372 | 0.72 |
| F — outer-of-both / 1R | 433 | 47.81% | -$257.84 | -5.16% | -0.1312 | 0.71 |
| G — outer-of-both / 1.5R | 422 | 41.23% | -$250.10 | -5.00% | -0.1295 | 0.73 |

No variant produced positive combined expectancy or a profit factor above 1. The fixed-percentage baseline was the least negative combined result, but it was still negative.

## 4. Fixed-percentage baseline by asset

Variant A applied exactly the same 0.75% stop and 1.50% target to every coin.

| Asset | Trades | Win rate | Net PnL before funding | Return on $1,000 |
|---|---:|---:|---:|---:|
| BTC | 78 | 41.03% | -$63.98 | -6.40% |
| ETH | 84 | 36.90% | -$60.23 | -6.02% |
| SOL | 77 | 36.36% | -$34.18 | -3.42% |
| DOGE | 78 | 51.28% | +$9.68 | +0.97% |
| AVAX | 104 | 43.27% | +$12.47 | +1.25% |

The same percentage settings did not behave consistently across assets. BTC, ETH and SOL were negative. DOGE and AVAX were only slightly positive before funding; these small gains are not evidence of a robust edge.

## 5. Asset consistency across all seven variants

Net return percentage on each asset's independent $1,000 ledger:

| Asset | A | B | C | D | E | F | G |
|---|---:|---:|---:|---:|---:|---:|---:|
| BTC | -6.40% | -10.70% | -10.56% | -6.25% | -6.50% | -7.54% | -7.04% |
| ETH | -6.02% | -10.65% | -10.89% | -7.91% | -7.87% | -7.78% | -8.40% |
| SOL | -3.42% | -8.42% | -6.72% | -2.12% | -5.90% | -2.49% | -5.57% |
| DOGE | +0.97% | -3.47% | -2.54% | -1.54% | +0.11% | -1.35% | +0.18% |
| AVAX | +1.25% | -10.03% | -11.31% | -8.29% | -6.04% | -6.62% | -4.18% |

No variant was positive across all five assets.

## 6. Trade and dependence accounting

- Per variant, 563 frozen candidates were accounted for.
- 491 had a completed 3-minute confirmation; 72 did not.
- Depending on exit geometry, 421–471 trades completed; 20–70 confirmed signals were skipped while a position in that asset was already open.
- No invalid stop/target geometry and no data-gap/data-end censored trade occurred in the completed test.
- 220 of the 243 frozen overlap clusters contributed at least one executed trade in each variant.
- In the fixed-percentage baseline, 68 of those 220 trade-bearing clusters contained both winning and losing trades. Other variants had 63–75 mixed win/loss clusters. Candidates within a cluster are not independent observations.

## 7. Interpretation and limitations

1. **Resistance rejection is not promoted.** Under this fixed entry, stop, target, 4-hour exit and cost model, all seven variants lost money in the combined five-asset view.
2. The common fixed-percentage baseline was less negative than the structural alternatives, but remained negative overall. Its small DOGE/AVAX gains do not offset the losses in BTC/ETH/SOL.
3. The signal-high structural stop variants were weakest, with combined losses of roughly 8.4–8.7%.
4. Drawdown is calculated from closed-trade equity changes only; it does not include intratrade mark-to-market drawdown.
5. Funding is excluded. Results are before funding and must not be described as fully net.
6. Entries are OHLC reference prices with modeled slippage, not verified exchange fills. OHLC cannot resolve intrabar order; stop-first handling is conservative.
7. The five assets were tested in independent ring-fenced ledgers, not a shared-capital portfolio.
8. The historical data has already been inspected during Phase 3. This is exploratory in-sample evidence, not out-of-sample validation.
9. Gate 0 remains CONDITIONAL HOLD. This test does not authorize live trading or establish strategy profitability.

**Decision:** Stop tuning this resistance-rejection specification. Do not promote any of the seven variants. Keep the result as a documented negative/weak finding and use the same disciplined test framework for a different pre-existing Phase 3 family only after its entry and exit rules are frozen.
