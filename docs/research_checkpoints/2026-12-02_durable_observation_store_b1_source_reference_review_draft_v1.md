# Durable observation store B1 source-reference review — draft v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: source-contract review draft; B1 remains open

## Scope reviewed

- `src/unified_five_phase_observation_envelope_v1.py`
- `src/paper_evidence_ledger_v1.py`
- `src/incremental_phase_context_v1.py`
- `src/unified_candle_aggregator_v1.py`
- `src/phase3_candle_aggregator_v1.py`
- `src/unified_five_phase_observation_supervisor_v1.py`
- Existing B1 projection inventory draft

This review distinguishes fields carried by the envelope from the evidence needed to independently resolve and verify source references. It does not freeze a journal schema.

## Phase 1/2/4/5 state snapshots

The adapter's identity projection binds the event to the asset, availability time, source observation ID, and source manifest hash. The wrapped envelope carries those source identifiers again, along with phase labels/context/metrics.

Upstream, the incremental phase context derives `observation_id` from asset, 4H bar timestamp, availability timestamp, and source manifest hash. The supervisor passes the completed 4H bar's `source_manifest_sha256` into that context.

The unified aggregator constructs the 4H manifest from the ordered 240 constituent minute event IDs, minute event hashes, source types, source identities, asset, bar-open timestamp, and count. For ledger-backed WebSocket rows, the source identity is the source ledger row's `event_hash`; the minute event hash/ID are separately produced by the candle-row validator. The aggregator's emitted bar retains those constituent arrays, but the phase-state envelope retains only the aggregate manifest hash and source observation ID.

The candle-row validator requires a `market_candle` record, exact instrument, confirmed OKX business-WebSocket provenance, candle-row hash, raw-message hash and matching raw row, event identity, receipt-time validation, and a lowercase source ledger event hash. It does not itself verify the complete ledger chain; that is the responsibility of the ledger verifier before replay. Therefore a source lookup must start from a fully verified ledger, not from an isolated record that merely passes candle validation.

For ledger-backed WebSocket mode, a candidate verification route is now concrete: verify the ledger, select the exact 240 consecutive minute records for the asset and 4H interval, run the same candle-row validation/normalization, recompute the manifest, and recompute the observation ID. Gaps, duplicates, conflicting timestamps, wrong instrument, or manifest mismatch must fail closed. This is a code-derived route, not yet an approved journal contract.

The unified aggregator also accepts normalized historical CSV sources. The historical adapter verifies the entire CSV file hash and exact schema/confirmed rows, and creates minute source IDs/hashes with a source identity that is either the VPS file SHA or verified REST bridge-manifest SHA. These inputs do not inherently provide the same per-minute ledger sequence/event-hash references as WebSocket ledger records. The authoritative artifact and permitted source modes for durable observations must therefore be decided explicitly; do not silently treat CSV-derived provenance as ledger-backed provenance.

## Phase 3 candidate lifecycle

The adapter wraps an existing candidate ledger event and preserves its ledger event ID/type, candidate ID, source event ID, family/state, and source-minute manifest hash plus original payload. The underlying evidence ledger uses its own sequence and hash-chain fields.

Code-level detail confirmed in the reviewed source:
- The wrapper's `source_ledger_event_id` is copied from the source record's top-level `event_id`; `source_event_id` is a distinct payload field and must not be conflated with it.
- The source ledger verifier checks contiguous sequence, previous-hash linkage, unique event IDs, event schema/type, and each record's event hash.
- Candidate source-minute provenance contains 15 minute event IDs and 15 hashes, bound by a manifest computed from the bar-open timestamp and ordered ID/hash lists.
- Candidate context provenance currently exposes a context manifest and 13 source-bar timestamps; this code excerpt does not establish a row-level context source lookup contract.
- Some candidate event types have additional first-eligible/later-minute provenance requirements. The adapter accepts only three candidate event types, while the source ledger also defines `candidate_cluster_finalized`; scope/handling of that fourth type needs an explicit decision rather than an assumption.

