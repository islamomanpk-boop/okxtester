# G0-03 Account-Bill Funding Mark-Price Validation Plan V1

**Recorded:** 2026-12-04  
**Status:** SOURCE CAPABILITY VERIFIED; REAL ACCOUNT SAMPLE NOT YET REVIEWED  
**Scope:** Read-only validation of OKX realized funding bill records. This does not change the funding engine or authorize strategy PnL backtests.

## 1. New authoritative source finding

The current official OKX V5 API guide documents account bill response field `px` as the **mark price** for:
- `subType=173`: Funding fee expense
- `subType=174`: Funding fee income

The same documentation says `pnl` may be used for the funding-fee payment on subtype 173. The bill schema also exposes `instId`, `instType`, `sz`, `ccy`, `ts`, `balChg`, `posBalChg`, `posBal`, `mgnMode`, `type`, and `subType`.

Official reference: https://my.okx.com/docs-v5/en/ (Account → Bills history / Bills history archive).

**Interpretation:** for a real account funding bill, OKX explicitly supplies a mark-price field associated with the funding-fee event. This is stronger than inferring a price from a public candle. It is the best identified source for an independent realized-settlement cross-check.

## 2. Important limitations

1. The bill `ts` is documented as the time when the balance update is complete. It must not be joined to public `funding_time` using exact timestamp equality without a timing analysis.
2. The bill is account-specific and exists only when that account held an eligible position. It cannot supply marks for hypothetical trades the account never held.
3. `sz` is a contract quantity for SWAP/FUTURES/OPTIONS, not necessarily base-asset quantity. Contract metadata and the correct linear/inverse contract formula are required for any arithmetic reconstruction.
4. A single bill row does not, by itself, prove the funding formula or position state used by a hypothetical strategy.
5. A read-only account sample can validate real account events and the meaning of `px`; it cannot alone establish a universal historical settlement-mark series for all 5,940 funding events.

## 3. Safe validation procedure

If a user independently exports their own OKX bills, process the file locally. Do not ask for API keys, secret keys, passphrases, or account login credentials. Do not upload raw account bills to GitHub or paste them into chat.

Filter only:
- `instType=SWAP`
- instruments in BTC-USDT-SWAP, ETH-USDT-SWAP, SOL-USDT-SWAP, DOGE-USDT-SWAP, AVAX-USDT-SWAP
- `subType` 173 or 174

Retain locally for reconciliation:
- `billId`, `instId`, `instType`, `type`, `subType`
- `ts`, `px`, `sz`, `ccy`, `pnl`, `balChg`, `posBalChg`, `posBal`, `mgnMode`

Before interpreting any row:
1. Validate required fields and numeric values; preserve original decimal strings.
2. Check whether `px` is populated and positive for the funding subtype.
3. Check the sign and magnitude relationship among `pnl`, `balChg`, and `posBalChg`; do not assume these fields are interchangeable.
4. Group by instrument and subtype; identify duplicate bill IDs.
5. Compare the bill's completion timestamp with nearby public funding timestamps, measuring the offset rather than forcing an exact join.
6. Reconcile only after contract metadata, funding rate timing, position quantity, and margin mode are known.
7. Produce an aggregate/redacted report. Keep account identifiers, balances, bill IDs, and raw rows local.

## 4. Relationship to the public mark-candle dataset

The existing immutable dataset `data/funding_mark_price_proxy_candidate_v1/` has 5,940/5,940 exact timestamp matches and zero gaps. Its 4H `mark_open` remains a **candidate candle proxy**, not an exact settlement mark.

The account-bill `px` field can be compared against that proxy for actual realized account events after timing and instrument mapping are resolved. Agreement would be useful independent validation for those sampled events, but must not be generalized beyond the observed sample.

## 5. Gate disposition

