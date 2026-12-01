# Causal Signal Adapter V1 — Full Snapshot Bootstrap Closeout

**Date:** 2026-12-01  
**Status:** STAGE C ENGINEERING VALIDATION PASSED; DETERMINISTIC REPLAY PASSED; FORMAL CLOSEOUT RECORDED  
**Branch:** `paper-evidence-v1`  
**Workflow run:** [46620010589](https://github.com/islamomanpk-boop/okxtester/actions/runs/46620010589)

## 1. Scope and source provenance

The one-shot GitHub-hosted workflow completed against the pinned, existing 1m source snapshot. All five source SHA-256 values matched the approved manifest; row counts and exact per-asset first/last timestamps matched the frozen protocol. The common five-asset overlap was 569,125 minute rows from 2025-10-20 08:50 UTC through 2026-11-19 14:14 UTC.

Source manifest SHA-256:
`b62d32446febbc7ffdd4a5ff00e0206b748cff0fad6b4f6412316c7fe16ab738`

The source files were not changed or downloaded. The adapter used the existing 1m data only.

## 2. Completed aggregation

For each of BTC, ETH, SOL, DOGE and AVAX, the adapter built:
- 37,941 complete UTC-aligned 15m bars;
- 2,370 complete UTC-aligned 4h bars;
- 394 complete UTC-aligned 1d bars.

Partial leading/trailing bars were excluded. No gaps were filled. ATR14 uses the same Wilder-style EWM formula and warm-up settings as the existing `signal_dataset_builder.py`.

## 3. Signal evidence output

The bootstrap emitted 576,664 signal events. Every row is a `signal` event with `event_origin=HISTORICAL_BOOTSTRAP` and `execution_mode=NONE`. The counts are descriptive detector-flag occurrences, not trades, candidate entries, or performance results.

| Asset | Signal events |
|---|---:|
| BTC | 115,645 |
| ETH | 114,384 |
| SOL | 115,283 |
| DOGE | 115,343 |
| AVAX | 116,009 |
| **Total** | **576,664** |

All 14 detector flag families were preserved. No candidate selection, order intent, simulated order, fill, stop, target or PnL was created.

## 4. Integrity and independent artifact audit

GitHub workflow completed successfully, including its independent ledger verification and artifact upload. Artifact:
- Name: `causal-signal-bootstrap-v1`
- Size: 64,226,624 bytes compressed
- Artifact SHA-256: `eb18ce518c3ad9e73bcdccec744a3620b3856e0b8a09d64abbc88b4a98c0be47`
- Ledger: 576,664 JSONL rows; 847,437,004 bytes
- Ledger head hash: `969bbab2241a697da5b21a76c92f7f4a3713a93236227d10bc0e785757311ce9`

A separate local streaming audit of the downloaded artifact independently checked every row:
- JSONL newline and schema validity;
- contiguous sequence numbers;
- unique event IDs;
- every previous-hash link and every SHA-256 event hash;
- exactly 576,664 `signal` rows and no other event type;
- correct historical-bootstrap origin and execution mode;
- signal availability equals 15m candle open plus 15 minutes;
- event timestamp equals signal availability timestamp;
- matched 4h and 1d context never comes from a future availability timestamp;
- per-asset counts match the summary;
- source manifest hash recomputes exactly.

All checks passed with zero detected errors. The independently recomputed ledger head hash and manifest hash matched the workflow summary.

## 5. Remaining validation before Stage C close

A second full bootstrap completed successfully in workflow [46621379428](https://github.com/islamomanpk-boop/okxtester/actions/runs/46621379428). The workflow compared 576,664 ordered event projections. `DETERMINISTIC_REPLAY_PASS`; signal counts matched; ordered event IDs and payloads matched; receipt timestamps and hash chains were correctly excluded because they depend on processing time. The source-manifest SHA-256 matched the first run.

The existing detector definitions have not been modified. This bootstrap is reconstructed historical signal evidence, not prospective live-observed signals. It does not validate breakout lifecycle logic, candidate eligibility, paper order rules, execution, profitability or Phase 3 Gate 0–7.

## 6. Disposition

- Full five-asset source verification: PASS.
- UTC 15m/4h/1d aggregation and signal reconstruction: PASS.
- Full ledger hash-chain integrity: PASS.
- Independent artifact semantic/integrity audit: PASS.
- Deterministic replay: PASS — 576,664 events compared; ordered event IDs and payloads matched.
- Stage C engineering closeout: PASS for the frozen adapter scope. This closes only the adapter build/reproducibility task, not Phase 3 execution gates or paper-order validation.
- Stage D paper-order protocol: NOT STARTED; no orders/fills permitted.
- Stage E continuous capture: DISABLED.


## 7. Deterministic replay evidence

- Workflow: [46621379428](https://github.com/islamomanpk-boop/okxtester/actions/runs/46621379428)
- Result: `DETERMINISTIC_REPLAY_PASS`
- Compared events: 576,664
- Source manifest SHA-256: `b62d32446febbc7ffdd4a5ff00e0206b748cff0fad6b4f6412316c7fe16ab738`
- Signal counts match: true
- Ordered event IDs and payloads match: true
- Receipt times and hash chains excluded from projection comparison: true
- All nine workflow steps completed successfully; independent ledger verification and artifact upload succeeded.

Stage C is therefore engineering-complete within its frozen scope. The next stage is a separate paper-order protocol design and review. No simulated orders/fills are authorized by this closeout.
