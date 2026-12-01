# Stage 3B — Portfolio concurrency validation checkpoint

Date: 2026-12-01  
Branch: `paper-trading-v1`

## Scope

Added an offline, deterministic portfolio concurrency validator in
`src/phase3_paper_portfolio_concurrency_v1.py`, with synthetic-only tests.

The validator requires explicit policy identity and version, concurrency caps,
per-asset and per-overlap-cluster caps, aggregate open-risk and gross-leverage
caps, and an explicit conflict policy. Every candidate position must provide a
unique identity, matching policy version, asset, overlap-cluster mapping,
direction, risk fraction, and gross exposure fraction.

## Fail-closed checks

- Aggregate open-risk and gross-exposure limits are checked across the complete set.
- Concurrent-position, per-asset, and overlap-cluster count limits are checked.
- Overlap-cluster gross exposure is aggregated conservatively.
- Missing cluster mappings, duplicate identities, stale policy versions, invalid
  directions, and malformed exposure inputs block validation.
- `ONE_POSITION_PER_ASSET` rejects multiple same-asset positions.
- `NET_BY_ASSET` rejects opposing directions until explicit netting semantics exist.
- `INDEPENDENT_HEDGED_POSITIONS` permits opposing directions but still sums gross
  exposure and risk without offsetting either.

## Non-claims and restrictions

This is validation-only code. It does not choose limits, size positions, approve a
policy, create order intents, model fills, calculate PnL, or interact with OKX.
Synthetic test values are not defaults or recommendations. The Stage 3B policy
remains `NOT_APPROVED`; position sizing and order emission remain disabled.
No capture runtime or paper observation was started.

## CI

A dedicated workflow compiles the module and runs its isolated synthetic tests.
Record the workflow result and tested commit after GitHub Actions completes.
