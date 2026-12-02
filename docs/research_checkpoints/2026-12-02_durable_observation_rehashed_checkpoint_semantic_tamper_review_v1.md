# Durable observation re-hashed checkpoint semantic-tamper review v1

Date: 2026-12-02
Branch: detector-warmstart-v1
Stage: D0 — documentation-only trust and verifier review
Status: attack-surface inventory and proof obligations; no trust policy selected

## 1. Purpose and boundary

This review examines a specific trust failure: a checkpoint is modified, then its nested and outer hashes are recomputed consistently. Can an independent verifier detect that the state is semantically false even though the file is internally self-consistent?

The key distinction is between **integrity of supplied bytes** and **correctness of the state those bytes claim to represent**. Recomputing a digest can prove that a particular byte sequence matches that digest. It cannot prove that the sequence was derived from the authentic, complete source history or that its semantic state is correct.

This is D0 documentation only on `detector-warmstart-v1`. It does not authorize source implementation, verifier implementation, tests, fixtures, workflows, collector start, VPS/runtime access or writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup, merge, policy selection or any change to canonical `price-action-v1`.

## 2. What a self-consistent re-hash establishes—and what it does not

Assume an attacker or faulty writer changes a checkpoint field, recomputes any affected nested digest, recomputes the top-level checkpoint digest, and updates any locally dependent references.

If the verifier only checks:
- schema validity;
- canonical serialization and digest recomputation;
- immediate parent digest linkage;
- ledger hash-chain consistency;
- cursor references that resolve to existing rows;
- internally consistent nested manifests;

then the altered checkpoint may still satisfy those structural checks.

Those checks can establish internal consistency relative to the supplied objects. They do not independently establish:
- authenticity of the checkpoint's author or writer;
- authenticity/completeness of its parent ancestry;
- completeness and authenticity of the source prefix;
- correctness of its semantic phase state;
- equivalence to state rebuilt from the source history;
- that no source rows or lifecycle events were omitted;
- that the state was available at the claimed historical time.

A self-hash is not an external trust anchor. A re-hashed semantic mutation is therefore a required adversarial case, not an exotic edge case.

## 3. Semantic tamper classes

A future verifier threat model should cover at least these mutation classes:

| Mutation class | Example | Why hashes alone are insufficient |
|---|---|---|
| Scalar state alteration | Change a range boundary, structure level, ER/RV value or retained last output | Recomputed digest only authenticates the altered bytes as a new object |
| History truncation | Remove earlier context bars or lifecycle rows, then update cursors/digests | Internal references may remain valid while required history is missing |
| History substitution | Replace a source row with another valid row and re-hash dependent manifests | Structural validity does not establish source authority or correct row membership |
| Cursor movement | Move a cursor to a different valid ledger row and update checkpoint digest | Existence of the row does not prove it is the correct prefix boundary |
| Pending-state alteration | Change a Phase 3 candidate from pending to finalized/rejected, or alter first-eligible minute | Valid-looking lifecycle state may contradict the actual event sequence |
| Per-asset divergence | Alter one asset context while leaving other contexts unchanged | Top-level digest covers bytes, not five-asset semantic consistency |
| Cross-phase inconsistency | Alter a phase output without corresponding causal inputs or dependency state | Hashes do not enforce domain invariants unless independently recomputed |
| Source-manifest substitution | Bind a checkpoint to a different valid manifest | A valid manifest digest does not prove it is the intended or trusted manifest |
| Ancestry rewrite | Recompute child and parent links within a fabricated checkpoint chain | A self-consistent chain may have no independently trusted root |
| Mixed-source projection change | Reclassify a historical row as live or change the selected canonical prefix | Digest checks do not establish source-mode or causal-availability policy |
| Omitted-event attack | Remove an event that would alter the resulting state, then re-hash the remaining sequence | A chain over the supplied rows cannot prove a missing row never existed |
| Canonicalization ambiguity | Exploit different JSON/decimal/Unicode serialization paths | Distinct byte contracts can produce inconsistent identity or digest interpretations |

This list is a threat inventory, not evidence that any such tampering has occurred.

## 4. Required trust layers

A defensible verification argument needs several independent layers. None can be substituted for another:

1. **Byte integrity** — recompute exact hashes using the correct versioned canonicalization and digest domain.
2. **Reference integrity** — resolve every referenced object to exactly one immutable object/row under the declared source schema.
3. **Source authority** — establish why the source object is trusted for the claim being made, using a separately governed anchor or admission policy.
4. **Prefix completeness** — establish the expected source interval, genesis/head or artifact boundary, and prove all required records are accounted for.
5. **Semantic reconstruction** — rebuild state from the independently resolved source prefix using the approved deterministic rules.
6. **Projection equality** — compare the rebuilt canonical semantic projection with the checkpoint's claimed projection.
7. **Verifier independence** — establish that the verifier does not merely trust producer-computed state or reuse the same untrusted assumptions.
8. **Report authenticity and completion** — bind the final report to exact inputs, verifier build and a complete run; any signature authenticates the signer's statement, not market truth.

A PASS at an earlier layer must not imply a PASS at a later layer.

## 5. Independent semantic reconstruction requirements

For a semantic-tamper test, the verifier must not accept the checkpoint's own state as the expected answer. It must independently derive the expected state from an independently admitted and complete source prefix.

The reconstruction contract must define:
- trusted genesis/source inventory and final head or artifact boundary;
- exact canonical prefix membership and ordering;
- source-mode and transition policy, if multiple modes are admitted;
- exact instrument/product/contract identity;
- event-time and availability semantics;
- canonicalization and numeric precision rules;
- aggregation rules and exact constituent membership;
- phase-specific state transition rules;
- lifecycle event ordering and pending-state reconstruction;
- checkpoint generation/ancestry rules;
- canonical semantic projection schema and equality semantics.

Only then can the verifier compare independently rebuilt values for:
- Phase 3 range/context state, threshold seed binding and pending/finalized candidate lifecycle;
- each of the five Phase 1/2/4/5 per-asset 4H structure, daily structure and ER/RV contexts;
- retained last input/output values;
- shared aggregation state and source positions;
- global and per-asset cursors;
- all derived manifests and source references.

A partial replay from the supplied checkpoint plus suffix is not full independent reconstruction of the prefix. The known current replay limitation remains: it restores the supplied checkpoint, replays the suffix and reports persisted-observation reconciliation as `NOT_PERFORMED`; it does not independently rebuild all prior state from trusted genesis.

## 6. Independent anchor and ancestry problem

Even a complete semantic rebuild is only as trustworthy as its inputs and rules. A fabricated source prefix can produce a reproducible state that matches a fabricated checkpoint.

The verifier therefore needs an independently governed root of trust for:
- source inventory and admitted source modes;
- ledger genesis and trusted final head, where ledger evidence is used;
- historical artifact identity and admission metadata;
- transition and reconciliation policy versions;
- checkpoint ancestry and expected generation;
- verifier build identity and report completion.

A parent digest supplied only by the child checkpoint is not independent ancestry evidence. A locally re-hashed chain can be self-consistent but fabricated. The exact anchor mechanism, key custody, signer authority, rotation/revocation, offline recovery and audit procedure remain undecided.

A digital signature, if adopted, would prove that a key signed specific bytes. It would not prove that the signer selected authentic market data, that the source was complete, or that the checkpoint state was semantically correct.

## 7. Digest domains and canonicalization must remain distinct

The existing design has separate identity domains, including ledger event ID/hash, candle source event ID/hash, candidate payload source references, envelope event ID/SHA-256, manifest digest, checkpoint digest and any external trust anchor.

The verifier must not conflate them or treat one as proof of another. In particular:
- the envelope-v1 canonicalization uses `ensure_ascii=True`;
- ledger and Phase 3 manifest helpers use UTF-8 with `ensure_ascii=False`;
- decimal formatting, Unicode escaping, key ordering and newline treatment require explicit golden vectors;
- a digest must always be interpreted with its object type, schema/canonicalization version and exact byte domain.

Re-hashing a checkpoint under a different serialization contract must not be accepted as a valid update to another digest domain.

## 8. Verifier result classification

A future report should distinguish:

- **PASS** — required trust, source, completeness, reconstruction and semantic-equality checks independently completed under approved policy.
- **FAIL** — an executed check found a contradiction, such as a semantic projection mismatch, invalid digest, wrong source row or forbidden mutation.
- **BLOCKED** — a required trust anchor, policy, source artifact, complete prefix or reconstruction rule is missing or undecided.
- **NOT_RUN** — the check was not executed.
- **NOT_APPLICABLE** — only where an approved policy explicitly excludes the check with a recorded rationale.

Examples:
- Correct checkpoint digest but semantic projection differs from independent rebuild: FAIL.
- Correct ledger chain but no trusted external head: BLOCKED for complete-prefix authenticity.
- Re-hashed checkpoint with fabricated ancestry and no independent root: BLOCKED for ancestry trust; FAIL if a trusted anchor disproves it.
- Verifier interrupted before all checks and report completion: NOT_RUN/BLOCKED, never PASS.
- Inputs changed during verification: BLOCKED for claims requiring one coherent immutable snapshot.

