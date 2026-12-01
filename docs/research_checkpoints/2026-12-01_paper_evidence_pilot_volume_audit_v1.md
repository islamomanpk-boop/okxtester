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
