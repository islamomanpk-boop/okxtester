# Durable observation input snapshot and non-mutation contract review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation/source review only  
Status: requirements and gaps documented; no snapshot policy selected

## 1. Purpose and boundary

This review examines how an eventual independent verifier can prove that it verified one consistent set of evidence inputs and did not alter the evidence store. It compares the current replay/ledger/checkpoint read paths with the proposed verifier architecture and report fields.

This is not an implementation specification freeze. It does not select a store-root boundary, snapshot mechanism, filesystem, lock, metadata policy, scratch-space location, or report attestation method. No code, tests, fixtures, workflows, collector, VPS, runtime, paper-observation, exchange or trading actions are authorized or performed.

## 2. Source basis

Reviewed current branch source:
- `src/unified_five_phase_read_only_replay_v1.py` — blob `a8439d70de92db4767a7b445dd12596890345b2b`
- `src/paper_evidence_ledger_v1.py` — blob `2513fd4b20b0feb0e517e7a0e213b6c845b91822`
- `src/unified_five_phase_atomic_checkpoint_v1.py` — blob `43ec56e59f5e105e371a48798699accff4c84841`
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_architecture_map_v1.md` — blob `a645441a3201903819a3e9e495b1e91297bd735d`
- `docs/research_checkpoints/2026-12-02_durable_observation_verifier_check_to_report_field_mapping_v1.md` — corrected blob `f835b44a3eed9842482111a2824ccbf6cb0f19fe`
- `docs/research_checkpoints/2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md` — blob `89cd72cc0819954e46e90e268482bbe34a693b4c`

The source files were read as repository text only. No program was run.

## 3. Current implementation observations

### 3.1 Ledger is read twice by replay

The current `replay_from_checkpoint` flow:
1. validates the supplied checkpoint dictionary;
2. calls `verify_ledger(ledger_path)`, which opens and reads the ledger;
3. opens the same ledger path again and parses it to build the sequence map and suffix replay input.

These are two independent path opens. There is no shared immutable byte snapshot or file-descriptor identity check connecting the first verification pass to the second replay pass. If the ledger is replaced or modified between reads, the chain summary and replay records may describe different file states.

This is a TOCTOU (time-of-check/time-of-use) design gap. It is not evidence that such a race occurred in a live run.

### 3.2 Missing ledger path is accepted as empty chain

`verify_ledger` returns a valid zero-row result with the genesis hash when the path does not exist. That behavior does not distinguish a deliberately initialized empty ledger from an absent, mistyped, inaccessible or incomplete store input. The independent verifier needs an explicit store-initialization and expected-input-presence contract before absence can be classified.

### 3.3 Report non-mutation booleans are not independent proof

The replay report sets `source_ledger_modified=false` and `checkpoint_modified=false`. Those values are assertions emitted by the replay routine; the routine does not construct a complete before/after store-root inventory or compare every inspected input's raw bytes and namespace entries.

The report also receives the checkpoint as an already materialized dictionary. It does not itself capture the original checkpoint file bytes, path, size or digest. A checkpoint's internal `checkpoint_sha256` is a content self-hash, not proof of which exact file bytes were supplied to the run.

### 3.4 Checkpoint reader captures bytes but does not report capture identity

`read_atomic_checkpoint` opens the checkpoint path, reads raw bytes once, parses JSON and validates the self-hash. This is a better single-file read pattern than reopening the path for parsing, but the function does not return a raw-input digest, byte length, file identity or before/after stability evidence to an independent run manifest.

### 3.5 Path checks are not a store-root inventory

The reviewed ledger and checkpoint functions use ordinary path existence/open operations. The inspected paths do not implement a complete root walk, symlink/path-escape rejection, file-type allowlist, unexpected-entry detection, or a before/after inventory of all files and directories. This observation is limited to the reviewed functions, not a claim about every unrelated repository component.

## 4. Required contract layers

A future contract should separate these layers rather than treating “read-only” as one boolean.

### 4.1 Run identity and declared scope

The run descriptor should identify:
- verifier source commit and build identity;
- declared store-root identity and approved root boundary;
- expected artifact classes and required/optional status under an approved policy;
- exact input path, relative path, type, schema/version and role;
- trusted manifest/generation references where available;
- capture start/end and snapshot method/version;
- exclusions and inaccessible paths, with reasons.

A partial directory listing must never be presented as a complete store inventory. The root boundary and expected-entry rules are unresolved owner decisions.

### 4.2 Per-file raw capture

For every required input, the eventual verifier needs a capture record with at least:
- normalized relative path and object type;
- presence/open result and explicit missing/inaccessible classification;
- byte length and raw SHA-256 computed over exact bytes before parsing;
- schema/version and parser contract used after raw capture;
- stable file identity metadata where the target platform provides it (for example device/inode or equivalent);
- read start/end and pre/post metadata needed to detect concurrent replacement or mutation;
- bounded-read outcome, including over-limit and short-read/error states.

Hash raw bytes before parsing or canonicalization. Parsed-object hashes, ledger row hashes, checkpoint self-hashes and raw file digests are distinct domains and must not be substituted for one another.

### 4.3 Cross-file snapshot consistency

Per-file digests alone do not prove that multiple files came from one committed generation. The eventual contract must establish a consistent relationship among ledger, checkpoint generations, journal, manifest and referenced source artifacts.

Candidate mechanisms for later owner review—not selected here:
- a filesystem-level read-only snapshot with a documented generation boundary;
- a manifest-anchored immutable generation where every referenced artifact is immutable and the verifier validates the complete reference graph;
- a bounded in-memory capture of every required file followed by all parsing/replay from those captured bytes;
- a versioned spool/copy outside the evidence root, with raw digests and capture provenance, if scratch writes are explicitly allowed and separately inventoried.

A cooperative lock alone does not prove immutability unless all writers are contractually required to honor the same lock and that behavior is independently established. A per-file stat-before/stat-after check detects some races but cannot, by itself, prove an atomic multi-file snapshot or rule out every change-and-restore pattern.

The snapshot mechanism, resource limits and allowed scratch behavior remain undecided.

### 4.4 Safe path and namespace handling

A future root-inventory contract should specify:
- whether traversal is recursive and which entries are expected;
- treatment of symlinks, hard links, sockets, FIFOs, devices and mount points;
- path normalization, traversal rejection and root containment;
- whether file descriptors are opened relative to a trusted directory descriptor;
- whether no-follow semantics are required for each path component;
- handling of renamed/replaced files and directory changes during traversal;
- inaccessible entries, permission errors and concurrent namespace changes;
- whether unexpected files block a complete-snapshot claim.

No target filesystem or exact implementation primitive is selected by this review.

### 4.5 Before/after non-mutation evidence

The verifier should preserve a baseline inventory and compare it with a post-inspection inventory under the same declared root boundary. At minimum, compare:
- relative path and entry type;
- raw content length and digest for regular files;
- presence/absence and created/deleted/renamed entry deltas;
- relevant stable identity and metadata fields;
- inaccessible or unobserved entries;
- whether the root changed during capture or inspection.

The report must distinguish:
1. evidence bytes unchanged;
2. evidence namespace unchanged;
3. selected metadata unchanged;
4. complete inspection coverage.

These are different claims. In particular, ordinary file reads may update access time on filesystems/mounts that record atime. A future metadata policy must explicitly state whether atime is excluded, expected to change, suppressed by a verified mount policy, or treated separately. It would be misleading to claim “all metadata unchanged” without addressing read-induced atime behavior.

The verifier must not repair, truncate, rename, quarantine, delete, rotate, rewrite or acknowledge evidence artifacts. If a comparison cannot be completed, non-mutation status is BLOCKED/INCOMPLETE, not PASS.

## 5. Minimum report evidence

The existing mapping's IV-LED-001 and IV-NON-001 fields are a useful start but need a richer, linked capture model. Candidate semantic field groups:

| Evidence group | Candidate contents | Purpose |
|---|---|---|
| Run descriptor | run ID, verifier commit/build, root ID, declared scope, snapshot method/version | Defines what the run claims to inspect |
| Inventory entry | relative path, expected/present status, object type, required flag, schema, byte length, raw digest | Identifies each expected and observed artifact |
| Capture identity | stable file identity, pre/post stat data, open/read result, byte count | Detects some replacement and concurrent-change conditions |
| Snapshot relation | manifest/generation, referenced artifact graph, capture epoch or snapshot token | Binds multiple files to one committed view |
| Namespace coverage | enumerated entries, unexpected entries, symlink/path errors, inaccessible paths | Prevents partial listings being mistaken for completeness |
| Non-mutation result | before/after content digest, entry delta, metadata delta, coverage status | Supports bounded claims about evidence preservation |
| Limitation | resource cap, read error, moving input, unsupported object, excluded path | Makes incomplete proof explicit |

These are descriptive groups, not approved field names or a frozen schema. A top-level boolean such as `inputs_unchanged=true` must be derived from complete child evidence and must not conceal any inaccessible or unobserved entry.

## 6. Failure and status rules

At minimum, the future verifier should not claim a consistent snapshot or non-mutation PASS when:
- a required artifact is absent, inaccessible or not declared;
- an input changes during capture or inspection;
- two reads used for verification and replay are not tied to the same captured bytes;
- the directory namespace changes during inventory;
- symlink/path escape or unsupported entry handling is unresolved;
- an input exceeds an approved resource limit or is only partially read;
- the manifest and artifact generations do not form one validated committed view;
- before/after inventory coverage is incomplete;
- any inspected evidence bytes or in-scope namespace entries change;
- the report cannot distinguish read-induced metadata effects from unauthorized modification.

Use distinct statuses for observed mutation (FAIL), incomplete evidence or authority (BLOCKED), and work not attempted (NOT_RUN). The exact overall aggregation and metadata scope remain policy decisions.

## 7. Proposed check-level additions and dependencies

No new stable check IDs are assigned in this review. Existing inventory IDs can carry the following requirements:
- **IV-LED-001:** raw input byte digest, byte length, path/type/schema, capture identity, and stable-snapshot evidence.
- **IV-NON-001:** before/after root inventory, file digest deltas, namespace deltas, metadata scope and completeness.
- **IV-DUR-001 / IV-JRN-003:** committed manifest/generation graph and artifact relationship used to establish a coherent store view.
- **IV-RPT-001:** run descriptor, verifier build identity, capture manifest digest and limitations.
- **IV-CKP-002 / IV-CKP-003:** distinguish absent store from explicit genesis and bind every checkpoint generation to the same captured evidence set.

These mappings do not make any check mandatory/optional and do not change blocker closure criteria.

## 8. Open owner decisions and empirical obligations

Still unresolved:
1. Exact store-root boundary and expected-entry inventory.
2. Required versus optional artifacts and treatment of unknown entries.
3. Snapshot mechanism and generation-consistency authority.
4. Whether verifier scratch/spool files are permitted, where they may exist, and how they are inventoried.
5. Stable identity metadata available on the eventual target filesystem.
6. Symlink, hard-link, mount-point and inaccessible-entry policy.
7. atime and other metadata treatment during reads.
8. Resource limits for in-memory capture, file sizes, entry counts and hashing.
9. Whether a shared lock is part of the design, and how writer cooperation is enforced.
10. Required failure behavior if an input changes after capture but before report completion.

Empirical acceptance, after separate authorization, would need fixtures for replacement between opens, in-place mutation during read, append during read, rename/unlink, symlink substitution, directory entry changes, missing and unexpected artifacts, permission loss, short reads, resource-limit boundaries, and read-induced metadata behavior. These are proposed test cases only; none were created or run.

## 9. Blocker relationship

| Blocker | Relationship to this review |
|---|---|
| B1 | Raw bytes and immutable capture must preserve the distinct canonicalization and identity domains. |
| B2 | Explicitly distinguish absent paths from approved empty-store genesis and capture the genesis artifacts. |
| B3 | Snapshot must bind manifest and referenced generation; never infer committed state from visibility alone. |
| B4 | Capture and inventory must be bounded by approved file, byte, entry and memory limits. |
| B5 | Snapshot and metadata behavior depend on target filesystem/mount semantics; no VPS evidence was gathered. |
| B6 | The independent report needs raw-input provenance, snapshot completeness and honest non-mutation results. |
| B7 | Race, crash, namespace and byte-for-byte non-mutation fixtures must be exercised against the frozen contract. |

All B1–B7 remain OPEN.

## 10. Current disposition

- Source-level TOCTOU gap identified in replay's two ledger reads.
- Existing non-mutation booleans are not independent before/after evidence.
- Checkpoint path/raw-byte identity is not captured by the replay report API.
- Missing ledger path is treated as empty genesis by current ledger verifier; explicit initialization authority is absent.
- Snapshot/root/metadata/scratch policies remain undecided.
- No code, tests, fixtures, workflows, collector, VPS, runtime or paper observation run.
- No exchange, orders, fills or PnL activity.
- Canonical `price-action-v1` remains untouched.

This review is a D0 documentation/source analysis only. It does not select a design, authorize implementation or close a blocker.
