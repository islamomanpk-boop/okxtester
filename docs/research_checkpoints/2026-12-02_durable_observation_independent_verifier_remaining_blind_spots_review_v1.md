# Independent verifier remaining blind-spots review v1

Date: 2026-12-02
Branch: `detector-warmstart-v1`
Status: documentation-only source review; no verifier implementation or acceptance run

## 1. Scope and method

This review examines additional verifier risks visible in the current ledger, replay, checkpoint and envelope source. It supplements (does not replace) the independent-verifier check inventory and report outline. Findings below distinguish directly observed code behaviour from proposed proof requirements. No source code, tests, workflows, collector, runtime, VPS, paper-observation or exchange activity was performed.

Reviewed source at exact branch blob IDs:
- `src/paper_evidence_ledger_v1.py` — `2513fd4b20b0feb0e517e7a0e213b6c845b91822`
- `src/unified_five_phase_read_only_replay_v1.py` — `a8439d70de92db4767a7b445dd12596890345b2b`
- `src/unified_five_phase_atomic_checkpoint_v1.py` — `43ec56e59f5e105e371a48798699accff4c84841`
- `src/unified_five_phase_observation_envelope_v1.py` — `20d88f76c2fa7863436c3ca979afe19c330a038f`
- `src/phase3_candidate_event_adapter_v1.py` — `8ae479fbb8329cae2812a454b7a05247ec627f8b`
- Existing verifier check inventory — `89cd72cc0819954e46e90e268482bbe34a693b4c`
- Existing report outline — `29b2b618f991370262b40f51c02aab9cf1998f54`

## 2. Additional findings

### IVB-01 — Verification and replay use separate reads of the ledger

**Observed:** `verify_ledger()` reads and validates the ledger, then `replay_from_checkpoint()` opens the path again and parses it a second time (`paper_evidence_ledger_v1.py:67-115`; `unified_five_phase_read_only_replay_v1.py:58-71`). No shared immutable byte snapshot, file-descriptor identity check, or before/after input digest binding is visible in this path.

**Risk:** If the ledger is replaced or appended between passes, the report can combine a verification summary from one byte state with replay records from another. A read-only verifier should not silently accept a moving input.

**Required proof:** Capture and hash a bounded, identified input snapshot once; verify and replay that same snapshot, or prove stable file identity, size and digest across all passes. Detect concurrent mutation and return BLOCKED/FAIL rather than mixing views. Define locking/snapshot semantics without mutating source evidence.

**Priority / blockers:** Critical; B3, B5, B6, B7.

### IVB-02 — Empty or missing ledger is treated as valid by the ledger helper

**Observed:** `verify_ledger()` returns `valid=True`, zero rows and the zero genesis hash when the path does not exist (`paper_evidence_ledger_v1.py:67-70`). The replay coordinator subsequently opens that path (`unified_five_phase_read_only_replay_v1.py:64`), so the missing-file case is not a complete successful replay path; more importantly, the helper's `valid` result alone does not distinguish absent storage from an explicitly initialized empty ledger.

**Risk:** A caller could mistake absence for verified genesis. This is an authority/state distinction, not merely a file-existence detail.

**Required proof:** The verifier must classify ABSENT, INITIALIZED_EMPTY and PRESENT_NONEMPTY separately, and bind an explicitly approved genesis/initialization manifest and trusted anchor. Absence must never be reported as a trusted empty store.

**Priority / blockers:** Critical; B2, B3, B6.

### IVB-03 — Strict raw JSON and scalar type checks are not complete in the ledger verification path

**Observed:** Ledger rows are parsed with ordinary `json.loads` (`paper_evidence_ledger_v1.py:75-82`); duplicate-key rejection is not supplied there. Sequence continuity compares the decoded value to an integer without explicitly rejecting booleans (`:92-93`). Timestamp normalization is called, but the verifier does not visibly enforce a complete per-field type/format schema before hashing (`:83-107`).

