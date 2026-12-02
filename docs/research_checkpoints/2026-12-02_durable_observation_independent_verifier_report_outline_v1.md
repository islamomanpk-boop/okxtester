# Durable observation independent verifier report outline v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: proposed report contract only; no verifier implementation or acceptance run

## 1. Purpose and non-claims

This outline defines the evidence an independent, read-only verifier would need to report for a durable observation store. It is not an approved final schema, implementation specification, or gate-acceptance result.

The report must distinguish:
- checks actually performed and passed;
- checks performed and failed;
- checks not performed;
- checks blocked because required authority, source material, or trusted genesis is absent.

A report's own SHA-256 digest is an integrity checksum over its canonical bytes, not a signature, trusted timestamp, or proof that its inputs were authoritative.

## 2. Current source schema facts

### 2.1 Unified observation envelope v1

Current envelope schema: `UNIFIED_FIVE_PHASE_OBSERVATION_EVENT_V1`.

Common top-level fields:
- `schema_version`, `event_kind`, `event_time_utc`, `received_at_utc`;
- `asset`, `instrument`, `phase_routes`;
- `source_event_id`, `source_manifest_hash`;
- `payload`, `event_id`, `event_sha256`.

Phase-state snapshot:
- `event_kind=PHASE_STATE_SNAPSHOT`;
- one asset and instrument;
- routes PHASE1, PHASE2, PHASE4, PHASE5;
- payload has 4H open/availability, 4H source manifest and source observation ID, all four phase labels, structure state, daily context and daily availability/manifest, metrics and explicit no-execution flags.

Phase 3 lifecycle:
- `event_kind=PHASE3_CANDIDATE_LIFECYCLE`;
- route PHASE3;
- top-level source event ID is the candidate payload's `source_event_id`;
- payload separately retains `source_ledger_event_id`, `source_ledger_event_type`, candidate ID/family/state, 15m source manifest and the original candidate payload, plus no-execution flags.

Envelope identity and digest are separate: `event_id` hashes a selected identity projection; `event_sha256` hashes the completed envelope. The current adapter uses sorted compact JSON with `allow_nan=False` and Python's default `ensure_ascii=True`. This must not be silently conflated with ledger canonicalization (`ensure_ascii=False`).

### 2.2 Checkpoint v1

Current schema: `UNIFIED_FIVE_PHASE_ATOMIC_CHECKPOINT_V1`.

Fields:
- `generation`;
- `parent_checkpoint_sha256`;
- `source_manifest_id`;
- global `ledger_cursor` containing sequence, event ID, event hash and receipt timestamp;
- `phase3_portfolio_checkpoint`, including per-asset route cursors and aggregator state;
- `phase_context_checkpoints`, exactly one for each of BTC, ETH, SOL, DOGE and AVAX;
- `checkpoint_sha256`.

Current validator checks self-hash, schema, generation/parent shape, global cursor format, all five portfolio adapters and contexts, route cursor not ahead of global cursor, and saved 4H/1D availability not later than global cursor receipt time.

Generation 1 is currently called a genesis checkpoint and must have no parent. It is not a defined empty-store genesis protocol: the empty journal bytes, initialization manifest, first durable install and recovery semantics remain unresolved. Parent hash validation of one checkpoint does not prove complete retained parent history.

### 2.3 Source ledger v1 and replay report v1

Ledger v1 records include schema version, sequence, event ID/type, event and receipt timestamps, instrument, payload, previous hash and event hash. The hash chain is internally verified from a zero genesis hash.

Replay report v1 currently reports ledger validity/count/head hash, checkpoint generation/hash/cursor, suffix replay counts and generated observation IDs, source/checkpoint non-modification booleans, `persisted_observation_reconciliation=NOT_PERFORMED`, and `paper_observation_authorized=false`.

It does not report durable-journal reconciliation, complete checkpoint ancestry, trusted genesis proof, or deterministic prefix reconstruction.

## 3. Proposed report top-level structure

The following is a conceptual outline, not frozen JSON:

| Section | Required content |
|---|---|
| `report_identity` | report schema/version, verifier version, verifier source commit, deterministic run identifier |
| `scope` | declared store root, source mode, assets, event families, expected time range, read-only assertion; initial admitted source mode is ledger-only under the recorded D0 owner decision |
| `inputs` | exact paths/logical IDs, byte lengths, SHA-256, schema versions, presence/absence |
| `authority` | policy ID and decision reference, trusted genesis/head anchors, authority status |
| `source_ledger` | syntax, strict schema, duplicate-key check, chain, event counts, trusted-head binding |
| `source_resolution` | per-event and per-reference resolution results, zero/multiple/wrong-kind matches |
| `envelopes` | schema, identity projection, digest, event-family counts and route coverage |
| `checkpoint` | self-hash, generation, parent linkage, complete ancestry, global and per-asset cursor binding |
| `state_reconstruction` | prefix replay start/end, per-asset aggregators, pending Phase 3 state, five incremental contexts |
| `journal` | canonicalization ID, projection ID, digest/chain verification, committed range and manifest binding |
| `reconciliation` | expected-versus-persisted missing/extra/duplicate/conflicting identities and digest mismatches |
| `durability` | manifest generation, journal/checkpoint references, orphan/tail classification, ambiguous-commit status |
| `non_mutation` | pre/post byte hashes and sizes for every inspected artifact |
| `coverage` | assets, routes, event families, source modes, time intervals and explicit gaps |
| `findings` | stable finding codes, severity, affected object, evidence references and remediation owner |
| `check_results` | exactly one result row per applicable stable check ID, with check version, status, blocker IDs, input/source references, expected contract, observed result, match count, evidence digest, finding codes, and blocked/not-run reason |
| `disposition` | PASS/FAIL/BLOCKED/NOT_RUN by proof obligation; overall disposition; prohibited downstream claims |
| `report_integrity` | canonicalization ID and report SHA-256 checksum |

The stable check registry is the 30-ID set in `2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md`. The eventual report must bind the exact inventory version/digest (or immutable source commit) used for the run and emit exactly one result row for each registry ID: applicable checks receive their execution status; a check may be `NOT_APPLICABLE` only where the frozen policy explicitly excludes it and the report records that authority. Do not silently omit a registry row. Any later registry change requires a versioned inventory update and corresponding report-contract update; this outline does not freeze the current inventory as final.

## 4. Required status vocabulary

Do not reduce all outcomes to a single boolean.

- `PASS`: the named check ran against identified inputs and met its stated contract.
- `FAIL`: the named check ran and found a contradiction or violation.
- `BLOCKED`: the check could not be meaningfully performed because authority, trusted anchor, or required artifact is missing.
- `NOT_RUN`: no check was attempted.
- `NOT_APPLICABLE`: only when the frozen schema/policy explicitly says the check does not apply.

`POLICY_BLOCKED` is used in the planning inventory to identify a check whose contract cannot yet be finalized. It is not a substitute for an execution result: if a report is emitted before that policy is resolved, the applicable check result is `BLOCKED` (or `NOT_RUN` if it was not attempted), with the policy dependency recorded in `blocker_ids` and the reason. Keep planning readiness distinct from execution status.

Overall `PASS` must be impossible if any mandatory proof obligation is BLOCKED, NOT_RUN, or FAIL. Whether optional scope may be excluded is a policy decision and remains open.

## 5. Mandatory proof-obligation groups

Registry crosswalk (all IDs refer to the versioned inventory named above):
- **A. Input and source-ledger integrity:** IV-LED-001 through IV-LED-007.
- **B. Source-reference resolution:** IV-SRC-001 through IV-SRC-006.
- **C. Envelope integrity and coverage:** IV-ENV-001 through IV-ENV-003.
- **D. Checkpoint and state reconstruction:** IV-CKP-001 through IV-CKP-006.
- **E. Durable journal and transaction/durability:** IV-JRN-001 through IV-JRN-003 and IV-DUR-001 through IV-DUR-003.
- **F. Non-mutation and report integrity:** IV-NON-001 and IV-RPT-001.

This crosswalk is a reporting-coverage aid, not a declaration that every check is mandatory under the still-open policy or that any check has passed. Applicability must be explicit in the report; no registry ID may disappear silently.


### A. Input and source-ledger integrity
- exact input bytes hashed before verification;
- raw JSON duplicate-key rejection before canonical interpretation;
- strict JSON types (notably reject booleans where integer sequence/timestamps are required);
- newline/record framing and maximum-size checks;
- exact schema, allowed event type, identity field formats;
- sequence continuity, previous hash, event hash and unique event IDs;
- independently trusted genesis and head commitment, not merely a self-consistent chain.

### B. Source-reference resolution
For every reference, record expected identity tuple and actual match count. Require exactly one match with matching event type, instrument/asset, event ID, event hash, timestamp, receipt constraints and payload row hash as applicable.

For state snapshots, reconstruct the 4H source manifest from the exact ordered 240 confirmed minute records; reconstruct the daily manifest from 1,440 rows where daily context is present. Check exact asset, instrument, timeframe, open/availability boundaries, continuity and source mode.

