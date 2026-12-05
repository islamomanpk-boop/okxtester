# Paper Observation V1 — Implementation Readiness Plan

**Status:** DESIGN / IMPLEMENTATION PLANNING ONLY — NOT CAPTURING  
**Branch:** `paper-observation-v2`  
**Base:** current `price-action-v1`  
**Controlling protocol:** `2026-12-02_paper_observation_protocol_v1.md`  
**Scope:** implement a read-only public-data collector and prove integrity before any sustained capture.

## 1. Repository findings

- The repository already contains `src/okx_instrument_ws_monitor.py` and `.github/workflows/g0-08-instrument-ws-capture.yml`. These capture only public instrument-parameter events for a bounded 30–600 second run. They are useful as a narrow precedent, not a complete market-observation collector.
- Existing G0-07 scripts inspect historical order-book archive metadata and reconstruct selected historical archives. They do not provide a continuous prospective WebSocket collector.
- Existing historical G0-07 work is not to be repeated. New capture must be explicitly prospective and separately labelled.
- The prior `paper-observation-v1` branch contains the frozen protocol, but it is five commits behind current `price-action-v1`. This branch reintroduces the protocol on the current base without merging the stale branch.

## 1A. Official OKX public-feed contract review — 2026-12-04

Official documentation reviewed:
- WebSocket overview and public/private separation: https://my.okx.com/docs-v5/en/#websocket
- Trades channel: https://my.okx.com/docs-v5/en/#websocket-public-channel-trades-channel
- Order-book channel: https://my.okx.com/docs-v5/en/#websocket-public-channel-order-book-channel
- Funding-rate channel: https://my.okx.com/docs-v5/en/#websocket-public-channel-funding-rate-channel
- Mark-price channel: https://my.okx.com/docs-v5/en/#websocket-public-channel-mark-price-channel
- Instruments channel: https://my.okx.com/docs-v5/en/#websocket-public-channel-instruments-channel
- WebSocket port 8443 retirement notice: https://app.okx.com/docs-v5/log_en/

Verified implementation consequences:
1. Use the public `wss://ws.okx.com/ws/v5/public` endpoint on the default TLS port (443). Do not use `:8443`; OKX's October 2026 changelog says public-internet port 8443 was discontinued on 2026-10-31.
2. Prefer `books` over `books5` for the sequence-audited order-book feed. `books` provides a 400-level initial snapshot and 100 ms incremental updates, with `seqId` and `prevSeqId` for continuity checks. The old `checksum` field is deprecated and fixed at zero; it must not be used as an integrity check. A sequence reset (new `seqId` smaller than `prevSeqId`) is a documented exception and must be recorded distinctly from a gap.
3. `books5` is a lighter five-level snapshot feed, updated when its snapshot changes. It is useful as an optional low-volume comparison feed, but it is not the primary sequence-continuity source.
4. The public `trades` channel may aggregate multiple matches from one taker order at a price/source. Preserve `tradeId`, `count`, `seqId`, `source`, `side`, `px`, `sz` and exchange `ts`; do not describe it as one-message-per-individual-fill. The `trades-all` channel is on the separate `/ws/v5/business` endpoint and is not required for the first minimal pilot.
5. The public `mark-price` channel pushes on changes (documented cadence: 200 ms) and every 10 seconds when unchanged. Preserve `markPx` and exchange `ts`.
6. The public `funding-rate` channel pushes every 30–90 seconds. Preserve `fundingRate`, `settFundingRate`, `settState`, `fundingTime`, `nextFundingTime`, `method`, `formulaType` and exchange `ts`. Predicted rates and settled rates must remain separate.
7. The public `instruments` channel is already used by the repository's existing G0-08 monitor. Reuse its tested parsing/recording patterns where appropriate; do not duplicate its existing bounded capture workflow.

Initial channel decision (subject to smoke-volume measurement):
- Required: `books`, `trades`, `mark-price`, `funding-rate`, `instruments`.
- Optional only if resource budget permits: `books5` as a comparison snapshot.
- All subscriptions are public and unauthenticated. Exact SWAP instrument IDs must be resolved from the live public instruments response before subscribing.

Resource consequence: `books` is substantially larger than `books5`. Do not begin a 30-day VPS capture based on assumptions. First implement a bounded smoke capture on an isolated, disposable runner; measure bytes/event rates per instrument and estimate 24-hour storage with a safety margin. If the five-asset 400-level stream exceeds the approved budget, stop and revise the capture scope rather than silently dropping depth or switching channels.

## 2. Proposed implementation stages

### Stage 0 — feed contract and resource feasibility
1. Verify current official OKX public WebSocket documentation for each proposed channel and exact subscription arguments.
2. Resolve the five exact SWAP instrument IDs from the public instruments endpoint at runtime; archive the raw response and hash.
3. Define a minimum viable feed set: trades, best bid/ask or tickers, bounded order-book depth, mark price, funding-rate/next-funding metadata, and instrument changes. Do not assume every channel has sequence/checksum semantics.
4. Record per-channel event timestamps, receive timestamps, connection ID, raw payload hash, sequence/update IDs and checksum where supplied.
5. Estimate expected bytes/day from a short bounded smoke capture before selecting retention or storage limits.

