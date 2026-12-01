# Prospective Paper-Trading Programme V1 — Scope and Build Plan

**Date:** 2026-12-01  
**Status:** USER-AUTHORIZED PROGRAMME; STAGES 0–2 TECHNICALLY COMPLETE; STAGE 3 PROTOCOL NOT YET FROZEN  
**Research repository:** `islamomanpk-boop/okxtester`  
**Branch:** `paper-trading-v1`  
**Base:** `price-action-v1` at `2898a0c1657d2f695bd35ab5cc6936298ffab7e4`

## 1. Authorization and objective

The user has explicitly chosen a proper prospective paper-trading evidence programme before any AI-agent work.

Build a low-cost, auditable system that observes new public market data, applies frozen causal Phase 3 candidate rules, records hypothetical paper-order lifecycles under explicit assumptions, and preserves enough source evidence to independently reproduce every event.

This is a research/paper simulation programme only. It is not a strategy selection, profitability test, live-readiness decision, or authorization to trade.

## 2. Initial pilot scope

- Start with **Phase 3 Sideways/Range only**, because its four candidate-family contracts and historical evidence are the most developed. This is a staged implementation choice, not a conclusion that Phase 3 is the best or most profitable regime.
- Keep all four families distinct: SUPPORT_REJECTION, RESISTANCE_REJECTION, BREAKOUT_CONTINUATION, FAILED_BREAKOUT_REVERSAL.
- Retain BTC, ETH, SOL, DOGE and AVAX USDT swaps. Do not add LINK.
- Preserve the accepted G0-05 family definitions, causal availability timestamps, 4h context validity, expanding-prior threshold policy, candidate identities, repeated-signal groups and overlap clusters.
- After the Phase 3 pipeline is proven, assess extending the same evidence framework to Phases 1, 2, 4 and 5 as separate scoped work. Do not silently mix regime definitions.

## 3. Hard safety boundaries

- Public market data only. No API keys, private/account endpoints, exchange order submission, deposits, production account changes or real-money actions.
- Do not submit OKX demo orders. Any future venue-paper integration would require separate explicit authorization and a dedicated safety review.
- No AI agents, paid APIs, subscriptions or paid hosting in this programme.
- No unattended continuous capture until the candle-only collector passes bounded resource, disk, restart, integrity and alert tests.
- No destructive cleanup, automatic deletion, branch merge, or modification of frozen source artifacts.
- Runtime evidence stays outside Git; commit code, tests, protocols and compact reports only.
- Keep VPS/runner/NTFY operations in `okxtester_private`; research code, tests and decisions stay in `okxtester`.

## 4. Reuse policy for existing work

Existing PR #6 (`paper-evidence-v1`) and PR #7 (`phase3-breakout-lifecycle-v1`) remain open drafts and must not be merged as-is. PR #6 is 122 commits ahead and 18 behind the current canonical branch; it is divergent. PR #7 is also a draft and its latest commit does not have confirmed CI evidence.

Reuse is selective and review-first:
- Inspect and port only the minimum required ledger, candle capture, compaction, prequential threshold and rejection-boundary components from PR #6.
- Inspect and port the breakout/failure observer from PR #7 only after code review and exact-head CI confirmation.
- Do not import the historical bootstrap as if it were prospective live data. All historical bootstrap records remain labelled HISTORICAL_BOOTSTRAP / execution_mode=NONE.
- Do not directly map generic Stage C detector flags to G0-05 candidate families.
- Do not merge either draft branch or copy its entire history.

## 5. Staged implementation and acceptance gates

### Stage 0 — programme contract (this document)

Accepted when the scope, safety limits, staged sequence and stopping rules are committed on this isolated branch. No runtime capture or order events.

### Stage 1 — source and integrity foundation

1. Review the reusable append-only hash-chain ledger and its crash/restart behaviour.
2. Implement a **candles-only** public collector for the five approved instruments. Do not subscribe to tickers or trades in the first pilot.
3. Verify exact instrument IDs, confirmed 1m candle state, UTC timestamps, duplicate/out-of-order/conflicting messages, reconnects, gaps and receipt-time provenance.
4. Add single-writer protection, bounded file sizes, disk free-space preflight, explicit stop-on-cap, and restart verification. Never delete old evidence automatically.
5. Run synthetic tests before any VPS capture.

Acceptance: deterministic tests pass; no private endpoints or order methods exist in the runtime path; every captured candle can be tied to its source channel, instrument, exchange timestamp, receipt timestamp and raw-message hash.

### Stage 2 — prospective Phase 3 candidate lifecycle

1. Reuse the accepted G0-05 contract and the exact causal expanding-prior threshold policy.
2. Build prospective range-context snapshots only when all required 4h/15m source bars are complete and available; enforce half-open validity and the 180-prior-context warm-up.
3. Implement all four family lifecycles, preserving source identities and every reject/expire/censor reason.
4. Use exact 15 consecutive 1m rows to build each completed 15m candle. Never forward-fill or repair gaps.
5. Preserve the original 4h boundary and source candidate identity for failed-breakout linkage.
6. Preserve repeated-signal and overlap-cluster metadata; do not filter candidates by these groups.
7. Reconcile synthetic cases and bounded historical reference cases against the accepted G0-04/G0-05 artifacts. Historical replay is a test oracle only; it must not be relabelled as prospective observations.