At minimum, a verifier must independently resolve the wrapped candidate's source ledger event ID to exactly one verified ledger row and check event type, asset/instrument, candidate identity, and source-minute manifest reference against that row. Whether the journal duplicates the source row's sequence/hash or instead relies on a verified lookup must be an explicit schema decision; the current proposal does not settle it.

## Integrity domains (keep separate)

- Envelope `event_id` / `event_sha256`: deterministic envelope identity and full-envelope digest.
- Source-ledger `event_id` / `event_hash` (and sequence/previous hash): source evidence identity and chain.
- Source manifest hashes: binding to the relevant source dataset/manifest.
- Future journal record/chain digest: not defined; must have its own explicit projection and golden vectors.

A journal record should preserve references to these domains, not substitute one hash for another.

## B1 decisions still required

1. Identify authoritative source artifact(s) and allowed source modes for Phase 1/2/4/5 snapshots; specify exact 4H constituent-record selection and verification.
2. Specify source-binding fields per event family and, where needed, per Phase 3 event type, including whether `candidate_cluster_finalized` is in scope.
3. Define behavior for zero matches, multiple matches, a valid ID with mismatched asset/type/payload, and a source manifest mismatch. All should fail closed unless a separately reviewed rule says otherwise.
4. Decide whether source sequence/hash/cursor are stored redundantly in journal records or resolved from the verified source artifact during verification.
5. Freeze journal canonicalization, digest projection (if any), chain linkage, and golden vectors only after the preceding source-binding decisions.
6. Add fixtures proving same-envelope/different-provenance conflicts are detected independently of `event_sha256`.

## Disposition

The upstream code establishes a deterministic verification route for WebSocket-backed 4H manifests, but not the authoritative artifact/source-mode policy or journal-reference policy. B1 remains **OPEN**; no journal projection or digest is frozen, and no implementation/runtime authorization is granted.


## Existing project-control documentation cross-check

The project control center and research register were also checked for an existing source-mode decision. They establish repository authority, preserve historical data, and prohibit treating workflow success as gate acceptance; they do not define an authoritative source artifact or permitted source mode for this proposed durable observation store. The historical adapter explicitly names `OKX_VPS_CONFIRMED_CSV` and `OKX_REST_HISTORY_CANDLES`, with the latter requiring a verified immutable bridge-manifest SHA. This confirms that multiple historical modes exist, but does not authorize them as inputs to the new observation journal.

Accordingly, the source-mode question is not resolved by existing project-control docs. Keep it as an explicit B1 decision; do not infer approval from the adapter's allowlist or from the broader five-phase descriptive closeout.


## Narrow B1 decision queue (from blocker-register cross-check)

The blocker register makes B1 the prerequisite for all later store design. The remaining choices are separated here so they are not accidentally answered by implementation details:

1. **Input authority / source modes:** choose whether durable observations may be sourced only from a verified append-only WebSocket evidence ledger, or also from hash-pinned historical CSV/REST bridge artifacts. If multiple modes are allowed, define a distinct source-binding contract for each.
2. **Phase 1/2/4/5 lookup key:** define the authoritative source artifact and exact selection rule for the 240 minute constituents of each 4H bar, including treatment of any registered historical gap. Existing code provides mechanics, but no journal-level authority decision.
3. **Phase 3 source-event scope:** decide whether the envelope remains limited to its three currently accepted candidate event types or how the ledger's `candidate_cluster_finalized` event is represented and verified.
4. **Reference representation:** decide whether journal entries carry source sequence/hash/cursor redundantly or resolve those values from the independently verified source artifact. In either case, require exactly one matching source record and fail closed on zero/multiple/mismatched matches.
5. **Byte identity:** only after decisions 1–4, freeze journal canonicalization, digest projection/chain fields (if any), duplicate-key policy, and golden vectors. Keep envelope hash, source-ledger hash, and source-manifest hash as separate integrity domains.

No existing project-control document or inspected adapter resolves decisions 1–4. These are specification decisions, not gaps that can safely be closed by guessing. B1 remains **OPEN**.


## Read-only replay and collector authority cross-check

