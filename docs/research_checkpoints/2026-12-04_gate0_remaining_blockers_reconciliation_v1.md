# Gate 0 Remaining Blockers — Evidence Reconciliation
**Date:** 2026-12-04  
**Canonical repository:** `islamomanpk-boop/okxtester`  
**Branch:** `price-action-v1`  
**Supporting evidence:** `islamomanpk-boop/okxtester_private@main`  
**Purpose:** Record the latest read-only reconciliation of G0-03, G0-07, G0-08 and G0-09. This checkpoint supplements, and does not silently replace, the 2026-11-30 Gate 0 reconciliation.

## Executive decision

**Gate 0 remains CONDITIONAL HOLD.** G0-03, G0-07, G0-08 and G0-09 remain OPEN. Gate 1 remains COMPLETE. Gate 2 is OPEN / NOT FORMALLY COMPLETE; Gates 3–4 are OPEN; Gate 5 is PARTIAL / OPEN; Gate 6 is NOT AUTHORIZED; Gate 7 is NOT STARTED. The full execution-validated extension remains DEFERRED.

No strategy selection, strategy PnL conclusion, execution-grade claim, live trading, order placement, collector activation, or PR merge is authorized by this checkpoint.

## Item status and closure conditions

| Item | Current disposition | Evidence established | Still required for closure |
|---|---|---|---|
| G0-03 — funding integration and assessment price/time | **OPEN** (integration subtask passed) | Real-input funding contract integration passed for 5,940 events across BTC, ETH, SOL, DOGE and AVAX. Each of 5,940 expected events had exactly one containing 1m mark-price candle. OKX Account Bills API documents `px` as mark price for funding subtypes 173/174. | Establish the exact per-contract assessment mark/time, or formally define and approve a bounded proxy treatment with its limitations. The user-facing CSV `Filled Price` → API `px` mapping remains unproven. Bill `ts` is balance-update completion time, not exact assessment instant. |
| G0-07 — historical L2 continuity and stop execution realism | **OPEN** | Sampled historical daily archive boundaries for BTC and AVAX showed 1,000ms gaps and non-identical book values/states. Historical sample records lacked usable sequence IDs/checksums. Public documentation reviewed did not establish historical daily archive continuity guarantees, empty-side semantics, or maximum inter-record gap. | Obtain authoritative clarification or an approved bounded evidence standard for archive continuity/replay semantics. Separately establish account-specific historical stop trigger configuration and execution evidence before making execution-grade claims. |
| G0-08 — fees and effective-dated instrument metadata | **OPEN** | Existing Main-account export: 9,630 rows, coverage 2026-08-27 to 2026-09-16 UTC+8; SOL and ETH fills only. SOL: 8,721 fill rows (8,660 derived at 0.02%, 61 at 0.05%); ETH: 13 rows (3 at 0.02%, 10 at 0.05%). Export lacks maker/taker `execType`; no BTC/DOGE/AVAX fill observations. Prospective five-instrument metadata snapshot exists. | Complete or formally bound historical fee attribution and effective-dated tick/lot/minimum-size, contract-value/multiplier and fee-group intervals across the research period. Do not label 0.02%/0.05% as maker/taker from this export alone or backdate current metadata. |
| G0-09 — funding/mark/trigger provenance | **OPEN** | OKX API documents `triggerPxType`, `slTriggerPxType` and `tpTriggerPxType` with last/index/mark options. Relevant attached TP/SL documentation describes `last` as default when omitted. | Obtain account-specific historical algo/order records with trigger settings, timestamps and fill linkage. Do not infer the trigger type used on a historical order from public candles or an export that omits those settings. Exact funding assessment time and CSV/API price mapping also remain unresolved. |

## Detailed evidence boundaries

### G0-03
- The 5,940/5,940 candle containment result proves interval coverage only; it does not prove the precise mark sampled during each individual funding assessment.
- OKX describes the Account Bills `ts` as balance-update completion time. Per-contract assessments occur within milliseconds, while the overall assessment may take up to one minute.
- Keep `candle_close_proxy` explicitly labelled as a proxy. Never promote candle OHLC to the exact settlement mark.
- A Q3 2026 Account Bills archive is an identified stronger potential source, but it has not been obtained/reconciled in this work. Do not request credentials or a new export without a separate explicit user decision.

### G0-07
- A 1,000ms boundary gap and differing book values do not, by themselves, prove missing records: legitimate market changes can occur during that interval.
- Sampled historical archive records contain `action, asks, bids, instId, ts`, without the live WebSocket `seqId/prevSeqId` continuity fields.
- Stop-gap diagnostics are preliminary and do not prove actual stop execution. Public trigger-type documentation does not identify the trigger type on a specific historical account order.
- Do not bulk-download more archives merely to repeat the same unresolved continuity question. Keep historical L2 bounded and descriptive, not execution-grade.

### G0-08
- The existing Main-account export is partial in both time coverage and asset coverage; do not describe it as a full-year or five-asset fee history.
- The export's commission observations are effective fee-rate calculations only. Without `execType`, maker/taker attribution is not established.
- The current prospective instrument snapshot improves future capture only; it cannot retroactively fill historical parameter gaps.
- Do not repeat the already-completed demo fee probe or request another account export solely to reproduce the same pattern.

### G0-09
- The documented API trigger fields establish available schema options, not the settings actually used on historical account orders.
- The documented default applies only when the relevant field was omitted; omission on a particular historical order has not been established.
- Do not infer last/index/mark trigger type from candle crossings or generic account trading-history rows.

## Supporting reports reviewed

Private supporting-repository reports reviewed for this reconciliation:
- `research/G0_03_G0_09_FUNDING_ASSESSMENT_MARK_PRICE_EVIDENCE_UPDATE_2026-11-30.md`
- `research/G0_07_L2_HISTORICAL_ARCHIVE_CONTINUITY_DOCUMENTATION_REVIEW_2026-11-30.md`
- `research/G0_08_HISTORICAL_INSTRUMENT_PARAMETER_EVIDENCE_REVIEW_2026-11-30.md`
- `research/G0_08_ACTUAL_MAIN_ACCOUNT_FILL_FEE_RECONCILIATION_2026-11-30.md`
- `research/G0_07_G0_09_STOP_TRIGGER_PRICE_TYPE_EVIDENCE_REVIEW_2026-11-30.md`

The private reports remain the detailed evidence record; this canonical checkpoint records conclusions and limitations without copying private account-level data.

## Controlled next steps

1. Preserve accepted work and existing source artifacts; do not rerun completed probes without a specific evidence gap or defect.
2. Keep all four blockers OPEN until their stated closure conditions are met and independently reviewed.
3. Do not activate a collector, request credentials, send an external support message, or obtain a new account export without explicit authorization.
4. Do not begin downstream execution-resolution comparison or strategy PnL work while the controlling roadmap prerequisites remain unmet.
5. Reconcile this checkpoint with the project control center/register in a later documentation pass if their wording conflicts; this file alone does not alter gate definitions.

## Scope and safety

This is a documentation-only evidence checkpoint committed to the canonical `price-action-v1` branch. It does not alter research data, backtester assumptions, workflows, VPS files, PR #14, or any account setting. It does not merge a pull request or enable trading/collector automation.

