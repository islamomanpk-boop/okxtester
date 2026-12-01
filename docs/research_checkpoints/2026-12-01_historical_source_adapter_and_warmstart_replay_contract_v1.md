# Historical Source Adapter and Warm-Start Replay Contract V1

**Date:** 2026-12-01  
**Branch:** `paper-trading-v1`  
**Status:** DESIGN / READ-ONLY REPLAY CONTRACT — NO RUNTIME AUTHORIZATION

## 1. Why a separate adapter is required

The first unified aggregator, `src/unified_candle_aggregator_v1.py`, currently accepts verified OKX business-WebSocket `market_candle` ledger records by calling the existing Phase 3 WebSocket validator. That is correct for prospective live candle evidence, but the verified warm-start sources are:
- the existing confirmed VPS CSV snapshot, ending 2026-11-25 with per-asset tails;
- a separately captured public REST history-candles bridge artifact, ending at the common 2026-12-01 17:29 UTC timestamp in the latest verified snapshot.

REST rows and historical CSV rows are not WebSocket ledger records. They must not be forged into WebSocket evidence or passed through the WebSocket-only validator.

**Required design:** add a source-neutral normalized-minute interface to the unified aggregator while retaining the existing strict WebSocket entry point unchanged. A separate historical adapter validates each CSV/REST source and converts only verified rows to that normalized interface.

## 2. Normalized minute contract

The normalized input to the common aggregator must contain:
- `asset` and exact `instrument`;
- 1M candle-open timestamp in Unix milliseconds;
- OHLC values;
- distinct `vol` (contract volume), `vol_ccy` (base-currency volume) and `vol_ccy_quote` (quote-currency volume);
- `confirmed=true`;
- source type, restricted to versioned values such as `OKX_BUSINESS_WS`, `OKX_VPS_CONFIRMED_CSV`, `OKX_REST_HISTORY_CANDLES`;
- deterministic source event ID;
- deterministic source event hash;
- source file/object SHA-256 or immutable source-manifest reference.

Validation:
- timestamps are positive, minute-aligned and strictly increasing per asset;
- prices are finite and positive; high/low geometry is valid;
- all three volume values are finite and non-negative;
- confirmed status must be exactly true;
- source type and source identity must be present and match the adapter contract;
- duplicate, conflicting, stale or out-of-order input fails closed.

The common aggregator must commit source type alongside each ordered source ID/hash in the timeframe source manifest. A 4H/1D bar may legitimately contain both VPS CSV and REST rows if the source boundary falls inside that bar; the manifest must make the mixed provenance explicit.

## 3. Historical source adapters

### 3.1 VPS confirmed CSV prefix

Use only:
- `~/okx_market_data_v1/csv/BTC_USDT_SWAP_1m.csv`
- `~/okx_market_data_v1/csv/ETH_USDT_SWAP_1m.csv`
- `~/okx_market_data_v1/csv/SOL_USDT_SWAP_1m.csv`
- `~/okx_market_data_v1/csv/DOGE_USDT_SWAP_1m.csv`
- `~/okx_market_data_v1/csv/AVAX_USDT_SWAP_1m.csv`

Before reading, verify the exact file SHA-256 values recorded by the successful read-only source audit:
- BTC `749b80d0ff37203d4408c914542a7e6495c8077f25f4a5e69d40b035a744e0d9`
- ETH `5df4d33682a95bf08af81994d9d05eebb0de49032048e708dbe3f8247bc7aaac`
- SOL `307ea6fe4c9ce978b397e7ad0b4e0438da436cc498f23aeda859e5b955fb012e`
- DOGE `68296bf9f7bf55d2360ba71d96207f6af7429c9c15c4a9e796e8f5c9ac665f50`
- AVAX `215424b685594e6e3016e5351375b3611334daa3aa8f1e9a46a1a130f8fb91d2`

Require `confirm=1` for every row. Preserve the exact CSV row text/hash and file hash in provenance. For this historical source pair, the project's previously frozen canonical `vol` field was reconciled to VPS `volCcy`; do not mislabel it as contract volume. The adapter must map:
- VPS `vol` → normalized `vol` (contract volume);
- VPS `volCcy` → normalized `vol_ccy` (base currency);
- VPS `volCcyQuote` → normalized `vol_ccy_quote` (quote currency).

### 3.2 Public REST bridge artifact

