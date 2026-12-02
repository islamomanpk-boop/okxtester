# Durable observation genesis and checkpoint ancestry gap review v1

Date: 2026-12-02
Branch: detector-warmstart-v1
Status: documentation-only source review; no genesis protocol selected and no implementation authorization

## 1. Executive finding

The current checkpoint code provides useful local self-consistency and immediate-parent checks, but it does not establish a trusted empty-store genesis or independently prove complete checkpoint ancestry. The read-only replay verifies the entire evidence ledger and binds the supplied checkpoint's global and five Phase 3 route cursors to exact ledger rows, then replays only the suffix after that checkpoint. It does not reconstruct the prefix from trusted genesis and compare the resulting five-asset state with the saved checkpoint.

Therefore, a valid checkpoint hash, generation number, parent-hash-shaped field, and valid ledger chain are not by themselves proof that the checkpoint belongs to the one authorized history. B2 remains OPEN; B6 and B7 have dependent proof obligations.

## 2. Existing behavior observed in source

### 2.1 Ledger empty-path behavior

`verify_ledger(path)` returns a valid zero-row ledger with `GENESIS_HASH` when the path does not exist. For an existing file it verifies newline framing, schema, sequence continuity, previous-hash linkage, unique event IDs, allowed event types, payload object shape, event hash, and timezone-aware timestamps.

This is a low-level empty-input convention, not an authenticated durable-store genesis. It does not distinguish an intentionally initialized empty store from a missing, misplaced, deleted or not-yet-created source artifact. The zero-hash start is internal chain convention, not an external trust anchor.

### 2.2 Checkpoint generation and parent linkage

The checkpoint schema requires generation >= 1; generation 1 has a null parent hash; later generations require a SHA-256-shaped parent hash. `create_checkpoint` requires generation 1 when no previous checkpoint is supplied, and otherwise requires exactly previous generation + 1 and records the supplied previous checkpoint digest.

The writer checks a new checkpoint against the currently present checkpoint: next generation, exact immediate parent digest, nondecreasing ledger cursor, and no conflicting identity at an unchanged cursor. When no checkpoint file exists, it permits only generation 1 with a null parent.

These checks establish a local transition against the checkpoint currently supplied/present. They do not independently establish that the current checkpoint is the authorized latest head, that no earlier generation was removed, or that the parent chain reaches a trusted root.

### 2.3 Replay behavior

`replay_from_checkpoint` validates the supplied checkpoint, verifies the complete source ledger, binds the checkpoint's global cursor to the exact ledger row, and separately binds each of the five Phase 3 route cursors to its exact row. It restores the checkpoint and replays only subsequent `market_candle` records.

The report explicitly sets `persisted_observation_reconciliation` to `NOT_PERFORMED`. The reviewed replay does not traverse checkpoint parent files to a root, reconstruct the entire source prefix through the checkpoint cursor, or compare all saved aggregators, pending Phase 3 state and five phase contexts against an independently reconstructed state.

## 3. Distinct trust questions

| Question | What current checks establish | What remains unproved |
|---|---|---|
| Is a ledger internally consistent? | Hash chain and row checks from the zero-hash convention. | Is this the authoritative complete ledger, with a trusted genesis and head? |
| Is a checkpoint internally self-consistent? | Its own digest and structural/schema checks. | Was this state actually produced by the source prefix it claims? |
| Does the checkpoint point to a real ledger row? | Global cursor and five route cursors are bound to exact verified rows. | Does the saved state equal deterministic replay of every relevant row up to that cursor? |
| Does a checkpoint have a parent-shaped link? | Generation and parent digest fields are validated; writer checks immediate parent against current file. | Is every ancestor present and valid, with no gaps, forks, substitutions or rollback relative to a trusted root? |
| Is the store genuinely empty? | Missing ledger path is treated as zero rows by a helper. | Is absence an approved initialized genesis, rather than missing/corrupt/incomplete storage? |

## 4. B2 policy decisions still required

1. Define the exact empty-store genesis artifacts: schema versions, canonical bytes, names/paths, fixed initial values, hashes and any initialization manifest.
2. Define whether genesis includes an empty journal, initial checkpoint, store manifest, trusted source-ledger anchor, or a precisely specified subset. A generation-1 operational checkpoint with a ledger cursor at sequence >= 1 is not an empty-store genesis.
3. Define the trust anchor for the initial state and latest committed head. A self-hash stored beside the data is not an independent trust anchor. Specify whether the anchor is pinned externally, signed/attested, retained in a separately protected location, or established by another reviewed mechanism.
4. Define one atomic genesis installation protocol and the exact recovery classification for every partial-artifact combination.
5. Define how a restart distinguishes a deliberately empty initialized store from absent files, wrong path, missing manifest, partial initialization, or deletion.
6. Define retention and verification of every checkpoint ancestor, and how the trusted latest generation/head is established without accepting an older valid prefix as current.

No option is selected by this review. These are decisions for B2 and linked B3/B6 policy, not implementation instructions.

## 5. Required ancestry and rollback model

A future independent verifier needs a frozen, deterministic procedure to:

