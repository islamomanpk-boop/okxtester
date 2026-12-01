# Phase 3 Gate 0 targeted provenance decision — G0-07 / G0-09

**Date:** 2026-12-01  
**Canonical ref:** `islamomanpk-boop/okxtester@price-action-v1`  
**Status:** EVIDENCE REVIEW COMPLETE; FORMAL GATE STATUS UNCHANGED

## 1. G0-07 — historical L2 continuity and replay

### Evidence confirmed
- The existing bounded archive work includes nine selected 5000-level archive-days across the five assets and expanded timestamp-order review of 776,187 records, with no timestamp regressions or duplicate adjacent timestamps in that sample.
- Additional BTC and AVAX daily-boundary samples showed one-second file-boundary gaps and non-identical replayed book states. These do not prove data loss because legitimate market changes can occur during the gap.
- The historical files examined did not expose usable sequence IDs/checksums. Therefore continuity cannot be certified from sequence linkage.
- OKX's current public WebSocket documentation distinguishes snapshot and incremental channels, says incremental channels send changes, and describes heartbeat/no-depth-update behavior. OKX's 2026-06-23 changelog says the checksum field on `books`, `books-l2-tbt` and `books50-l2-tbt` is deprecated/fixed to zero and directs clients to `seqId/prevSeqId` for continuity validation. This is useful current protocol guidance, but it cannot retroactively add sequence IDs to old archive files.
- The historical empty-side/no-op replay interpretation remains provisional. The reviewed public documentation does not establish an authoritative semantic guarantee for the particular historical archive format.

### Decision
Do not download more large archive-days merely to repeat the same continuity question. The current evidence is sufficient to state the limitation precisely, not to claim execution-grade replay.

For the existing Phase 3 OHLC research, retain the L2 work as bounded corroboration only. If an execution-grade order-book replay is ever required, it needs an archive with sequence continuity and documented update semantics (or a source that supplies equivalent verifiable integrity metadata). Until then, do not claim queue position, historical depth continuity, or executable fill reconstruction.

## 2. G0-09 — stop trigger and funding assessment provenance

### Stop trigger
- OKX's current API documentation defines `last`, `index`, and `mark` trigger-price types for attached TP/SL fields, with `last` as the documented default when the type is omitted.
- The documentation exposes the configured trigger-price-type field in order/algo-order records. This supports a narrow retrieval route if a relevant historical account order/algo-order record is available.
- Public market-price series and candle crossings cannot establish which trigger type a particular account order used. The currently audited trade-history export does not establish this field.

### Funding mark/time
- The five-asset funding integration and 5,940-event minute-mark proxy coverage work are already complete. Do not repeat them.
- The remaining issue is exact exchange assessment mark and settlement timestamp provenance, not event coverage. The minute-mark proxy must remain labelled as a proxy.

### Decision
No additional public-market-data sweep can prove an account-specific historical stop trigger setting. Do not request credentials, deposits, or a duplicate generic trade-history export. If the user later has an order/algo-order history export containing trigger fields, inspect only the relevant fields locally and keep identifiers private. Otherwise carry last/index/mark as explicit sensitivity scenarios and mark the historical account setting unavailable.

For funding, preserve the existing minute-mark proxy and record exact assessment mark/time as unavailable unless an authoritative settlement record/source is obtained. Do not convert proxy evidence into exact provenance.

## 3. Gate and scope disposition

- G0-07 remains OPEN for execution-grade historical L2 continuity/replay semantics.
- G0-09 remains OPEN for historical account stop trigger and exact funding assessment provenance.
- G0-03 remains OPEN/PARTIAL only for exact settlement mark/time provenance.
- G0-08 remains materiality-only; no repeat fee or parameter probes.
- Gate 0 remains CONDITIONAL HOLD; Gate 1 remains COMPLETE; Gates 2+ remain not formally closed.
- Existing Phase 3 OHLC descriptive findings remain valid within their stated assumptions. They are not execution-grade fills or strategy profitability evidence.

## 4. Proposed efficient closure route

The project should not spend more time collecting repetitive public candles or bulk historical L2 samples. The remaining choice is a scope decision:

1. Keep G0-07/G0-09 open and prohibit execution-grade claims/backtests until authoritative account/archive evidence becomes available; or
2. Explicitly accept these items as permanent limitations for a **research-only Phase 3 scope**, while preserving the prohibition on claims of verified historical fills, queue position, exact account trigger type, or exact funding assessment mark/time.

This addendum does not make that acceptance decision on the user's behalf and does not silently change any gate status.
