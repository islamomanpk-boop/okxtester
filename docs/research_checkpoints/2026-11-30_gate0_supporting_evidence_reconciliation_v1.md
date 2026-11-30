# Gate 0 Supporting Evidence Reconciliation — 2026-11-30

**Canonical repository:** `islamomanpk-boop/okxtester`  
**Branch:** `price-action-v1`  
**Supporting evidence repository:** `islamomanpk-boop/okxtester_private@main`  
**Purpose:** Reconcile newer supporting-repository findings with the canonical Phase 3 gate record without copying private account data or reopening completed audits.

## Executive decision

**Gate 0 remains CONDITIONAL HOLD. Gate 1 is COMPLETE. Gates 2–7 remain closed/not authorized as specified by the controlling roadmap.**

This addendum supersedes stale status wording in earlier control documents only where the item-level evidence below is explicit. It does not replace the roadmap, protocols, or source reports.

## Status reconciliation

| Item | Current evidence-based status | Disposition |
|---|---|---|
| G0-01 / G0-02 funding source files | PASS for the five audited local files | Closed for the audited inputs only. |
| G0-03 funding integration | Real-input contract integration and 5,940-event 1m interval coverage passed; exact assessment mark/time is not fully established | Partial / OPEN. |
| G0-04 causal event provenance/reconstruction | Accepted in the 2026-11-30 project checkpoint | CLOSED. Retain the frozen source and causal-availability rules. |
| G0-05 three-family candidate/event contract | Technically accepted in the 2026-11-30 project checkpoint | CLOSED. Do not reopen accepted work without a specific defect. |
| G0-07 market-data/execution realism | Bounded L2 and stop-gap diagnostics completed; historical archive semantics, continuity and execution-grade suitability remain unresolved | OPEN. |
| G0-08 fees and instrument metadata | Current demo fee snapshot and partial actual Main-account SOL/ETH fee observations exist; historical maker/taker attribution and effective-dated instrument parameters remain incomplete | OPEN. |
| G0-09 funding/mark/trigger provenance | Public schema evidence improves field semantics, but account-specific exact assessment time/price and historical stop trigger configuration remain unproven | OPEN. |
| Gate 1 descriptive lifecycle | Rejection Module A and breakout/failed-breakout Module B formally accepted | COMPLETE. |
| Gate 0 overall | Multiple required evidence items remain open | CONDITIONAL HOLD. |

## G0-03 — funding and mark-price evidence

Supporting reports:
- `okxtester_private/research/G0_03_G0_09_MARK_PRICE_FULL_EVENT_COVERAGE_EVIDENCE_2026-11-29.md`
- `okxtester_private/research/G0_03_G0_09_FUNDING_ASSESSMENT_MARK_PRICE_EVIDENCE_UPDATE_2026-11-30.md`
- `okxtester_private/research/G0_03_G0_09_ACCOUNT_BILLS_ARCHIVE_EXACT_FUNDING_MARK_PRICE_EVIDENCE_PATH_2026-11-30.md`

Findings:
- 5,940 / 5,940 expected funding events had exactly one confirmed containing 1-minute mark-price candle; no missing, multiple, or failed public requests were reported.
- This establishes candle-interval availability only. It does not prove the exact mark sampled during each individual funding assessment.
- OKX's Account Bills schema documents `px` as the mark price for funding subtypes 173/174. The bill `ts` is documented as balance-update completion time, not the exact per-contract assessment instant.
- The user's Trading History CSV `Filled Price` to API `px` mapping remains unproven.
- The historical Account Bills archive is a possible stronger account-specific source, but obtaining/reconciling it is not assumed or authorized by this addendum. Do not request credentials or a new export without the user's explicit decision.

**Rule:** Keep `candle_close_proxy` labelled as a proxy. Do not promote public candle OHLC to exact settlement mark. Keep missing exact settlement evidence explicit; never silently treat missing funding as zero.

## G0-07 — order-book and stop-gap evidence

Supporting reports:
- `okxtester_private/research/G0_07_FIVE_ASSET_L2_PILOT_CONSOLIDATED_EVIDENCE_2026-11-29.md`
- `okxtester_private/research/G0_07_L2_ARCHIVE_TIMESTAMP_ORDER_AUDIT_EVIDENCE_2026-11-29.md`
- `okxtester_private/research/G0_07_L2_HISTORICAL_ARCHIVE_CONTINUITY_DOCUMENTATION_REVIEW_2026-11-30.md`
- `okxtester_private/research/G0_07_ETH_CROSS_MODULE_MISMATCH_TRIAGE_DECISION_2026-11-30.md`
- `okxtester_private/research/G0_07_L2_BTC_AUG01_AUG02_BOUNDARY_CONTINUITY_EVIDENCE_2026-11-30.md`
- `okxtester_private/research/G0_07_HISTORICAL_STOP_GAP_AUDIT_2026-11-28.md`
- `okxtester_private/research/G0_07_G0_09_STOP_TRIGGER_PRICE_TYPE_EVIDENCE_REVIEW_2026-11-30.md`