For Phase 3 candidate events, resolve all 15 observation minute references, signal references where present, 13 context source timestamps/references, first eligible minute references, and first later-after-gap references where required. Decide whether cluster-finalized events are included before accepting event-family completeness.

### C. Envelope integrity and coverage
- validate top-level and family-specific schema;
- recompute identity projection and envelope digest under the exact versioned canonicalization;
- ensure source-ledger ID/hash is not confused with payload source-event ID/hash;
- verify five-asset coverage, phase route coverage, candidate family/state coverage and explicit no-execution flags;
- detect duplicate IDs, duplicate logical observations, missing lifecycle transitions and conflicting versions.

### D. Checkpoint and state reconstruction
- validate checkpoint self-hash and structural invariants;
- establish empty-store genesis and traverse every parent generation to the trusted committed head;
- reject missing parents, forks, generation gaps, rollback, substituted parent, rehashed tampering and cursor regression;
- bind global and five route cursors to exact source rows;
- independently replay source prefix from trusted genesis through the checkpoint cursor;
- compare reconstructed five asset aggregators, pending Phase 3 candidate state and all five incremental contexts with the stored checkpoint state.

### E. Durable journal reconciliation
- validate journal records and manifest commit generation;
- reconstruct expected envelope stream deterministically from authoritative source prefix/suffix;
- compare expected and persisted journal one-to-one;
- report missing, extra, duplicate, conflicting identity and digest mismatch separately;
- prove that the manifest references the exact committed journal/checkpoint generation and range;
- classify uncommitted tails, orphan immutable checkpoints and ambiguous manifest durability without repair.

### F. Non-mutation and recovery classification
- hash and size all source artifacts before and after;
- verify no bytes changed and no files were created/deleted by verification;
- report recovery state as confirmed prior generation, confirmed new generation, uncommitted tail, orphan artifact, referenced-artifact corruption, or durability-unknown hold;
- never repair, truncate, quarantine, rewrite, roll back or acknowledge a new commit from the verifier.

## 6. Event-family reconciliation matrix

| Event family | Existing producer evidence | Independent verifier must additionally prove |
|---|---|---|
| Phase 1/2/4/5 state snapshot | 4H manifest hash, observation ID, four labels, optional daily context manifest | exact 240/1,440 row resolution, manifest recomputation, deterministic prefix reconstruction, exact persisted envelope equality |
| Phase 3 source observed | candidate payload, candidate ID, observation 15m manifest and source IDs/hashes | all 15 references resolve uniquely to verified rows; candidate identity/source event relationship; lifecycle state consistency |
| Phase 3 available | eligible state and first eligible minute reference | first eligible row resolves uniquely, is temporally valid and follows the required gap-free rule |
| Phase 3 disposition | terminal state and missing-minute/later-row metadata where applicable | disposition semantics and referenced first/later rows resolve uniquely |
| Phase 3 cluster finalized | ledger producer can emit it; current envelope adapter does not accept it | explicit scope decision and, if included, a versioned envelope mapping plus complete cluster-member source resolution |

## 7. Non-negotiable fail-closed cases

At minimum, overall disposition cannot be PASS when:
- no trusted genesis/head authority exists;
- duplicate JSON keys or invalid strict types occur;
- source reference resolves zero or multiple times;
- a source row has wrong asset, instrument, type, timestamp, receipt or hash;
- manifest recomputation differs;
- a checkpoint parent is missing or lineage forks/regresses;
- reconstructed state differs from checkpoint state;
- persisted journal differs from deterministic expected events;
- manifest references missing or uncommitted data;
- directory-fsync outcome leaves commit durability ambiguous;
- any inspected input changes during verification.

## 8. Decisions intentionally not made

The initial source-mode scope is already recorded in the D0 owner decision register: the initial verifier is ledger-only; historical-file and REST modes are deferred, not rejected. This outline does not independently re-approve or expand that decision.

The following decisions remain open:
- empty-store genesis representation or trust anchor;
- checkpoint history retention/lineage index;
- journal digest or chain projection;
- candidate cluster-finalized event scope;
- whether daily 1,440-row source manifests are persisted directly or reconstructed only;
- capacity, retention or maximum record size;
- filesystem/lock deployment requirements;
- optional versus mandatory report scopes.

These remaining items require explicit contract decisions and evidence. No values are inferred from current implementation.

## 9. Disposition

This is a documentation outline only. It does not close B1 or B6, and does not close B2, B3, B4, B5 or B7. No implementation, tests, workflow, runtime, collector, VPS write, paper observation, exchange action, trading, or gate-promotion authorization is granted.
