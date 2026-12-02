# Prospective Paper Evidence Collector — Pilot Volume Audit

**Date:** 2026-12-01  
**Research repository:** `islamomanpk-boop/okxtester`  
**Branch:** `paper-evidence-v1`  
**VPS pilot:** [46604275584](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46604275584)

## Result

The corrected five-minute public-only pilot completed successfully. All 16 subscription acknowledgements were received, both WebSocket endpoints connected, no errors were reported in the final capture summary, and the 20,841-row daily ledger passed full SHA-256 chain verification.

- 1m candle events: 1,563
- Ticker snapshots: 9,281
- Trade snapshots: 9,927
- Instrument metadata: 5 in the final capture summary (10 ledger records when REST baseline and WebSocket observations are both counted)
- Explicit connection gaps in the final capture summary: 0
- Offline tests: 19/19 passed
- Uploaded artifact: 3,354,471 bytes (compressed ZIP)
- Raw JSONL ledger: 23,465,178 bytes

Only completed candles (`confirm=1`) may be used as completed OHLC inputs. The pilot observed five confirmed one-minute candles per instrument; interim updates are retained as observations but must not be treated as completed bars.

## Measured raw storage rate

The 23,465,178-byte raw ledger represents approximately 4.47 MiB/minute over the five-minute capture window, or approximately 6.3 GiB/day if the same event rate continued uninterrupted. The 2 GiB safety ceiling would therefore be reached in roughly 7.6 hours. This is an observed pilot rate, not a guaranteed future rate.

Approximate raw ledger size by event channel:

| Event channel | Rows | Raw size |
|---|---:|---:|
| `candle1m` | 1,568 | 1.39 MiB |
| `tickers` | 9,281 | 11.64 MiB |
| `trades` | 9,927 | 9.30 MiB |
| Lifecycle and instrument metadata | 35 | 0.03 MiB |

The uploaded artifact is smaller because it is compressed. Disk planning must use the uncompressed VPS ledger size, not the ZIP size.

## Decision — do not schedule continuous capture yet

The initial pilot proves that the public feed subscriptions, event ledger, hash-chain verification, and artifact upload work. It does **not** prove that the current uncompressed event rate is suitable for continuous collection on the 24 GiB / 1 GiB VPS.

Do not enable a recurring or continuous collector using the current all-events configuration. Keep the existing 2 GiB hard stop and do not delete evidence automatically.

## Required storage-efficient V2 changes

1. Keep every confirmed 1m candle, with its exchange timestamp, receipt timestamp, raw-message SHA-256, and explicit confirmation flag.
2. Do not write every interim candle update by default; optionally retain the latest in-progress candle per instrument/minute as a clearly labelled provisional observation.
3. Replace high-frequency ticker writes with a documented bounded sampling policy (initial proposal: latest snapshot per instrument per second).
4. Aggregate trades into deterministic one-second buckets per instrument: trade count, buy/sell count and size, total size, VWAP, high/low, first/last trade price, bucket start/end, and a hash over the ordered source-message hashes. Do not describe aggregated trades as raw tick-level evidence.
5. Record dropped/aggregated message counts and the exact sampling/aggregation configuration in the capture summary.
6. Add tests for bucket boundaries, ordering, duplicate messages, empty intervals, reconnect gaps, and deterministic aggregation output.
7. Re-run a bounded 30-minute storage pilot, verify the full ledger, and calculate a conservative daily storage estimate before scheduling any longer capture.
8. Keep the 2 GiB hard stop. Any future rotation/compression must preserve verifiability and be tested before use.

## Safety and interpretation

- Public market data only; no private/account endpoints, API keys, or live orders.
- No real-money execution.
- No strategy, profitability, win-rate, expectancy, or live-readiness claims.
- Raw source evidence and transformed aggregates must remain distinguishable.
- A reconnect or missing interval remains an explicit evidence gap; never silently fill it.
- Existing completed five-phase descriptive research remains closed and unchanged.

## V2 implementation checkpoint — 2026-12-01

The first storage-compaction module is now implemented separately from the V1 recorder:

- `src/okx_paper_event_compactor_v1.py`
- `tests/test_okx_paper_event_compactor_v1.py`
- `.github/workflows/paper-evidence-v2-compactor-tests.yml`

