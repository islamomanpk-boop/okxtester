# Paper Observation V1 — Prospective Capture Protocol

**Status:** Approved scope; protocol frozen before prospective capture  
**Protocol version:** V1  
**Canonical repository:** `islamomanpk-boop/okxtester`  
**Branch:** `paper-observation-v1`  
**Date frozen:** 2026-12-02  
**Authority:** User explicitly authorized starting the paper-observation programme. This authorizes research-only design and prospective public-market-data observation. It does not authorize live orders, capital deployment, private account access, or exchange credentials.

## 1. Purpose and boundary

The purpose is to create a new, prospective evidence stream that can later support a carefully bounded assessment of whether a frozen research hypothesis behaves consistently in live market conditions.

This is not a historical backtest, not proof of profitability, and not a live trading system. It cannot retroactively repair missing historical fills, account fee tiers, historical stop configuration, or historical funding-assessment provenance. Existing Gate 0–7 statuses remain unchanged unless a separate evidence-backed gate decision is approved.

**Initial programme stage:** market observation and capture-readiness. No strategy has been selected or accepted. Therefore, the programme must not emit simulated entries/exits, paper fills, trade PnL, or a strategy score until a separate strategy specification is frozen and independently checked against the existing research record.

## 2. Research question

Can the project capture a continuous, auditable prospective record of the public OKX swap market inputs needed to evaluate a predeclared hypothesis later, while preserving event timing, source provenance, gaps, and uncertainty?

The first stage tests data capture integrity and operational feasibility—not trading performance.

## 3. Population and scope

- Venue: OKX public market-data interfaces only.
- Instruments: the existing five-asset universe — BTC, ETH, SOL, DOGE, and AVAX swaps.
- Exact instrument IDs and contract metadata must be resolved from the exchange's effective instrument-instrumentation response at capture start and archived with timestamps. Do not infer IDs from asset symbols.
- Initial observation horizon: 30 consecutive calendar days after the capture system passes its readiness checks and an explicit start record is committed. A period with material capture failure is not silently counted as complete.
- Data types, where available from documented public feeds: trades, best bid/ask, bounded order-book depth with sequence/update identifiers, mark/index prices, funding rate/next-funding metadata, instrument metadata, and exchange event timestamps.
- No account-specific/private endpoints, credentials, user data, deposits, orders, or fills.

## 4. Capture contract

For every received message, preserve:
- exact raw exchange payload bytes or an explicitly documented lossless representation;
- venue, channel, instrument ID, and schema/version where known;
- exchange event timestamp(s), local UTC receive timestamp, and monotonic receive sequence;
- connection/session identifier, reconnect count, and source endpoint;
- exchange sequence/update identifiers and checksum where supplied;
- parser version and capture software commit;
- explicit parse outcome and error details.

Capture must preserve original events before normalization. Normalized tables are derived outputs and must be reproducible from the raw archive. Never fabricate missing events, bridge sequence gaps, silently deduplicate conflicting messages, or replace exchange timestamps with local timestamps.

## 5. Integrity, immutability, and outage handling

- Write append-only, time-partitioned raw event segments.
- Produce a manifest for each segment with start/end receive times, event counts by channel/instrument, byte size, software commit, and SHA-256 digest.
- Chain manifests by recording the preceding manifest digest; publish daily manifest digests to the canonical Git record without committing bulky raw market data or secrets.
- Keep raw segments read-only after finalization. Corrections create a new version and preserve the original.
- Record every disconnect, reconnect, sequence gap, checksum failure, clock-health warning, parser error, disk-pressure event, and dropped-message indication.
- Any interval with unresolved continuity or clock integrity is marked invalid/incomplete for the affected feed. Do not interpolate it.
- Monitor disk capacity and process health. Stop capture safely before storage exhaustion; never delete older evidence automatically.
- If a feed does not provide sequence/checksum semantics, explicitly mark that limitation; do not describe the feed as sequence-verified.

## 6. Clock and event-time safeguards

