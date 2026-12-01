# Causal Signal Adapter V1 — Stage C Protocol

**Status:** DESIGN FROZEN FOR IMPLEMENTATION; no adapter code or paper orders are authorized by this document alone  
**Date:** 2026-12-01  
**Research repository:** `islamomanpk-boop/okxtester`  
**Implementation branch:** `paper-evidence-v1`

## 1. Research question and practical purpose

Can the existing OHLC-only Price Action signal and multi-timeframe structure detectors be connected to the prospective evidence ledger without changing signal definitions, reading future data, or relying on the old indicator-assisted dataset path?

The adapter is an evidence bridge only. It records when an existing signal becomes knowable. It does not choose a strategy, turn signals into orders, calculate trade outcomes, or establish profitability.

## 2. Source-code inventory and reuse boundary

The following canonical modules were inspected on `price-action-v1`:

- `src/price_action_signals.py`: existing causal 15-minute OHLC signal detector. It includes engulfing/pin-bar flags, confirmed pivots, support/resistance zone touches and rejections, and order-block creation/first-retest flags. Its ATR14 input is used internally for zone sizing and displacement definitions.
- `src/price_action_structure.py`: existing indicator-free multi-timeframe structure detector. It confirms pivots only after the configured right-side candles close, emits structure/BOS fields, and supplies `structure_available_at`.
- `src/signal_dataset_builder.py`: existing historical dataset builder. It reads 15m/4h/1d files from the legacy indicators directory and also attaches a separate Model B indicator-assisted regime. It is not the prospective raw-1m bootstrap path and must not be called wholesale by this adapter.
- `src/trade_candidate_engine.py` and `docs/trade_candidate_engine_v1.md`: Model A trend-candidate generator with LONG_ONLY/SHORT_ONLY/NO_TREND permission. It deliberately does not create SIDEWAYS/range candidates. The adapter must not call it or import its candidate-ranking/permission logic.

Reuse the two detector modules without modifying their definitions. The adapter passes OHLC plus the required 15m ATR14 into the 15m signal detector. The 4h and 1d structure detectors receive only timestamp and OHLC. Do not attach Model B regime labels, EMA/RSI/ADX fields, or direction permissions.

**Scope limitation:** the current `price_action_signals.py` output contains its own `SIGNAL_COLUMNS`; it is not the Phase 3 breakout lifecycle detector. Breakout lifecycle classifications remain in their accepted descriptive artifacts and are not silently represented as live signal flags by this adapter.

## 3. Frozen input contract

- Use the existing canonical files only: `data/market_1m/{ASSET}_USDT_USDT_1m.csv` for BTC, ETH, SOL, DOGE and AVAX. No network fetch, new historical download, or account endpoint is permitted.
- Baseline row counts are BTC 569,125; ETH 569,125; SOL 569,126; DOGE 569,126; AVAX 569,127. The previously audited common intersection is 569,125 minute timestamps, from 2025-10-20 08:50 UTC through 2026-11-19 14:14 UTC. Recompute and verify this from source bytes; do not rely on the stated counts alone.
- The accepted Phase 1 source metadata records the following SHA-256 values. Treat any mismatch as a source-version change requiring a new manifest and explicit provenance review:
  - BTC: `3afab3d60387c87fc4b96f54911538fea6bbb7682b2e18001537bc4359da6633`
  - ETH: `8a2924bcb23bd5963cd1c46b8871475ff7ff4a3c8d8bed6325dbd406ec0552d2`
  - SOL: `8ed0a2efade22a11aa50f4511cdab3d32f438759f7acd7819ccbe41ab92ac0b3`
  - DOGE: `eabf087b1a782d316fa1560b10fc4ee7adfc0adb426ef3d1158dc18c248c40f4`
  - AVAX: `44ac7db951247a374aecba845336517b82b2655489920d62ec70f9b02fccdfd5`
