# Prospective Paper Evidence Collector — V1 Build Plan

**Status:** V1 PILOT PASSED; V2 COMPACTOR MODULE TESTED; CAPTURE INTEGRATION AND 30-MINUTE PILOT OPEN  
**Date:** 2026-12-01  
**Research repository:** `islamomanpk-boop/okxtester`  
**Implementation branch:** `paper-evidence-v1`  
**Base checkpoint:** final handoff commit `a78d074e569cac6a38037daaa1a21d167e9f42dc`

## 1. Objective

Create a prospective, append-only evidence system for the five existing OKX USDT swap instruments:

- BTC-USDT-SWAP
- ETH-USDT-SWAP
- SOL-USDT-SWAP
- DOGE-USDT-SWAP
- AVAX-USDT-SWAP

The system records market observations, signal availability, simulated order intents and state transitions, explicitly labelled paper fills, fees/funding observations, instrument metadata and collector health. It must preserve the distinction between raw exchange observations, modelled paper events and verified venue-provided paper fills.

## 2. Safety and research boundaries

- Public market-data endpoints and public WebSocket channels only for the initial collector.
- No private/account endpoints, API keys, deposits, live orders, or production account changes.
- No real-money execution.
- A `paper_fill` is never described as an exchange fill unless a venue explicitly supplies that paper-fill record; every record must state its fill basis.
- No strategy selection, profitability claim, win rate, expectancy, drawdown or live-readiness claim is authorized by this collector.
- Do not repeat fee/funding audits or initiate bulk historical L2 downloads.
- Preserve the completed five-phase descriptive research and final handoff.
- Keep all raw runtime evidence on the VPS, outside Git. Commit source code, schemas, tests and documentation only.
- One writer per ledger file. Use daily file rotation and verify the full hash chain on restart.
- Initial storage ceiling: 2 GiB for the collector. At the ceiling, stop capture and notify; do not silently delete or overwrite evidence.
- Keep the existing self-hosted GitHub runner and its private operations repository separate from research code.

## 3. Infrastructure check — passed 2026-12-01

Read-only VPS health workflow run [46602408016](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46602408016) completed successfully on runner `ubuntu-s-1vcpu-1gb-blr1`.

Observed:
- Disk: 24 GiB total, 5.8 GiB used, 18 GiB available (25% used).
- Memory: 961 MiB total, 549 MiB available; no swap.
- Load average: 0.00 / 0.00 / 0.00.
- Existing SQLite OHLCV database: 422,957,056 bytes.
- The prior `download_okx.py` process was not running at check time.
- The health workflow and NTFY notification both succeeded.

No process was stopped, no files were deleted, and no historical download was started.

## 4. Implementation stages

### Stage A — event ledger foundation

Implemented in this branch:
- `src/paper_evidence_ledger_v1.py`
- `tests/test_paper_evidence_ledger_v1.py`

Contract:
- JSONL append-only event records.
- Monotonic sequence number and unique event ID.
- UTC event and receipt timestamps.
- SHA-256 hash chain with a genesis hash.
- Full-ledger verification on startup.
- Finite JSON only; malformed or incomplete records fail closed.
- Order intent/state and paper-fill events must explicitly declare `execution_mode=PAPER`.
- Paper fills must disclose `MODELLED`, `VENUE_PAPER`, or `SYNTHETIC_TEST` fill basis.
- Live/exchange order identifiers are rejected from paper-fill records.
- The ledger module itself performs no network or exchange actions.

### Stage B — bounded public market capture

V1 implementation and five-minute pilot completed successfully. The final capture summary reported 16 subscription acknowledgements, 1,563 1m candle events, 9,281 ticker snapshots, 9,927 trade snapshots, zero connection gaps in the final capture, and no errors. All 19 offline tests passed; the 20,841-row ledger passed full SHA-256 chain verification. See [pilot volume audit](2026-12-01_paper_evidence_pilot_volume_audit_v1.md).

**Important:** the uncompressed ledger reached 23,465,178 bytes in five minutes (about 6.3 GiB/day at that observed rate). The 2 GiB ceiling would be reached in roughly 7.6 hours. Therefore the current all-events capture is not approved for scheduled or continuous operation. Storage-efficient V2 is required before a longer pilot.

V2 compactor module now exists as `src/okx_paper_event_compactor_v1.py` and is wired into `src/okx_paper_market_capture_v1.py` behind the explicit `--compact-market-data` flag. Raw V1 remains the default. Twelve focused V2 tests pass, including routing through the capture ledger, hash-chain verification, out-of-order ticker updates, exact decimal arithmetic, and fail-closed memory limits. It retains confirmed candles, samples the latest ticker per instrument/exchange-second, and creates exact-decimal one-second trade aggregates with deterministic ordering and source-message hashes. These aggregates are explicitly not raw tick-level evidence.