- Public 4H mark-candle coverage: **PASS** for all 5,940 audited funding timestamps.
- Account-bill API schema capability: **DOCUMENTED**; `px` is defined as mark price for funding expense/income subtypes 173/174.
- Real account bill sample: **NOT YET REVIEWED**.
- Universal historical exact settlement marks: **NOT ESTABLISHED**.
- Funding proxy policy acceptance: **NOT ACCEPTED**.
- Funding engine mode change: **NOT AUTHORIZED**.
- G0-03 / G0-09: **OPEN**.
- Gate 0: **CONDITIONAL HOLD**.

No historical strategy rerun, tuning, or profitability claim is made by this checkpoint.

## 6. Next evidence required

A small, user-controlled, locally processed account-bill export is the next possible empirical check. If no eligible account bill exists, or the user does not wish to use private account records, retain the public mark-candle proxy as an explicitly approximate candidate and document that exact settlement validation is unavailable. Do not block safe research by repeatedly requesting credentials or exposing private account data.


## 7. Previously supplied funding-rate CSVs and completed trade-level audit

The five historical funding-rate CSVs were already supplied by the user and processed locally in Termux. They are **not being requested again**. Their source hashes matched the committed five-asset funding manifest:

| Asset | SHA-256 |
|---|---|
| BTC | `44c1c9c219adb2f1808612a492f451b995d27d3a258d5bbd5ef8ff1a4ccf5642` |
| ETH | `146a3b8310eb0f361d014c61aeb3cd311e19964faf4a231f98881d228fdbe903` |
| SOL | `fe473ac103c549853fd0ca044d8607776fe07bdfd95f1fcf303d6df35fee3041` |
| DOGE | `c00d261ba97e2d64fbb173e4d4c28c01970b3ee3ea4ff1e8e7d32c1ac4113749` |
| AVAX | `c3e84c3271dd233f65e9cf61393f49109b3f155c6f0cd7d44bd1eab805c444a9` |

The local audit consumed `phase3_resistance_rejection_strategy_trades_v1.csv` and `phase3_funding_adjustment_audit_v1.py` and returned `AUDIT_PASS`:
- Source trade rows: 3,063.
- Selected completed primary trades: 421 (BTC 78, ETH 84, SOL 77, DOGE 78, AVAX 104).
- Definite interior settlement events: 137.
- Entry-boundary events: 0.
- Exit-boundary uncertain events: 2 (BTC only).
- Definite funding PnL adjustment: +3.4041261 USDT.
- Net before funding: -136.2524173 USDT.
- Net after definite funding: -132.8482912 USDT.
- If both uncertain exit-boundary events are included, funding adjustment becomes +3.4374497 USDT and net becomes -132.8149676 USDT.

All 421 selected trades in this sample were SHORT. The observed positive funding cashflow credited shorts in this sample; this result must not be generalized to other directions, periods, or strategies. Funding was applied using the complete 4H `mark_open` proxy dataset. That proxy is not independently proven to be the exact OKX settlement assessment mark.

**Interpretation:** the actual funding-rate inputs and their trade-level cashflow adjustment have already been audited. This does not resolve the separate mark-price fidelity question. The funding-rate CSVs contain `instrument_name,funding_rate,funding_time`; they are not private account-bill exports containing OKX's realized funding bill `px` field. The latter is an optional, distinct evidence source for checking actual account events; no credentials or raw account data are required for the completed rate audit.

The result is not a profitability claim. The sample remains net negative after the measured funding adjustment, and all gate restrictions remain in force.

## 8. Updated disposition

- User-supplied funding-rate CSV integrity and 421-trade adjustment audit: **PASS / COMPLETED**.
- 4H mark-open proxy coverage: **PASS for timestamp coverage; exact settlement fidelity NOT PROVEN**.
- Real account-bill `px` sample: **NOT REVIEWED**; this is a separate optional cross-check, not a request to resend the already audited funding-rate CSVs.
- G0-03 / G0-09: **OPEN**.
- Gate 0: **CONDITIONAL HOLD**.