Acceptance: each event is causal, deterministic, provenance-linked, idempotent across restart, and independently reconcilable. No order intent or fill is emitted at this stage.

### Stage 3 — freeze the paper-order protocol

Before any simulated order is emitted, freeze and test:
- candidate-to-order event ordering and duplicate/supersession policy;
- the separately identified entry arms (E0, E3 and any E1/E2 hypotheses retained);
- order activation, timeout, source expiry and family invalidation precedence;
- fill basis and conservative/ambiguous/unfilled handling;
- stop/target variants and gap/intrabar ambiguity;
- hypothetical equity, risk, leverage, position sizing, contract rounding and concurrency caps;
- fee/slippage convention using already documented assumptions, without repeating fee/funding audits;
- restart, cancellation, stale-data and missing-minute behaviour.

Do not select a single preferred strategy or fill model from pooled results. If multiple predeclared scenario arms are retained, keep their ledgers and denominators separate. OHLC-derived fills must be labelled MODELLED and must never be described as actual exchange fills. No fill is emitted where the frozen evidence rule cannot support one.

Acceptance: protocol has synthetic tests for every state transition and explicit unresolved states. If a required policy is not yet justified, keep paper-fill generation disabled rather than inventing a rule.

### Stage 4 — bounded candle-only pilot

1. Run a short, explicitly bounded five-asset candle-only capture after Stages 1–3 prerequisites pass.
2. Measure bytes/minute, maximum RSS, CPU, disk growth, reconnects, missed candles and integrity failures.
3. Verify the full ledger independently and test restart from the exact checkpoint.
4. Set hard duration, disk and memory limits. Send health/failure notification through the existing private operations path where available.
5. Do not enable continuous or scheduled capture until the measured candle-only rate and recovery design are approved.

Acceptance: zero unexplained missing/duplicate/conflicting candles, valid hash chain, reproducible restart, and safe resource margin on the small VPS.

### Stage 5 — controlled paper observation

Only after all preceding stages pass:
- begin with a short bounded prospective observation window;
- keep all five assets and all four Phase 3 families visible;
- record candidate availability, order intents/states and explicitly labelled modelled outcomes under the frozen protocol;
- reconcile daily counts, source coverage, ledger hashes, resource usage and unresolved states;
- pause automatically on data-integrity, disk, memory or checkpoint failure;
- do not report profitability or select strategies from early samples.

The duration and sample sufficiency rule must be frozen before looking at outcomes. No continuous run is authorized by this plan alone.

## 6. Explicit exclusions

- No repeat G0-04/G0-05 reconstruction, broad fee/funding audits, broad L2 searches or multi-gigabyte downloads.
- No entry/stop/target optimization or outcome-driven parameter grids.
- No strategy ranking, PnL/profitability claim, win-rate/expectancy claim or live-readiness claim.
- No Gate 0–7 status promotion.
- No AI-agent construction until the paper evidence pipeline is stable and the user separately chooses to start agents.

## 7. Stop conditions

Stop and preserve the evidence if source hashes/identity cannot be verified, a candle gap or duplicate cannot be reconciled, restart changes event identity, the hash chain fails, storage/resource limits are approached, a future context is detected, or a required paper-order rule is not frozen. Report the exact blocker; do not silently repair data or widen scope.

## 8. Current status — updated 2026-12-01

- Programme authorized by the user; implementation remains isolated on `paper-trading-v1`.
- No code or history has been merged from PR #6 or PR #7.
- Stage 1 source/integrity foundation: implemented and CI-validated. Latest paper candle / evidence-ledger workflow [46673661274](https://github.com/islamomanpk-boop/okxtester/actions/runs/46673661274) passed.
- Stage 2 prospective Phase 3 candidate lifecycle: **technical acceptance passed**. Exact-head workflow [46677457318](https://github.com/islamomanpk-boop/okxtester/actions/runs/46677457318) passed all 18 steps, including frozen G0-04/G0-05 reference reconciliation, all four family routes, source-minute provenance, first-minute resolution, failed-breakout linkage, idempotent evidence append, engine checkpoint/restore and replay-runner safety.
- The independent main research execution-scenario audit also passed: [46598128678](https://github.com/islamomanpk-boop/okxtester/actions/runs/46598128678). It reconciled 149,514 frozen OHLC scenario rows with exact key coverage; it does not prove actual fills or profitability.
- The Stage 3 paper-order protocol is **not yet frozen**. It must reuse the existing E0/E1/E2/E3 and execution-aware simulation contracts rather than inventing new entry definitions.
- No live OKX capture, VPS runtime pilot, paper-order intent, modelled fill, PnL or strategy conclusion has been produced.
- No formal Phase 3/Gate 0–7 status has changed. Gate 0 remains CONDITIONAL HOLD.

The next bounded task is to write and synthetically validate the Stage 3 paper-order protocol. Any unresolved order-sizing, concurrency or fill policy keeps paper-fill generation disabled. Stage 4 capture and Stage 5 observation remain blocked until their explicit prerequisites are accepted.
