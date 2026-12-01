# Prospective Paper Evidence Collector — V1 Build Plan

**Status:** STAGES A–B BOUNDED ENGINEERING VALIDATION PASSED; STAGE C ENGINEERING-COMPLETE AFTER FULL BOOTSTRAP, INDEPENDENT AUDIT AND DETERMINISTIC REPLAY  
**Date:** 2026-12-01  
**Research repository:** `islamomanpk-boop/okxtester`  
**Implementation branch:** `paper-evidence-v1`  
**Base checkpoint:** final handoff commit `a78d074e569cac6a38037daaa1a21d167e9f42dc`

## 1. Objective and boundaries

Build a prospective, append-only evidence path for BTC, ETH, SOL, DOGE and AVAX USDT swaps. Keep raw exchange observations, reconstructed historical signals, simulated paper events and venue-provided paper fills clearly distinct.

- Public market data only in the initial collector.
- No API keys, private/account endpoints, live orders, deposits, production account changes or real-money execution.
- No strategy selection, profitability, win-rate, expectancy, drawdown or live-readiness claim.
- Do not repeat fee/funding audits or start bulk historical L2 downloads.
- Preserve the completed five-phase descriptive research and final handoff. The deferred execution-validation gates are not promoted by this engineering work.
- Runtime evidence stays outside Git. Commit source, tests, protocols and summaries only.
- Keep the private operations repository and self-hosted runner separate from the canonical research repository.

## 2. Stage A — append-only evidence ledger

**Implemented and tested.**

- `src/paper_evidence_ledger_v1.py`
- `tests/test_paper_evidence_ledger_v1.py`

The JSONL ledger enforces monotonic sequence numbers, unique event IDs, UTC event/receipt timestamps, finite JSON and a SHA-256 hash chain. It verifies the full chain on startup. Order lifecycle events require `execution_mode=PAPER`; paper fills require an explicit `MODELLED`, `VENUE_PAPER` or `SYNTHETIC_TEST` basis and reject live/exchange order IDs. The ledger performs no network or exchange actions.

## 3. Stage B — bounded public market capture

**V1 raw capture:** bounded five-minute pilot passed. Its observed byte rate was approximately 6.3 GiB/day, so raw mode is not approved for continuous or scheduled operation.

**V2 compaction:** implemented behind explicit `--compact-market-data`; V1 raw mode remains the default and was not silently changed. The compactor retains confirmed candles, latest ticker snapshots per instrument/exchange-second, and deterministic exact-decimal one-second trade aggregates. Aggregates are transformed observations, not raw tick-level evidence. Pending buckets and duplicate-ID tracking have fail-closed limits.

**V2 bounded VPS pilot:** [workflow run 46611417999](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46611417999) passed capture, ledger verification, resource reporting, artifact upload and notification. Independent full-ledger verification passed. The 30-minute artifact contained 15,894 ledger rows, no reported connection gaps or capture errors, and used about 186 MiB maximum RSS. Available RAM changed from about 525 MiB to 496 MiB; swap use remained negligible.

Observed storage was 24,232,694 bytes in 30 minutes, approximately 1.08 GiB/day—an 82.8% reduction versus V1, but still too large for unattended continuous capture under the 2 GiB ceiling. Therefore:
- no schedule or persistent service is enabled;
- only bounded, justified captures may be run;
- do not delete evidence to make room;
- further ticker/trade reduction, retention/rotation and restart/recovery design are deferred until a concrete evidence need justifies them.

Full measurements and limitations are recorded in `2026-12-01_paper_evidence_pilot_volume_audit_v1.md`.

## 4. Stage C — causal signal event adapter

**Adapter implementation added; focused offline tests passed. Full pinned-snapshot bootstrap and independent artifact audit passed; deterministic full replay is running.**

Controlling protocol: `2026-12-01_causal_signal_adapter_v1_protocol.md`.

Inspected reusable modules on the canonical `price-action-v1` branch:
- `src/price_action_signals.py`: existing 15m OHLC signal flags; ATR14 is used internally for zone sizing and displacement definitions.
- `src/price_action_structure.py`: indicator-free higher-timeframe structure and BOS with explicit availability timestamps.
- `src/signal_dataset_builder.py`: historical builder reads the legacy indicators directory and attaches a separate Model B indicator-assisted regime; do not call it wholesale for prospective bootstrap.
- `src/trade_candidate_engine.py`: Model A trend-only candidate generator; it excludes SIDEWAYS/NO_TREND. Do not use it in this generic signal adapter.

Implementation: `src/causal_signal_adapter_v1.py`; tests: `tests/test_causal_signal_adapter_v1.py`; CI run [46619643510](https://github.com/islamomanpk-boop/okxtester/actions/runs/46619643510) passed 20/20 tests. The one-shot GitHub-hosted bootstrap completed successfully: 576,664 signal events across five assets, 37,941 complete 15m bars, 2,370 4h bars and 394 daily bars per asset. The full 847,437,004-byte ledger was independently streamed and checked: schema, contiguous sequence, unique event IDs, all SHA-256 links, signal-only event types, historical origin, execution mode, availability timestamps, no future higher-timeframe context, per-asset counts and source manifest hash all passed. The artifact is 64,226,624 bytes compressed. A second full run completed in [workflow 46621379428](https://github.com/islamomanpk-boop/okxtester/actions/runs/46621379428): `DETERMINISTIC_REPLAY_PASS`; 576,664 events compared; signal counts and ordered event IDs/payloads matched; receipt times and hash chains were excluded from the deterministic projection. The adapter bootstraps only from the existing five-asset 1m snapshot after exact path, row-count, coverage and SHA-256 checks. It must derive complete UTC-aligned 15m/4h/1d bars without forward-fill, reuse the existing detectors unchanged, record signal-candle time separately from signal-available time, and backward-align higher-timeframe structure. It emits raw `signal` events only—not candidates, orders, fills, stops, targets or PnL. No Model B regime, EMA filter or trend-direction permission is attached.

The protocol lists fail-closed tests and acceptance criteria. A passing adapter does not pass Phase 3 Gate 0–7 and does not establish trading performance.

## 5. Stage D — frozen paper-order protocol

**Protocol design is the next task; simulated orders remain blocked until its rules are frozen and reviewed.**

A separate versioned contract must freeze candidate eligibility, repeated-signal handling, activation/expiry, order type, stop/target geometry, gap and same-candle ambiguity, fill basis/model, and fee/funding treatment. The adapter must not invent these rules. No simulated order or paper fill is authorized until this protocol is reviewed and accepted.

## 6. Stage E — persistent operations

**Not started; continuous service remains disabled.**

Before considering a persistent service, require lower storage use, explicit retention/rotation, restart/recovery verification, one-writer protection, disk-cap stop/alert behavior and NTFY health reporting. Never stop or replace the existing GitHub runner.

## 7. Overall disposition

- Stage A: implemented; ledger tests passed.
- Stage B: bounded V1 and V2 capture validated; continuous capture blocked by measured storage rate.
- Stage C: engineering-complete for its frozen adapter scope; focused offline tests, full pinned-source bootstrap, independent artifact audit and deterministic full replay all passed (576,664 ordered events matched).
- Stage D: not started; no simulated orders or fills.
- Stage E: not started; no persistent collector service.

A successful workflow or hash-chain check is engineering evidence only. It is not a research-gate pass, a strategy result, proof of fills, profitability or live readiness.