Use the private `five-phase-public-history-bridge` artifact from the successful private workflow run. Verify its manifest and each bridge CSV SHA-256 before processing. Require nine fields in the exact OKX order:
`ts,o,h,l,c,vol,volCcy,volCcyQuote,confirm`.

Require `confirm=1`; preserve original row text and bridge manifest identity. Map volume units exactly as above. The artifact is a separate immutable source snapshot and must not be copied into or appended to VPS files as part of this replay.

### 3.3 Overlap and boundary

- The REST bridge overlaps the final VPS rows. Compare exact decimal OHLC and `volCcy` for all overlap rows before joining.
- Keep VPS rows through each asset's last confirmed timestamp inclusive.
- Add only REST rows strictly later than that asset's last confirmed timestamp.
- Do not duplicate the boundary timestamp.
- Verify the first REST bridge row is exactly one minute after the last confirmed VPS row and every following confirmed timestamp is exactly one minute later.
- The known SOL 2026-08-28 08:30 UTC row remains unconfirmed in the historical SQLite/source evidence and is not present in the confirmed-only VPS CSV. Do not invent or insert it. It invalidates the 08:00–12:00 UTC 4H bucket; resume complete 4H bars from the next natural boundary, 12:00 UTC.
- Preserve asset-specific tails. Combined cross-asset diagnostics use only timestamps available for all five assets.

## 4. Aggregator interface refactor

Add `observe_minute(normalized_minute)` to `UnifiedCandleAggregator`:
- validate the normalized source-neutral contract;
- preserve per-asset monotonic timestamp and gap rules;
- feed the existing direct 15M/4H/1D bucket builders;
- include source type in ordered timeframe provenance;
- retain all three volume units separately.

Keep `observe_record(websocket_ledger_record)` as the existing public-WebSocket path:
1. validate using the existing Phase 3 candle record validator;
2. normalize the record to the source-neutral minute shape with source type `OKX_BUSINESS_WS`;
3. call `observe_minute`.

Do not weaken or replace the Phase 3 validator or Phase 3 aggregator. This refactor only separates source validation from common bar aggregation.

## 5. Historical replay output

Run a read-only, per-asset stream from the pinned VPS CSV prefix plus the verified REST bridge:
- write complete 4H and 1D bars to runner temporary storage;
- 15M bars may be generated for parity but are not required in the warm-start output;
- record every gap and incomplete bucket;
- produce source-manifest hashes, bar counts, first/last open and availability timestamps, and exact per-asset coverage;
- keep raw input files and outputs in private workflow artifacts only; do not write to VPS or public Git.

The known SOL gap must be represented explicitly. It is acceptable for the first complete 4H bar after that gap to begin at 2026-08-28 12:00 UTC. All later 4H bars through the bridge end must be contiguous.

## 6. Acceptance tests

- WebSocket and historical normalized inputs produce identical bars when given identical OHLCV and volume values, while source types/manifests remain distinct.
- Mixed VPS/REST source bar across the join boundary contains exactly 240 source minutes and both source types in its manifest.
- All overlap OHLC and `volCcy` values compare exactly before join.
- The boundary candle is present once only.
- The first bridge timestamp equals last VPS confirmed timestamp plus 60,000 ms.
- Missing SOL 08:30 row invalidates the 08:00–12:00 4H bucket and the next complete 4H bar starts at 12:00.
- No fabricated or forward-filled candles.
- All 15M/4H/1D bars have exact constituent counts and correct availability timestamps.
- Direct 4H bars match the accepted Phase 3 aggregator on the historical overlap after explicit timestamp normalization; 1D bars match the frozen batch aggregation.
- Restart/checkpoint/replay at the VPS/REST boundary is deterministic and idempotent.
- All five assets have a common latest confirmed 1M timestamp and cross-asset coverage is explicit.

## 7. Warm-start readiness boundary

The latest verified bridge contains 45,247 confirmed 1M candles across the five assets through a common 2026-12-01 17:29 UTC endpoint. Starting from the first complete 4H bucket after the known SOL gap (2026-08-28 12:00 UTC), there are 571 consecutive complete 4H bars through the latest complete 4H bar (2026-12-01 12:00 UTC). This exceeds the 565-bar Phase 4/5 warm-up requirement by six bars.

This is a raw-history sufficiency calculation only. It is not a completed warm-start build, does not prove historical detector parity and does not create detector state snapshots. Those remain separate acceptance requirements.

