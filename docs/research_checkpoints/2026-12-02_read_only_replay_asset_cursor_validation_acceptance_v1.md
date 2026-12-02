# Read-only replay coordinator: exact asset cursor validation acceptance

Date: 2026-12-02  
Branch: `detector-warmstart-v1`

## Decision

Accept the read-only replay coordinator's exact asset-cursor validation at the tested unit scope.

## Evidence

- Coordinator implementation commit: `e7fba8f0f7a7a1dbab0df891568e98e8c19f1bca`
- Replay test adaptation commit: `c9fea89a083f903b9c6d63cf5e9d3a26cf077972`
- Direct validator regression tests commit: `d2983a968986bd321005f8671104dcd984866679`
- CI run [46811904207](https://github.com/islamomanpk-boop/okxtester/actions/runs/46811904207): SUCCESS.
- Tests exercise exact matching ledger rows for all five assets and reject an altered event hash. Existing replay tests also verify cursor mismatch rejection and read-only ledger preservation.

## Scope and limitations

This accepts only the tested read-only replay/cursor-integrity component. It does not establish persisted envelope reconciliation, cross-route exactly-once delivery, a live collector/runtime, VPS crash/resource/stop/alert readiness, paper observation, orders, fills, PnL, profitability, or any Phase 3 execution gate pass. No ledger or checkpoint was changed by the tests.

## Next bounded engineering item

Review and specify durable observation-event reconciliation (including duplicate/restart behavior) before implementation. Keep the system offline and execution-disabled; do not begin paper observation without all required gates and separate user approval.
