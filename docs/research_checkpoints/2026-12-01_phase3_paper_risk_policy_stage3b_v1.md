# Prospective Phase 3 Risk Policy — Stage 3B Readiness Assessment

**Date:** 2026-12-01  
**Branch:** `paper-trading-v1`  
**Status:** EQUITY-BASIS GUARD UPDATED — 15/15 LOCAL MIRROR TESTS PASS; DEDICATED GITHUB CI NOT YET OBSERVED; RISK POLICY STILL BLOCKED

## 1. Decision

Stage 3B is not complete. The repository contains reusable contract-sizing and portfolio-allocation code, but no reviewed Phase 3-specific risk policy. This checkpoint deliberately records the gap rather than choosing risk limits without an agreed evidence basis or user-approved scope.

The Stage 3B readiness guard validates the completeness and internal consistency of a proposed policy record. It never approves that record and never enables sizing or order emission. Even a complete synthetic policy fixture remains blocked.

## 2. Existing components reviewed

The canonical research branch already contains:
- `src/okx_contract_sizing.py`: a pure Decimal-based OKX linear-swap sizing helper. It requires caller-supplied equity, risk fraction, leverage, taker fee, slippage and effective instrument metadata; floors contracts to lot size; rejects below-minimum and over-limit sizes; rounds stops conservatively; and recalculates risk after rounding.
- `docs/research_checkpoints/2026-11-28_g0-07_contract_sizing_rounding_implementation_v1.md`: documents the helper and explicitly says it is not integrated into execution engines and that effective-dated historical metadata remains a blocker.
- `src/portfolio_engine.py`: a separate historical research allocator with 0.5% per-position risk, 1x gross leverage, one position per asset and a priority/ATR-distance ranking rule.

The historical allocator's defaults and ranking policy are not adopted. They were built for a different strategy/research path and have not been approved for the Phase 3 four-family prospective candidate cohort. Current-only instrument increments and account fee snapshots are not retroactively valid historical inputs.

## 3. Policy decisions required before sizing

A Phase 3 risk policy must explicitly resolve:

1. **Equity basis:** fixed hypothetical USDT equity versus an approved paper-venue equity source; explicit currency and source; positive amount when using a fixed hypothetical basis; explicit reset, replenishment and drawdown treatment. The guard now requires these fields and enforces the fixed-amount versus venue-source distinction. Test fixture values are synthetic only.
2. **Per-position risk:** numeric risk budget and whether it is measured to rounded stop, cost-adjusted stop, or stress-gap loss.
3. **Portfolio risk:** total open-risk cap, gross leverage cap and whether margin/liquidation buffer is modeled.
4. **Concurrency:** maximum simultaneous positions, maximum positions per asset and treatment of opposite-side signals.
5. **Dependence:** overlap-cluster/repeated-signal exposure cap and how correlated cross-asset candidates consume risk budget. Candidate rows and geometry variants are not independent trades.
6. **Stops:** explicit research trigger reference. The frozen OHLC source is last-trade OHLC; mark/index stop models require matching historical mark/index data. A last-price model remains a research convention, not a live-order recommendation.
7. **Execution costs:** fee tier and slippage stress assumptions must be explicit inputs. Previously audited assumptions may be referenced within their supported scope; no new fee/funding audit is authorized here.
8. **Contracts:** effective-dated instrument metadata, lot/tick/minimum/maximum constraints, floor-to-lot sizing and reject-below-minimum behavior.
9. **Conflicts and lifecycle:** whether same-asset signals are rejected, netted or independently hedged; how pending/partially filled/cancelled positions consume risk and concurrency.
10. **Approval and auditability:** named policy version, scope, effective date and recorded approval reference before any sizing or order-intent code can be enabled.

## 4. Explicit non-decisions

No numeric per-position risk, total portfolio risk, leverage, concurrency, cluster exposure, equity, slippage stress or trigger-reference setting is selected in this checkpoint. The existing 0.5% / 1x historical allocator defaults are not silently reused. No stop geometry is widened to make E2 valid. No position is sized and no PnL is computed.

## 5. Synthetic guard implementation

The new readiness guard:
- enumerates all required policy fields, including equity currency/source, reset, replenishment and drawdown treatment;
- requires a positive explicit equity amount for a fixed hypothetical basis, while a paper-venue basis must identify its source and cannot also carry a fixed hypothetical amount;
- checks positive/nonnegative numeric bounds and internal risk-fraction consistency;
- requires explicit stop trigger reference, effective-dated metadata, conservative contract rounding and portfolio conflict handling;
- distinguishes a complete policy record from an approved policy;
- hardcodes approval status to NOT_APPROVED and always returns sizing/order-emission disabled.

Its synthetic fixture contains arbitrary test-only values. Those values are not candidate settings, recommendations or defaults.

## 6. Acceptance and next step

Dedicated GitHub Actions workflow [46685891474](https://github.com/islamomanpk-boop/okxtester/actions/runs/46685891474) completed successfully on 2026-12-01. Compile and isolated unit-test steps passed; **12/12 synthetic tests passed**. The tested code/workflow head was `a833aabc84b9f852f0607581c24710f94dfcb2ca`.

This validates only the guard's fail-closed behavior. Stage 3B remains blocked until the substantive policy choices above are resolved and separately approved. After that, a separate sizing-adapter integration and synthetic risk/concurrency test suite can be scoped.

Stage 3 overall remains BLOCKED / NOT ACCEPTED. Stage 4 bounded candle-only runtime pilot must wait. Stage 5 controlled paper observation must wait. No continuous capture, exchange order, paper order, modelled fill, PnL, live account access or live trading is authorized by this checkpoint.


## 7. Corrective review — equity-basis completeness

The original guard required an equity-basis label but did not require the operational rules that make that basis reproducible. It now requires an explicit currency, source, reset policy, replenishment policy and drawdown treatment. A fixed hypothetical USDT basis must supply a positive amount; a paper-venue basis must identify its equity source and cannot silently fall back to a fixed hypothetical amount.

Three new regression tests cover missing/invalid fixed equity amounts, the paper-venue source distinction, and explicit reset/replenishment/drawdown rules. Synthetic values in the tests are fixtures only and do not establish recommended policy settings. The fetched source and test logic were mirrored into an isolated Python 3.12-compatible test run: **15/15 tests passed**. This is a local mirror check, not a GitHub Actions run. The dedicated GitHub workflow did not appear in the repository's workflow-run listing after the commits, so CI acceptance of this revision is explicitly pending. The prior 12/12 GitHub Actions result applies only to the earlier guard version.


The updated branch head includes the source, tests and workflow check changes. The workflow adds explicit presence checks for the reset, replenishment and drawdown fields. No claim of GitHub CI acceptance is made for this revision because no new run was returned by the Actions API during this review.