No live collector, continuous runtime, order intent, paper fill, PnL or live trading is authorized by this contract.


## 8. Implementation progress — normalized aggregation boundary

On 2026-12-01, commit `3b1f1769ddfd5d4cf78123499f14ac4397091c8b` added
`UnifiedCandleAggregator.observe_minute(normalized_minute)`. The existing
`observe_record()` WebSocket path still invokes the strict Phase 3 record
validator first, then maps the verified record into the normalized interface.
The common interface independently checks asset/instrument, confirmed status,
source type, timestamp alignment, finite OHLC/volume values, OHLC geometry,
and source hash/identity shape. Each completed bar now commits ordered source
types and source identities alongside event IDs and hashes, so a mixed-source
bar can retain its provenance.

Commit `992ab29cff12e085aec0e9949b3305fa9e5f3851` adds synthetic tests for a
single 4H bar containing both VPS-CSV and REST-history minute sources, plus
fail-closed unconfirmed and invalid-geometry cases. The matching GitHub Actions
run is `46706656291`; its result must be checked before marking this change
CI-accepted.

**Still open:** the dedicated file/REST artifact adapters, exact source-byte
hash verification, overlap/boundary reconciliation in the replay harness,
historical 15M/4H/1D parity, five-phase detector warm-start snapshots, and
replay/restart parity. The normalized interface is not a historical adapter
and does not by itself authorize replay or runtime.


## 9. Implementation progress — hash-pinned CSV adapter

Added `src/unified_historical_source_adapter_v1.py`:
- Verifies each complete input CSV against its expected SHA-256 before yielding rows.
- Requires the exact nine-column OKX header: `ts,open,high,low,close,vol,volCcy,volCcyQuote,confirm`.
- Rejects non-confirmed rows, malformed rows, timestamp misalignment, unexpected gaps, and source/hash contract violations.
- Produces deterministic historical event IDs and exact raw-line hashes while preserving all three volume units.
- Allows only the single frozen SOL VPS CSV gap (2026-08-28 08:30 UTC) as an explicit source exception. It does not insert or synthesize the missing candle. The same gap remains rejected for the REST bridge source.
- Separately records the VPS file SHA or supplied immutable REST-manifest SHA as source identity.

