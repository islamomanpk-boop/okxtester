# Unified Five-Phase Candle Aggregation and Warm-Start Contract V1

**Date:** 2026-12-01  
**Branch:** `paper-trading-v1`  
**Status:** CONTRACT / READ-ONLY DESIGN — NO RUNTIME AUTHORIZATION  
**Scope:** shared confirmed-1M input, exact 15M/4H/1D aggregation, historical warm-start and source continuity.

## 1. Purpose

Define the single candle foundation required by all five prospective phase observers without changing the frozen detector definitions or weakening the accepted Phase 3 source-provenance path.

This contract is a design and test specification. It does not start collection, download data, modify the VPS, enable reconnection, or authorize paper orders/fills/PnL.

## 2. Frozen source and universe

- Instruments: BTC-USDT-SWAP, ETH-USDT-SWAP, SOL-USDT-SWAP, DOGE-USDT-SWAP, AVAX-USDT-SWAP.
- Input: confirmed OKX public 1-minute candles only; canonical OHLCV fields `ts,open,high,low,close,vol`.
- Timestamp: Unix milliseconds, UTC, candle **open** time.
- Only records with source confirmation `confirm=1` may enter the evidence ledger.
- Preserve raw WebSocket message, receipt timestamp, source event ID/hash and candle hash from the existing collector/ledger.
- No private/account/order channels; no ticker, trades, orderbook, or unconfirmed candle input.

The frozen historical preflight in `reports/phase1_uptrend_research_v1/data_preflight_v1/run_metadata_v1.json` records five source hashes and row counts:
- BTC 569,125
- ETH 569,125
- SOL 569,126
- DOGE 569,126
- AVAX 569,127
- Common timestamp intersection: 569,125; union: 569,127.
All five source files had zero duplicate timestamps, zero unexpected one-minute intervals and valid OHLCV in that historical preflight.

The canonical files are not in the Git repository's root tree under `data/`; the manifest is present, but the actual CSVs must be located and re-verified in the approved source store before any warm-start build. A manifest/hash is not a substitute for possessing the bytes.

## 3. Canonical bar contract

### 3.1 Time and fields
**Volume-unit boundary:** OKX swap candle row[5] `vol` is contract volume; row[6] `volCcy` is base-currency volume; row[7] `volCcyQuote` is quote-currency volume. The existing Phase 3 aggregator consumes row[5] for its legacy `vol` field. The frozen historical canonical CSV's `vol` was reconciled to VPS/SQLite `volCcy` (row[6]), not contract volume. The unified aggregator therefore preserves all three outputs separately (`vol`, `vol_ccy`, `vol_ccy_quote`). Phase 1/2/4/5 detector definitions are price-structure/ER/RV based and do not consume volume. Any future volume-dependent detector must declare its exact unit and must not reuse an ambiguous `vol` field.

All bars use epoch-aligned, left-closed, left-labelled UTC intervals. Every bar record must expose both:
- `bar_open_ts_ms`: interval start;
- `available_ts_ms`: interval end, when all constituent candles are confirmed and the bar becomes knowable.

Canonical OHLCV:
- open = first constituent open;
- high = maximum constituent high;
- low = minimum constituent low;
- close = last constituent close;
- vol = ordered sum of constituent `vol` values using the same numeric conversion and summation semantics as the accepted Phase 3 aggregator for compatibility. Original raw candle rows and their hashes remain preserved in the evidence ledger; this aggregate is not a replacement for exact-decimal source reconciliation.

Do not overload a single `ts` field with both open and close time. Compatibility adapters may map to existing Phase 3 fields, but must explicitly document the mapping.

### 3.2 Completeness

A 15M bar requires exactly 15 consecutive, minute-aligned confirmed 1M candles.
A 4H bar requires exactly 240 consecutive, minute-aligned confirmed 1M candles.
A 1D bar requires exactly 1,440 consecutive, minute-aligned confirmed 1M candles.

A missing, duplicate, conflicting, unconfirmed, stale or out-of-order constituent prevents the affected interval from being emitted as complete. Do not forward-fill, bridge, interpolate, fabricate, or relabel a partial bucket as complete.

At a gap:
- record the gap and affected interval;
- discard any incomplete in-progress higher-timeframe bucket;
- resume only at the next natural epoch boundary for the target interval;
- retain explicit incomplete/gap status in the manifest.

### 3.3 Provenance

Every completed bar must include:
- asset/instrument and timeframe;
- open and availability timestamps;
- exact constituent count;
- ordered constituent source event IDs and hashes, or a deterministic manifest hash that commits to the ordered list;
- source-manifest schema/version;
- deterministic bar hash;
- completeness and gap status.