The isolated module:
- emits confirmed 1m candles only and labels their confirmation state;
- keeps the latest ticker observation per instrument/exchange-second;
- aggregates trades per instrument/exchange-second with deterministic ordering, duplicate trade-ID handling, exact decimal arithmetic, directional counts/sizes, total size, VWAP, high/low, first/last prices and source-message hashes;
- explicitly labels trade aggregates as transformed data, not raw tick-level evidence;
- preserves event and receipt timestamps and emits no synthetic empty-interval rows.

Validation: **8/8 V2 unit tests passed**, including hash-chained ledger append/verification and malformed-trade regression coverage. GitHub Actions:
- [V2 compactor tests — 46610784531](https://github.com/islamomanpk-boop/okxtester/actions/runs/46610784531)
- [Existing paper-ledger tests — 46610784296](https://github.com/islamomanpk-boop/okxtester/actions/runs/46610784296)

**Not yet complete:** the compactor is not yet wired into the WebSocket capture loop. No 30-minute V2 capture has run, no V2 storage rate has been measured, and no continuous/scheduled service is approved. The V1 recorder and its successful artifact remain unchanged.


## V2 bounded 30-minute VPS pilot — completed 2026-12-01

Private operations workflow: [run 46611417999](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46611417999). All workflow steps passed, including preflight tests, 30-minute capture, ledger verification, resource reporting, artifact upload and NTFY notification.

Artifact: `paper-evidence-v2-30m-pilot-46611417999` (7,205,709-byte ZIP; raw JSONL 24,232,694 bytes).

Observed capture:
- 1,800 seconds requested; 30m19s total process elapsed.
- Five instruments: BTC, ETH, SOL, DOGE, AVAX.
- 150 confirmed 1m candles (30 per instrument); 10,054 interim candle updates omitted.
- 56,015 ticker rows observed; 9,005 ticker snapshots retained (latest exchange timestamp per instrument-second).
- 121,223 trade rows observed and processed; 6,712 deterministic one-second aggregate records written; zero duplicate trade IDs and zero invalid rows.
- 15,717 market_snapshot events total = 9,005 ticker snapshots + 6,712 trade aggregates.
- 22 connection lifecycle/ack records, 5 instrument metadata records, 0 connection gaps, 0 capture errors.
- 15,894 total ledger records. Independent local re-verification of every JSONL line confirmed contiguous sequence IDs, unique event IDs, previous-hash links and SHA-256 event hashes; final head hash: `f881bba59db2e2fb1713189727d9e9c3ca81fe19030fa4081e5912f8fcf019c5`.

Resource observations:
- Max RSS reported by `/usr/bin/time -v`: 190,536 KiB (~186 MiB).
- VPS available RAM: 525 MiB before / 496 MiB after; swap 780 KiB before / 11 MiB after.
- VPS root disk: 7.2 GiB used before / 7.3 GiB after, 16 GiB available both snapshots.
- Pilot evidence directory: 24 MiB.

Storage comparison with V1 pilot:
- V1 raw pilot: 23,465,178 bytes / 300 seconds = 78,217 bytes/s, approximately 6.30 GiB/day at the observed rate.
- V2 compact pilot: 24,232,694 bytes / 1,800 seconds = 13,463 bytes/s, approximately 1.08 GiB/day at the observed rate.
- Measured reduction: approximately 82.8%.
- At the observed V2 rate, a 2 GiB cap would be reached in approximately 44.3 hours if capture ran continuously without rotation.

Interpretation and disposition:
- V2 compaction is validated for this bounded sample; integrity and resource use passed.
- The pilot is a successful engineering/data-capture test, not evidence of strategy performance, fills, profitability, or live readiness.
- **Do not enable continuous capture yet.** 1.08 GiB/day remains too much for an unattended long-running service on this VPS without an explicit retention/rotation policy and further event reduction. Keep bounded, manually/one-shot initiated runs only for now.
- Trade aggregates are transformed one-second observations, not raw tick-level evidence. V2 intentionally does not preserve every original trade payload.
- Next: freeze this pilot result; assess whether ticker cadence can be reduced and whether all trade aggregates are necessary for the causal research questions; define retention/rotation and recovery policy before any persistent service. Then proceed to causal signal adapter; paper-order protocol remains a separate future stage.
