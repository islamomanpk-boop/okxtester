# Paper Candle Collector V1 — Stage 1 Checkpoint

**Date:** 2026-12-01  
**Status:** Stage 1 implementation and synthetic validation passed; no live capture performed.  
**Branch:** `paper-trading-v1`  
**Verified head:** `0fd1a5582759f0e15d09af082acf477a5d2581c1`

## Implemented

- `src/paper_evidence_ledger_v1.py`: append-only JSONL ledger with sequence numbers, deterministic event hashes, previous-hash chaining, fsync writes, schema checks and full-ledger verification.
- `src/okx_confirmed_candle_collector_v1.py`: bounded collector restricted to OKX business WebSocket `candle1m` for BTC/ETH/SOL/DOGE/AVAX USDT swaps.
- `tests/test_okx_confirmed_candle_collector_v1.py`: parser, ledger, safety and mocked-WebSocket capture tests.
- `requirements-paper-capture.txt`: pinned `websocket-client==1.8.0`.
- `.github/workflows/paper-candle-collector-tests.yml`: isolated compile, dependency install and unit-test workflow.

## Safety and integrity behaviour

- Only the single `candle1m` channel is subscribed. No tickers, trades, order book, funding, fee, account, private or order endpoints.
- Only `confirm=1` candles are recorded; unconfirmed current-minute candles are counted and ignored.
- Candle identity is deterministic by instrument and bar-open timestamp.
- Exact replay is ignored; same-identity changed content, out-of-order bars, stale/future receipt timing and corrupted existing ledgers fail closed.
- Receipt age is constrained to 55–180 seconds relative to the bar open.
- Single-writer OS file lock; no reconnect or gap repair; storage ceiling 32 MiB by default / 64 MiB hard maximum; free-disk reserve 100 MiB by default; capture duration 30–300 seconds.
- Hash-chain verification is included in the capture summary. The raw WebSocket message and SHA-256 are retained for each confirmed candle.
- No signals, candidate events, paper orders, fills, PnL or trading decisions are generated.

## Validation

GitHub Actions run: [46660114563](https://github.com/islamomanpk-boop/okxtester/actions/runs/46660114563)

- Exact tested head: `0fd1a5582759f0e15d09af082acf477a5d2581c1`
- Python 3.12 compilation: passed.
- Pinned runtime dependency installation: passed.
- Unit tests: **18 passed**.
- Mocked WebSocket capture: passed; one confirmed candle stored, one unconfirmed candle ignored, subscription limited to the five approved instruments and `candle1m`, ledger hash chain verified.

## Limitations / not yet verified

- No live OKX WebSocket connection has been made by this programme.
- Real exchange subscription behaviour, real receipt-age distribution, actual VPS CPU/RAM/disk growth, disconnect behaviour and capture restart on the VPS remain unverified.
- No unattended or scheduled capture is enabled.
- This is not yet the prospective candidate lifecycle or a paper-trading engine.

## Next authorized work

Proceed to Stage 2 of the approved programme: review the accepted G0-05 four-family Phase 3 candidate contract and existing PR #6/#7 components, then implement a causal, prospective candidate lifecycle with explicit provenance, rejection/censor states and deterministic restart. Do not emit paper-order intents or fills until Stage 3 freezes the separate paper-order protocol.

## Project status

- Existing Gate 0–7 statuses remain unchanged.
- No strategy selection, performance claim or live-trading readiness is implied.
- PR #6 and PR #7 remain open drafts and are not merged.