An overall PASS must be impossible while any required trust layer or semantic projection remains unresolved.

## 9. Required adversarial vectors and negative fixtures

Before implementation or acceptance, an owner-approved fixture set should include:

1. Change one checkpoint scalar and recompute all affected hashes.
2. Change one Phase 3 candidate lifecycle state and re-hash.
3. Alter one of the five asset contexts and re-hash.
4. Remove an earlier context bar while keeping later cursors structurally valid.
5. Omit a lifecycle event that would change candidate disposition.
6. Move a cursor to another valid ledger row and recompute the checkpoint digest.
7. Replace a source reference with a different valid row of the same instrument.
8. Bind a valid but unintended source manifest.
9. Fabricate a fully self-consistent parent/child checkpoint chain without a trusted root.
10. Supply a correct digest for an incomplete ledger prefix.
11. Change source-mode classification while keeping candle values unchanged.
12. Change decimal/Unicode serialization and recompute using the wrong canonicalization version.
13. Alter a derived 4H/daily value without changing its constituent records.
14. Alter constituent membership while preserving the resulting OHLCV.
15. Present a stale trusted head or rolled-back ancestry.
16. Mutate source inputs during verification.
17. Interrupt report generation after some checks pass.
18. Supply a signed report whose inputs are not independently anchored.

Each vector must specify exact expected result, source evidence, anchor dependencies, semantic projection, report fields and downstream BLOCKED dependencies. These are proposed acceptance obligations only; no tests or fixtures were created or run.

## 10. Report fields required to expose the trust argument

A future independent report should expose, at minimum:
- checkpoint identity, generation, schema and exact digest domain;
- parent checkpoint reference and independently verified ancestry status;
- source inventory digest and external anchor status;
- ledger genesis/head and completeness status;
- historical/REST artifact admission and coverage status, if applicable;
- canonical prefix definition and policy version;
- per-source exact reference resolution and coverage;
- normalization/aggregation contract versions;
- checkpoint-supplied state projection digest;
- independently rebuilt state projection digest;
- field-by-field semantic differences and phase/asset scope;
- source-mode and causal-availability dispositions;
- verifier build identity and independence evidence;
- immutable input snapshot and non-mutation status;
- each check's PASS/FAIL/BLOCKED/NOT_RUN/NOT_APPLICABLE result;
- report completion marker and any signature/anchor metadata.

The report must make it impossible to confuse “checkpoint bytes hash correctly” with “checkpoint state independently matches authentic complete history.”

## 11. Blocker mapping

| Blocker | Re-hashed semantic-tamper dependency |
|---|---|
| B1 — identity, digest and source projections | Correct digest domains, canonical state projection, object identity and exact reference resolution. |
| B2 — genesis/empty-store initialization | Independently trusted genesis/source inventory and complete ancestry; no self-declared empty prefix. |
| B3 — ambiguous replace/fsync recovery | Recovery must distinguish committed state from re-hashed but ambiguously persisted state without guessing. |
| B4 — capacity and retention | Preserve full source prefix, parent checkpoints and evidence required for independent rebuild and adversarial audit. |
| B5 — VPS filesystem and writer lock | Stable read-only snapshot and root/path identity during independent reconstruction. |
| B6 — independent verifier and report | Independent trust anchors, full-prefix reconstruction, semantic projection comparison and complete report. |
| B7 — reconciliation and crash acceptance | Re-hash mutation, omitted-event, forged-ancestry, interrupted-report and semantic mismatch acceptance cases. |

All seven blockers remain **OPEN**. This review closes none of them.

## 12. Disposition

The principal conclusion is that digest correctness is necessary but insufficient. A verifier that only validates self-consistent hashes, references and suffix replay can accept a semantically altered checkpoint if all dependent hashes are recomputed. Detecting that case requires an independently anchored, complete source prefix and deterministic reconstruction of the claimed state, followed by canonical semantic projection comparison.

The actual trust-anchor mechanism, canonical prefix, reconstruction rules, report signature policy and verifier implementation remain unselected. This review does not authorize or claim any test, implementation or runtime result.

No code/tests/fixtures/workflows, collector, VPS, runtime writes, paper observation, exchange actions, orders/fills/PnL, destructive cleanup or merge occurred. Canonical `price-action-v1` and its control documents remain untouched.
