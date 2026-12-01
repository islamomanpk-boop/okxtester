# Phase 3 Resistance-Rejection Executable Strategy Test Protocol V1

**Date:** 2026-12-01  
**Status:** PRE-ANALYSIS PROTOCOL — no outcomes from this test inspected  
**Branch:** `price-action-v1`  
**Authorization:** User-approved bounded follow-up after the restricted Phase 3 descriptive closeout  
**Scope:** One resistance-rejection short strategy family across BTC, ETH, SOL, DOGE and AVAX

## 1. Purpose and governance

This protocol authorizes a first exploratory, cost-modelled strategy test using the already frozen Phase 3 resistance-rejection candidates and existing 1-minute OHLCV data. It supersedes the earlier Strategy Discovery Protocol's explicit exclusion of PnL testing only for this narrowly defined test.

It does **not** pass Gate 0, close Gates 2–7, validate exchange fills, establish live readiness, or authorize live trading. Gate 0 remains CONDITIONAL HOLD. G0-03/G0-08 and the accepted G0-07/G0-09 limitations remain disclosed. Do not repeat fee/funding/L2 audits as part of this test.

No new candidate generation, threshold tuning, parameter sweep, coin-specific optimization, or reserved-OOS inspection is permitted. This is an exploratory historical test on data already inspected during Phase 3, **not an out-of-sample validation**.

## 2. Frozen population and data

- Canonical G0-05 candidate ledger artifact: `15265023491`, ZIP SHA-256 `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`.
- Select exactly the eligible `RESISTANCE_REJECTION` candidate IDs: expected cohort 563, across BTC, ETH, SOL, DOGE and AVAX.
- Do not regenerate or alter candidate IDs, frozen boundaries, event IDs, overlap-cluster IDs, signal timestamps or candidate dispositions.
- Use the committed canonical 1-minute source files under `data/market_1m/`; verify their row continuity, source hashes and common time intersection before simulation.
- Keep every eligible candidate in the accounting. Report no-confirmation, invalid geometry, data-gap and expiry attrition explicitly; never silently drop them.

## 3. Fixed entry rule

Use only the pre-existing E3 completed 3-minute confirmation rule:

1. The 15-minute rejection candidate becomes available at `signal_available_at_ts_ms`; no earlier candle may be used.
2. Starting at that timestamp, build complete 3-minute bars from exactly three consecutive 1-minute candles. Do not forward-fill.
3. A short confirmation occurs when a completed 3-minute close is strictly below the candidate's completed 15-minute signal-candle close.
4. Maximum confirmation wait: 60 minutes after signal availability.
5. Entry reference: the first 1-minute open whose timestamp equals the confirming 3-minute close timestamp.
6. If the confirming interval is incomplete, the next 1-minute open is missing, or no confirmation occurs before expiry, classify the candidate as censored/no-confirmation and do not create a trade.

This is a reproducible market-entry reference, not proof of an exchange fill.

## 4. Fixed stop/target comparison — seven variants only

All rules apply identically to all five assets. No coin-specific stop or target tuning.

**Variant A — common fixed-percentage baseline**
- Stop: 0.75% above actual short entry.
- Target: 1.50% below actual short entry.

**Variants B–G — structural stop with fixed R target**
- Stop S1: exact completed 15-minute signal-candle high.
- Stop S2: frozen upper range boundary (family invalidation boundary).
- Stop S3: `OUTER_OF_BOTH`, the farther adverse of S1 and S2.
- For each stop, test target T1 = 1.0R and T2 = 1.5R, where 1R is the absolute entry-to-stop distance. Targets are calculated from the actual reference entry price.

A candidate with a stop not above its short entry or a target not below its short entry is invalid for that variant and remains in the attrition report. Do not move levels to make geometry valid.

The old `RANGE_MIDPOINT` and `OPPOSITE_RANGE_BOUNDARY` targets remain descriptive OHLC research references; they are not mixed into this first executable-rule comparison. They may be considered only in a later separately frozen protocol.

## 5. Trade lifecycle and conservative OHLC handling

- Scan 1-minute candles beginning with the entry candle.
- Maximum holding period: 240 minutes from entry.
- If stop and target are both touched in one 1-minute candle, count the stop first.
- Stop gaps use the worse opening price, with adverse slippage.
- Target gaps are filled no better than the target price, with adverse slippage.
- If neither barrier is touched by 240 minutes, exit at the final available 1-minute close with adverse slippage and label `TIME_EXIT_240M`.
- A missing minute before exit censors the trade; do not bridge gaps.
- Record entry/exit timestamps, reference and modeled fill prices, exit reason, stop/target distances, gross PnL, fees, slippage and net PnL before funding.
- No limit-entry assumptions, partial fills, queue priority or order-book execution are introduced.

## 6. Cost and sizing assumptions

Use the existing baseline assumptions without re-auditing them:
- Initial notional equity reference: USD 1,000 per asset's independent test ledger.
- Planned risk budget: 0.5% of current per-asset test equity per accepted trade.
- Maximum gross leverage: 1.0x per asset.
- Taker fee: 0.0005 per side.
- Adverse slippage: 2 basis points per side.

**Funding is excluded from this first run.** Report results as net of the stated taker fees and slippage, but **before funding**. Do not call them fully net returns or use them as a final profitability decision. This exclusion is intentional to avoid reopening the already-reviewed funding audit; disclose it prominently.

Run each asset as a separate ledger so results are directly comparable. Within each asset, allow at most one open position at a time; later signals whose entry time occurs while a position is open are skipped and counted. Do not pool overlapping candidates as independent simultaneous positions.

## 7. Required outputs

For each of the seven variants, report:
- Frozen cohort count, confirmed entries, invalid geometries, no-confirmations, censored trades and skipped-while-open signals.
- Trade count, stop/target/time-exit counts.
- Gross PnL, fees, slippage, net PnL before funding.
- Win rate, average win/loss, expectancy in USD and R, profit factor, maximum drawdown and return on starting equity.
- Median/mean holding time and stop distance.
- Full metrics separately for each of the five assets and for the combined five-asset descriptive view.
- Candidate and overlap-cluster denominators; cluster concentration and mixed outcomes.
- Exact source-file hashes, candidate-ledger artifact/hash, code commit, assumptions and run/artifact provenance.

Do not rank variants solely by pooled profit. Show every asset. Flag any variant whose apparent result is concentrated in one asset or a small number of overlap clusters.

## 8. Interpretation and stop rule

This is a bounded first test, not an optimization loop. After one successful run:
- Do not tune parameters or rerun variants based on observed outcomes.
- State whether the common fixed-percentage baseline and structural alternatives show consistent behaviour across assets.
- If results are weak or inconsistent, report that plainly; do not search a larger grid for a winner.
- If data, source provenance, candidate joins, entry causality, or simulator validation fails, stop and report the blocker rather than relaxing the contract.

No live trading, deployment, or claim of a profitable strategy is permitted from this test.
