# Durable observation decision-to-verifier traceability map v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation/inventory only  
Status: traceability mapping only; no acceptance check has passed

## 1. Purpose and boundary

This map links the unresolved decision IDs in `2026-12-02_durable_observation_unresolved_decision_by_decision_register_v1.md` to the independent-verifier check IDs in `2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md` and to concrete acceptance fixture families.

It answers: once a policy is explicitly selected and its contract frozen, what must the verifier check, what evidence must exist, and what tests would be needed before a blocker could be considered for closure?

This is not implementation authorization. It does not convert existing partial code coverage into a PASS, select any policy, close any blocker, or authorize tests, workflows, collector operation, VPS inspection/write, paper observation, exchange interaction, or branch merge. All B1–B7 remain OPEN; canonical `price-action-v1` remains untouched.

## 2. Traceability vocabulary

- **Decision**: unresolved owner policy or contract item, identified by SA/ID/GE/TX/FS/CP/IV in the decision register.
- **Verifier check**: stable `IV-*` check ID from the existing independent-verifier inventory. A mapped check is a required proof obligation, not a passing result.
- **Acceptance fixture**: a proposed reproducible positive/negative/fault fixture. Fixture IDs below are planning labels only; no fixture is created or executed here.
- **Evidence artifact**: exact source snapshot, trust anchor, row, manifest, checkpoint generation, report or target-environment record that must be identified in the eventual report.

A check may be **POLICY_BLOCKED** until its upstream decision is recorded, **NOT_RUN** when not attempted, **BLOCKED** when required authority/input is absent, and **PASS** only after it runs against identified trusted inputs and all assertions succeed. Existing partial coverage is never promoted to PASS by this mapping.

## 3. Source authority and event-scope traceability

| Decision ID | Verifier checks | Acceptance fixtures / evidence required | Blockers |
|---|---|---|---|
| SA-01 source-mode authority | IV-LED-006/007, IV-SRC-001, IV-ENV-003, IV-CKP-004, IV-RPT-001 | SRC-001: one frozen source-mode fixture per admitted mode; SRC-002: unapproved-mode rejection; SRC-003: missing/invalid trust root; SRC-004: source-mode substitution. Evidence: versioned allowlist, immutable source snapshot and trusted head. | B1, B6 |
| SA-02 historical CSV / REST admissibility | IV-SRC-001/002/003, IV-SRC-006, IV-ENV-001 | SRC-010: byte-pinned CSV and row-index resolution; SRC-011: changed bytes at same path; SRC-012: REST bridge cursor/provenance; SRC-013: missing/duplicate row; SRC-014: cross-mode reference rejection. Evidence: exact artifact bytes, schema, row identity and provenance contract. | B1, B6, B7 |
| SA-03 trusted source root/head | IV-LED-007, IV-CKP-003, IV-RPT-001 | AUTH-001: correct trusted head; AUTH-002: stale head; AUTH-003: substituted/recomputed ledger with no matching external anchor; AUTH-004: trust-anchor rotation/rollback. Evidence: externally controlled trust material and verifier provenance. | B2, B6 |
| SA-04 cluster-finalized scope | IV-ENV-002/003, IV-SRC-001, IV-JRN-002, IV-RPT-001 | EVT-001: each of four lifecycle event families; EVT-002: unsupported family; EVT-003: cluster membership missing/duplicated/reordered; EVT-004: explicit exclusion disposition; EVT-005: producer/envelope/verifier/report scope mismatch. Evidence: versioned event-family contract and deterministic cluster identity/member order if included. | B1, B6, B7 |
| SA-05 event-family evolution | IV-LED-005, IV-ENV-001/002, IV-RPT-001 | EVT-010: supported older/newer schema; EVT-011: unknown family; EVT-012: unknown field/version behavior; EVT-013: incompatible schema downgrade. Evidence: compatibility matrix and schema registry. | B1, B6, B7 |

## 4. Identity, canonicalization and source-projection traceability