Findings:
- Nine selected 5000-level archive-days across BTC, ETH, SOL, DOGE and AVAX were inspected (776,187 records in the expanded timestamp-order audit). No timestamp regressions or duplicate adjacent timestamps were found in that bounded sample.
- The ETH 2026-08-09 cross-module same-price differences were explained by the 5000-level stream's actual top-400 depth boundary in the tested sample; do not continue treating those 470 observations as unexplained contradictory values.
- Two consecutive BTC daily archive boundaries had a 1-second gap and non-identical replayed book states. This does not prove data loss, but exact cross-file continuity is not established.
- Downloadable historical archives did not expose usable sequence IDs/checksums in the inspected records. OKX's public documentation review did not find a formal historical daily-file continuity or empty-side semantic guarantee.
- The stop-gap audit covered 2,844,994 active transitions, but it remains preliminary for actual stop execution. The 35/35 sampled OHLC source match is not full-file provenance certification. CSV `vol` is base-currency volume, not contract quantity.
- Public documentation describes last/index/mark trigger types, but the historical account trigger type for an individual stop is not established by the supplied export.

**Rule:** Historical L2 remains bounded descriptive evidence, not execution-grade replay. Do not bulk-download more archives solely to repeat the unresolved continuity question. Do not infer actual stop fills or trigger type from candle crossings.

## G0-08 — fees and historical instrument parameters

Supporting reports:
- `okxtester_private/research/G0_08_DEMO_ACCOUNT_FEE_RATE_SNAPSHOT_2026-11-28.md`
- `okxtester_private/research/G0_08_ACTUAL_MAIN_ACCOUNT_FILL_FEE_RECONCILIATION_2026-11-30.md`
- `okxtester_private/research/G0_08_FILL_EXECUTION_TYPE_RECONCILIATION_ADDENDUM_2026-11-30.md`
- `okxtester_private/research/G0_08_HISTORICAL_INSTRUMENT_PARAMETER_EVIDENCE_REVIEW_2026-11-30.md`
- `okxtester_private/research/G0_08_PARAMETER_PAGE_AND_SOL_TIMELINE_FOLLOWUP_2026-11-30.md`
- `okxtester_private/research/G0_08_HISTORICAL_CONTRACT_VALUE_MULTIPLIER_FEE_GROUP_REVIEW_2026-11-30.md`

Findings:
- The already-verified demo-account snapshot reports maker 0.02% and taker 0.05% for the five target SWAP instruments. This is a demo-account snapshot, not a historical Main-account fee schedule; do not repeat this probe just to reconfirm the same values.
- The existing Main-account export supports derived effective fee-rate observations of 0.02% and 0.05% for SOL and ETH fills. The export lacks maker/taker `execType`, so those rates must not be labelled maker/taker from the CSV alone.
- The export does not contain BTC, DOGE or AVAX fill evidence; do not request another export merely to repeat the rate pattern.
- Current instrument metadata is captured for all five instruments, but current values must not be backdated.
- Historical tick/lot/minimum-size, contract-value/multiplier and fee-group timelines remain incomplete. The SOL transition to current 0.01 lot/minimum size is not precisely dated in the evidence reviewed.

**Rule:** Keep current/demo and historical Main-account evidence separate. Keep all unknown historical parameter intervals explicit; do not silently apply current metadata to the full historical sample.

## Controlled next actions

1. Preserve the existing reports, artifacts, source hashes and accepted decisions. No duplicate funding-candle, demo-fee, or account-export audits.
2. Continue prospective public instrument capture already implemented; record raw responses, effective-time fields and hashes. This improves future periods but cannot fill historical gaps retroactively.
3. Keep the OKX historical L2/parameter clarification message as an unsent draft unless the user explicitly authorizes sending it.
4. Where an account-specific production archive/API route would require credentials or an account prerequisite the user has declined, do not pursue it, request a deposit, or ask the user to paste secrets. Record the evidence limitation and use only a user-approved alternative.
5. Do not begin Gate 2 execution-resolution comparison or Gate 6 strategy PnL backtests until the controlling roadmap's prerequisites are formally satisfied.

## Safety and scope

This reconciliation is read-only. It does not authorize account API access, orders, fills, execution simulation, strategy PnL, live trading, destructive repository changes, or VPS work. The VPS is not required for the evidence summarized here; GitHub-hosted workflows and existing artifacts are sufficient for the completed bounded audits.


## Supplemental evidence reconciliation — 2026-11-30 (later same-day captures)

This section adds later bounded evidence without changing any gate decision.

### G0-07 — additional AVAX daily-boundary samples

Three consecutive AVAX 5000-level daily boundaries were audited in the supporting private repository:

- [2026-07-27 → 2026-07-28](https://github.com/islamomanpk-boop/okxtester_private/blob/main/research/G0_07_L2_AVAX_JUL27_JUL28_BOUNDARY_CONTINUITY_EVIDENCE_2026-11-30.md)
- [2026-07-28 → 2026-07-29](https://github.com/islamomanpk-boop/okxtester_private/blob/main/research/G0_07_L2_AVAX_JUL28_JUL29_BOUNDARY_CONTINUITY_EVIDENCE_2026-11-30.md)
- [2026-07-29 → 2026-07-30](https://github.com/islamomanpk-boop/okxtester_private/blob/main/research/G0_07_L2_AVAX_JUL29_JUL30_BOUNDARY_CONTINUITY_EVIDENCE_2026-11-30.md)

All three had a 1,000 ms gap between the previous day's final update and the next day's first snapshot. The shared price-key sets matched, but shared-price size/order-count values did not reconcile exactly:

| Boundary | Ask value mismatches | Bid value mismatches |
|---|---:|---:|
| AVAX 2026-07-27 → 2026-07-28 | 14 | 20 |
| AVAX 2026-07-28 → 2026-07-29 | 13 | 7 |
| AVAX 2026-07-29 → 2026-07-30 | 12 | 7 |

The samples contain no usable sequence IDs or checksums. The one-second interval allows legitimate market changes, so these results do **not** prove missing records or an archive defect. They extend the observed non-exact boundary behavior from BTC to AVAX; they do not establish its cause or a missing-record rate. Empty-side update arrays remain interpreted under a provisional preserve/no-op replay rule, not an authoritative historical-archive guarantee.

**Disposition unchanged:** historical L2 completeness, archive continuity and execution-grade replay remain OPEN; G0-07 remains OPEN.

### G0-08 — prospective instrument capture progress

The supporting repository's [prospective instrument archive report](https://github.com/islamomanpk-boop/okxtester_private/blob/main/research/G0_08_PROSPECTIVE_INSTRUMENT_PARAMETER_ARCHIVE_2026-11-30.md) records a corrected immutable capture at 2026-11-30 13:15:23 UTC:

- Five expected instruments (BTC, ETH, SOL, DOGE, AVAX) captured and validated.
- Offline tests: 14/14 passed.
- Snapshot committed as `23359b9e529b36bfb9b6b0eba214d69e6a3564d8`.
- Comparison with the earlier validated 05:13 UTC capture found zero normalized instrument-field changes across the five instruments.
- A later instrument WebSocket capture workflow also completed successfully (run [46430045652](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46430045652)); its compact artifact is retained.

This is prospective coverage only. Two same-day snapshots do not establish uninterrupted intraday history or retroactively recover effective-dated historical values. Historical instrument parameters and account fee schedule gaps remain open.

### Gate decision

No item is promoted to PASS by these supplemental observations. Gate 0 remains CONDITIONAL HOLD; Gate 1 remains COMPLETE; Gates 2–7 remain closed/not authorized under the controlling roadmap.


### G0 source-volume semantics and active code-path audit — 2026-11-30

A read-only audit reconciled the existing canonical-Git/VPS field comparison with the current active Phase 3 data and signal code. The canonical five-asset `vol` field maps exactly to OKX/VPS `volCcy` (base-currency volume), not contract count. The current pipeline sums this field during timeframe aggregation and computes a 15M `volume_sma20`; however, the inspected Model B regime classifier and price-action signal/structure detectors do not use volume in their decisions. Do not use this field for contract sizing or lot rounding, and do not compare raw base-currency volume across assets without normalization.

The full code-path findings, exact inspected source blob IDs, evidence limits and next action are recorded in [the G0 source-volume semantics code-path audit](2026-11-30_g0_source_volume_semantics_code_path_audit_v1.md). This is a documentation audit only: no data was rewritten and no gate status changed. Gate 0 remains CONDITIONAL HOLD.


### G0-08 historical tick-size notice addendum — 2026-11-30

A targeted official-notice search found two additional positive dated matches: AVAX-USDT-SWAP tickSz 0.01 → 0.001 in OKX's 2023-08-17 notice (scheduled 2023-08-24), and SOL-USDT-SWAP tickSz 0.001 → 0.01 in OKX's 2023-11-04 notice (scheduled 2023-11-10 06:33–06:34:59 UTC). Both post-change values agree with the 2026-11-30 prospective snapshot. These predate the canonical 2025-10-20 research period and do not establish that no later changes occurred. No new BTC, ETH or DOGE tick-size record was found in this pass; absence from this limited search is not proof of no change. Keep the SOL 0.1 → 0.01 minimum-size effective date separate and unresolved; tick size is not lot/minimum size.

Private supporting evidence and exact official links: `okxtester_private/research/G0_08_HISTORICAL_TICK_SIZE_OFFICIAL_NOTICE_ADDENDUM_2026-11-30.md`. G0-08 remains OPEN; overall Gate 0 remains CONDITIONAL HOLD.
