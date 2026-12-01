# Stage D Source Provenance Feasibility Audit V1

**Date:** 2026-12-01  
**Status:** READ-ONLY FEASIBILITY REVIEW; NO CANDIDATE GENERATION AUTHORIZED  
**Branch:** `paper-evidence-v1`  
**Purpose:** Determine whether the source inputs needed by a prospective Phase 3 candidate adapter are reconstructible from existing accepted contracts, without reopening the Phase 3 execution programme or creating candidates.

## 1. Scope control

The canonical `price-action-v1` project control center states that the five descriptive phases are closed at their approved restricted scopes and that the full Phase 3 execution-validated programme is deferred. This side-branch review is limited to engineering feasibility for the already approved bounded paper-evidence experiment. It does not reopen Phase 3, change any gate, authorize candidate generation, or authorize paper orders/fills, execution simulation, PnL, or live/demo orders. The draft PR remains draft.

## 2. Rejection boundary-test identity — reconstructible in principle

The accepted canonical source defines an immutable physical rejection identity from:

- asset;
- boundary direction;
- zero-based snapshot index;
- continuity segment ID;
- test rank within the snapshot/segment/direction;
- boundary-test start timestamp.

Evidence inspected:

- `research/sideways_boundary_events_historical_v1.py`, Git blob `1a1c468cd28f3a01505b4c6b27fb803d4a7b13cf`.
- `research/sideways_rejection_episode_retest_anatomy_v1.py`, Git blob `674510d78c9d1a4656bf7cd781fb5061eeb593ae`.
- `research/sideways_detector_original_v1.py`, Git blob `c7c8caa2428d33293e8a82376e23b4d412859598`.
- `research/phase3_g0_05_candidate_contract_v1.py`, Git blob `0be9513e73413270f0a84fbd5c88de86fc7a632c`.

The boundary-event reconstruction specifies the state machine over 15m bars and a frozen 4h snapshot: upper/lower boundaries are independent; a test begins at first touch of the 10%-inside band; the first strong rejection is recorded; separation closes the test; a 15m gap closes active tests and increments the continuity segment; test rank increments per side within a segment. The physical identity excludes future test-end/retest outcomes. Therefore the identity fields can be assigned prospectively as observations arrive, provided the exact accepted detector snapshot and bar/suppression rules are reproduced.

**Disposition:** `CAUSALLY_DERIVABLE_WITH_TESTS`, not yet runtime-proven. Before enabling this family, implement and independently test exact snapshot indexing, first-bar suppression, continuity-gap resets, upper/lower independent state, rank reset, touch/rejection/separation boundaries, and deterministic restart. A historical ledger row must not be copied forward as a prospective event.


## 2A. Important population-selection caveat — historical rejection source is not a prospective selector

A deeper cross-read of the accepted rejection reconstruction and detector source found a material distinction:

- `research/sideways_detector_original_v1.py` computes `width_p25_pct` and `width_p40_pct` in `classify_asset()` from quantiles of the full historical feature array. Those fields are retrospective full-sample thresholds.
- `research/sideways_boundary_events_historical_v1.py` calls `context_passes(feature, "strict"/"broad")` using those `width_p25_pct` / `width_p40_pct` fields before it processes 15m bars and creates boundary-test identities. Therefore the historical boundary ledger contains tests only from snapshots admitted by the retrospective strict/broad cohort screen.
- The accepted G0-05 source audit subsequently applies the causal `EXPANDING_PRIOR` / `UNIQUE_4H_FEATURE_ROWS` threshold to those already-existing physical rejection events. This makes their *causal disposition* valid for those source events, but it does not establish that the historical event ledger enumerates every physical rejection event that a prospective causal regime screen would admit.

**Consequence:** the physical boundary-test state machine is reconstructible, but the historical G0-05 rejection source ledger cannot be treated as an exhaustive prospective event-population oracle. A prospective adapter must determine strict/broad context eligibility from the causal expanding-prior threshold at each snapshot, then run the boundary-test state machine within those causally eligible snapshots. It must never use the retrospective full-sample `width_p25_pct` / `width_p40_pct` fields as a live filter.