| Decision ID | Verifier checks | Acceptance fixtures / evidence required | Blockers |
|---|---|---|---|
| ID-01 preserve envelope-v1 bytes | IV-ENV-001, IV-JRN-001 | ID-001: known envelope golden vectors; ID-002: non-ASCII payload; ID-003: exact old/new implementation byte parity. Evidence: canonical bytes, digest, schema and versioned vector corpus. | B1, B6 |
| ID-02 logical identity/conflict rules | IV-ENV-001/003, IV-SRC-001, IV-JRN-001/002 | ID-010: same ID/same digest; ID-011: same ID/different digest; ID-012: same digest/different provenance; ID-013: duplicate logical identity in expected and persisted streams. Evidence: frozen per-family identity projection and conflict matrix. | B1, B6, B7 |
| ID-03 source-binding tuple per source mode | IV-SRC-001/002/003/004/005/006, IV-CKP-004 | SRC-020: exactly one match; SRC-021: zero matches; SRC-022: multiple matches; SRC-023: wrong asset/instrument/type/time/schema; SRC-024: correct ID with conflicting digest or source head. Evidence: source-mode-specific tuple, exact source row location and resolver output. | B1, B6, B7 |
| ID-04 journal digest/chain | IV-JRN-001/002/003, IV-RPT-001 | JRN-001: canonical journal golden vectors; JRN-002: record tamper; JRN-003: range/head mismatch; JRN-004: same logical ID with altered provenance; JRN-005: explicitly documented no-journal-digest alternative if selected. Evidence: journal schema, byte function, digest domain and committed-range manifest. | B1, B6, B7 |
| ID-05 strict raw JSON and types | IV-LED-002, IV-LED-003, IV-LED-004, IV-LED-005, IV-ENV-001, IV-JRN-001 | PAR-001: duplicate keys; PAR-002: bool as integer sequence; PAR-003: wrong scalar/object/array types; PAR-004: NaN/infinity; PAR-005: malformed UTF-8; PAR-006: missing newline; PAR-007: exact size limit and one byte over. Evidence: raw bytes and parser contract. | B1, B4, B6, B7 |
| ID-06 timestamp/order semantics | IV-LED-005, IV-SRC-004/005, IV-ENV-001/003 | TIME-001: timezone offsets; TIME-002: precision boundary; TIME-003: equal event timestamps; TIME-004: receipt after availability boundary; TIME-005: out-of-order arrival; TIME-006: deterministic replay order. Evidence: normalized timestamp representation and tie-breaker. | B1, B6, B7 |
| ID-07 manifest projection registry | IV-SRC-002/003/004/006, IV-ENV-001, IV-JRN-002 | MAN-001: Phase 3 15m exactly 15 ordered minute rows; MAN-002: Phase 3 4H chain resolves 16 15m manifests/240 minute rows; MAN-003: unified 4H exactly 240 rows; MAN-004: daily exactly 1,440 rows; MAN-005: wrong schema/order/count/hash. Evidence: separate named versioned projection definitions and recomputed digests. | B1, B6, B7 |
| ID-08 Phase 3 13-bar context proof | IV-SRC-006, IV-ENV-001 | CTX-001: all 13 bars resolve to unique source evidence; CTX-002: missing/duplicate/reordered bar; CTX-003: context digest recomputation; CTX-004: family-specific lag/end-time violation. Evidence: either per-bar constituent references or an independently anchored immutable context artifact, as explicitly selected. | B1, B6, B7 |
| ID-09 candidate source resolver registry | IV-SRC-001, IV-ENV-001/002, IV-JRN-002 | CAND-001: rejection source resolution; CAND-002: raw breakout crossing resolution; CAND-003: failed-breakout source-breakout plus confirmation linkage; CAND-004: synthetic ID distinguished from physical row ID; CAND-005: missing/wrong versioned source artifact. Evidence: resolver registry, exact artifact bytes, row set, family and rule version. | B1, B6, B7 |
| ID-10 first-minute/gap semantics | IV-SRC-005, IV-ENV-003, IV-JRN-002 | GAP-001: exact first eligible minute; GAP-002: expected minute absent and earliest later row; GAP-003: earlier eligible row exists; GAP-004: delayed/out-of-order receipt; GAP-005: authoritative source ends before resolution; GAP-006: source-mode-specific gap/censoring result. Evidence: complete ordered source interval and frozen end-of-source semantics. | B1, B6, B7 |

## 5. Genesis and checkpoint ancestry traceability