The inspected read-only replay verifies the complete evidence ledger, binds its checkpoint cursor to an exact verified ledger row, and replays only subsequent `market_candle` events. Its report explicitly marks persisted-observation reconciliation as not performed and paper observation as unauthorized. This supports using a verified ledger as the evidence source for the WebSocket replay path; it does not define the durable store's allowed inputs or authorize historical CSV/REST ingestion.

The public collector records confirmed `candle1m` business-WebSocket rows for the frozen five-asset universe, with deterministic candle identity, row/raw-message hashes, and receipt-age validation. These are useful upstream evidence controls, but the collector's existence and bounded capture policy are not themselves an authorization to run it or to make its ledger the sole durable-store source.

### Source-authority options (unselected)

| Option | What existing code supports | Decision still needed |
|---|---|---|
| Verified WebSocket evidence ledger only | Full-ledger verification, exact checkpoint cursor binding, confirmed candle validation, 4H constituent manifest reconstruction | Whether this is the intended durable-store boundary; how Phase 3 candidate lifecycle rows join to that evidence |
| WebSocket ledger plus hash-pinned historical sources | Historical CSV adapter verifies whole-file hash, exact schema, confirmed rows, continuity, and source identity | Whether historical modes are permitted, which immutable manifests are authoritative, and how their references are represented distinctly |
| Separate source contracts by mode | Existing code already distinguishes ledger event hashes from CSV row/file/bridge-manifest identities | Whether the extra complexity is accepted and how source mode is encoded and verified in each envelope/journal record |

No option is selected here. A decision must be explicit and separately reviewed; do not infer it from available code paths. B1 remains **OPEN**.


## Phase 3 recorder-to-envelope join cross-check

A follow-up inspection of `phase3_candidate_event_adapter_v1.py`, `phase3_candidate_event_recorder_v1.py`, `paper_evidence_ledger_v1.py`, and `unified_five_phase_observation_envelope_v1.py` clarifies the existing join boundary:

- The Phase 3 recorder appends lifecycle facts to the same `PaperEvidenceLedger` used for market evidence. It emits `candidate_source_observed`, then `candidate_available` for ELIGIBLE state or `candidate_disposition` for terminal REJECTED/EXPIRED/CENSORED state; it can additionally emit `candidate_cluster_finalized` when the overlap cluster is finalized.
- The ledger validates the event-type-specific deterministic ID field, candidate schema/origin/execution-mode, candidate identity, and the 15-minute source-manifest structure/hash. Its append-idempotent path rejects a replay whose event type, payload, event time, or instrument conflicts with the prior row (receipt time may differ).
- The Phase 3 envelope adapter currently accepts only `candidate_source_observed`, `candidate_available`, and `candidate_disposition`. It deliberately does not accept `candidate_cluster_finalized`, although the underlying ledger supports and records that type. This is a concrete scope mismatch to resolve explicitly; do not broaden the envelope allowlist by inference.
- Candidate observation provenance carries 15 source minute event IDs and hashes plus a recomputed manifest. First-eligible-minute provenance may separately retain a present minute row or a later row proving a gap. These fields establish claimed references and internal manifest consistency; the adapter/recorder validation inspected here does not itself prove that every referenced ID/hash resolves to exactly one independently verified market-candle ledger row. The durable-store verifier must perform that cross-record resolution (or document an equally strong verified index) and fail closed on missing, duplicate, or mismatched references.
- The envelope's `source_ledger_event_id` is copied from the ledger row's top-level `event_id`, while payload `source_event_id` identifies the underlying candidate source event. These are distinct identities and must remain separately named and bound. The envelope's own `event_id` and `event_sha256` are separately derived from envelope identity/content; neither replaces the ledger row's `event_hash` or the minute-manifest hash.

### Resulting B1 scope questions

