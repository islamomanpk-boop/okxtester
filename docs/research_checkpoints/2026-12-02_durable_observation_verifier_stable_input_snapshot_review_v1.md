# Durable observation verifier stable-input snapshot review v1

Date: 2026-12-02
Branch: detector-warmstart-v1
Stage: D0 — documentation-only snapshot and non-mutation review
Status: requirements and failure cases; no snapshot mechanism selected

## 1. Purpose and boundary

This review asks whether an independent verifier can demonstrate that every input it relied on belonged to one coherent, stable snapshot for the full verification interval—and that verification itself did not alter those inputs.

A successful digest check before reading is not enough if a file, directory entry, symlink, source artifact, ledger tail, checkpoint or verifier configuration can change before or during the read. A digest check after reading is also insufficient if the verifier consumed a mixture of versions. Likewise, observing no change at one path does not establish that the path continued to identify the same object.

This is documentation-only work on `detector-warmstart-v1`. It does not authorize implementation, tests, fixtures, workflows, collector start, VPS/runtime access or writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup, merge, policy selection or any change to canonical `price-action-v1`.

## 2. Snapshot claim must be precise

A future report should distinguish these claims:

1. **Content identity** — the bytes read match a declared digest.
2. **Object/path identity** — the input path resolved to the intended object, not a substituted symlink, mount, directory entry or replacement file.
3. **Cross-input coherence** — all inputs correspond to one defined checkpoint/source prefix, rather than a mixture of independently changing versions.
4. **Temporal stability** — the selected snapshot remained stable for the verification interval, or the verifier operated on an immutable captured copy.
5. **Non-mutation** — verifier activity did not change the protected source objects.
6. **Completeness** — the snapshot contains the entire policy-required inventory and prefix, not merely a stable subset.

These are independent dimensions. A stable, immutable, correctly hashed but incomplete snapshot cannot establish completeness. A complete inventory whose members change during reading cannot establish coherent reconstruction.

## 3. Time-of-check/time-of-use hazards

The threat model should include:

- File replaced after its digest is checked but before it is parsed.
- File modified while being read, producing a mixed byte stream.
- Directory entry replaced while a recursive inventory is in progress.
- Symlink target changed between resolution and open, or path redirected to another mount.
- Ledger appended or rewritten while global and route cursors are being resolved.
- Checkpoint replaced between checkpoint digest calculation and state restoration.
- Manifest or historical CSV replaced after its identity is recorded.
- Verifier configuration, rules file or executable changed after its identity is measured.
- A source changed and restored between two observations, evading a simple before/after comparison.
- One source remains stable while another source changes, creating a cross-input mixture.
- Concurrent writer holds an advisory lock incorrectly, uses a different lock path, or ignores the lock.
- Verification reads cached content while the report records a later on-disk version.
- A file is truncated or extended during verification, or a crash leaves a partial snapshot.
- Report output is written into a protected input tree, changing the inventory being verified.

These are plausible failure classes to test later, not claims that any occurred.

## 4. Snapshot acquisition properties

Before selecting a mechanism, the owner-approved contract should answer:

- What is the exact input inventory, including files, directories, manifests, source artifacts, policy/configuration and verifier build?
- Which object identity is authoritative: content digest, filesystem object identity, immutable object ID, version ID, or a combination?
- What defines the coherent boundary: checkpoint generation, ledger head, per-source segment heads, artifact versions, or a separately recorded snapshot manifest?
- Can the verifier use an immutable copy/snapshot, and how is that copy proven byte-identical to the admitted source?
- If copying is used, how are concurrent writes during copy detected?
- Are all writers required to honor one lock contract? What prevents a non-cooperating writer or path replacement?
- Are directory traversal, symlink handling, hard links, mount boundaries and special files explicitly specified?
- What happens when a source is missing, unreadable, changing, truncated or inconsistent?
- How are snapshot creation time, verification start/end, monotonic ordering and clock assumptions recorded?
- How are snapshot failure and recovery represented without accepting a partial inventory?

A lock alone is not an immutable snapshot. A before/after digest alone does not rule out a change-and-restore race. The chosen mechanism must be evaluated against the actual filesystem and writer model, not assumed from an API name.

## 5. Read-only and non-mutation evidence

“Read-only verifier” should be an evidenced property, not just a code intention.

The acceptance contract should identify:
- protected input roots and every permitted output location;
- whether verifier-created temporary files are allowed and where;
- whether opening files can update metadata under the target filesystem/mount configuration;
- whether logs, caches, lock files or report artifacts can enter the input inventory;
- how input content and object identities are measured before and after;
- how directory membership and metadata changes are detected;
- how mutation by another process is distinguished from mutation by the verifier;
- what evidence is retained if a mismatch is detected;
- how verification stops safely without rewriting or “repairing” source evidence.