- load the independently trusted store identity and expected genesis/head anchor;
- enumerate the complete checkpoint generation set and manifest references without silently skipping absent artifacts;
- validate each checkpoint's exact bytes, schema, generation, parent digest and own digest;
- require exactly one generation-1 root and a contiguous generation sequence through the trusted head;
- verify each generation N parent digest equals the exact digest of generation N-1;
- reject missing parents, duplicate generations, forks, substituted ancestors, generation gaps, rollback to an older valid head and unreferenced/orphan checkpoint files according to an explicit policy;
- bind each checkpoint's global and five route cursors to exact rows in the independently verified source ledger;
- reconstruct the complete source prefix through each relevant checkpoint cursor and compare canonical state projections for all five aggregators, pending Phase 3 lifecycle state and all five incremental contexts;
- report exact inputs, bytes, versions, trust anchors, findings and non-mutation evidence.

A parent hash chain alone detects accidental inconsistency only relative to the presented root. If an attacker or operator can replace the whole chain and its local head pointer, a separate trusted head/anchor is needed to detect valid-history substitution or rollback.

## 6. Genesis crash matrix — required future fixtures

| Observed artifact state after interruption | Required classification question |
|---|---|
| No store directory or no artifacts | Is this an approved uninitialized state or wrong/missing path? |
| Empty directory only | Is directory creation itself meaningful, or is genesis still absent? |
| Only genesis manifest exists | Must classify as incomplete initialization; never silently treat as initialized. |
| Only empty journal exists | Must not infer genesis from an empty file alone. |
| Only initial checkpoint exists | Must not infer a committed store without the exact manifest/anchor protocol. |
| Manifest exists but referenced journal/checkpoint absent | Corrupt or incomplete; fail closed and preserve artifacts. |
| All genesis artifacts visible but directory fsync outcome unknown | Durability-unknown recovery hold; visibility is not proof of durable commit. |
| Valid-looking generation 1 with altered/recomputed digest | Must compare against independently trusted genesis bytes/anchor, not merely accept its self-hash. |

## 7. Ancestry and prefix-reconstruction negative fixtures

Required future acceptance coverage includes: missing generation; duplicate generation; forked children sharing one parent; wrong parent digest; replaced ancestor with a recomputed local chain; stale/rolled-back trusted head; unreferenced checkpoint; manifest pointing to wrong generation; cursor moved backward; valid cursor with altered state and recomputed checkpoint hash; missing source rows; source ledger replaced by another internally valid chain; and a checkpoint whose parent chain is valid but whose state differs from full-prefix reconstruction.

Reconstruction fixtures must cover all five assets and all five incremental phase contexts, Phase 3 pending candidate state, 4H/1D context availability, multi-asset interleaving, and restart at partial bucket boundaries. The expected comparison must use a separately versioned canonical state projection rather than comparing only checkpoint self-hashes.

## 8. Durability boundary and no-repair rule

The authoritative contract proposal correctly treats the manifest as the logical commit pointer and requires recovery hold when manifest replacement may have succeeded but directory fsync durability is uncertain. The genesis protocol must use the same rigor: no partial initialization may be auto-completed based only on which files happen to be visible.

Recovery must preserve bytes. No automatic rollback, journal truncation, orphan deletion, checkpoint replacement, or guessed repair is acceptable. A recovery classifier may report states; any repair or reconciliation action requires a separately approved procedure.

## 9. Blocker mapping

| Blocker | Effect of this review |
|---|---|
| B1 identity/projections | Requires a canonical reconstructed-state projection and exact cursor/source bindings; still OPEN. |
| B2 empty-store genesis | Main subject; genesis bytes, anchor, initialization and full ancestry remain undefined; OPEN. |
| B3 durability ambiguity | Partial genesis and uncertain directory-fsync outcomes need fail-closed classification; OPEN. |
| B4 capacity/retention | Complete ancestor retention and trusted-head history depend on explicit retention policy; OPEN. |
| B5 VPS filesystem/lock | No target filesystem, mount, fsync or lock evidence was inspected or produced here; OPEN. |
| B6 verifier/report | Must prove trusted genesis/head, full ancestry and prefix-state equality; OPEN. |
| B7 reconciliation/crash suite | Requires the crash matrix, ancestry negatives and byte-preserving restart fixtures; OPEN. |

## 10. Disposition and guardrails

All seven blockers remain OPEN. This is a source/document review only. No source files changed, no tests or workflows were run, and no collector, runtime, VPS, paper-observation or exchange activity occurred. No merge to `price-action-v1`, Price Action gate change, trading action or destructive operation is authorized.

## 11. Source basis

- `docs/research_checkpoints/2026-12-02_durable_observation_store_authoritative_implementation_contract_proposal_v1.md` — blob `7febc8ff21a155b7e730af3cecd12489a43e9479`.
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md` — blob `89cd72cc0819954e46e90b268482bbe34a693b4c`.
- `src/unified_five_phase_atomic_checkpoint_v1.py` — blob `43ec56e59f5e105e371a48798699accff4c84841`.
- `src/unified_five_phase_read_only_replay_v1.py` — blob `a8439d70de92db4767a7b445dd12596890345b2b`.
- `src/paper_evidence_ledger_v1.py` — blob `2513fd4b20b0feb0e517e7a0e213b6c845b91822`.