A compact manifest hash may be used in the streaming record, but the underlying ordered source IDs/hashes must remain recoverable from the append-only evidence ledger. The 4H manifest must commit to all 240 source 1M candles. The 1D manifest must commit to all 1,440.

## 4. Phase 3 compatibility boundary

The existing `src/phase3_candle_aggregator_v1.py`:
- validates confirmed OKX candle ledger records and source provenance;
- aggregates exact 1M→15M→4H;
- requires 15 complete 1M candles per 15M and 16 consecutive 15M bars per 4H;
- emits the Phase 3 4H `ts` as the interval **end** and carries source manifest hashes;
- has existing checkpoint/restore and gap-reset behaviour.

The historical Phase 1/2/4/5 batch aggregation instead uses direct 1M→4H and 1M→1D resampling, with left-labelled interval-open timestamps and availability at open plus interval width.

**Do not replace or modify the accepted Phase 3 aggregator as part of the first common-foundation change.** Build a parity harness/adapter first:
1. Feed identical synthetic and historical confirmed 1M inputs through direct 1M→15M→4H and the existing Phase 3 path.
2. Compare exact OHLCV, interval boundaries and source constituent identity.
3. Explicitly normalize only the timestamp representation (Phase 3 end timestamp versus canonical open timestamp) in the comparison adapter.
4. Add a separate direct 1M→1D output and verify its exact 1,440 constituents.
5. Prove gap, duplicate, out-of-order, incomplete first/last bucket and restart cases.
6. Preserve the Phase 3 accepted engine's input contract until an independently reviewed adapter is accepted.

The earlier audit `2026-11-22_1m_to_15m_4h_aggregation_audit.md` already verified the historical 1M→15M/4H OHLCV convention across all five assets (37,941 15M and 2,370 4H bars per asset, with no timestamp or OHLCV differences). Do not repeat that historical batch audit absent a source or code contradiction; the new tests target the prospective common implementation and exact Phase 3 compatibility.

## 5. Historical warm-start requirements

### 5.1 Phase 4 and Phase 5 volatility state

The frozen detector uses:
- ER from 25 completed 4H closes / 24 close-to-close changes;
- RV as population standard deviation (ddof=0) of the latest 24 completed 4H log returns;
- current RV compared with the linear-interpolated Q75 of the **previous 540 finite RV observations**, excluding current RV.

A full first valid current threshold therefore needs 540 prior RV observations, and each RV itself needs 24 prior close-to-close returns. The warm-start package must supply at least **565 consecutive complete 4H closes** per asset (approximately 94.2 days), not merely 540 bars / 90 days. This is a minimum computational history for the first thresholded label; any source gaps or invalid intervals reset or invalidate the affected continuity according to the frozen policy.

Do not shorten the 540-history window, use current RV in its own threshold, or backfill missing history. Until the full prior history is present and verified, Phase 4 and Phase 5 output `INSUFFICIENT_HISTORY`.

### 5.2 Structure and daily context

- Phase 1/2/4/5 4H structure needs confirmed two-left/two-right strict swing pivots. A pivot cannot be used until the second following complete 4H bar closes.
- Daily structure/context is calculated independently from complete 1D bars, using the same strict confirmation rule. It is metadata, not a hidden primary filter.
- Warm-start enough complete 4H and 1D history to reconstruct the exact pivot state at the prospective start. Store pivot candle time and confirmation/availability time separately.
- No state may be initialized from a pivot whose confirmation time is after the prospective observation start.

### 5.3 Phase 3 threshold seed

Phase 3 retains its accepted expanding-prior threshold seed and source manifest. The current threshold state requires a minimum 180 prior contexts. Reuse the exact verified seed and source-manifest identity; do not rebuild or substitute thresholds from the new warm-start dataset unless a separate, explicit parity decision authorizes it.

## 6. Historical-to-prospective bridge

The existing canonical historical dataset ends around 2026-11-19 14:14 UTC (asset tails differ slightly). The current project date is 2026-12-01. Therefore, the historical archive does not by itself provide an uninterrupted bridge to a new prospective start.

Required bridge procedure:
1. Locate the actual five canonical historical CSVs in the approved source store; verify their bytes against the frozen SHA-256 values in the Phase 1 preflight manifest.
2. Locate the already audited VPS snapshot or another approved public-source archive that covers the post-2026-11-19 interval. Preserve the source identity and confirmation semantics; do not assume the VPS export is identical to the canonical historical files.
3. Reconcile overlap per asset using exact timestamps and decimal OHLCV comparisons. Respect the documented `vol` ↔ `volCcy` mapping where that specific source pair applies; do not generalize volume semantics to other feeds.
4. Explicitly classify source-status conflicts, including the known historical SOL canonical-only timestamp at 2026-08-28 08:30 UTC which was `confirm=0` in the audited VPS/OKX source. It must not be silently treated as a confirmed candle.
5. Establish the exact contiguous confirmed 1M run through the intended warm-start cutoff for each asset. Build per-asset gap/duplicate/conflict manifests and a five-asset common-intersection report.
6. Recompute warm-start bars/states from the verified contiguous data and compare historical overlap to frozen research outputs. Any mismatch blocks that asset/detector; no automatic repair or relaxed rule.
7. Begin the seven-day observation clock only after warm-start and prospective stream continuity are verified and the separate runtime gates are approved.