1. Should the durable envelope scope remain the three currently accepted Phase 3 lifecycle types, with `candidate_cluster_finalized` explicitly excluded, or should a separately reviewed schema extension include it?
2. For each accepted candidate lifecycle row, which exact minute references must resolve against verified `market_candle` rows: all 15 observation minutes, first eligible/present-or-gap minute evidence, and any other source-row arrays in the payload?
3. Must the verifier resolve the candidate's own `source_event_id` and each minute reference to unique ledger rows and compare event type, asset/instrument, timestamps, and hashes, rather than trusting internally consistent payload fields alone? The recommended fail-closed answer is yes, but this remains a proposal pending review.

This inspection strengthens the case for a single verified evidence-ledger source boundary while exposing a real Phase 3 envelope-versus-ledger event-type mismatch. It does not settle the input-authority policy, close B1, or authorize implementation/runtime activity.


## Phase 1/2/4/5 source-manifest reconstruction cross-check

Inspection of `unified_candle_aggregator_v1.py`, `phase3_unified_shared_stream_adapter_v1.py`, and `unified_five_phase_observation_supervisor_v1.py` establishes the current intended derivation:

- The supervisor accepts `market_candle` ledger rows only and dispatches each row into the per-asset unified aggregator and Phase 3 shared-stream adapter. A completed 4H bar is passed into the incremental Phase 1/2/4/5 context; a completed 1D bar may accompany it, but a completed 1D bar without a simultaneous completed 4H bar is rejected.
- The unified aggregator constructs 15m, 4h, and 1d bars from exactly 15, 240, and 1,440 consecutive confirmed minute rows respectively. It requires epoch-aligned bucket starts, resets buckets on gaps, and emits no complete bar for an incomplete/gapped bucket. Each bar's source manifest hashes schema, asset/instrument context, bar-open timestamp, ordered minute source event IDs, ordered minute source event hashes, source types, source identities, and constituent count.
- In the WebSocket ledger path, the normalized source identity is the enclosing ledger row's `event_hash`; the candle row's own deterministic `source_event_id` and `source_event_hash` remain separate. These three identifiers must not be conflated. The manifest therefore binds both the minute-level source identity fields and the ledger-row identity field.
- The Phase 1/2/4/5 envelope currently receives the already-derived 4H `source_manifest_hash` and `observation_id`, then checks only that each is a lowercase SHA-256 string and that required timestamps/phase labels exist. The envelope adapter itself does not reconstruct the 240-minute manifest or resolve its references against the ledger. The 1D context manifest is also carried as an optional context field, not independently reconstructed by this envelope adapter.
- The existing read-only replay verifies the full ledger hash chain, checkpoint cursor, and per-asset checkpoint cursors, then replays later `market_candle` records. It explicitly does not claim persisted-envelope reconciliation. Thus the current replay is not yet the independent verifier for persisted 4H/1D envelope manifests.

### B1 verifier requirements indicated by this path

1. Rebuild every 4H state snapshot's 240-minute source manifest from exact verified ledger rows in sequence order; verify same asset/instrument, confirmed candle schema, expected minute timestamps, no gaps, and exact count.
2. Recompute the 1D context manifest from its 1,440-minute source set when present, and verify its availability is not later than the dependent 4H observation's availability. If the source contract intentionally uses a different 1D derivation, freeze that exact rule before acceptance.
3. Compare the rebuilt manifest and observation identity to the stored envelope fields; a syntactically valid SHA-256 string is not evidence of source correctness.
4. Preserve separate comparisons for candle `source_event_id`, candle `source_event_hash`, and enclosing ledger `event_hash`; do not use one as a substitute for another.
5. Test missing, duplicate, reordered, wrong-asset, wrong-instrument, unconfirmed, gapped, and hash-mismatched constituent rows, including boundary cases at 15m/4H/1D alignment.

These are verifier requirements inferred from the current code path, not a claim that the checks already exist. Source-mode policy remains unresolved because the unified aggregator currently lists WebSocket, confirmed CSV, and REST-history source types as allowed normalized sources, while the supervisor/replay route inspected here consumes ledger-backed `market_candle` records. No source-mode equivalence or historical-source authorization is assumed.

## Checkpoint-to-source replay boundary cross-check

A follow-up inspection of `unified_five_phase_atomic_checkpoint_v1.py`, `unified_five_phase_observation_supervisor_v1.py`, and `unified_five_phase_read_only_replay_v1.py` establishes the current boundary:

- The read-only replay first verifies the complete evidence-ledger hash chain, then binds the global checkpoint cursor (`sequence`, `event_id`, `event_hash`, `received_at_utc`) to the exact verified ledger row.
- It separately binds each of the five saved Phase 3 adapter cursors to the exact row at that saved sequence, checking `market_candle`, asset instrument, event ID, event hash, and receipt timestamp. This is stronger than the checkpoint module's standalone structural validation.
- Standalone checkpoint validation checks that each route sequence is not ahead of the global sequence, route receipt time is not ahead of the global receipt time, and saved 4H/1D context availability is not later than the global cursor receipt time. It does not independently replay the entire pre-checkpoint ledger to reconstruct and compare every saved aggregator and phase-context state.
- The supervisor restores the checkpointed Phase 3 portfolio and five incremental contexts, then replay processes only subsequent `market_candle` rows. The report explicitly sets `persisted_observation_reconciliation` to `NOT_PERFORMED`; it reports newly generated event IDs, not a comparison against a previously persisted observation journal.
- Consequently, current controls prove ledger integrity and exact cursor-row binding, but do not yet prove that the saved checkpoint state is the unique deterministic state produced by all source rows through that cursor. Nor do they prove that persisted envelopes correspond one-to-one with the expected observations across the full pre-cursor history.

### Acceptance requirements exposed by this boundary

1. Define a deterministic checkpoint-to-source reconciliation procedure: replay from a trusted genesis/checkpoint lineage through the exact cursor, or provide an independently verifiable state commitment with an equivalently strong proof.
2. Verify all five route cursors against the exact ledger rows and bind the global cursor as the current replay already does; retain explicit tests for absent, duplicate, wrong-asset, wrong-type, and mismatched cursor rows.
3. Recompute each 4H/1D source manifest from the exact verified constituent records and compare the resulting phase-context state/observation IDs with the checkpoint. Availability-time bounds alone are insufficient.
4. Compare expected envelopes with persisted envelopes using exact deterministic identity and content digests; require one-to-one matching and fail closed on missing, extra, duplicate, reordered-conflicting, or same-identity/different-provenance records.
5. Keep post-checkpoint replay output separate from persisted-history reconciliation. A successful suffix replay must not be reported as proof that the prefix or persisted journal reconciles.
6. Include crash/restart fixtures at genesis, an ordinary checkpoint boundary, a partially processed multi-asset interval, and a checkpoint whose cursor is valid but whose saved context has been tampered with and re-hashed.

This is a specification gap, not a claim that the existing read-only replay is defective for its stated purpose. Its current report accurately disclaims persisted reconciliation. B1 remains **OPEN**, and all seven durable-store blockers remain open.

## Genesis and checkpoint-lineage cross-check

The atomic checkpoint implementation distinguishes checkpoint generation 1 from later generations by requiring a null parent hash for generation 1 and a SHA-256 parent reference thereafter. Each later checkpoint is created with generation exactly one greater than the supplied previous checkpoint and embeds that previous checkpoint's digest. Its ledger cursor cannot move backwards; if the sequence is unchanged, event ID and event hash must also remain unchanged.

Important limits of the current contract:

- Generation 1 is a genesis *checkpoint*, not an empty-store genesis. Its global ledger cursor must have sequence >= 1, and the checkpoint validator requires every asset route to have an initialized sequenced ledger cursor. It therefore does not define the empty journal/store genesis bytes or initialization transaction required by B2.
- `create_checkpoint` validates the supplied previous checkpoint object and links its digest, but a standalone checkpoint contains no full parent object or independently verifiable durable checkpoint-history index. `validate_checkpoint` validates only the supplied checkpoint's own digest and structure; it cannot establish that its parent was committed, that all intermediate generations exist, or that the supplied lineage is complete.
- The checkpoint writer checks the currently installed file's generation and digest before replacing it. This protects a single current-file transition, but does not itself provide a retained, independently verifiable history of every committed generation.
- The read-only replay verifies the full source ledger and binds the global and per-asset cursors to exact rows. It does not traverse a checkpoint parent chain or reconstruct the checkpointed state from ledger genesis through the checkpoint cursor.
- A checkpoint can therefore be internally well-formed and hash-valid, and its cursor can point to a genuine ledger row, while its saved aggregator/context state is not proven to be the deterministic result of replaying the ledger prefix.