**Risk:** Duplicate keys can be collapsed by the parser before canonical hashing, and Python's boolean/integer relationship can allow a boolean sequence value to compare equal to an integer. Hash-chain consistency does not repair ambiguity in the original raw representation.

**Required proof:** Versioned strict parser contract: reject duplicate object keys, non-finite numbers, invalid UTF-8, booleans in integer fields, malformed identifiers/hashes, invalid timestamp forms and unknown/mistyped fields before canonical interpretation. Preserve raw-line evidence and identify the exact parser/canonicalization version.

**Priority / blockers:** High; B1, B6, B7.

### IVB-04 — Input framing and resource bounds are not enforced by the reviewed verifier

**Observed:** The ledger verifier iterates line-by-line and requires a newline terminator (`paper_evidence_ledger_v1.py:75-82`), but no maximum raw record size, total input size, record count, parse-depth, memory budget or time budget is visible. Replay retains all records in `records_by_sequence` and all post-cursor records in memory (`unified_five_phase_read_only_replay_v1.py:61-71`). Checkpoint loading reads the complete file at once (`unified_five_phase_atomic_checkpoint_v1.py:173-180`).

**Risk:** Malformed or unexpectedly large artifacts can exhaust memory or verifier availability. A verifier that stops partway must not emit an overall PASS.

**Required proof:** Approve measured limits for ledger bytes, record bytes, checkpoint bytes, nesting, row count, memory and elapsed time; stream where feasible; record truncation/resource-limit outcomes as BLOCKED or FAIL. Exercise boundary and one-byte-over cases, including disk/inode/quota constraints at the storage layer.

**Priority / blockers:** High; B4, B6, B7.

### IVB-05 — No complete store-root artifact inventory or path identity proof is present in the replay API

**Observed:** The replay entry point accepts a ledger path and an in-memory checkpoint object; it does not accept or enumerate a declared store root, manifest inventory, expected file set or path policy (`unified_five_phase_read_only_replay_v1.py:54-64`). The reviewed path does not show checks for symlink substitution, unexpected files, duplicate logical paths or unlisted generation artifacts.

**Risk:** A valid ledger/checkpoint pair in isolation does not establish that the complete durable store is present, that the selected files are the committed ones, or that hidden/orphan artifacts have been classified.

**Required proof:** Define a canonical store-root inventory and path policy. Bind each artifact's logical role, relative path, file type, size and digest to a committed manifest; explicitly reject or classify symlinks, path traversal, unexpected/missing/duplicate files and unreferenced generations. Include race-safe handling of path replacement during inspection.

**Priority / blockers:** High; B2, B3, B5, B6, B7.

### IVB-06 — Current replay report does not prove non-mutation or verifier provenance

**Observed:** The report sets `source_ledger_modified=False` and `checkpoint_modified=False`, then hashes its own payload (`unified_five_phase_read_only_replay_v1.py:99-118`). It does not include before/after byte hashes and sizes for every inspected artifact, a complete directory inventory, verifier source commit/version, input byte digests, policy IDs, trusted-anchor references or an external report attestation. The report outline already correctly notes that a self-hash is not a signature or trusted timestamp.

**Risk:** These booleans are declarations, not independent evidence of non-mutation. A self-hash detects later report-byte changes but does not establish who produced the report, which exact inputs were read, or whether the verifier was trustworthy.

**Required proof:** Bind report to verifier build/source commit, exact input inventory and digests, policy/authority decisions, deterministic canonicalization, check IDs and explicit PASS/FAIL/BLOCKED/NOT_RUN statuses. Capture pre/post artifact and directory inventories. Define a separate trusted signing/attestation or externally anchored report-head policy; until approved, label report integrity as checksum-only.

**Priority / blockers:** Critical for acceptance; B5, B6, B7.

