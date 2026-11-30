# G0 Source Volume Semantics and Active Code-Path Audit — 2026-11-30

**Canonical repository:** `islamomanpk-boop/okxtester`  
**Branch:** `price-action-v1`  
**Scope:** Read-only reconciliation of the already-established OKX candle volume mapping with the current Phase 3 data-preparation, indicator, regime and price-action signal code.  
**Disposition:** Documentation/code-path audit only. No data was downloaded, regenerated or modified; no workflow or backtest was run.

## 1. Question

Does the generic market-data CSV field `vol` represent OKX contract quantity or base-currency volume, and does the active Phase 3 regime/signal path consume it as if it were contract quantity?

## 2. Established source mapping

The prior five-asset canonical-Git/VPS reconciliation (checkpoint `2026-11-25_phase3_vps_canonical_ohlcv_reconciliation_v1.md`) established, for every matched timestamp:

- Canonical CSV `vol` equals VPS/OKX `volCcy` (base-currency quantity) exactly.
- The match covers 569,125 BTC rows, 569,125 ETH rows, 569,125 matched SOL rows, 569,126 DOGE rows and 569,127 AVAX rows.
- Canonical `vol` did not consistently equal the exchange contract-count field `vol`.
- The deterministic public-API sample audit separately matched OHLC and base-currency volume on 35/35 samples (seven per asset).

Therefore the five canonical CSVs' `vol` column is **base-currency volume**, not a universal contract-count field. For BTC, ETH and DOGE the sample comparison directly distinguished it from contract volume; for SOL and AVAX the sampled values can coincide because of their contract denomination. Do not use this column for contract sizing, lot rounding or contract-count calculations.

## 3. Static code-path inspection

The following exact source blobs were inspected on `price-action-v1`:

| File | Git blob SHA-1 | Finding |
|---|---|---|
| `src/prepare_data.py` | `330e8b6003ab31ed8fa16df7e9150bd07c2b46df` | Reads `vol` and sums it when resampling 1M into higher timeframes. |
| `src/calculate_indicators.py` | `3c117124d7774c2eb749422949d5e222f90135a4` | Computes `volume_sma20` from `vol` on 15M bars. |
| `src/classify_regimes.py` | `d59854009c84d0579f0a8b5175ac69157d5593cc` | Active Model B regime decisions use daily/4H EMA relationships and ADX; no volume field is referenced in the classifier. |
| `src/signal_dataset_builder.py` | `c8187e40ef53d1e022599cca5dbdb187d1714fd3` | Requires and numerically validates `vol` in 15M indicator files; the inspected builder does not use it in ATR or signal calculations. |
| `src/price_action_signals.py` | `bf85e0c1149b9eb7a37f15bfb59bf3a3ab41046f` | Signal detector uses OHLC and ATR; no volume reference. |
| `src/price_action_structure.py` | `3f779709c77a757d78e240773d40a72daff04443` | Structure detector uses price structure; no volume reference. |

The current five-phase research data path therefore carries base-currency volume through aggregation and computes a 15M `volume_sma20`, but the inspected active regime classifier and price-action signal/structure detectors do not use that volume feature to determine their labels/signals.

## 4. Practical implications

1. Existing OHLC aggregation equivalence is unaffected by this volume-unit clarification.
2. Summing base-currency volume across 1M candles is a consistent same-asset aggregation, but it remains base-currency volume at the higher timeframe.
3. Raw `volume_sma20` values are not directly comparable across different base assets. Any future volume-based cross-asset feature must specify a normalization (for example quote notional) and a frozen conversion policy.
4. Any future contract sizing or order-quantity calculation must use instrument metadata and contract-value/multiplier rules, never this `vol` field.
5. The generic `vol` column name remains semantically weak. A future schema revision should use an explicit name such as `volume_base_ccy`, while preserving the original source files and versioning any transformed dataset. This audit does not authorize a bulk rename or data rewrite.

## 5. Evidence boundary

This is a static inspection of the named code files plus reuse of the prior full overlap reconciliation and deterministic 35-row public-API sample. It is not a new full-file exchange API audit, a fresh five-file data hash run, or a full repository-wide proof that no other consumer references volume. The historical 1M acquisition process and exact byte-level link to the original Termux files remain subject to the separate provenance records.

## 6. Gate decision

- Volume unit for the five canonical 1M files: **ACCEPTED AS BASE-CURRENCY VOLUME (`volCcy`)** on the existing reconciliation evidence.
- Active Phase 3 regime/signal use of volume: **NO VOLUME-BASED DECISION LOGIC FOUND IN THE INSPECTED ACTIVE PATH**.
- Contract quantity / lot sizing use of `vol`: **PROHIBITED**.
- G0-07/G0-08 historical instrument rounding, execution costs and stop assumptions: **OPEN**.
- Gate 0 overall: **CONDITIONAL HOLD — unchanged**. This audit does not authorize Gate 2 execution comparison, Gate 6 strategy PnL backtests, or live trading.

## 7. Next action

Continue only against the remaining named Gate 0 blockers. Do not repeat the five-asset volume sample or canonical/VPS overlap comparison unless a specific source change or contradiction is found.