### B2/B6/B7 implications

1. Define empty-store genesis separately from generation-1 operational checkpoint: exact canonical bytes, digest, source-ledger starting condition, manifest identity, and atomic installation/recovery states.
2. Define whether checkpoint history is retained as immutable generations, an authenticated manifest/index, or deterministically reconstructed from the source ledger. Specify how a verifier proves every parent link and detects missing, forked, substituted, or rolled-back generations.
3. Require monotonic checkpoint cursor semantics across the verified lineage, including explicit handling of skipped source sequence ranges and non-market rows.
4. Require deterministic prefix replay (or an equivalently strong independent state proof) from the trusted genesis boundary through the exact checkpoint cursor, comparing all five asset aggregators, pending Phase 3 candidate state, and all five incremental phase contexts.
5. Add negative fixtures for a hash-valid checkpoint with tampered-and-rehashed context, missing parent generation, forked parent, parent cursor regression, generation jump, and a valid cursor paired with an inconsistent saved state.
6. Keep the distinction explicit in reports: checkpoint self-integrity, parent-lineage integrity, source-cursor binding, prefix-state reconstruction, and persisted-envelope reconciliation are separate claims.

These findings refine the B2 and B6/B7 acceptance questions; they do not change blocker status or select a storage architecture. B1 remains **OPEN** and all seven blockers remain **OPEN**.

## Existing checkpoint/replay test coverage audit

Inspected the current tests:
- `tests/test_unified_five_phase_atomic_checkpoint_v1.py`
- `tests/test_unified_five_phase_read_only_replay_v1.py`
- `tests/test_unified_five_phase_observation_envelope_v1.py`
- `tests/test_unified_five_phase_observation_supervisor_v1.py`

Coverage that already exists:
- Five-asset checkpoint structure and basic global-versus-route cursor ordering.
- Parent digest linkage in a happy-path generation 1 -> 2 transition.
- Backward cursor and same-sequence conflicting global event identity rejection.
- A context availability timestamp later than the global cursor rejection.
- Atomic checkpoint writer failpoints before and after replace, with old/new complete-file expectations.
- Checkpoint self-hash tampering and a wrong-parent digest rejected by the current-file writer.
- Exact route-cursor-to-row binding for all five assets, and global cursor mismatch rejection.
- Suffix replay of only market rows after the cursor, plus a source-ledger byte-preservation assertion.
- In-memory mid-bucket checkpoint/restore parity and supervisor rollback on a downstream envelope exception.

Important gaps in the inspected tests:
- No empty-store genesis bytes/manifest/install/recovery test; current "generation 1" fixture starts at ledger sequence 5.
- No traversal or verification of a complete retained checkpoint parent chain; no missing-parent, fork, substituted-parent, generation-gap, or rollback-to-an-older-valid-checkpoint fixture.
- No test that mutates saved aggregator/phase-context state, recomputes the checkpoint hash, and proves source-prefix reconstruction detects the inconsistency.
- No replay from trusted genesis through the checkpoint cursor comparing all five aggregators, pending Phase 3 state, and five incremental contexts.
- Route cursor negative coverage is limited: one altered hash case. Missing row, wrong instrument, wrong event type, event-ID mismatch, receipt mismatch, duplicate sequence handling, and route cursor collision cases are not all exercised.
- The replay test patches `verify_ledger`, route-cursor verification, checkpoint validation, and supervisor restore in its suffix-replay test. It is therefore a unit test of replay orchestration, not end-to-end evidence for the underlying integrity proof.
- No persisted observation journal is supplied to replay tests; exact expected-versus-persisted envelope reconciliation, missing/extra/duplicate records, digest mismatch, and byte-for-byte nonmutation of both source and persisted observation stores are not tested.
- Atomic failpoints cover before/after replacement at the checkpoint file, but not manifest replacement plus directory-fsync ambiguity, process kill/reboot, filesystem/mount-specific behavior, or ENOSPC/short writes.
- The supervisor mid-bucket parity test proves in-memory deterministic continuation for its fixture; it does not bind that state to a verified ledger prefix or verify the checkpoint's historical lineage.