The known historical preflight had two tail timestamps not shared across all five assets. For combined cross-asset comparisons use the common timestamp intersection; never forward-fill another asset's missing candle. Asset-specific detector states may continue on each asset's own verified sequence, but combined portfolio diagnostics must mark incomplete cross-asset coverage.

## 7. Warm-start manifest schema requirements

A versioned manifest must contain, per asset:
- instrument and source-store identifier;
- original source file names, SHA-256, row counts, first/last timestamps;
- post-archive bridge source identity, retrieval window, confirmation policy and file/object hashes;
- overlap reconciliation counts and exact mismatch/conflict counts;
- contiguous confirmed 1M coverage start/end and every gap/duplicate/conflict;
- complete 15M/4H/1D bar counts, first/last open and availability timestamps;
- source-manifest roots/hashes for each timeframe;
- Phase 1/2/4/5 detector-state snapshot hashes, including pivot history and Phase 4/5 rolling RV state;
- Phase 3 threshold seed identity/hash (reference only; do not rewrite);
- code commit, schema versions, protocol versions and deterministic build timestamp;
- explicit pass/fail/insufficient status per asset and detector.

The manifest must be deterministic apart from separately stored build metadata; it must not embed credentials, account data or secrets.

## 8. Acceptance tests before any runtime request

- [ ] Exact 15M/4H/1D boundaries and OHLCV on complete synthetic fixtures.
- [ ] Exact 240/1,440 constituent counts and ordered provenance.
- [ ] Direct and Phase 3 4H OHLCV parity with explicit open/end timestamp mapping.
- [ ] Missing minute invalidates the affected 15M, 4H and 1D buckets; no later bucket is fabricated.
- [ ] Duplicate, conflicting, unconfirmed, stale and out-of-order inputs fail closed.
- [ ] Partial initial/final buckets are never emitted complete.
- [ ] Restart in the middle of a 15M/4H/1D bucket restores exact state or safely discards the incomplete bucket.
- [ ] Phase 4/5 first threshold is unavailable until 540 prior finite RV values plus the 24-return warm-up exist.
- [ ] Prior-only Q75 excludes current RV and matches the frozen NumPy linear quantile exactly.
- [ ] Strict pivot tie and two-right-bar confirmation timing match frozen batch logic.
- [ ] Historical source hashes, overlap bridge, confirmation status and warm-start continuity are independently verified.
- [ ] Combined cross-asset coverage distinguishes common intersection from asset-specific tails.
- [ ] No order, fill, PnL or sizing event is created; existing emission and ledger hard-off controls remain unchanged.

## 9. Current disposition

The contract is specified. A first isolated implementation of direct 1M→15M/4H/1D aggregation, checkpoint/restore, and synthetic parity against the existing Phase 3 15M/4H aggregator is present and CI-tested (six tests passed on 2026-12-01). The warm-start package and historical bridge are **not yet built or accepted**. The actual historical CSV bytes are not present in the Git repository root, so a repository-only review cannot establish current bridge continuity. Next work is to implement a small deterministic aggregation/parity test module against synthetic fixtures and the existing Phase 3 aggregator, then locate and verify the historical/bridge data in the approved source store.

**No collector runtime, continuous process, VPS data download, paper-order intent, modeled fill, PnL or live exchange action is authorized by this document.**
## 10. Read-only VPS source audit result (2026-12-01)

Private runner workflow [46702119660](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46702119660) completed successfully. It downloaded the five pinned canonical CSVs to runner temporary storage, read the existing VPS CSVs under `~/okx_market_data_v1/csv`, and uploaded only a 1.6 KB metadata JSON artifact. No VPS file was changed and no raw market data was uploaded.