| Decision ID | Verifier checks | Acceptance fixtures / evidence required | Blockers |
|---|---|---|---|
| GE-01 absent vs initialized-empty | IV-LED-006/007, IV-CKP-002, IV-DUR-001 | GEN-001: store path absent; GEN-002: explicitly initialized empty; GEN-003: partially initialized; GEN-004: empty ledger without trusted genesis marker. Evidence: distinct exact states and report classifications. | B2, B3, B6 |
| GE-02 genesis representation | IV-CKP-002, IV-DUR-001, IV-JRN-003 | GEN-010: exact initial bytes; GEN-011: interruption at each genesis write/fsync/rename boundary; GEN-012: partial manifest/checkpoint; GEN-013: restart classification. Evidence: frozen genesis byte contract and atomic initialization sequence. | B2, B3 |
| GE-03 trusted head anchor | IV-LED-007, IV-CKP-003, IV-RPT-001 | AUTH-010: valid root/head; AUTH-011: wrong head; AUTH-012: head rollback; AUTH-013: internally rehashed but externally unanchored history. Evidence: independent head authority and report binding. | B2, B6 |
| GE-04 complete ancestry | IV-CKP-001/003/004, IV-RPT-001 | ANC-001: complete chain; ANC-002: missing generation; ANC-003: fork; ANC-004: substituted parent; ANC-005: generation gap; ANC-006: rollback; ANC-007: retention boundary. Evidence: all retained generation artifacts and trusted root traversal. | B2, B6, B7 |
| GE-05 checkpoint semantic correctness | IV-CKP-005/006, IV-SRC-002/003/004/006 | STATE-001: full-prefix rebuild from genesis; STATE-002: all five asset aggregators; STATE-003: Phase 3 pending/breakout/rejection/observer state; STATE-004: five incremental phase contexts; STATE-005: rehashed semantic tampering; STATE-006: canonical state projection equality. Evidence: independently reconstructed state and exact comparison report. | B2, B6, B7 |

## 6. Transaction and durability recovery traceability

| Decision ID | Verifier checks | Acceptance fixtures / evidence required | Blockers |
|---|---|---|---|
| TX-01 commit order | IV-JRN-003, IV-DUR-001/002, IV-NON-001 | TXN-001: each journal/checkpoint/manifest operation boundary; TXN-002: acknowledgement only after contractually durable commit; TXN-003: restart after each interruption. Evidence: frozen state-transition table and fault-injection results. | B3, B5, B7 |
| TX-02 ambiguous commit boundary | IV-DUR-001, IV-JRN-003, IV-RPT-001 | TXN-010: manifest replace succeeds then directory fsync fails/unknown; TXN-011: restart with either visible state; TXN-012: no inference, rollback, truncate or new write while unresolved. Evidence: deterministic recovery classification. | B3, B5, B7 |
| TX-03 recovery authority | IV-DUR-001, IV-RPT-001 | TXN-020: unauthorized actor/action rejected; TXN-021: authorized evidence package; TXN-022: recovery decision audit trail. Evidence: owner-approved authority and action matrix. | B3, B6, B7 |
| TX-04 artifact classification | IV-DUR-001, IV-JRN-003, IV-NON-001 | TXN-030: committed/uncommitted/orphan/partial/corrupt/unknown artifacts; TXN-031: referenced artifact missing; TXN-032: unexpected artifact or symlink. Evidence: complete store-root inventory and no-repair classifier. | B3, B5, B6, B7 |
| TX-05 restart behavior | IV-DUR-001/002, IV-NON-001 | TXN-040: process death at each boundary; TXN-041: idempotent retry only after confirmed durable state; TXN-042: recovery hold prevents mutation; TXN-043: byte-for-byte before/after equality. Evidence: restart report and full mutation inventory. | B3, B5, B7 |

## 7. Filesystem, lock and capacity traceability