These are observations about the inspected test files only; no test suite was run in this documentation-only review. Existing tests provide useful component-level evidence but do not close B2, B3, B5, B6, or B7. All seven durable-store blockers remain **OPEN**.

## Evidence-ledger verifier and append-path review

Inspected `src/paper_evidence_ledger_v1.py`, `tests/test_paper_evidence_ledger_v1.py`, and `src/unified_five_phase_read_only_replay_v1.py`. This was a source review only; no tests or runtime operations were performed.

### Existing protections observed
- Verifier checks newline termination, JSON parseability, exact top-level key set, schema version, contiguous sequence values, previous-hash linkage, duplicate event IDs, allowed event types, object payload, event hash, and timezone-aware timestamps.
- Canonical hashing uses sorted keys, compact separators, UTF-8, `ensure_ascii=False`, and `allow_nan=False`.
- Append path uses `O_APPEND`, `O_CREAT`, `O_NOFOLLOW` when available, mode `0600`, checks for a short write, and calls `fsync`.
- Order lifecycle writes are explicitly disabled. Candidate evidence validates several event-specific identity and source-manifest fields.
- Read-only replay first verifies the whole ledger, binds the global cursor and all five route cursors to exact rows, then replays only later market-candle records. Its report explicitly says persisted observation reconciliation was not performed.

### Verifier gaps / unresolved contracts
- Python's standard `json.loads` accepts duplicate object keys by keeping the last value. The verifier does not reject duplicate keys at raw ingestion, so the byte-level record can be ambiguous even though the resulting parsed object hashes consistently.
- Sequence validation compares values but does not explicitly require an integer that is not a boolean. Python booleans compare equal to integers, so a boolean sequence value can potentially satisfy a numeric equality check in a one-row fixture.
- Several fields are used before strict type/format validation: event ID, event type, previous hash, event hash, instrument, and payload subfields. Malformed types can produce inconsistent exception classes or pass checks that should be schema-level rejections.
- Timestamp parsing verifies timezone awareness but does not require the stored timestamp string to equal its normalized canonical UTC representation. Multiple textual forms can represent the same instant.
- Missing ledger path is treated as a valid empty ledger with the zero hash. That is useful for a low-level helper but does not define or authenticate the durable store's genesis transaction, manifest, or initialized checkpoint.
- No explicit maximum line/record size, total-ledger capacity, or bounded-memory verification contract is present; verifier reads line by line, but a single hostile/accidental huge line remains unbounded.
- Verifier does not validate domain-level candle identity/instrument/asset/time consistency or resolve candidate source IDs and hashes to exactly one verified market-candle row. Candidate append checks manifest shape/hash consistency but not existence and uniqueness of the referenced source rows in the ledger.
- Hash chaining proves internal byte consistency from the assumed zero-hash start; it does not by itself authenticate that the file is the authoritative complete ledger, prevent replacement with a different valid prefix, or establish checkpoint lineage.

### Append-path durability and concurrency concerns
- `os.write` is called once. A short write raises, but any bytes already written remain; there is no durable tail-recovery protocol or quarantine/recovery state here.
- If `fsync` raises after bytes have been appended, the durable outcome is ambiguous. The in-memory sequence/head are not advanced, but the code does not force a recovery hold or re-verify before a retry.
- The class describes itself as single-writer, but this module does not acquire a process lock or verify exclusive ownership. Two independently initialized instances/processes can hold the same next sequence and previous hash.
- `append_idempotent` scans for an existing event ID, then appends if absent; absent a cross-process lock, the check-and-append sequence is not atomic.
- No explicit file/directory fsync protocol for first-time ledger creation, directory-entry durability, disk-full behavior, torn-write recovery, or filesystem-specific guarantees is implemented in this module.