Results:
- All five canonical historical files matched their frozen SHA-256 values.
- Historical overlap had zero OHLC field mismatches and zero canonical `vol` versus VPS `volCcy` mismatches.
- BTC, ETH, DOGE and AVAX had zero canonical-only rows and zero confirmed timestamp gaps in their VPS CSV sequences.
- SOL had one canonical-only row, exactly the previously known 2026-08-28 08:30 UTC row; the SQLite lookup again reported `confirm=0`. The confirmed-only SOL CSV therefore has one internal confirmed-sequence gap. Do not promote this row to confirmed or silently repair the gap.
- VPS CSV confirmed rows: BTC 578,022; ETH 578,051; SOL 578,080; DOGE 578,111; AVAX 578,141. Each CSV contained zero unconfirmed rows.
- VPS CSV last confirmed candle opens were staggered: BTC 2026-11-25 09:41 UTC; ETH 10:10; SOL 10:40; DOGE 11:10; AVAX 11:40. The common five-asset confirmed coverage therefore ends no later than 2026-11-25 09:41 UTC.
- The current project date is 2026-12-01. The CSV snapshot is stale for a prospective start today; a further bridge is required. A second read-only check of SQLite per-asset latest confirmed timestamps is pending and must not be assumed to extend the CSV coverage.

**Warm-start consequence:** the frozen historical prefix is reproducible against the VPS snapshot, but this does not yet prove a continuous confirmed 1M bridge to the intended prospective start. The known SOL gap and the post-2026-11-25 stale tail must remain explicit. Do not build final detector warm-start states from this audit alone.
### SQLite latest-confirmed check

Private read-only audit [46702631793](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46702631793) also queried the existing SQLite database in read-only mode. For all five assets, `sqlite_last_confirmed_ts_ms` exactly matched the corresponding VPS CSV last confirmed timestamp. The database's absolute `MAX(ts)` was one minute later for each asset, but that final row was unconfirmed (`confirm=0`). Therefore SQLite contains **no newer confirmed 1M candles** than the CSV snapshot.

Latest confirmed coverage remains BTC 2026-11-25 09:41 UTC, ETH 10:10, SOL 10:40, DOGE 11:10, AVAX 11:40. The common confirmed five-asset tail is BTC 09:41 UTC. A public historical-candle bridge is required for the interval after those per-asset endpoints; the existing VPS database cannot fill it.
## 11. Public historical bridge result (2026-12-01)

Private runner workflow [46703442334](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46703442334) used the public OKX `GET /api/v5/market/history-candles` endpoint for 1M bars, with no credentials. The endpoint supports up to 300 candles per request and returns the 9-field candle row including the `confirm` flag. Only `confirm=1` rows were retained; one unconfirmed current row per asset was excluded. The API request was rate-limited and paginated backwards until it overlapped the VPS snapshot.

All five bridge streams passed:
- BTC: 9,107 confirmed bridge rows, 2026-11-25 09:42 UTC through 2026-12-01 17:28 UTC.
- ETH: 9,078 rows, 2026-11-25 10:11 UTC through 2026-12-01 17:28 UTC.
- SOL: 9,048 rows, 2026-11-25 10:41 UTC through 2026-12-01 17:28 UTC.
- DOGE: 9,018 rows, 2026-11-25 11:11 UTC through 2026-12-01 17:28 UTC.
- AVAX: 8,988 rows, 2026-11-25 11:41 UTC through 2026-12-01 17:28 UTC.
- Common five-asset confirmed endpoint: **2026-12-01 17:28 UTC**.
- API/VPS overlap comparisons: 11–281 rows per asset; zero OHLC mismatches and zero `volCcy` mismatches.
- Each asset had one unconfirmed current row excluded. Every confirmed bridge sequence was contiguous from the first missing minute after its VPS CSV endpoint.

The private artifact `five-phase-public-history-bridge` (artifact ID `15515389377`, SHA-256 `005e4551ddef00cc84a2ca52871431c88e04e0cd3c2cf1ff102819aed5eb37d0`) contains five bridge CSVs plus the manifest. It is private and expires 2027-03-01. No VPS CSV or SQLite data was changed; the bridge was stored only as a GitHub Actions artifact.

### Warm-up sufficiency calculation

The one known SOL confirmed-history gap is at 2026-08-28 08:30 UTC, which invalidates the 4H bucket opening 08:00 UTC. The next natural 4H bucket opens 2026-08-28 12:00 UTC. From that bar through the latest complete 4H bar opening 2026-12-01 12:00 UTC there are **571 complete consecutive 4H bars** per asset, assuming the audited per-asset continuity and new bridge continuity. Phase 4/5 require 565 completed 4H closes for the first current RV to have 540 prior finite RV observations plus the 24-return warm-up. This gives six bars of margin.

This establishes that the available raw 1M history is long enough in principle for Phase 4/5 warm-up after the known SOL gap. It does **not** yet prove the new direct 4H/1D aggregator's full historical replay parity or create detector-state snapshots. G2 therefore advances to PARTIAL, not COMPLETE.

**Next step:** implement a source-neutral normalized-minute adapter for the existing confirmed VPS CSV and the public REST bridge artifact, then stream both through the tested unified aggregator and independently verify 4H/1D counts, gap boundaries, source manifests and Phase 3 compatibility. Do not append bridge data to VPS files or start live capture.