A verifier must not silently normalize, repair, re-hash, rotate, prune, truncate or rewrite source material. Any mutation finding should preserve evidence and yield a non-PASS result. It should not attempt automatic remediation.

## 6. Snapshot manifest and report binding

A future snapshot manifest could record, subject to an approved schema:
- unique snapshot identity and schema/version;
- exact inventory and path/object resolution results;
- content digests and digest domains;
- source-native version IDs and coverage boundaries;
- checkpoint generation/parent and trusted head references;
- policy, canonicalization and verifier build/configuration identities;
- acquisition method and its guarantees;
- acquisition start/end and verification interval;
- per-object read status and before/after identity evidence;
- missing, excluded, unreadable or changing objects;
- snapshot completeness, coherence and non-mutation dispositions.

The final report must bind to the exact snapshot manifest bytes and verifier build/configuration. It must not report a result for one snapshot while citing identities measured from another. The snapshot manifest itself needs independent identity/authority; a self-hash alone cannot prove its inventory is complete.

## 7. Required failure classification

- **PASS** — approved snapshot mechanism establishes required inventory, coherence, stability and non-mutation; all other required verification checks also pass.
- **FAIL** — an executed check detects a forbidden mutation, identity mismatch, content mismatch or contradictory snapshot evidence.
- **BLOCKED** — no approved snapshot mechanism, writer model, filesystem guarantee or complete inventory exists; a required object cannot be read consistently.
- **NOT_RUN** — a check did not execute.
- **NOT_APPLICABLE** — only under explicit approved policy with a recorded reason.

Examples:
- Input changes during verification: FAIL for the detected mutation; overall verification cannot PASS.
- Before/after digests match but change-and-restore cannot be excluded under the stated threat model: BLOCKED for temporal stability.
- Stable files but no proof that the inventory is complete: BLOCKED for completeness.
- Snapshot is coherent but a trusted source head is absent: BLOCKED for source-prefix authenticity.
- Report generation is interrupted: NOT_RUN/BLOCKED, never PASS.
- An input was changed by the verifier: FAIL and preserve evidence; do not repair it.

## 8. Adversarial acceptance cases

A future acceptance suite should include:
1. Replace a file after pre-read digest measurement.
2. Modify a file during streaming read.
3. Change a symlink target between resolution and open.
4. Replace a directory entry during inventory traversal.
5. Append or alter ledger rows while cursor resolution is underway.
6. Change a checkpoint between digest validation and restore.
7. Change a source artifact and restore its original bytes before the final check.
8. Change one input while another remains stable to create a mixed-version snapshot.
9. Use a writer that ignores or misidentifies the lock.
10. Truncate/extend an input during acquisition.
11. Alter verifier configuration or executable after measurement.
12. Cause report output or temporary artifacts to modify the protected input tree.
13. Interrupt snapshot acquisition or report generation.
14. Present a stable but intentionally incomplete inventory.
15. Use a mount/path substitution while preserving a familiar path string.

Each case needs an approved expected disposition, evidence retained, and proof that no automatic repair or source rewrite occurs. These are proposed cases only; no tests or fixtures were created or run.

## 9. Blocker mapping

| Blocker | Stable-snapshot dependency |
|---|---|
| B1 — identity, digest and source projections | Exact object/content identity and coherent projection inputs. |
| B2 — genesis/empty-store initialization | Snapshot must distinguish truly empty initialized state from missing or omitted inputs. |
| B3 — ambiguous replace/fsync recovery | Snapshot must not observe or bless an ambiguous mixture of old/new durable state. |
| B4 — capacity and retention | Inventory completeness must expose missing/pruned evidence and preserve required inputs. |
| B5 — VPS filesystem and writer lock | Directly depends on filesystem, path, lock, mount and concurrent-writer guarantees. |
| B6 — independent verifier and report | Must bind reconstruction and report to one stable, complete, non-mutated snapshot. |
| B7 — reconciliation and crash acceptance | Must test concurrent changes, interrupted acquisition and change/restore ambiguity. |

All seven blockers remain **OPEN**. This review closes none of them.

## 10. Disposition

A trustworthy verification result requires more than read-only intent and matching hashes. It needs a precisely scoped inventory, a coherent snapshot boundary, stable object/content identity throughout acquisition and verification, evidence of non-mutation, and explicit handling of concurrency and interruption.

No snapshot mechanism, filesystem assumption, lock policy or acceptance threshold is selected here. No implementation, test, fixture, workflow, collector, VPS/runtime action, paper observation, exchange action, order/fill/PnL activity, destructive cleanup or merge occurred. Canonical `price-action-v1` and its control documents remain untouched.