### IVB-07 — Timestamp canonicalization and semantic time constraints need an explicit independent contract

**Observed:** Envelope `_timestamp_ms()` accepts timezone-aware ISO strings and converts them to integer milliseconds (`unified_five_phase_observation_envelope_v1.py:39-48`). The reviewed function does not itself require a canonical UTC `Z` spelling or reject sub-millisecond precision before conversion. The replay path relies on other validators for ledger timestamps and does not expose a single verifier-level time-policy result.

**Risk:** Distinct textual timestamps can collapse to the same millisecond value; truncation or timezone spelling differences may affect identity, ordering or source-binding decisions if consumers assume a stricter representation than the parser enforces.

**Required proof:** Freeze per-field timestamp rules: accepted timezone form, UTC normalization, precision, rounding/truncation, leap-second handling, ordering and event-time versus receipt-time constraints. Add golden vectors proving the exact byte and millisecond behaviour for offsets, fractional precision and boundary values.

**Priority / blockers:** Medium-high; B1, B6, B7.

### IVB-08 — Checkpoint self-hash and local parent checks are not an independent semantic trust proof

**Observed:** `validate_checkpoint()` recomputes the checkpoint self-hash and structural invariants (`unified_five_phase_atomic_checkpoint_v1.py:161-170`). Creation validates an immediately supplied prior checkpoint and links its hash (`:130-158`); the replay path validates only the supplied checkpoint and restores it before replaying the suffix. It does not independently traverse a retained parent history to a trusted root or reconstruct the prefix and compare canonical state.

**Risk:** A self-consistent checkpoint can still encode incorrect state if an actor can produce a new self-hash. Local parent linkage proves only the supplied transition, not trusted ancestry or semantic correctness.

**Required proof:** Independently validate complete ancestry against a trusted root/head, then reconstruct all five aggregators, pending Phase 3 lifecycle/cluster state and all five incremental contexts from the authoritative prefix and compare versioned canonical state projections. Include rehashed semantic tampering, missing/forked/substituted parents, generation gaps and rollback fixtures.

**Priority / blockers:** Critical; B1, B2, B6, B7.

## 3. Consolidated priority order

1. **Trust and consistency first:** IVB-01, IVB-02, IVB-06, IVB-08. Without stable inputs, explicit genesis authority, trustworthy report provenance and semantic prefix reconstruction, an overall PASS is not supportable.
2. **Strict input and availability controls:** IVB-03, IVB-04, IVB-05. These protect parsing, resource limits and completeness of the inspected store.
3. **Deterministic time semantics:** IVB-07. Freeze this before final identity golden vectors and source-reference acceptance.

These are proposed proof obligations, not claims that the defects have been reproduced by execution. No tests or runtime checks were run.

## 4. Relationship to existing verifier inventory

This review intentionally adds focus to the existing inventory rather than restating all previously documented gaps. In particular, it sharpens the separate-read race, absent-versus-initialized-empty distinction, resource bounds, complete store-root inventory, report provenance/non-mutation evidence and timestamp precision policy. Existing known gaps remain: trusted genesis/head, complete ancestry, exact source-row resolution, full-prefix state reconstruction, persisted-journal reconciliation, ambiguous durability recovery, target filesystem/lock proof and measured capacity.

## 5. Disposition and guardrails

- B1 identity/source projection: OPEN.
- B2 empty-store genesis: OPEN.
- B3 durability ambiguity recovery: OPEN.
- B4 capacity and retention: OPEN.
- B5 VPS filesystem and lock: OPEN.
- B6 independent verifier/report: OPEN.
- B7 reconciliation and crash suite: OPEN.

This review does not authorize implementation, test execution, workflow execution, collector start, runtime writes, VPS inspection/write, paper observation, exchange actions, orders/fills/PnL or gate promotion. It does not change canonical `price-action-v1` control documents or research status. The durable-observation investigation remains isolated on `detector-warmstart-v1`.