A bounded 30-minute compact V2 VPS pilot is now running in the private operations repository: [workflow run 46611417999](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46611417999). It uses an isolated output directory, a 2 GiB hard stop, preflight tests, resource reporting, ledger verification, artifact upload and NTFY notification. It is a one-time bounded run, not a recurring service.\n\nStill required after this pilot:
- Integrate the compactor into a separate V2 capture path without changing the V1 baseline.
- Preserve connection/subscription/heartbeat/gap records and instrument metadata; preserve raw-message hashes and receipt timestamps for retained/aggregated observations.
- Record sampling/aggregation configuration and all observed/compacted/duplicate/invalid counts in the final summary.
- Bound pending in-memory buckets and duplicate-ID tracking for the 30-minute pilot.
- Add tests for late/out-of-order messages and reconnect-gap handling in the integrated capture path.
- Run a bounded 30-minute V2 pilot, verify the full ledger, inspect memory/disk use and calculate a conservative daily storage estimate.
- Keep the 2 GiB hard stop; do not schedule continuous capture until the pilot and restart/recovery tests pass.
- No order-book depth capture in this initial V2 path.

### Stage C — causal signal event adapter

- Bootstrap only from an existing local data snapshot after manifest/hash and timestamp coverage checks.
- Derive 15m, 4h and 1d bars from completed 1m data with strict UTC boundaries and no forward-fill.
- Reuse the existing OHLC-only price-structure and signal modules.
- Record signal candle time separately from signal-available time.
- Reject future higher-timeframe information.
- Preserve the distinction between raw signal events and trade candidates.
- Do not change or optimize signal definitions based on prospective outcomes.

### Stage D — frozen paper-order protocol

Do not create simulated orders until a separate, versioned contract freezes:
- candidate eligibility and duplicate/repeated-signal handling;
- entry activation time and order type;
- stop/target geometry and cancellation/expiry;
- gap and same-candle ambiguity handling;
- paper fill model and its evidence label;
- fee/funding application and censoring rules.

The existing historical work does not select a profitable strategy or a unique paper-order contract. The collector must not invent one.

### Stage E — operations

- Runtime data stays under a dedicated path such as `~/okx_paper_evidence_v1/`, separate from historical market-data files and Git checkouts.
- Use a single-writer service, daily JSONL rotation, disk-cap guard, integrity verification and NTFY health summaries.
- Install as a persistent service only after bounded capture and restart/recovery tests pass.
- Never stop or replace the GitHub Actions runner.

## 5. Acceptance criteria

1. V1 raw mode retains complete observed market payloads with hashes and receipt timestamps. V2 compact mode retains every confirmed candle, selected ticker snapshots and deterministic trade aggregates with source-message hashes and receipt timestamps; V2 aggregates are not represented as raw tick-level records.
2. Subscription and connection gaps are explicit; reconnects never silently bridge missing intervals.
3. Candle close confirmation is required before a candle becomes signal input.
4. Signal availability is never earlier than the close of all required input bars.
5. Higher-timeframe joins are backward-only and checked.
6. Every paper order lifecycle event is explicitly PAPER.
7. Every paper fill discloses its evidence basis; no modelled fill is labelled an actual exchange fill.
8. Restart resumes sequence and hash chain without overwriting prior events.
9. Tampering, duplicate IDs, invalid timestamps, non-finite values and truncated final lines fail closed.
10. Disk cap stops capture safely and produces an alert.
11. No live-order or account endpoint exists in the initial collector code.

## 6. Current disposition

- Stage A ledger foundation: implemented and covered by tests.
- Stage B V1 public WebSocket capture: bounded five-minute pilot passed; the hash-chained evidence artifact was uploaded and verified.
- Stage B V2 compaction and opt-in capture integration: implemented; 12/12 focused tests and GitHub-hosted ledger CI passed. The bounded 30-minute VPS pilot passed, including ledger integrity and resource checks. Measured storage remains approximately 1.08 GiB/day, so continuous or scheduled capture remains blocked pending further reduction and retention/rotation policy.
- Stage C causal signal adapter: not started.
- Stage D frozen paper-order protocol: not started; no simulated orders or fills are authorized yet.
- Stage E persistent service: not started; do not install a continuous service at this stage.

The pilot is valid evidence of a working public-data capture path, not proof of a production-ready collector or trading system. Existing completed five-phase descriptive research remains closed.


## V2 pilot disposition — 2026-12-01

- Successful 30-minute VPS capture; 15,894 ledger records; 0 capture errors and 0 reported connection gaps.
- Independent full-file hash-chain verification passed.
- 82.8% lower byte rate than the V1 pilot, but estimated 1.08 GiB/day remains unsuitable for unattended continuous collection on the current VPS.
- V2 bounded capture is validated as a one-shot research evidence mechanism. No recurring service is enabled.
- Next engineering priority: assess research value versus storage cost for ticker/trade capture; add explicit retention/rotation and restart/recovery design before considering any persistent collector.
- Paper trading has not started: no causal signal adapter, frozen paper-order protocol, simulated orders or modelled fills are present yet.