| Decision ID | Verifier checks | Acceptance fixtures / evidence required | Blockers |
|---|---|---|---|
| FS-01 store root/inventory | IV-LED-001, IV-DUR-002, IV-NON-001 | FS-001: exact root inventory; FS-002: missing/extra/orphan files; FS-003: symlink/path escape; FS-004: path replacement/race; FS-005: two-read snapshot consistency. Evidence: root identity and before/after inventory. | B5, B6, B7 |
| FS-02 filesystem/mount | IV-DUR-002, IV-NON-001 | FS-010: actual filesystem/mount identification; FS-011: same-directory rename; FS-012: file fsync; FS-013: directory fsync; FS-014: reboot/durability behavior. Evidence: target mount and test environment records. | B5, B7 |
| FS-03 lock semantics | IV-DUR-002, IV-NON-001 | LOCK-001: concurrent writer exclusion; LOCK-002: process death releases lock; LOCK-003: competing reader/writer policy; LOCK-004: lock file substitution/race. Evidence: target lock ownership contract and process-level tests. | B5, B7 |
| FS-04 quotas/failure model | IV-DUR-002/003 | CAP-001: quota limit; CAP-002: inode exhaustion; CAP-003: read-only remount; CAP-004: I/O error and fsync failure. Evidence: target quota/mount assumptions. | B4, B5, B7 |
| FS-05 target evidence | IV-DUR-002, IV-RPT-001 | FS-020: exact target configuration evidence; FS-021: exact commit/environment binding; FS-022: independent reproduction. Evidence: separately authorized target-environment report. | B5, B6, B7 |
| CP-01 workload envelope | IV-LED-004, IV-DUR-003 | CAP-010: measured event rate and size distribution; CAP-011: burst/batch size; CAP-012: checkpoint/temp/orphan/report growth. Evidence: measured representative workload and reproducible method. | B4, B6 |
| CP-02 ceiling/reserve | IV-LED-004, IV-DUR-003 | CAP-020: exact limit; CAP-021: one byte/record over; CAP-022: free-byte reserve; CAP-023: inode reserve; CAP-024: whole-transaction refusal before mutation. Evidence: owner-approved limits and target capacity model. | B4, B5, B7 |
| CP-03 observation horizon | IV-DUR-003, IV-RPT-001 | CAP-030: horizon at approved worst-case rate; CAP-031: peak/burst headroom; CAP-032: horizon recalculation when assumptions change. Evidence: bounded capacity calculation. | B4, B6 |
| CP-04 retention/archive | IV-CKP-003, IV-DUR-003, IV-NON-001 | RET-001: retained ancestry; RET-002: archive integrity; RET-003: restore and independent verification; RET-004: attempted unapproved deletion/rotation rejected. Evidence: explicit policy and archive/restore proof if selected. | B2, B4, B7 |
| CP-05 exhaustion semantics | IV-DUR-001/003, IV-NON-001 | CAP-040: ENOSPC before/during append; CAP-041: short write; CAP-042: failed fsync; CAP-043: no truncate/delete/auto-rotate; CAP-044: durable hold/report. Evidence: exact fail-closed behavior. | B3, B4, B7 |

## 8. Independent verifier/report traceability

| Decision ID | Verifier checks | Acceptance fixtures / evidence required | Blockers |
|---|---|---|---|
| IV-01 verifier trust model | IV-LED-007, IV-CKP-003, IV-RPT-001 | RPT-001: verifier source/build identity; RPT-002: trusted source/head binding; RPT-003: independent reviewer reproduction. Evidence: pinned verifier commit/build and trust policy. | B6 |
| IV-02 stable input snapshot | IV-LED-001, IV-NON-001, IV-DUR-002 | SNAP-001: immutable snapshot captured once; SNAP-002: mutation between separate reads; SNAP-003: unexpected/missing/symlinked artifacts; SNAP-004: digest before/after mismatch. Evidence: snapshot manifest and complete store-root inventory. | B5, B6, B7 |
| IV-03 full-prefix reconstruction | IV-CKP-005, IV-CKP-006, IV-SRC-002, IV-SRC-003, IV-SRC-004, IV-SRC-006 | STATE fixture family STATE-001–006 above. Evidence: independently rebuilt state from trusted genesis; supplied checkpoint cannot be used as the proof origin. Explicitly covers daily-context manifest resolution (IV-SRC-003) and canonical reconstructed-versus-stored state comparison (IV-CKP-006). | B2, B6, B7 |
| IV-04 persisted journal reconciliation | IV-JRN-001, IV-JRN-002, IV-JRN-003, IV-ENV-003 | JRN-010: exact expected/persisted equality; JRN-011: missing row; JRN-012: extra row; JRN-013: duplicate; JRN-014: reorder; JRN-015: same ID/different digest; JRN-016: source provenance mismatch. Evidence: full expected envelope stream and committed journal range. | B1, B6, B7 |
| IV-05 report schema/status | IV-RPT-001 and one row for every applicable IV check | RPT-010: PASS only with actual evidence; RPT-011: missing authority => BLOCKED; RPT-012: unattempted => NOT_RUN; RPT-013: explicit limitations and evidence links; RPT-014: deterministic report serialization. Evidence: frozen report schema and check registry. | B6 |
| IV-06 report attestation | IV-RPT-001, IV-LED-007 | RPT-020: report self-hash; RPT-021: missing/wrong external attestation; RPT-022: report bound to trusted verifier/head. Evidence: selected attestation/head policy and external proof if required. | B6 |
| IV-07 non-mutation proof | IV-NON-001, IV-LED-001 | MUT-001: byte-for-byte source file equality; MUT-002: directory inventory equality; MUT-003: no created/deleted/renamed files; MUT-004: incomplete before/after observation must not PASS. Evidence: complete pre/post snapshot hashes and metadata. | B6, B7 |