### Stage 1 — isolated collector and deterministic tests
- One process, one public WebSocket connection where documented subscription limits allow; reconnect with bounded exponential backoff.
- Raw append-only JSONL segments partitioned by UTC date and channel. Preserve exact received text payloads.
- Explicit connection lifecycle, subscribe acknowledgements, heartbeat, reconnect, stale-feed, parser-error, sequence-gap and checksum-failure records.
- No silent sequence-gap repair, deduplication of conflicting messages, interpolation, or timestamp substitution.
- A normalizer reads only finalized raw segments and emits reproducible derived files.
- Tests use synthetic fixtures for malformed messages, duplicate/out-of-order updates, reconnects, missing sequence values, checksum mismatch, stale feed, disk threshold and restart recovery.

### Stage 2 — integrity and storage safeguards
- Per-segment manifest: schema/software commit, config hash, UTC start/end, event counts by channel/instrument, bytes, SHA-256.
- Daily manifest chain references the previous digest. Store manifests separately from raw data.
- Predeclare disk soft/hard thresholds; stop capture safely at the hard threshold. No automatic deletion or overwrite.
- Capture clock synchronization/offset snapshots and host resource measurements.
- Restart recovery must preserve finalized segments and explicitly mark the interruption.

### Stage 3 — bounded non-evaluative smoke capture
- Run a short capture only after offline tests pass.
- Reconcile raw message counts and hashes to normalized records.
- Verify all five instrument mappings and subscription acknowledgements.
- Report channel coverage, sequence/checksum availability, gaps, CPU/RAM/disk, and estimated daily storage.
- A smoke pass proves only collector operation for that interval, not continuous coverage or trading execution.

### Stage 4 — readiness review
Do not begin the 30-day pilot until all eight readiness conditions in the controlling protocol are evidenced, including restart recovery, alerting, storage headroom, clock checks and no trading credentials/permissions.

## 3. Initial safety and resource policy

- Public unauthenticated endpoints only. No API keys, account endpoints, orders, fills, deposits, or capital.
- Five assets only: BTC, ETH, SOL, DOGE, AVAX.
- No full-depth archive subscription by default. Start with the lowest documented depth/rate that can answer the research question; preserve the channel's limitations.
- The existing VPS was last recorded at approximately 1 vCPU and 961 MiB RAM. Treat this as a dated baseline, not current telemetry. Do not start a long-running process until a fresh read-only health/disk check is reviewed.
- Do not push raw market-data segments into Git. Git stores code, tests, configuration templates, manifests, and compact reports only.
- No automatic cleanup, rotation deletion, service installation, firewall changes, or persistent process activation in this stage.

## 4. Acceptance criteria for the collector implementation

1. All channel subscriptions and instrument mappings are verified against current official documentation.
2. Offline deterministic tests pass.
3. Raw payload preservation and SHA-256 manifests reproduce exactly.
4. Reconnects and every detectable sequence/checksum gap are explicit.
5. Clock, disk, memory and process-health records are present.
6. Restart recovery and safe-stop tests pass.
7. A bounded smoke capture reconciles without unexplained message loss.
8. The final readiness report explicitly lists feeds without sequence/checksum support and any limitations.

## 5. Prohibitions and gate boundary

- No strategy signals, simulated entries/exits, paper fills, trade PnL, profitability score, parameter optimization, or strategy selection in this implementation stage.
- No live/test orders, account access, trading credentials, or capital.
- No changes to Phase 3 Gate 0–7 statuses. New prospective evidence may inform a later separately reviewed gate decision; it cannot retroactively prove historical execution facts.
- Do not call a smoke capture a 30-day pilot or a Gate 0 pass.

## 6. Next implementation tasks

Stage 0 feed-contract review and the first collector/test prototype are now recorded in Section 7. Continue in this order:
1. Add immutable configuration/software-revision hashes and clock synchronization/offset snapshots to each capture manifest.
2. Add deterministic restart/recovery tests and daily chained manifest generation.
3. Add storage headroom, safe-stop, process-health and alerting tests.
4. Add independent raw-to-normalized reconciliation.
5. Only after these pass, run a short non-evaluative smoke capture on an ephemeral GitHub runner and measure event/byte rates.
6. Review the measured storage budget and current VPS health before considering any persistent capture.

No sustained capture or 30-day pilot is authorized by this document.


## 7. Initial implementation checkpoint — 2026-12-04

Prototype files:
- `src/okx_public_market_observation_collector.py`
- `src/test_okx_public_market_observation_collector.py`
- `.github/workflows/paper-observation-collector-tests.yml`

Validation:
- GitHub Actions run [47413532440](https://github.com/islamomanpk-boop/okxtester/actions/runs/47413532440) completed SUCCESS on commit `4ae618d432fdf4a0192f73a0bf95e312cbc1beba`.
- Python compilation passed.
- 11 offline contract tests passed, covering subscription construction, exact five-instrument mapping, fail-closed mapping, JSON validation, order-book sequence continuity/gap/reset classification, and raw JSONL byte-limit/hash behavior.
- A documented OKX sequence reset is now recorded separately from a sequence gap; it does not automatically count as a continuity-gap failure.
- The raw segment byte ceiling is enforced for both market messages and connection-gap records.

**Important status:** this is an initial bounded collector prototype, not a capture-readiness pass. No live smoke capture has been run, no VPS process has been started, and no raw market data has been collected. Remaining implementation/readiness items include clock synchronization/offset evidence, durable daily manifest chaining, restart/recovery tests, storage/alerting tests, independent raw-to-normalized reconciliation, and measured feed-volume estimates. Do not start the 30-day pilot or change any Phase 3 gate status.
