# Paper Observation / Execution Gateway Compatibility Audit

Date: 2026-12-07

## Scope

Read-only compatibility review of:
- `paper-observation-v2` at `530a785631105d180f3ad219649e59ddec340fab`
- `paper-execution-gateway-v1` at `b95c19d1d00071bcba0b9c25f917aafb37ce434f`

No merge, cherry-pick, deployment, VPS action, exchange connection, or live/paper order was performed.

## Findings

### Compatible without change

`src/paper_account_risk.py` and `src/test_paper_account_risk.py` have identical Git blob IDs on both branches:
- risk module: `5fd7ca0cee2d9acabade78cd4fee8a5875da2985`
- risk tests: `87b27eda9c0ee99c3233975c76e0fdb744be26b5`

### Store dependency mismatch

The store files differ:
- observation store blob: `9e4eae78a3b410a33f19e454b63c6f2bf240fa39`
- gateway store blob: `ca62ce3cb6ac1669fd8a305ca2eeb4c331147525`

The gateway branch store adds:
1. `get_order_by_client_order_id()`, required by gateway submission idempotency.
2. Strict timezone-aware UTC timestamp validation for entry and exit fills.
3. Validation that a close timestamp is not earlier than the position open timestamp.

The observation branch store does not yet contain these additions. Copying only the gateway module would therefore fail at runtime when submitting an order because the required lookup method is absent.

### Gateway scope

The gateway module is a strategy-neutral, offline paper boundary. It:
- validates timestamped fresh marks,
- checks risk before creating a NEW order,
- rechecks risk at explicit full fill,
- blocks partial fills/exits,
- makes retries idempotent,
- requires explicit funding PnL on exit,
- reports pending orders for manual reconciliation after restart.

It does not connect to OKX, infer fills from candles, or activate a strategy.

### Branch history

GitHub compare reports the branches as diverged:
- gateway branch ahead by 48 commits
- gateway branch behind by 4 commits

A whole-branch merge is not an appropriate minimal integration method.

## Recommended minimal integration sequence

1. Port and test the three narrowly scoped store additions listed above on `paper-observation-v2`.
2. Port the gateway module and its dedicated offline test suite only after the store dependency passes.
3. Port only the required read-only market-data adapter modules/tests if needed by the chosen integration tests; keep collector/socket activation out of scope.
4. Extend the observation-branch account workflow to compile and run the gateway and its tests.
5. Add one combined offline integration regression using the gateway API for submit → explicit full fill → exit → fees/funding → durable restart/reconciliation.
6. Keep the gateway branch and PR #19 isolated, Draft, Open, and Unmerged until the user explicitly authorizes a merge.

## Current status

Compatibility review: complete.
Direct integration: pending.
Live execution or deployment: not performed and not authorized.
