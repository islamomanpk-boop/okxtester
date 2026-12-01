# Phase 1/2/4/5 Incremental Detector Adapter Contract V1

**Date:** 2026-12-01  
**Branch:** `paper-trading-v1`  
**Status:** DESIGN / TEST CONTRACT — NO LIVE RUNTIME AUTHORIZATION

## 1. Purpose

Specify how the four frozen historical batch detectors become causal incremental observers over the common completed 4H and 1D bars. This contract does not change thresholds, pivot rules, detector populations or descriptive labels. It creates no trades, orders, fills, PnL or strategy-performance claims.

Phase 3 remains on its separately accepted prospective engine and receives the same confirmed 1M source sequence. Do not replace Phase 3 detector logic with these adapters.

## 2. Inputs and ordering

Each adapter consumes canonical bars from `src/unified_candle_aggregator_v1.py`:
- complete epoch-aligned 4H bars;
- complete epoch-aligned 1D bars;
- explicit `bar_open_ts_ms`, `available_ts_ms`, OHLCV and source-manifest hash.

The orchestrator must stage all bars emitted by one confirmed 1M input and process them in this order:
1. validate and update any newly completed 1D context bar;
2. update the Phase 1/2/4/5 daily structure state;
3. process the newly completed 4H bar through the 4H structure and volatility state;
4. emit phase observations with the exact availability timestamp and the latest daily context whose availability is less than or equal to that 4H availability.

This ordering resolves a daily/4H close occurring at the same UTC instant: the completed daily state is available at that instant and may be attached to the 4H observation at that instant. A daily label must never be backdated to an earlier 4H bar.

All phase states are independent and may overlap. Do not force one exclusive regime label or use another phase's output as an unregistered filter.

## 3. Shared confirmed-pivot state

Implement one versioned, per-timeframe strict pivot state machine and use it for both 4H and 1D structure. For each newly completed bar at index (j):
- once at least five complete consecutive bars are available, evaluate candidate pivot (i=j-2);
- strict swing high iff its high is greater than both preceding highs and both following highs;
- strict swing low iff its low is less than both preceding lows and both following lows;
- ties are not pivots;
- record pivot bar-open timestamp and confirmation availability timestamp separately;
- a pivot is usable only when its second right-hand bar has closed;
- compare the two latest confirmed pivot highs and two latest confirmed pivot lows, ordered by pivot-bar timestamp.

Four-state structure output:
- `INSUFFICIENT_STRUCTURE`: fewer than two confirmed highs or fewer than two confirmed lows;
- `BULLISH_STRUCTURE`: latest high strictly exceeds prior high AND latest low strictly exceeds prior low;
- `BEARISH_STRUCTURE`: latest high is strictly below prior high AND latest low is strictly below prior low;
- `NEUTRAL_STRUCTURE`: sufficient pivots exist but neither joint directional condition holds.

Preserve the exact batch convention in:
- `research/phase1_uptrend_causal_structure_v1.py::build_structure_labels`;
- `research/phase2_downtrend_causal_structure_v1.py::build_structure_labels`;
- `research/phase4_choppy_high_vol_causal_structure_v1.py::structure_labels`.

Phase-specific projections:
- Phase 1 primary label: `BULLISH_STRUCTURE` or `NOT_BULLISH_STRUCTURE`, with insufficient kept distinct.
- Phase 2 primary label: `BEARISH_STRUCTURE` or `NOT_BEARISH_STRUCTURE`, with insufficient kept distinct.
- Phase 4 consumes the four-state structure and requires `NEUTRAL_STRUCTURE` for its choppy/high-volatility condition.
- Phase 5 records four-state structure as context only; it does not filter the expansion label.

Daily structure uses the same strict rule on complete 1D bars and is descriptive context only.

## 4. Shared rolling ER/RV state for Phase 4 and Phase 5

Maintain, per asset, the last 25 completed 4H closes and the prior finite RV observations.

At current completed 4H bar (t):
- ER is (|close_t-close_{t-24}| / sum_{k=t-23}^{t}|close_k-close_{k-1}|); if the denominator is zero, use 0.0 exactly as the frozen batch function.
- RV is population standard deviation (ddof=0) of the latest 24 completed 4H log returns.
- The current RV threshold is linear-interpolated Q75 from the previous 540 finite RV observations only; current RV is excluded.
- Evaluate the current threshold before appending current RV to the prior-history queue.
- If fewer than 540 prior finite RV values exist, output `INSUFFICIENT_HISTORY` for the volatility condition. Do not shorten, backfill or substitute the window.
- Retain exactly the last 540 finite prior RV values once warm.