- Hash/count/coverage provenance is archived in `reports/phase1_uptrend_research_v1/causal_structure_v1/run_metadata_v1.json`; the source-audit implementation is `research/phase1_uptrend_data_preflight_v1.py`. The adapter must produce its own explicit source manifest including exact relative paths, byte sizes, SHA-256, row counts, first/last UTC timestamps, common coverage and manifest hash.
- Require unique, strictly increasing UTC minute-open timestamps, finite positive OHLCV, valid OHLC geometry, and the expected one-minute grid. Do not forward-fill, interpolate, silently drop malformed rows, or bridge gaps.
- Only fully closed 1m candles may enter aggregation. Exclude an incomplete trailing minute.
- Aggregate 15m, 4h and 1d bars using UTC epoch-aligned half-open intervals. Emit a bar only when every expected 1m constituent is present exactly once. OHLC is first open, maximum high, minimum low, last close; volume is summed only if the source volume contract is verified. No partial bars. The first incomplete UTC buckets at the beginning of the shared coverage window must be excluded.
- Derive ATR14 using the existing Wilder-style calculation on completed 15m OHLC, with the same initialization and warm-up behavior as the existing signal dataset builder. ATR is an input to the existing detector, not a separate strategy filter.

## 4. Causal timing contract

- All candle timestamps are UTC Unix milliseconds at candle OPEN.
- 15m signal availability is exactly `15m_open_ts + 900000`.
- 4h structure availability is exactly `4h_open_ts + 14400000`.
- 1d structure availability is exactly `1d_open_ts + 86400000`.
- Preserve both source candle time and availability time in every emitted signal record.
- Align 4h and 1d structure to the 15m signal using backward as-of joins on availability timestamps. Exact-time matches are allowed; future matches are forbidden.
- A signal must not be emitted until every required input timeframe is closed and available. No future candle, future pivot confirmation, or unfinished higher-timeframe bar may be attached.
- Keep detector event time distinct from receipt/processing time. Historical bootstrap events must be labelled as reconstructed from the frozen snapshot, not as live-observed events.

## 5. Output and ledger contract

- Emit one `signal` ledger event per true detector flag and asset/signal candle, with deterministic identity derived from adapter version, source-manifest hash, asset, signal type, and signal candle timestamp.
- Preserve the complete signal family/flag name; do not rank, filter, deduplicate across candles, or convert flags into trade candidates.
- Include `event_origin=HISTORICAL_BOOTSTRAP`, `execution_mode=NONE`, adapter version, source-manifest hash, signal candle open timestamp, signal availability timestamp, 15m OHLC/ATR values required for audit, and the exact matched 4h/1d availability timestamps and structure values.
- Never include order intent, paper fill, target, stop, entry price, PnL, or profitability fields. The ledger's existing `signal` event type is sufficient; do not expand the ledger schema for this stage.
- Bootstrap output must be deterministic: identical source bytes and code version produce identical ordered signal payloads and event IDs. Ledger receipt timestamps may reflect actual processing time and therefore need not produce identical ledger hashes across separate runs.

## 6. Required fail-closed tests

1. Exact 15m/4h/1d UTC boundary aggregation, including midnight/day boundaries.
2. Missing, duplicated, out-of-order and malformed 1m source rows.
3. Incomplete trailing minute and incomplete 15m/4h/1d bins are excluded, never fabricated.
4. Source manifest missing, hash mismatch, row-count mismatch and coverage mismatch.
5. ATR warm-up parity with the existing Wilder calculation.
6. Signal availability equals 15m close, never candle open.
7. 4h/1d joins use backward-only availability and reject future rows, including equal/near-boundary cases.
8. Confirmed pivot cannot be emitted before its right-side confirmation candles close.
9. Existing signal detector outputs are unchanged when called with the same completed 15m OHLC/ATR inputs.
10. No Model B regime, EMA filter, direction permission, trend candidate, order intent or fill is emitted.
11. Deterministic event IDs and output order across repeated runs.
12. Every event can be appended to the existing hash-chained ledger and the full ledger verifies.

## 7. Acceptance and stopping rules

Stage C can be marked engineering-complete only after source provenance is independently checked, all tests pass, a bounded offline bootstrap is reproducible, the full ledger verifies, and a closeout records counts, coverage, limitations and exact hashes.

A passing adapter does not pass Phase 3 Gate 0–7, validate a strategy, or authorize paper orders. If the existing source manifest or volume semantics cannot be verified, stop and report the blocker rather than guessing.

## 8. Explicitly deferred

A separate frozen paper-order protocol is still required before any simulated order. It must define candidate eligibility, duplicate/repeated-signal treatment, activation/expiry, order type, stop/target geometry, gap and intrabar ambiguity, fill model and fees/funding treatment. The adapter must not invent these rules.

Persistent/continuous market capture remains disabled. The compact 30-minute pilot measured approximately 1.08 GiB/day at its observed event rate; further storage reduction and restart/retention design are separate prerequisites.