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

1. Reconcile the full accepted G0-05 `source_manifest.json` / `source_audit_report.json` from its retained canonical workflow artifact, including its final manifest ID and all input SHA-256 values. The selected threshold policy/population is no longer unknown: `EXPANDING_PRIOR` / `UNIQUE_4H_FEATURE_ROWS`.
2. Use the now-verified G0-04 threshold CSV SHA-256 `39bc0a66112bdce96282a46ef9caac82765131d0ff36ee9e722497bd5c908b0d` as the exact historical threshold source. Do not regenerate it unless its original artifact expires or an independent byte-equivalence check requires it.
3. Build synthetic state-machine fixtures for prospective rejection boundary-test identity and breakout/failure lifecycle, including gap/restart and exact half-open endpoints. Then prove a prequential threshold state machine produces exact per-snapshot values equivalent to the pinned artifact before enabling any prospective family.
4. Keep any family disabled if a source hash, threshold policy, snapshot, or event identity cannot be reconciled exactly.

## 6. Explicit non-goals

No candidate ledger, candidate availability event, order intent, paper order, modelled fill, venue fill, stop/target, trade, PnL, profitability claim, Gate 0/2 pass, strategy selection, or live readiness is produced by this audit.