- Store timestamps in UTC.
- Record both exchange event time and local receive time; retain original precision.
- Record host clock synchronization status and offset/uncertainty snapshots.
- Use monotonic time for local ordering and latency diagnostics; do not assume exchange and local clocks are identical.
- A signal, if later introduced, may use only data received by its decision timestamp. Late-arriving data must not be backfilled into the information set that was available at that time.
- Candle-derived features may use only complete bars whose close time has passed and whose receipt is recorded. Gaps remain gaps.

## 7. Strategy and paper-trade firewall

No strategy is currently selected. Before any hypothetical trade generation, a separate immutable strategy card must specify:
- exact signal definitions and input fields;
- decision timestamp and bar-completion rules;
- eligible instruments and session conditions;
- entry order type and conservative fill assumptions;
- spread, fees, funding, slippage, latency, partial-fill, cancellation, and stop/target assumptions;
- sizing and risk limits for the simulation;
- treatment of missing/stale data and ambiguous intrabar paths;
- version/hash, test fixtures, and predeclared evaluation criteria.

The strategy card must be frozen before prospective outcomes are inspected. Strategy changes create a new version and a new evaluation cohort; old records remain intact. No optimization or parameter sweep is permitted in this programme's initial observation stage.

Paper fills must be explicitly labelled simulated. They must never be represented as exchange fills. A trade cannot be marked filled merely because an OHLC candle touched a price. If conservative executable bid/ask/depth evidence is unavailable, the event is recorded as unfilled or indeterminate under the frozen rule.

## 8. Readiness gates before capture starts

Capture may start only after all of the following are demonstrated and archived:
1. Public feed documentation and exact instrument mapping reviewed.
2. Reconnect, resubscribe, sequence-gap, checksum, stale-feed, and malformed-message tests pass.
3. Raw append-only persistence and SHA-256 manifest generation pass.
4. Clock health and dual timestamp capture are verified.
5. Disk limits, safe shutdown, restart recovery, and alerting are tested.
6. A short non-evaluative smoke capture is reconciled from raw messages to normalized outputs with no unexplained loss.
7. No private credentials or trading permissions are present in the capture environment.
8. The capture start timestamp, software commit, configuration hash, and instrument metadata snapshot are frozen in a start manifest.

Until these conditions pass, status is **DESIGN / IMPLEMENTATION ONLY — NOT CAPTURING**.

## 9. Initial success and stopping criteria

The 30-day pilot is considered operationally usable only if:
- all five instruments have documented mapping and feed coverage;
- every expected connection interruption is recorded and recovery is tested;
- all raw segments have verifiable digests and linked manifests;
- no unexplained loss, silent gap bridging, or timestamp substitution is found;
- invalid intervals are explicitly quantified by instrument and feed;
- storage and process health remain within predeclared safe limits.

The pilot is inconclusive, not a pass, if critical feeds lack reliable continuity or if capture integrity cannot be established. Stop safely for repeated checksum/sequence failures, clock instability, storage risk, undocumented schema changes, or any indication that trading credentials/orders are enabled.

At day 30, close the operational pilot with coverage, gap, latency, integrity, and resource summaries. Do not infer strategy profitability. Any extension, strategy activation, or simulated trading evaluation requires a new written decision/protocol.

## 10. Required outputs

- Frozen protocol and configuration hash.
- Instrument mapping and public-feed schema snapshots.
- Raw immutable event segments in a suitable private/operational store (not Git).
- Per-segment and daily chained SHA-256 manifests.
- Capture health, reconnect, sequence-gap, checksum, clock, and storage logs.
- Reproducible normalized data outputs and independent reconciliation tests.
- A day-30 closeout with coverage, failure rates, limitations, and a decision to accept, revise, or stop.

## 11. Explicit prohibitions

- No live or test orders, no capital, no deposits, no API trading permissions.
- No account-specific/private endpoints or credentials.
- No unattended strategy selection or rule mutation.
- No backdating prospective data or presenting it as historical evidence.
- No claim of profitability, execution-grade historical replay, or live readiness from this programme.
- No changes to the existing Phase 3 Gate 0–7 statuses by virtue of starting observation.

## 12. Immediate next action

Implement and test the public-data capture harness and its integrity controls on an isolated branch. Do not start a continuous capture process until the readiness gates in Section 8 are evidenced and the exact capture environment is known. The assistant must not claim VPS access or a running process unless an actual supported workflow confirms it.
