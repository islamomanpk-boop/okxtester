# Durable observation journal bounds and tail recovery — proposal v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: **design proposal; not implementation authorization**

## Scope

This proposal narrows journal growth and recovery behavior for the durable observation store. It does not authorize implementation, a collector, paper runtime, orders, fills, PnL, or gate promotion.

## Proposed v1 policy

1. **One append-only journal; no automatic rotation or compaction in v1.** Rotation changes the journal-chain/manifest model and should be designed and tested separately rather than added implicitly.
2. **A configured hard store-size ceiling is mandatory before enabling writes.** The value is an operator/deployment setting, not a guessed constant. It must account for journal, manifests, generation-specific checkpoints, temporary files, and retained orphan files. The ceiling and available-space reserve must be validated before a transaction begins.
3. **Fail closed before append when the next transaction could exceed the configured ceiling or required free-space reserve.** Do not partially accept a batch, prune records, overwrite an older checkpoint, or delete committed data to make room. Report a distinct capacity-blocked result; retry only after an explicitly reviewed offline maintenance procedure.
4. **The 1 MiB record limit remains a proposed per-record protocol limit**, enforced before parsing. Oversized records reject the transaction before any durable mutation. The implementation must also bound total batch bytes before append.
5. The manifest is the **logical commit pointer**, not proof of durability in the ambiguous replace/fsync case. Recovery validates the committed byte range and chain only after commit state is established. A manifest-replace/directory-fsync ambiguity enters recovery hold; do not infer commitment from visibility.
6. **Recovery does not truncate or rewrite the journal.** In an unambiguous recovery state, report bytes after the established committed boundary as an uncommitted tail. In durability-unknown recovery hold, do not classify the visible tail as safely uncommitted until the approved recovery procedure establishes the boundary.
7. **Orphan generation-specific checkpoints are reported, not automatically deleted.** No automatic rollback to an older manifest or checkpoint is permitted.
8. If the accepted manifest points to missing, malformed, or hash-mismatched committed content, recovery fails closed. This is corruption, not an uncommitted tail.

## Required evidence before freezing

- Measure representative and worst-case observation/batch sizes using synthetic fixtures; document expected growth and a defensible deployment ceiling.
- Test capacity checks and failure paths (including short writes, disk-full, and free-space changes) without modifying committed bytes.
- Test crash recovery with valid, invalid, LF-terminated, and partial-record tails; verify byte-for-byte preservation of the committed prefix.
- Verify repeated recovery is idempotent and does not mutate the journal, manifest, or committed checkpoints.
- Define operator-visible diagnostics for capacity block, orphan tail, orphan checkpoint, and durability-unknown hold.

## Open questions

- What store-size ceiling and free-space reserve fit the actual VPS filesystem and expected event rate? This requires measurement; do not guess.
- What offline maintenance/archive procedure is permitted once capacity is reached?
- Whether a future version needs segmented journals/rotation, and how segment identity and manifest chaining would work.
- How the approved durability-unknown recovery procedure establishes the committed boundary.

## Decision

Use the above as the v1 implementation candidate only after review and tests. No size values, filesystem guarantees, or operational readiness are asserted here.
