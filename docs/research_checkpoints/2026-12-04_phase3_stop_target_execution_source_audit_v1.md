# Phase 3 Stop/Target Execution Source Audit V1

**Status:** SOURCE AUDIT RECORDED; SYNTHETIC ACCOUNTING TESTS ADDED  
**Date:** 2026-12-04  
**Base branch:** `phase3-evidence-deterministic-batch-v1`  
**Scope:** Existing Phase 3 resistance-rejection SHORT simulator only. No strategy parameters, historical outcomes, or source market data changed.

## Files inspected

- `research/phase3_resistance_rejection_strategy_test_v1.py`
- `tests/test_phase3_resistance_rejection_strategy_test_v1.py`
- `research/phase3_execution_contract_primitives_v1.py`
- `tests/test_phase3_execution_contract_primitives_v1.py`
- `research/phase3_stop_target_path_feasibility_v1.py`
- `tests/test_phase3_stop_target_path_feasibility_v1.py`
- `research/phase3_target_touch_unfilled_later_stop_v1.py`
- `tests/test_phase3_target_touch_unfilled_later_stop_v1.py`
- Frozen protocol: `docs/research_checkpoints/2026-12-01_phase3_resistance_rejection_executable_strategy_test_protocol_v1.md`

## Findings in the executable simulator

1. **Same-minute stop/target collision:** The simulator checks the short stop before the target. If both candle extremes cross their barriers, the stop is selected. This is conservative and matches the frozen protocol; OHLC does not reveal the intraminute path.
2. **Stop gap:** For a short, if candle open is at/above stop, exit reference is the opening price (`STOP_GAP`), not the more favorable stop price.
3. **Target gap:** For a short, if candle open is at/below target, exit reference is capped at the target (`TARGET_GAP`). It does not assume a better opening fill.
4. **Slippage:** Entry sell fill is reduced by configured adverse bps; exit buy fill is increased by configured adverse bps.
5. **Fees:** The configured taker fee is applied to both modeled entry and exit fill notionals.
6. **Net accounting:** Reported pre-funding net PnL is gross PnL minus explicit slippage cost minus both-side fees.

## Independent path-state distinction

The separate 1m path-feasibility audit does **not** convert OHLC touches into fills or PnL. It labels same-bar collision ambiguous, stop touch execution unresolved, target touch fill unresolved, and stop/target gaps separately. The later-stop continuation audit excludes the target-touch candle when target fill is unverified. These descriptive audits must not be confused with the deliberately conservative executable simulator assumptions.

## Added tests

`tests/test_phase3_stop_target_execution_accounting_v1.py` adds six deterministic synthetic checks for:
- stop-first same-minute collision;
- adverse stop-gap opening fill;
- target-gap fill capped at target;
- adverse entry and exit slippage;
- fees on both sides;
- gross-to-net PnL reconciliation.

## Limitations and governance

- These are simulator-contract tests, not exchange-fill validation.
- OHLC cannot establish intraminute ordering, queue position, liquidity, partial fills, or actual exchange execution.
- The stop-first collision rule is a conservative modeling convention, not a claim that the stop was first in real market chronology.
- Target-gap treatment is intentionally no better than target, per the frozen protocol; actual limit order price improvement/queue behavior is not established.
- No historical strategy rerun, parameter tuning, OOS analysis, profitability conclusion, or live-trading authorization is performed here.
- Funding is outside this audit; the separate funding adjustment remains an estimate using the confirmed 4H mark-open proxy.
- Gate 0 remains CONDITIONAL HOLD until all required gates and limitations are formally resolved.

## Verification command

```bash
python -m unittest discover -s tests -p "test_phase3_stop_target_execution_accounting_v1.py" -v
```

## CI verification (2026-12-04)

GitHub Actions workflow: `.github/workflows/phase3-stop-target-execution-audit-v1.yml`

- Run `47387580806`, commit `f3063e4bbbbd7ad5e1e846d570340368dc6e5ab6`: **SUCCESS**.
- Run `47387614238`, commit `c81a1cc75db257d6149bf0ed5b4cfd7d6858e0df`: **SUCCESS**.
- Latest run log confirms all six named tests passed; `Ran 6 tests`, `OK`.

The initial run `47387171724` failed because the stop-gap synthetic fixture incorrectly placed the gap on the entry candle. The fixture was corrected to put the gap on the subsequent candle. The successful runs above validate the corrected fixture and all six synthetic accounting checks.

This CI result validates only the six synthetic tests; it does not validate real exchange fills, resolve OHLC path ambiguity, close G0-03, or close Gate 0.
