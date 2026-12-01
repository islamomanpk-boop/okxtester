# Real five-asset detector warm-start replay — acceptance record

Date: 2026-12-01
Research branch: `detector-warmstart-v1`
Private operations workflow: [run 46724697742](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46724697742)
Artifact: `five-phase-detector-warmstart-derived-report` (artifact ID `15527989716`)
Artifact SHA-256: `7c80fc86ea8d1c050b101c7979e059c3a5a930fe76c4fcfc4f1d849ae065d734`

## Decision

**ACCEPTED — REAL HISTORICAL INCREMENTAL DETECTOR PARITY PASSED FOR ALL FIVE ASSETS.**

The self-hosted VPS workflow completed successfully. The derived report was downloaded and inspected independently after workflow completion. Its top-level acceptance fields are:
- `all_five_assets_present: true`
- `all_five_detector_parity_passed: true`
- `raw_market_data_uploaded: false`
- `source_data_modified: false`
- `live_runtime_started: false`
- `orders_or_fills_created: false`
- `pnl_created: false`
- `paper_observation_authorized: false`

## Five-asset results

All five assets passed independent segmented frozen-batch parity with zero mismatches.

| Asset | Complete 4H bars / observations | Complete 1D bars | Gap resets | Mismatches |
|---|---:|---:|---:|---:|
| BTC | 2,446 | 407 | 0 | 0 |
| ETH | 2,446 | 407 | 0 | 0 |
| SOL | 2,445 | 406 | 1 | 0 |
| DOGE | 2,446 | 407 | 0 | 0 |
| AVAX | 2,446 | 407 | 0 | 0 |
| **Total** | **12,229** | **2,034** | **1** | **0** |

The parity comparison covered 4H structure, confirmed pivot and confirmation timestamps, Phase 1/2/4/5 labels, ER/RV/prior-only Q75/percentile rank/displacement, daily context and availability, observation ordering, and source-manifest identity. Each asset's report records an empty per-field mismatch map and no mismatch examples.

## Source and gap semantics

- Pinned public-history bridge artifact SHA-256: `340b89a1c2decb44290502ab676f2f7aedf34e308d2bbc8d8a162197f9df5e6d`.
- Pinned bridge manifest SHA-256: `925ce920013ee8ec3824d0b7f4c17e740b3d6603710900f8238291fd646a5e1d`.
- Source-pins SHA-256: `141fb45580323d3af08f5fc1dd3e960821a8b41ae118137e665b4a45fda7a213`.
- Common replay endpoint: 2026-12-01 17:29 UTC.
- SOL's known unconfirmed 2026-08-28 08:30 UTC minute remains excluded. Its missing 4H/1D intervals cause a clean reset; the independent frozen-batch reference also restarts at each missing interval. No synthetic bar, forward-fill, or cross-gap pivot/rolling history is used.
- Accordingly, SOL post-gap parity is against the confirmed-only segmented frozen definitions, not an assertion of equivalence to legacy output that may have included the unconfirmed minute.

## Checkpoint integrity

All five state snapshots use schema `incremental-phase-context-checkpoint-v1`; each snapshot SHA matches the corresponding report checkpoint SHA:

| Asset | Checkpoint SHA-256 |
|---|---|
| BTC | `b4594334f05a9abc3b80eee310e313b4a79f7dd9704a9f0d1776be29fd5fc321` |
| ETH | `3add98d5f1283d0c1a781de4f76172265b92655af6ea4c529b46e0821cb1ce47` |
| SOL | `37d2c720044d5033c21e8ebb03b7d57f2f146fece06c5764ad5b84ac6c281e7f` |
| DOGE | `d151415714bac26af2eae02893e93ff24a8445e1f2fbd05ab0c071cabbf15ccd` |
| AVAX | `d59ae6ab4d2e8d25990833ff18900eb67ee620510f506d2aef64656ff125871e` |

## Scope and boundary

This acceptance establishes historical incremental detector parity on the pinned five-asset confirmed-only dataset. It does not establish strategy profitability, fills, execution-grade replay, paper-trading readiness, or live readiness. It does not close Phase 3 execution gates or authorize a collector/runtime, order lifecycle, modeled fills, PnL, or paper observation.

The next engineering step is to integrate the accepted warm-start detector adapter with the already agreed unified five-phase observation schema and audit the remaining stage prerequisites. Keep all five phases in one common eventual observation window. Do not start runtime or paper observation without the separately required gate reviews and explicit approval.