Phase 4:
- `CHOPPY_HIGH_VOL` iff structure is `NEUTRAL_STRUCTURE`, ER <= 0.25 and RV >= prior-only Q75.
- If structure or RV history is insufficient, label `INSUFFICIENT_HISTORY`.
- Otherwise `NOT_CHOPPY_HIGH_VOL`.

Phase 5:
- expansion condition iff ER >= 0.50 and RV >= prior-only Q75.
- direction is UPWARD when close_t > close_(t-24), DOWNWARD when close_t < close_(t-24).
- equal endpoint closes are `INSUFFICIENT_HISTORY` exactly as the frozen batch code.
- otherwise `NOT_EXPANSION`.
- Four-state 4H structure is retained as context only.

Do not add new indicator filters, thresholds, smoothing, alternate quantiles or adaptive windows.

## 5. Output event contract

Each observation must carry:
- schema version and deterministic observation ID;
- asset/instrument, phase ID and detector version;
- 4H bar open and availability timestamps;
- source 4H manifest hash and source timeframe;
- current phase label and previous label;
- ER/RV/threshold/prior-count fields where applicable;
- confirmed pivot bar timestamps and their confirmation availability timestamps;
- latest fully available daily context and its availability timestamp;
- explicit `INSUFFICIENT_STRUCTURE`, `INSUFFICIENT_HISTORY`, `GAP_RESET` or `SOURCE_INVALID` state where applicable;
- checkpoint/replay provenance.

Emit a deterministic state observation for each complete 4H bar, not only episode starts, so phase-level coverage and transitions can be audited. Episode grouping is a downstream deterministic roll-up; do not discard non-regime bars.

No forward path, entry, stop, target, fill, order or PnL fields belong in this detector adapter.

## 6. Checkpoint and replay requirements

Per asset, checkpoint:
- last processed 4H and 1D bar timestamps and source-manifest hashes;
- enough recent OHLC bars to evaluate two-left/two-right pivots;
- confirmed high/low pivot histories required to compare the latest two;
- 25-close ER/RV calculation state;
- last 540 finite prior RV values and exact current warm-up count;
- last emitted observation IDs / deterministic replay cursor;
- schema/version and checkpoint integrity hash.

Restore must reject a wrong asset, wrong schema, invalid/non-monotonic timestamps, impossible partial history, corrupted hash or a checkpoint inconsistent with the last processed source manifest. Replaying the same source bar must be idempotent or fail closed; it must never create duplicate observations.

## 7. Historical parity and synthetic tests

Before connection to any collector:
- replay the exact frozen Phase 1/2/4/5 historical source window through the incremental adapters;
- compare every complete 4H label, pivot timestamp, confirmation timestamp, ER, RV, Q75, percentile rank and daily context with the frozen batch output;
- preserve the known per-asset source tails and use the five-asset timestamp intersection only for combined cross-asset diagnostics;
- no historical source hash changes or unexplained mismatches may be waived.

Synthetic tests must cover:
- strict pivot highs/lows, equal ties, pivot at each edge and exact two-right-bar confirmation;
- no-look-ahead when future bars are withheld;
- bullish, bearish, neutral and insufficient structure transitions;
- exact ER denominator and zero-denominator case;
- RV ddof=0 and log-return window boundaries;
- 539 versus 540 prior RV observations;
- Q75 linear interpolation and exclusion of current RV;
- Phase 4 threshold boundary equality and all three conjunction terms;
- Phase 5 ER threshold, volatility threshold, up/down/equal displacement;
- daily/4H simultaneous close ordering;
- gaps, duplicate, out-of-order and incomplete bars;
- checkpoint/restore equivalence, tampered checkpoint rejection and deterministic replay.

## 8. Implementation sequence

1. Implement and test the shared strict pivot state machine.
2. Implement and test the prior-only ER/RV state machine independently.
3. Compose Phase 1 and Phase 2 projections; prove parity to their frozen batch functions.
4. Compose Phase 4 and Phase 5 labels; prove parity to their frozen batch functions.
5. Add daily context ordering and a unified versioned observation envelope.
6. Run independent parity review and only then connect these adapters to the common evidence stream.
7. Keep Phase 3 as a separately tested route until common orchestration is independently accepted.

