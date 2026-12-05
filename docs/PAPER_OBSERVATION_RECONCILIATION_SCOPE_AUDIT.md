# Paper Observation — Reconciliation Scope Audit

Date: 2026-12-05  
Branch: `paper-observation-v2`

## Finding

The current raw reconciliation helper is a **metadata-linkage and raw-integrity check**, not a complete independent reconstruction of every normalized market-data field.

For each JSONL record it:
- requires a text `raw_payload`;
- verifies `raw_sha256` against the exact UTF-8 payload text;
- parses the payload as a JSON object;
- for `market_data` records, finds a raw data row matching normalized `inst_id` and `exchange_ts`;
- checks normalized `channel` and `action` against the raw envelope.

## Explicit limitations

- The collector preserves the complete WebSocket message in `raw_payload`; it does not currently materialize every raw row field as a separate normalized field.
- Therefore the helper cannot compare normalized price, size, trade ID, bid/ask levels, funding rate, or other row values field-by-field: those values are not separately represented in the normalized record.
- `book_sequence_status` is derived from collector state and cannot be independently validated by the present stateless helper.
- Existing tests use synthetic payloads. No genuine captured JSONL segment has yet been independently reconciled.
- REST instrument-baseline records have raw hashes, but the current market-data-specific row reconciliation does not independently compare their parsed `instrument` object to the raw REST response.

## Readiness interpretation

Status: **PARTIAL — offline contract tests pass; real-segment validation remains blocked by the absence of a genuine capture.**

This is not evidence of corrupted data. It is a boundary on what the current audit proves. Do not describe this gate as full raw-to-normalized field reconciliation.

## Safe next validation

1. Preserve this scope boundary in the readiness record.
2. After the separately authorized bounded smoke capture, run the read-only reconciler against the resulting genuine JSONL segment.
3. Review its findings and the raw record schema before deciding whether a broader field-level normalized schema is needed.
4. Do not start sustained capture or a 30-day pilot based solely on synthetic tests.

No capture, network connection, deletion, or persistent service was started by this audit.