Before enabling rejection candidates, perform a bounded historical *population-selection reconciliation*: run the causal screen across all valid 4h snapshots, reconstruct physical boundary-test identities only in causally eligible snapshots, and compare with the accepted historical G0-05 source ledger. Report exact common identities, expected additions caused by removing the retrospective pre-screen, and any unexplained omissions. Do not alter the accepted historical ledger or call a changed population a defect without this reconciliation.

**Updated disposition:** `POPULATION_RECONCILIATION_COMPLETED_WITH_EXPLAINED_DELTA; PROSPECTIVE_CANDIDATE_GENERATION_STILL_DISABLED`. The bounded comparison completed in workflow run `46627348350`; see Section 2C. All observed population differences are explained by causal warm-up, causal regime eligibility, expiry, or removal of the retrospective full-sample pre-screen. This does not authorize candidate generation or invalidate the accepted G0-05 historical contract; it defines the distinct prospective population that a future adapter must use.


## 2B. Historical 15m candle-input provenance — derived source not pinned in G0-05 manifest

The accepted `research/sideways_boundary_events_historical_v1.py` reads 15m OHLCV files from an external `--data-dir` (defaulting to a separate `okx_adaptive_bot/data` directory). It validates columns, OHLC values, timestamp alignment, uniqueness and ordering, but does not calculate or record a SHA-256/Git-blob hash for those 15m input files. The G0-05 source-audit `EXPECTED_BLOBS` and complete source manifest pin the resulting boundary-test ledger, event anatomy, detector feature CSVs, Module A/B files and G0-04/1m source artifacts; they do not pin the raw 15m OHLCV files consumed by the historical boundary reconstruction.

The five 1m input files are pinned in the G0-05 manifest and G0-04 artifact, so a deterministic 15m open-labelled aggregation can be rebuilt from those inputs. However, without the original external 15m file hashes, that rebuild cannot be assumed byte- or event-equivalent to the historical boundary script's original 15m input.

**Disposition:** `ORIGINAL_15M_HASHES_NOT_PINNED; PINNED_1M_DERIVATION_RECONCILED`. The bounded reconciliation now derives 15m bars from the pinned 1m sources, records per-asset derived hashes, and compares physical identities with the accepted G0-05 ledger. It found 1,120 common identities with zero payload mismatches, zero unexplained historical-only identities, and zero prospective-only identities within the retrospective broad screen. The original external 15m file hashes remain unavailable, so retain that provenance caveat; however, the derived 1m-to-15m reconstruction explains the observed event-population delta.


## 2C. Bounded rejection population reconciliation — completed