**Current status:** contract only. The adapters are not yet implemented or historically parity-tested. No collector/runtime, paper-order, fill, PnL or live-trading authorization is granted.


## 9. First isolated incremental primitives — 2026-12-01

Work is isolated on branch `detector-warmstart-v1`; the accepted `paper-trading-v1` branch has not been modified.

Implemented:
- `src/incremental_structure_state_v1.py`: shared causal two-left/two-right strict-pivot state machine for 4H and 1D bars. It emits every-bar four-state structure observations, pivot and confirmation timestamps, explicit gap-reset status, duplicate/out-of-order guards, and integrity-hashed checkpoint/restore.
- `src/incremental_er_rv_state_v1.py`: incremental ER(24), population RV(24), and prior-only linearly interpolated Q75 over the previous 540 finite RV observations. Current RV is excluded from its own threshold seed; the current RV is appended only after threshold evaluation. Gaps reset all rolling windows and threshold history.
- Synthetic tests compare the structure stream and pivot timestamps to the frozen Phase 4 batch detector; Phase 1 and Phase 2 directional projections are also compared to their frozen batch labels. ER, RV, prior-only Q75, percentile rank and readiness timing are compared to the frozen Phase 4 batch function.

CI:
- [Run 46721520287](https://github.com/islamomanpk-boop/okxtester/actions/runs/46721520287): SUCCESS, 11 structure-state tests.
- [Run 46721900876](https://github.com/islamomanpk-boop/okxtester/actions/runs/46721900876): SUCCESS, 16 combined structure and ER/RV tests, including checkpoint/restore, tamper rejection, duplicate handling, no-look-ahead, exact two-right-bar confirmation, strict ties, and gap resets.
- An earlier ER/RV checkpoint test exposed an in-memory tuple versus JSON-list restoration edge; the restore parser was corrected to accept both representations and the complete suite then passed.

**Disposition:** isolated primitives are CI-accepted at synthetic-test scope only. They are not yet composed into complete Phase 1/2/4/5 detector adapters and have not been replayed across the five historical assets. Daily-context ordering, unified observation envelopes, independent historical parity, per-asset warm-start manifests and source-boundary state handling remain open. Phase 3 remains a separate route. No collector, paper order, fill, PnL or live runtime is connected or authorized.


## 10. Shared Phase 1/2/4/5 projections — synthetic parity accepted

Added `src/incremental_phase_labels_v1.py` to compose the shared structure and ER/RV observations without introducing new thresholds:
- Phase 1 maps the frozen bullish-structure state.
- Phase 2 maps the frozen bearish-structure state.
- Phase 4 applies the frozen neutral-structure + ER <= 0.25 + current RV >= prior-only Q75 conjunction.
- Phase 5 applies the frozen ER >= 0.50 + current RV >= prior-only Q75 rule and uses the causal 24-bar close displacement for direction. Equal endpoint closes remain insufficient, matching the batch definition.

The projection rejects mismatched asset, bar-open or availability timestamps. A gap reset from either component propagates to the combined observation and the affected regime label remains insufficient.

CI run [46722380314](https://github.com/islamomanpk-boop/okxtester/actions/runs/46722380314) completed SUCCESS: compile passed and all 19 isolated tests passed. The tests independently compare Phase 1, 2, 4 and 5 labels with their frozen batch implementations on deterministic synthetic input; ER/RV/threshold/rank parity is covered by the separate metric test.

**Still open:** this is synthetic parity, not the full five-asset historical detector replay. The four phase projections are not yet run over the pinned historical data; daily-context availability ordering, complete per-bar observation ledgers, checkpointed combined state, independent historical reproduction, and per-asset warm-start manifests remain required. No strategy, execution, paper order, fill, PnL or runtime is created.


## 11. Unified Phase 1/2/4/5 point-in-time context envelope — synthetic acceptance

Added `src/incremental_phase_context_v1.py`. It composes the 4H structure state, 4H ER/RV state and separate 1D structure state into a deterministic per-4H observation. Every 4H observation carries its source-manifest hash, deterministic observation ID, four phase labels and the latest daily structure whose availability timestamp is no later than the 4H observation's availability.

When 1D and 4H closes share the same availability timestamp, the daily bar is processed first. If the daily bar closes later, the 4H observation is emitted using the previous daily context and the daily bar is processed afterward. Duplicate latest observations are idempotent; stale/out-of-order replays fail closed. The combined checkpoint contains the three component checkpoints and the latest input/output cursors under an integrity hash.

CI run [46722930877](https://github.com/islamomanpk-boop/okxtester/actions/runs/46722930877) completed SUCCESS: compile passed and all 24 isolated tests passed, including daily/4H simultaneous-close ordering, no future daily-context leakage, combined checkpoint/restore equivalence, immediate duplicate idempotency and stale replay rejection.

**Disposition:** the shared Phase 1/2/4/5 detector primitives and synthetic point-in-time orchestration now pass isolated CI. This does not yet include Phase 3, five-asset historical warm-start replay, source-manifest binding to actual aggregated historical bars, independent historical detector reconstruction, or acceptance of any detector state snapshot. Do not start a collector or the seven-day paper observation clock from this result.


## 12. Historical detector replay harness — synthetic gap-aware oracle accepted

Added `src/unified_detector_warmstart_replay_v1.py`. The existing hash-pinned historical replay now exposes completed aggregator bars through an optional read-only callback; its default behavior and original report schema remain unchanged. The new detector harness:
- consumes only complete 4H/1D bars emitted by the validated unified aggregator;
- composes the incremental Phase 1/2/4/5 labels and point-in-time daily context;
- independently reruns the frozen batch definitions on each contiguous 4H and 1D segment, restarting pivots and ER/RV history at every gap;
- compares every 4H state, phase label, pivot/confirmation timestamp, ER, RV, prior-only Q75, percentile rank, displacement, daily-context value/availability and source-manifest hash;
- writes compact derived reports and integrity-hashed per-asset state snapshots, not raw minute data.

The source-gap treatment is explicit: the known SOL 2026-08-28 08:30 UTC unconfirmed minute remains excluded. The batch reference is segmented at the resulting missing 4H/1D intervals. This validates the frozen detector definitions against the confirmed-only source without pretending SOL's post-gap states are identical to legacy results that may have included that unconfirmed minute.

CI run [46724263367](https://github.com/islamomanpk-boop/okxtester/actions/runs/46724263367) completed SUCCESS: all 24 primitive/context tests and both synthetic end-to-end replay-oracle tests passed (26 total). The synthetic historical fixture includes a 4H gap and a corresponding missing daily bar; all incremental labels and context matched the segmented batch reference with zero mismatches. A deliberate label corruption was also detected by the audit.

**Still open:** the real five-asset pinned VPS/REST historical replay has not yet been run through this detector harness. Historical detector parity and warm-start state snapshots remain NOT ACCEPTED until the private VPS workflow completes and its five per-asset reports/checkpoints are inspected. No paper observation clock or collector is authorized.

## 13. Real five-asset historical parity acceptance — 2026-12-01

The four incremental phase projections and their shared daily-context envelope are now implemented and accepted at real historical replay scope on branch `detector-warmstart-v1`.

- Primitive and context CI: [46722930877](https://github.com/islamomanpk-boop/okxtester/actions/runs/46722930877), 24 synthetic tests passed.
- End-to-end gap-aware replay oracle CI: [46724263367](https://github.com/islamomanpk-boop/okxtester/actions/runs/46724263367), 26 tests passed, including synthetic gap segmentation and deliberate mismatch detection.
- Real five-asset VPS replay: [46724697742](https://github.com/islamomanpk-boop/okxtester_private/actions/runs/46724697742), SUCCESS. The derived report and state snapshots were downloaded and inspected.
- All five assets present; 12,229 complete 4H observations and 2,034 complete 1D bars; independent segmented frozen-batch mismatch count is zero for each asset.
- SOL has one confirmed-source gap reset. The known unconfirmed 2026-08-28 08:30 UTC minute remains excluded; no cross-gap pivot or rolling history is carried.
- Per-asset state checkpoint hashes match between report and snapshot. Raw market data was not uploaded and source files were not modified.

Full evidence and hashes: `docs/research_checkpoints/2026-12-01_real_five_asset_detector_warmstart_replay_acceptance_v1.md`.

**Updated disposition:** Phase 1/2/4/5 incremental detector logic, causal daily context and real five-asset historical parity are ACCEPTED for the pinned confirmed-only dataset. This does not yet mean the Phase 3 route is integrated, that a unified five-route observation envelope is accepted, or that combined runtime checkpoint/resource recovery has passed. The original Phase 3 engine remains separate and must retain its accepted semantics. No collector, order lifecycle, fills, PnL or paper observation is authorized.
