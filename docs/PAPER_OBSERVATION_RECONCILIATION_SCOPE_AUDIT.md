# Paper Observation — Reconciliation Scope Audit

Date: 2026-12-07  
Branch: `paper-observation-v2`

## Genuine capture evidence

The bounded public-only smoke segment captured on 2026-12-07 was independently reviewed:
- 7,580 JSONL records; existing raw hash / metadata reconciliation returned zero issues.
- Five REST instrument baselines: all raw hashes valid, API code `0`, and `inst_id`, raw `data[0].instId`, and normalized `instrument.instId` agree.
- The complete normalized `instrument` object matched the parsed raw REST `data[0]` object in the separate read-only audit.
- Market-data raw hash counts matched persisted record counts: books 1,153; trades 5,809; mark-price 585; funding-rate 5.
- The schema inventory observed channel-specific raw fields and types; it did not independently validate every field before this enhancement.

These are bounded-segment findings only, not sustained observation readiness.

## Reconciliation contract

The reconciler verifies:
- required raw payload presence, exact UTF-8 SHA-256, JSON parsing, and object shape;
- REST baseline API success, one-row response shape, expected instrument ID, and exact equality of normalized `instrument` to the raw response row;
- WebSocket control-event linkage and connection ID;
- per-channel required row structure and stable field types, while allowing additional exchange fields;
- normalized `inst_id`, `exchange_ts`, `channel`, and `action` linkage to raw market-data rows;
- book sequence status by independently replaying the captured book rows in file order;
- invalid JSONL lines and non-object JSONL records.

The channel schemas are minimum structural contracts, not exhaustive allow-lists. Full exchange rows remain in `raw_payload`; the collector does not create separate normalized columns for every price, size, trade ID, bid/ask level, or funding field.

## Remaining limitations

- A bounded smoke sample cannot prove long-duration feed continuity or production stability.
- Funding-rate observations are sparse and depend on the public feed cadence; five records are not statistical coverage.
- The stateless single-record matching contract does not constitute a full independent reconstruction of every exchange payload or all collector runtime state.
- Disk-pressure, forced-kill recovery, active watchdog, alerting, and sustained-observation gates remain separate and open.

## Readiness interpretation

Status remains **PARTIAL**. The genuine smoke segment supports raw integrity, REST baseline consistency, and observed channel schema checks. It does not authorize a sustained pilot, paper execution, strategy activation, or trading.

No new capture, network connection, account access, order, or persistent service is initiated by this audit.