Workflow run [`46627348350`](https://github.com/islamomanpk-boop/okxtester/actions/runs/46627348350) completed successfully. The report artifact is `15476515549`, SHA-256 `ce91f3be0fed4e3d7416af4866b6289c862ea5de1db5ee808d23b7b75a995a74`, retained through `2026-12-15T10:31:24Z`.

The audit rebuilt 15m bars from the five exact G0-05-pinned 1m inputs using 15 consecutive minute opens, left-closed 15m bins, open-labelled output, incomplete-bin exclusion and no forward-fill. Each asset produced 37,941 derived 15m rows; there were zero within-snapshot 15m gaps in the processed causal broad windows.

Population comparison:

| Measure | Count |
|---|---:|
| Historical G0-05 broad physical rejection events | 1,154 |
| Prospective causal broad physical events | 1,281 |
| Exact common physical identities | 1,120 |
| Prospective-only identities | 161 |
| Historical-only identities | 34 |
| Common identity payload mismatches | 0 |
| Unexplained historical-only identities | 0 |
| Unexplained prospective-only identities | 0 |

All 161 prospective-only identities fall outside the historical retrospective full-sample broad screen. The 34 historical-only identities resolve to 29 causal-threshold warm-up events, 2 contexts not causally broad, and 3 snapshot-endpoint expiries. The source audit's full historical causal dispositions were independently recomputed and matched exactly:

- `CAUSAL_STRICT_ELIGIBLE`: 942
- `CAUSAL_BROAD_ONLY_ELIGIBLE`: 141
- `CAUSAL_REGIME_NOT_ELIGIBLE`: 2
- `CAUSAL_THRESHOLD_WARMUP`: 29
- `SNAPSHOT_EXPIRED_BEFORE_CONFIRMATION`: 40

This exact disposition match confirms the accepted G0-05 causal screen is being applied with the same ordering and threshold values. Among common identities, historical strict membership and prospective causal strict membership differ by 6 historical-only strict labels and 168 prospective-only strict labels; this is expected because historical membership used full-sample strict/broad filtering while prospective membership uses causal P25/P40. A future prospective adapter must use causal cohort labels, not copy historical membership labels.

Derived 15m SHA-256 values:
- BTC: `4833e20784a2a7a5fe72c1df0b87aa1f5c1e3f3bc205daa49b1298fc1da9a386`
- ETH: `85990a201551db6e8b56b63f5d8d4be94bde925de1ac90a2f70e715617c7648a`
- SOL: `4d3ecb22809426032a3c95fc78f5861e4b218b294e8e7256758a9f6f7c282056`
- DOGE: `1dfb978654e86b6732e51fdac1bee4194c55192c035258bf3e71740b2676e70c`
- AVAX: `4ecfb8afde311d455cb9de3555544a84fafb99a892653017004b21d2b4d89715`

**Disposition:** `REJECTION_BOUNDARY_IDENTITY_RECONSTRUCTION_SUPPORTED; HISTORICAL_TO_PROSPECTIVE_POPULATION_DELTA_EXPLAINED`. The prospective causal population is now well-defined at the descriptive reconstruction level. No candidate ledger was emitted; the result is not an order, execution, PnL, profitability, or Phase 3 gate pass.

## 3. Expanding-prior P25/P40 thresholds — exact G0-05 selection and artifact verified

Evidence inspected:

- `research/phase3_g0_04_causal_breakout_reconstruction_v1.py`, Git blob `bd09db658dcb4522419a98006cddbaf7d08b8c01`.
- Its `thresholds()` routine creates per-asset, per-snapshot thresholds for three policies (`FIXED_180`, `EXPANDING_PRIOR`, `ROLLING_180`) and two populations (`UNIQUE_4H_FEATURE_ROWS`, `JOINED_15M_ROWS`).
- For each classified context, calibration uses only strictly earlier contexts with complete 16-row 15m coverage. The expanding policy uses all such prior contexts; the unique-4h population uses one channel-width observation per prior context. Quantiles use NumPy linear interpolation. The minimum is 180 prior contexts. The script's self-test checks the 179/180 warm-up boundary and verifies that the current context is excluded from its own calibration.
- The workflow writes `causal_thresholds_by_context.csv` and hashes all output files in `run_metadata.json`, but uploads the output as a GitHub Actions artifact with a 14-day retention period.

The G0-05 source-audit implementation resolves the selected policy explicitly: every rejection event calls `exact_threshold_for_snapshot(..., "EXPANDING_PRIOR", "UNIQUE_4H_FEATURE_ROWS")`. It requires the exact asset/snapshot/policy/population key, refuses a neighboring threshold, checks at least 180 prior contexts, and requires the last prior context to be strictly earlier than the snapshot. The same source audit verifies the 15m joined population separately and does not substitute it for the selected unique-4h population.

The exact G0-04 artifact was located and downloaded from run `45756061179` / artifact `15087542445`. GitHub reports it unexpired through `2026-12-10T04:36:54Z`; artifact ZIP SHA-256 is `ef6204b546b49880675514ff76b4f6cb86e2821ba2b0d1d5412549927388f0a1`. Its metadata confirms code revision `86b49598d676b6ab00649bf31d4490ffbb1e608f`, baseline `20/20`, and 569,125 common 1m timestamps. The exact `causal_thresholds_by_context.csv` is 8,109,282 bytes with SHA-256 `39bc0a66112bdce96282a46ef9caac82765131d0ff36ee9e722497bd5c908b0d`; it contains 65,310 rows, as independently required by the G0-05 source audit. The G0-05 audit validates all six policy/population variants and their stored flags, and selects only `EXPANDING_PRIOR` + `UNIQUE_4H_FEATURE_ROWS` for rejection dispositions.

The older `sideways_detector_original_v1.py` full-sample quantiles are retrospective and must not be substituted.

**Disposition:** `EXACT_POLICY_AND_PINNED_ARTIFACT_VERIFIED`. The exact historical threshold source is now identified and its artifact/hash is pinned in this report. A prospective consumer still needs to prove deterministic prequential equivalence; do not assume that the historical artifact alone is a prospective runtime engine.


## 3B. Exact calibration-width lineage — one-4h-bar-lagged series

The G0-04 call site passes `legacy_finite` into `thresholds()`, not `detector_finite`. `legacy_finite` is produced by `historical_breakout_context(b4)`, which shifts the 12-bar channel and its efficiency/overlap context by one 4h bar. The threshold table's `channel_width` calibration values therefore come from this one-4h-bar-lagged context series. The `full` calibration population is then restricted to snapshots with exactly 16 joined 15m rows in the following 4h window.

G0-05 applies the resulting threshold keyed to snapshot `t` to the detector feature row available at `t` (the current detector feature series). Thus the calibration width series and the width being classified are intentionally distinct. A prospective state implementation must:
- compute the lagged calibration width for snapshot `t`;
- evaluate the threshold for current snapshot `t) from strictly earlier matured calibration contexts;
- only add the lagged context at `t) to future calibration after its following 4h window has 16 complete 15m bars;
- apply the returned P25/P40 values to the current detector feature width at `t).

The new helper's input is explicitly named `calibration_width_pct` and its state contract now documents this lagged/matured ordering. Synthetic tests verify strict-prior behavior and restart, but the complete per-asset artifact comparison remains outstanding.


## 3C. Prequential helper implementation and CI

Added `src/expanding_prior_threshold_v1.py` (final code commit `cd0fff3fcbad0699516fb64c263401032e38d798`) and `tests/test_expanding_prior_threshold_v1.py`. The helper is intentionally threshold-only: no signal classification, candidate rows, order intents, fills or performance records. Its input is explicitly the lagged G0-04 calibration width; it adds a context only when the following 4h window has exactly 16 completed 15m bars, and the caller evaluates the current snapshot before committing the matured prior context.

The first CI attempt exposed a malformed-checkpoint test-field mismatch and a weak validation error path. Both were corrected. Final focused offline suite passed: **62 tests passed** in [workflow run 46626361144](https://github.com/islamomanpk-boop/okxtester/actions/runs/46626361144). A subsequent full historical parity audit in [run 46627976323](https://github.com/islamomanpk-boop/okxtester/actions/runs/46627976323) recomputed all **10,885** selected per-asset threshold rows (2,177 per asset) from the one-bar-lagged calibration context and exact 16-close coverage rule. P25, P40, prior counts, first-prior timestamps and last-prior timestamps all matched the pinned G0-04 artifact with **zero mismatches**.


## 3D. Exact prequential threshold parity — completed

The expanded read-only reconciliation recomputed the G0-04/G0-05 selected threshold series using `ExpandingPriorThresholdState`, the exact one-4h-bar-lagged `historical_breakout_context.channel_width`, and the 16 joined 15m close labels in `[snapshot_ms, snapshot_ms + 4h)`. Each matured prior context was committed before looking up the current snapshot threshold; the current context was not included in its own calibration.

| Asset | Selected threshold rows | Recomputed rows | Mismatches |
|---|---:|---:|---:|
| BTC | 2,177 | 2,177 | 0 |
| ETH | 2,177 | 2,177 | 0 |
| SOL | 2,177 | 2,177 | 0 |
| DOGE | 2,177 | 2,177 | 0 |
| AVAX | 2,177 | 2,177 | 0 |
| **Total** | **10,885** | **10,885** | **0** |

All P25/P40 values and calibration metadata (prior count, first prior snapshot and last prior snapshot) matched the pinned artifact within absolute tolerance `1e-12`. This completes exact historical-to-prequential threshold algorithm equivalence for the audited source interval. The original G0-04 threshold artifact remains the frozen reference; no threshold policy or population was changed.

Run [`46627976323`](https://github.com/islamomanpk-boop/okxtester/actions/runs/46627976323) artifact `15479430001`, SHA-256 `9dbffd44e3045cd661d91e6e5af1ed1f768f97f24f363332a894dade8fc865b1`, retained through `2026-12-15T10:35:05Z`.

**Disposition:** `PREQUENTIAL_EXPANDING_PRIOR_THRESHOLD_PARITY_VERIFIED_FOR_ALL_10,885_SELECTED_SNAPSHOTS`. This verifies threshold computation only; it does not generate or authorize candidates, orders, fills or performance evaluation.

## 4. Other causal dependencies

| Dependency | Current finding | Disposition |
|---|---|---|
| Confirmed 1m market observations | Bounded public capture/pilot exists; no continuous capture is enabled | Available for bounded pilots only |
| Exact 15m bars | Accepted contracts require exactly 15 consecutive minute opens; no gap repair | Derivable with fail-closed tests |
| 4h context timing | Accepted detector features carry explicit availability time and half-open validity; exact 4h snapshot must be available at rejection-bar open and remain valid through confirmation | Derivable with fail-closed tests |
| Breakout crossing identity | G0-04 reconstructs unique raw crossing keys from asset, direction, signal time and context snapshot, with source mismatch checks | Algorithm exists; prospective replay/restart proof outstanding |
| Failed-breakout linkage | G0-05 requires exact linked eligible source breakout and first completed 15m close inside its original frozen boundary before the half-open 12h endpoint | Contract available; prospective lifecycle proof outstanding |
| Instrument/source provenance | Collector and capture pilot have bounded evidence; production-like persistent operation still lacks approved retention/rotation/restart design | Not ready for continuous operation |

## 5. Required next bounded engineering task

Before any candidate generation is considered, perform a source-manifest reconciliation only:

1. The retained canonical G0-05 artifact supplies the exact source manifest ID `8458ca73f07db7d3ff4517123dd0d6b33acb39e99174ecd39056b585a9988c82`, plus report and ledger hashes; no duplicate historical audit is needed absent a specific defect.
2. Use the verified G0-04 threshold CSV SHA-256 `39bc0a66112bdce96282a46ef9caac82765131d0ff36ee9e722497bd5c908b0d` and selected `EXPANDING_PRIOR` / `UNIQUE_4H_FEATURE_ROWS` policy. Do not regenerate it unless an independent byte-equivalence check requires it.
3. First resolve the retrospective full-sample rejection pre-screen versus prospective causal cohort population by bounded historical reconciliation across all 4h snapshots, deriving 15m bars from the pinned 1m files because original 15m input hashes are not present in the accepted G0-05 manifest. Separate causal-screen population differences from raw 15m-source/aggregation differences.
4. Then build synthetic state-machine fixtures for the prospective boundary identity and breakout/failure lifecycle, including gap/restart and exact half-open endpoints.
5. Prove the prequential threshold state machine produces exact per-snapshot values equivalent to the pinned artifact before enabling any prospective family.
6. Keep rejection candidate generation disabled if the prospective-vs-historical population delta or 15m source/aggregation delta is unexplained; keep all families disabled if any source hash, threshold policy, snapshot, or event identity cannot be reconciled exactly.

## 6. Explicit non-goals

No candidate ledger, candidate availability event, order intent, paper order, modelled fill, venue fill, stop/target, trade, PnL, profitability claim, Gate 0/2 pass, strategy selection, or live readiness is produced by this audit.


## 3A. Retained G0-05 canonical artifact — exact manifest reconciled

The successful canonical build workflow run `46150045661` was located. Its artifact `15265023491` (`phase3-g0-05-canonical-candidate-ledger-46150045661`) is still available through `2026-12-28T13:32:14Z`; GitHub artifact ZIP digest is `0b9464cbeda0a513cea915aae78a1c43aab2b5563448a0e19b247c02b4081935`. The artifact was downloaded and its reports inspected.

Verified identities from that canonical artifact:

- Source manifest schema: `G0_05_COMPLETE_SOURCE_MANIFEST_V2`.
- Exact source manifest ID (SHA-256 of canonical pretty-printed manifest plus final newline): `8458ca73f07db7d3ff4517123dd0d6b33acb39e99174ecd39056b585a9988c82`.
- `source_audit_report.json` SHA-256: `3f8b9f6baf39e7405de241e61ef1f0c304c95371eb867fce4aa301f2c3c20ddb`.
- `source_manifest.json` SHA-256: `8458ca73f07db7d3ff4517123dd0d6b33acb39e99174ecd39056b585a9988c82` (matches the manifest ID).
- `independent_source_verification.json` SHA-256: `964716b8acf907198fed3138ff62a13dc16adfd750f5c6b391490cfbf620b8e3`; status `INDEPENDENT_SOURCE_IDENTITY_AND_LIFECYCLE_PASS`.
- `g0_05_canonical_build_report.json` SHA-256: `95f755d81ed2eb7ef685a199751f2f844f4a1ab8cbf00e0c76d45e4cf16a17d8`; status `G0_05_REAL_CANONICAL_CANDIDATE_LEDGER_BUILD_AND_VALIDATION_PASS`.
- `g0_05_postbuild_review_report.json` SHA-256: `75d1002632a640c711bf2db374f78e3d1ce6ea18ee7e53535e5b069c758b4c2f`; status `G0_05_POST_BUILD_EVIDENCE_REVIEW_PASS`.
- Canonical ledger: 4,947 rows / 60 fields; JSONL SHA-256 `387d376bc269587de6fb48686641cd27e885a2d3bd6c6a8ae96a9a9dd61333d8`; CSV SHA-256 `325c714e5923612a711d18a855d1540e1f59b27d26d65636ebabd7578c81bb43`.
- All 932 failed-breakout source links independently validated; aggregate dispositions remain 2,856 eligible for further validation, 1,884 rejected, 207 expired, 0 censored.

The canonical source manifest and report explicitly bind the G0-04 artifact ZIP digest and every source file's Git blob SHA-1 / SHA-256 / size / row count / schema. The source report recomputes all six G0-04 policy/population variants (15,594 threshold-event joins); the accepted G0-05 disposition builder selects `EXPANDING_PRIOR` + `UNIQUE_4H_FEATURE_ROWS` for rejection and breakout families. The independent verifier separately recomputes source identities, lifecycle and source links.

**Important distinction:** G0-05's canonical historical ledger build and independent review are accepted historical evidence. They do not prove that a prospective streaming implementation has already matched those outputs. The source manifest ID is run-specific and must be treated as an immutable historical reference, not reused as the identity of a future prospective data stream.


## 7. Completed historical population-selection reconciliation — 2026-12-01

The bounded read-only reconciliation completed successfully in [workflow run 46627055399](https://github.com/islamomanpk-boop/okxtester/actions/runs/46627055399). Report artifact: `phase3-rejection-population-reconciliation-46627055399`; artifact SHA-256 `94da1fccd1cdbbc194796cb34f17ffa64d52fa57ac36664970be00ed57b1d6ce`.

The run:
- Verified all five pinned 1m source SHA-256 values and row counts.
- Rebuilt open-labelled 15m bars using 15 consecutive 1m opens, left-closed bins, incomplete bins excluded, and no forward-fill.
- Pinned and verified the exact G0-04 threshold artifact SHA-256 `39bc0a66112bdce96282a46ef9caac82765131d0ff36ee9e722497bd5c908b0d`.
- Reconstructed the prospective causal broad/strict snapshot population using the exact selected `EXPANDING_PRIOR` / `UNIQUE_4H_FEATURE_ROWS` threshold.
- Reused the accepted boundary-test state machine and compared immutable physical identities and first-rejection/boundary payloads against the historical ledger.

Results:
- Historical broad physical rejection events: **1,154**.
- Prospective causal broad physical rejection events: **1,281**.
- Exact common physical identities: **1,120**.
- Historical-only: **34** (32 causal-threshold warm-up; 2 retrospective-only contexts not causally broad).
- Prospective-only: **161**, all explained as causal broad additions outside the retrospective full-sample broad screen.
- Common identity payload mismatches: **0**.
- Unexplained historical-only identities: **0**.
- Unexplained prospective-only identities: **0**.
- G0-05 historical causal disposition counts recomputed exactly match the accepted source-audit disposition totals.
- The strict-membership labels differ on some common physical identities (6 historical-strict-only; 168 prospective-strict-only). This is a cohort-membership change under the causal versus retrospective thresholds, not a physical identity or payload mismatch.

**Disposition:** `POPULATION_SELECTION_RECONCILED_WITH_EXPLAINED_DELTAS`. The former blocker about unexplained rejection-population identity/source differences is resolved for this bounded historical comparison. The report deliberately retains status `RECONCILIATION_COMPLETED_POPULATION_DELTA_REQUIRES_REVIEW` because the historical 15m files were not hash-pinned; the comparison uses deterministically derived 15m bars from the pinned 1m inputs. No unexplained differences remain, but this is not a byte-for-byte replay of the unpinned external 15m files.

## 8. Exact prequential threshold helper equivalence — PASS

The helper was compared against every selected historical threshold row in [workflow run 46627293517](https://github.com/islamomanpk-boop/okxtester/actions/runs/46627293517).

- Selected policy/population: `EXPANDING_PRIOR` / `UNIQUE_4H_FEATURE_ROWS`.
- All five assets replayed 2,357 historical context snapshots each.
- **10,885 / 10,885** selected P25/P40 threshold rows matched the pinned G0-04 artifact.
- All prior-context counts, 15m row counts, first/last calibration timestamps and P25/P40 values matched within the strict numerical tolerance.
- The incomplete final 10-row 15m context was correctly excluded from future calibration.
- The exact threshold CSV SHA-256 remained `39bc0a66112bdce96282a46ef9caac82765131d0ff36ee9e722497bd5c908b0d`.

**Disposition:** `EXPANDING_PRIOR_THRESHOLD_ARTIFACT_ROW_BY_ROW_EQUIVALENCE_PASS`. The threshold state helper is now proven equivalent to the selected historical artifact for all 10,885 selected rows. This validates threshold calculation and matured-context ordering only; it does not create or validate candidate events, orders, fills, or strategy performance.

## 9. Remaining bounded work

The next task is no longer threshold identification or historical rejection-population reconciliation. It is to freeze and test the prospective event lifecycle boundary-by-boundary:

1. Rejection boundary identity state machine: snapshot indexing, first-bar suppression, gap segmentation, test-rank resets, upper/lower independence, touch/rejection/separation boundaries, and checkpoint/restart determinism.
2. Breakout continuation identity: unique raw crossing key, frozen context/boundary, threshold and source provenance, causal availability and deterministic restart.
3. Failed-breakout reversal: exact source breakout linkage, original frozen boundary retention, first completed 15m close back inside, and half-open 12h endpoint tests (12h minus 1ms, exactly 12h, and after).
4. Source manifest and derived 15m provenance must be carried into any prospective event records. Keep historical source rows separate from prospectively observed rows.
5. Do not create a candidate ledger or paper orders/fills until these tests and a separate paper-order protocol review are complete.

The draft PR remains unmerged. Gate 0 remains CONDITIONAL HOLD; Gate 1 remains COMPLETE; no other gate status changes.


## 10. Prospective rejection-boundary state machine — synthetic validation PASS

Added `src/phase3_rejection_boundary_state_v1.py` with a checkpointable per-snapshot 15m boundary state machine. It preserves the accepted historical mechanics: independent upper/lower boundaries, touch/rejection thresholds, first-rejection-only emission, separation closure without starting a same-candle next test, 15m-gap closure, segment increment, and rank reset. It serializes active tests, counters, ranks, segment and closed-test state for deterministic restart, and now enforces suppression of the first 15m candle when the snapshot contract requires it.

The focused suite was extended to compare incremental emitted rejection identities and first-rejection OHLC against the accepted `research/sideways_boundary_events_historical_v1.py::process_snapshot` reference on a synthetic fixture. It also tests independent sides, threshold boundaries, separation, gaps, rank/segment reset, checkpoint/restart without duplicate emission, half-open snapshot bounds, and fail-closed input/checkpoint handling.

CI passed: **72 tests passed** in [run 46627806508](https://github.com/islamomanpk-boop/okxtester/actions/runs/46627659403).

**Disposition:** `REJECTION_BOUNDARY_STATE_SYNTHETIC_AND_REFERENCE_FIXTURES_PASS`. This is a tested state-machine component only. It has not yet been wired to prospective market capture, does not emit G0-05 candidate rows, and does not validate the full G0-05 confirmation/first-execution-minute lifecycle. Candidate generation remains disabled.