Added isolated adapter tests in `tests/test_unified_historical_source_adapter_v1.py` and expanded the unified aggregator workflow path filters. CI run [46707330342](https://github.com/islamomanpk-boop/okxtester/actions/runs/46707330342) completed SUCCESS on commit `5e8d7c5cad9b9210dfd27efe5973a85c38cde074`: compile passed, 8 unified aggregation tests passed, and 3 historical adapter tests passed.

The unified aggregator provenance schema was bumped to V2 because source type and source identity are now part of the checkpointed minute state and bar manifests.

**Still open:** verify and parse the REST manifest itself; configure the five pinned VPS file hashes and five bridge CSV hashes; verify the bridge manifest's all-five/common-end and overlap audit flags; run the five-asset joined historical replay; compare exact 15M/4H/1D bars and source manifests; then build and parity-test the incremental detector warm-start states. No historical full replay has yet been run and no runtime is authorized.


## 10. Pinned five-asset source manifest and replay runner

Added `data/manifests/unified_historical_source_pins_v1.json` (commit
`26f8787d9f5a072109c8f0345cadaaa69f5b0d81`). It pins all five VPS CSV SHA-256
values and row/timestamp bounds from the read-only snapshot audit, plus all
five REST bridge CSV hashes and manifest values. The REST artifact is pinned
to private workflow run `46703778123`, artifact `15516878537`, and ZIP SHA-256
`340b89a1c2decb44290502ab676f2f7aedf34e308d2bbc8d8a162197f9df5e6d`. Its
extracted bridge manifest SHA-256 is
`925ce920013ee8ec3824d0b7f4c17e740b3d6603710900f8238291fd646a5e1d`.

The replay policy truncates every asset at the shared 2026-12-01 17:29 UTC
confirmed endpoint. This intentionally excludes the one later 17:30 candle
present for SOL, DOGE and AVAX, ensuring identical cross-asset observation
bounds. No forward-fill or synthetic minute is permitted.

Added `src/unified_historical_replay_v1.py`. It verifies the artifact ZIP
digest, exact archive file set, manifest digest and five-asset overlap flags;
then independently verifies each VPS/REST CSV hash, exact schema, row count,
first/last timestamp and VPS-to-REST boundary before feeding normalized
minutes into the shared aggregator. It writes only a compact derived report
with per-timeframe ordered-bar-stream hashes and checkpoint hashes.

Added four fail-closed manifest tests in
`tests/test_unified_historical_replay_v1.py` and included the replay module,
pin manifest and tests in the existing CI workflow.

**Replay has not yet been executed on the five full source files.** The next
acceptance step is to run it on the self-hosted VPS runner, where the original
VPS CSV snapshot is available, using the already verified private bridge
artifact. Then compare output bars against the independent Phase 3 15M/4H
aggregator and frozen 1D batch aggregation before creating detector warm-start
snapshots. This remains offline research replay only.


CI acceptance for the replay runner and pinned-manifest gate: run
[46708666790](https://github.com/islamomanpk-boop/okxtester/actions/runs/46708666790)
completed SUCCESS on code commit `03887cfa34e7d97788e5f7f657f168e074af92d3`.
It compiled the replay runner and executed 8 unified aggregation tests, 3
historical CSV adapter tests, and 4 replay-manifest tests (15 total). This
validates the isolated code paths and manifest rejection rules; it is not a
substitute for the full five-asset source replay.


## 11. Full replay execution status

A bounded read-only self-hosted workflow was added to
`okxtester_private@main` commit
`32da4e25d215c00e86a9d22c8cb40d1881d3e65e`:
`.github/workflows/unified-five-asset-historical-replay.yml`.

Run [46708810834](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46708810834)
successfully completed both repository checkouts, confirmed all five original
VPS CSVs exist, and downloaded the pinned private bridge artifact. At the
latest checkpoint, the full five-asset aggregation replay step was still
in progress; no completion or parity claim is made yet. The job has a
60-minute hard timeout and uploads only the compact derived report, not raw
market data. It does not modify VPS source CSVs or start any trading runtime.


## 12. Full five-asset historical replay — completed

Private operations workflow
[46708810834](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46708810834)
completed SUCCESS on 2026-12-01. The report artifact
[15520662604](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46708810834/artifacts/15520662604)
was downloaded and independently inspected. Its ZIP SHA-256 is
`cb3bcdf05c6972ee87dbe4caaa32c9c99d90b00005b82d14cf829e6c7bb3d46a`.

The report confirms:
- all five assets replayed through the common 2026-12-01 17:29 UTC endpoint;
- included minute counts: BTC 587,130; ETH 587,130; SOL 587,129;
  DOGE 587,130; AVAX 587,130;
- all VPS and REST rows verified against pinned hashes, row counts and
  timestamp bounds;
- source boundary was joined without duplicating the VPS tail;
- zero gaps for BTC/ETH/DOGE/AVAX and exactly one known gap for SOL;
- no forward-filled or synthetic minute was introduced;
- source files were not modified; no runtime, orders or fills were created.

SOL correctly has 14 discarded minutes for the interrupted 15M interval,
209 for the interrupted 4H interval, and 929 for the interrupted daily
interval. These are incomplete intervals after the known 2026-08-28
08:30 UTC missing minute; they are not repaired or counted as complete.
The report records 39,141 complete 15M bars, 2,445 complete 4H bars and
406 complete 1D bars for SOL, versus 39,142 / 2,446 / 407 for the other
assets over the common endpoint.

**Disposition:** hash-pinned five-asset historical aggregation replay
ACCEPTED as a successful execution of the replay contract. This is not
yet 15M/4H parity against the accepted Phase 3 engine, not 1D parity
against the frozen batch reference, and not detector warm-start parity.
Those remain explicit next gates. The next work is an independent,
read-only parity harness using the same pinned sources; no detector
snapshots or prospective collector/runtime are to start until parity passes.


## 13. Independent historical parity harness — implementation added, execution pending

Added `src/unified_historical_parity_v1.py` and
`tests/test_unified_historical_parity_v1.py`. The harness reuses only the
pinned-source verification and safe bridge extraction gates; its bar
calculation is separate from `UnifiedCandleAggregator`.

For each of BTC, ETH, SOL, DOGE and AVAX it independently builds:
- direct 1M→15M bars;
- direct 1M→4H bars;
- direct 1M→1D bars;
- a separate 1M→15M→4H cascade corresponding to Phase 3's two-stage
  aggregation structure.

It compares every emitted bar's open/availability timestamp, OHLC, all three
volume units and constituent count, plus ordered stream hashes, counts and
incomplete-bucket discard accounting.
The 4H cascade is also compared as a complete stream against direct 4H output.
Missing minutes invalidate their affected buckets; no fill or repair is used.
The small synthetic tests cover complete 24-hour parity and a missing-minute
case. The existing synthetic test still compares 15M/4H OHLCV and timestamp
mapping against the actual Phase 3 aggregator class.

The main-repository CI workflow now compiles and runs the new parity tests.
The private operations workflow was extended to run the full pinned historical
parity audit on the self-hosted runner and upload only its compact JSON report.
Relevant commits:
- parity runner source-boundary and discarded-bucket accounting: `59d3d60c3a31ee39688ee7f40637bd089df455c2`
- parity tests: `0ac7c03d9e2a610286f5e0c2beccc21ae517fbe7`
- main CI path update: `f757ab24d3964dcb270394d2e27c4920b16c7b95`
- private workflow final trigger update: `09a4b017e9b8802fa4436ad94560b67b5b428b4a`

**Status at this checkpoint:** implementation and source-boundary hardening are committed. CI and the full historical parity run have not yet been inspected. Do not mark parity
accepted until both the test run and the five-asset report are verified.
The audit is limited to aggregation parity; it does not run the historical
WebSocket receipt-age validator, compare detector states, or establish
strategy performance or paper/runtime readiness. No source data, runtime,
orders, fills or PnL are changed or created.


## 14. Parity implementation hardening and CI result

The first full historical parity attempt, private run
[46711117980](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46711117980),
successfully replayed all five pinned sources but correctly failed the
additional 1M→15M→4H cascade check. The direct unified 15M, 4H and 1D checks
reported zero mismatches for every asset. The cascade's strict bit-for-bit
volume comparison reported mismatches; this is consistent with floating-point
addition not being associative when 240 minute volumes are summed directly
versus grouped into sixteen 15M subtotals. This was not accepted as a pass.

The cascade comparator was then hardened with an explicit numeric rule:
OHLC and all structural fields remain exact; the three volume fields are
compared with relative tolerance 1e-12 and absolute tolerance 1e-15. Ordered
digest representations normalize only those volume values to 12 significant
digits. The audit report also records maximum absolute and relative volume
differences. A unit test verifies that rounding-level differences pass while
a materially larger difference fails.

A transient malformed newline in the report source caused CI run
[46711394426](https://github.com/islamomanpk-boop/okxtester/actions/runs/46711394426)
to fail at compile time. The source was corrected and verified on the branch.
Main-repository CI run
[46712850918](https://github.com/islamomanpk-boop/okxtester/actions/runs/46712850918)
completed SUCCESS, including compilation and all isolated tests:
8 unified aggregation tests, 3 source-adapter tests, 4 replay-manifest tests,
and 3 parity-oracle tests (18 total).

**Full five-asset tolerance-based parity execution remains pending.** The
read-only private workflow is queued/running against the updated branch. No
parity acceptance, detector-state parity, paper-readiness or trading claim is
made until its final report is inspected. Source files remain unchanged.


## 15. Direct Phase 3 aggregation-method parity added

The historical audit now also exercises the actual Phase 3 aggregation
functions, without weakening or bypassing the strict WebSocket receipt
validator:
- `complete_15m_bar` receives the same exact 15 consecutive normalized
  minute constituents and is compared with the independent 15M result.
- `Phase3CandleAggregator._append_15m_to_4h` receives the completed 15M bars
  and is compared against the independent direct 4H stream on common fields:
  open/availability timestamps, OHLC, contract volume and 240-minute
  constituent count.
- Audit-only source-manifest hashes are deterministic placeholders required
  by the Phase 3 aggregation method; they are not presented as original
  WebSocket event provenance. The legacy receipt validator is not replayed.
- The separate three-volume independent 4H cascade remains as an additional
  check, with explicit bounded floating-point comparison.

This direct Phase 3 reference path is committed in
`eddde9c531ade9613da0b38398f8b0c2329b375e`; console summary compatibility
was updated in `e712e657341cce6302a33cf249d069f56b34ce66`.
CI run [46713343892](https://github.com/islamomanpk-boop/okxtester/actions/runs/46713343892)
completed SUCCESS on the direct Phase 3 integration revision. The latest
console-summary revision has its own CI run queued. Full five-asset execution
of this direct Phase 3 reference path is still pending; do not accept the
parity gate until its report is inspected.
