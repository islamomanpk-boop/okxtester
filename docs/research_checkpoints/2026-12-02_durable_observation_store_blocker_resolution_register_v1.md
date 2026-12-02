# Durable observation store blocker resolution register v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: design tracking only; no implementation authorization

This register turns the blockers in the authoritative implementation-contract proposal and updated reconciliation spec into explicit closure evidence. A blocker is closed only when its artifact is reviewed and linked here; a proposed choice or successful documentation commit is not closure.

| ID | Blocker | Required closure evidence | Current status |
|---|---|---|---|
| B1 | Envelope/journal digest and source-binding projections | Versioned field-by-field projection, canonical byte rules, golden vectors (including Unicode), duplicate-key rejection tests, independent reproduction | OPEN |
| B2 | Genesis/empty-store initialization | Exact genesis manifest/checkpoint bytes and hashes; atomic install sequence; crash matrix for partial genesis; recovery classification tests | OPEN |
| B3 | Manifest replace + directory-fsync ambiguity | Approved recovery protocol that distinguishes confirmed durable generations from durability-unknown replacement; fault-injection and restart tests; no inference from visibility alone | OPEN |
| B4 | Capacity and retention bounds | Measured synthetic event/batch growth; approved hard ceiling, free-space reserve, record/batch limits; ENOSPC/short-write tests; documented archive/maintenance procedure | OPEN |
| B5 | Target VPS filesystem and writer lock | Actual store path, filesystem and mount options recorded; atomic rename/file+directory fsync checks; lock exclusion, process-death release and reboot tests; deployment boundary approved | OPEN |
| B6 | Independent verifier and report schema | Versioned stable report schema; read-only verifier checks source chain/head, cursors, envelope and journal hashes, committed range, checkpoint, counts; reproducibility evidence | OPEN |
| B7 | Reconciliation/crash acceptance suite | Synthetic fixtures for five assets, ordering/cursors and duplicate/missing references; every crash boundary; byte-for-byte non-mutation checks; exact-commit CI evidence | OPEN |

## Dependency order

1. Resolve B1 first because identity and byte projections define what is persisted and verified.
2. Resolve B2 and B3 together; genesis and steady-state recovery must share an unambiguous generation model.
3. Resolve B5 before making any filesystem durability claim or selecting `flock`.
4. Measure B4 using the frozen record shape from B1; do not set limits from estimates alone.
5. Freeze B6's report schema, then complete B7 against the resulting protocol and schema.
6. Conduct a final cross-document consistency review. Only then may a separately scoped implementation authorization be considered.

## Guardrails

- Do not close a blocker based solely on a proposal, code presence, or a green CI run that does not exercise the relevant failure model.
- No source/runtime changes, collector start, paper observation, exchange interaction, orders/fills/PnL, or Phase 3 gate promotion are authorized by this register.
- Preserve existing evidence and artifacts. No truncation, deletion, rollback, or destructive cleanup without separate explicit approval.
- Keep the journal-plus-manifest transaction layout a candidate until B2/B3/B5 evidence supports freezing it.

## Current disposition

All seven blockers remain **OPEN**. This register is a tracking aid, not evidence that the store is safe to implement or deploy.