## 9. Cross-cutting acceptance matrix by blocker

| Blocker | Required verifier coverage | Minimum acceptance families |
|---|---|---|
| B1 — identity, digest and source projections | IV-LED-002–005; IV-SRC-001–006; IV-ENV-001/002; IV-JRN-001 | ID, PAR, TIME, SRC, MAN, CTX, CAND, GAP, EVT, JRN |
| B2 — empty-store genesis | IV-LED-007; IV-CKP-001–003 | AUTH, GEN, ANC |
| B3 — durability ambiguity recovery | IV-CKP-002; IV-JRN-003; IV-DUR-001 | GEN, TXN |
| B4 — capacity and retention | IV-LED-004; IV-DUR-003 | PAR-007, CAP, RET |
| B5 — VPS filesystem and lock | IV-DUR-002; IV-NON-001 | FS, LOCK, SNAP, TXN |
| B6 — independent verifier/report | All applicable IV-LED, IV-SRC, IV-ENV, IV-CKP, IV-JRN, IV-DUR, IV-NON and IV-RPT checks | All source, authority, reconstruction, snapshot and report families |
| B7 — reconciliation and crash suite | IV-ENV-003; IV-CKP-005/006; IV-JRN-002; IV-DUR-001/002/003; IV-NON-001 | JRN, STATE, TXN, FS, LOCK, CAP, MUT |

## 10. Required report shape for traceability

For every applicable verifier check, the eventual report should contain at least:
- stable `check_id` and `check_version`;
- mapped decision ID(s) and blocker ID(s);
- status: `PASS`, `FAIL`, `BLOCKED` or `NOT_RUN`;
- exact input snapshot ID and artifact/row references;
- source blob/commit and schema/projection versions;
- expected value, observed value and comparison result where applicable;
- fixture/test ID and exact commit/environment for empirical evidence;
- reason and limitations for every `BLOCKED` or `NOT_RUN` result.

A check with no approved policy, trusted source/head, stable input snapshot or required evidence must not be marked PASS. A test name or CI-green badge alone is not proof; the report must bind results to the exact contract, fixture, input and commit.

## 11. Current implementation coverage is not acceptance

The source inventory records some existing checks: ledger chain continuity, checkpoint structure/self-hash, cursor-to-row matching, selected source validation, atomic writer fsync/replace patterns and suffix replay. Those are useful partial components, but this map deliberately does not mark them as accepted verifier checks.

In particular, the reviewed replay starts from a supplied checkpoint and replays the suffix; it does not independently reconstruct the full prefix from trusted genesis. It explicitly reports `persisted_observation_reconciliation=NOT_PERFORMED`. The current report self-hash is not an external attestation. No current evidence establishes target VPS filesystem durability, full source-reference resolution, complete ancestry, semantic checkpoint correctness, complete store-root non-mutation or safe capacity horizon.

## 12. Safe next D0 work

A subsequent documentation-only pass may inspect the existing report outline and check inventory against this map, identify missing check IDs, and produce a report-schema coverage review. It must not run a verifier, create fixtures, execute tests, change source code, select owner policies, or claim any mapped proof has passed.

## 13. Source basis

- `2026-12-02_durable_observation_unresolved_decision_by_decision_register_v1.md`
- `2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md`
- `2026-12-02_durable_observation_decision_acceptance_checklist_v1.md`
- `2026-12-02_durable_observation_source_reference_resolution_requirements_v1.md`
- `2026-12-02_durable_observation_decision_dependency_matrix_v1.md`
- `2026-12-02_durable_observation_independent_verifier_report_outline_v1.md`

## 14. Disposition

D0 traceability mapping only. No decision is selected, no contract is frozen, no verifier or test is run, no blocker is closed, and no implementation/runtime activity is authorized. All B1–B7 remain OPEN. The work remains isolated on `detector-warmstart-v1`; canonical `price-action-v1` remains untouched.