### Acceptance implications
These findings reinforce, rather than close, B1 (raw identity and exact source binding), B2 (authenticated genesis), B3 (ambiguous append/fsync recovery), B4 (record and store bounds), B5 (VPS filesystem and locking), B6 (strict verifier/report contract), and B7 (crash, malformed-input, and reconciliation tests). All seven blockers remain **OPEN**. The source comments and current tests do not authorize collector operation, paper observation, or execution.

## Confirmed-candle collector restart, locking, and write-path review

Inspected `src/okx_confirmed_candle_collector_v1.py` and `tests/test_okx_confirmed_candle_collector_v1.py`. No collector was run and no tests were executed.

### Protections already present
- Public business WebSocket only; exact five approved swap instruments and `candle1m` channel.
- Only confirmed (`confirm=1)) minute candles are recorded; candle timestamps must be minute boundaries and numeric values finite.
- Receipt age is bounded to 55–180 seconds.
- Deterministic candle event IDs, exact replay deduplication, changed-row conflict rejection, and per-instrument out-of-order rejection.
- Startup rebuilds seen candle identities from the ledger.
- Capture has a nonblocking POSIX `flock`, duration and byte ceilings, free-space preflight, subscription acknowledgements, heartbeat checks, and no reconnect.
- Tests cover basic parsing, deduplication, conflict/out-of-order rejection, restart identity rebuilding, one mocked capture, storage preflight, lock exclusion, and corrupted-ledger rejection.

### Remaining collector-to-ledger gaps
- On restart, tracker reconstructs candle keys and row hashes but does not verify each candle record's deterministic `event_id` against instrument + bar timestamp, nor compare stored `candle_sha256` with a recomputed hash of `candle_row`. Generic ledger hashing protects the record bytes, not the correctness of these duplicated semantic fields.
- The tracker checks duplicate and decreasing timestamps, but does not require contiguous one-minute candles. The collector documents no reconnect/gap repair, yet it does not emit a structured per-instrument gap interval or a coverage manifest that makes missing minutes independently auditable.
- The ledger lock is acquired by the collector, not by `PaperEvidenceLedger` itself. Other writers that bypass this collector lock can still append concurrently to the same file.
- The lock file is opened and locked, but there is no documented/tested VPS mount or filesystem guarantee that `flock` coordinates all possible writers or survives the intended deployment topology.
- A short write or `fsync` exception from ledger append is caught as an incomplete capture, but no tail quarantine/recovery hold follows. A subsequent invocation may encounter an incomplete final line and fail verification without a prescribed non-destructive recovery path.
- The capture lock scope ends before the final ledger verification and summary write. Another writer/capture may change the ledger during that interval; the summary's counts and integrity result are not tied to a stable locked snapshot.
- `capture_summary.json` is written directly with `write_text`: no temp-file + fsync + atomic replace + directory fsync, no summary hash, and no protection against partial replacement after a crash.
- Storage preflight checks free bytes once. Per-record headroom is an estimate with a fixed 4096-byte allowance, while lifecycle writes use a similar estimate; neither reserves space atomically against external writers or accounts for filesystem metadata and concurrent unrelated disk use.
- `json.loads` is used for WebSocket messages and existing ledger rows without duplicate-key rejection. This shares the raw JSON ambiguity noted in the ledger verifier review.
- Existing tests do not exercise process death during candle append, short writes, fsync failure, disk-full during lifecycle/summary output, concurrent non-collector ledger writers, restart after an incomplete tail, minute-gap reporting, semantic candle-field tampering with a recomputed ledger hash, or summary/ledger snapshot races.

### Boundary conclusion
The collector has meaningful bounded-capture safeguards and useful restart deduplication, but it is not a durable-store recovery implementation. Its collector-level lock does not resolve general ledger writer concurrency, and its restart path depends on a ledger that already passes the current verifier. These findings keep B1, B3, B4, B5, B6, and B7 open; they do not select an implementation or authorize capture. B2 (authenticated genesis/lineage) also remains open.

