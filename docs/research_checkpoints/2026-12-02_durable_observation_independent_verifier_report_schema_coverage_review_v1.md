# Durable observation independent-verifier report schema coverage review v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation/inventory only  
Status: review findings only; report schema remains proposed and unfrozen

## 1. Purpose and boundary

This review compares the proposed independent-verifier report outline against the stable check inventory, decision-to-verifier traceability map, and unresolved decision register. It identifies whether the report outline has an explicit place to express every required proof result and its limitations.

This is not a final schema, policy decision, verifier design approval, implementation authorization, or acceptance result. It does not select optional scope, source authority, trust anchors, attestation, storage semantics, or retention. All B1–B7 remain OPEN. The work remains isolated on `detector-warmstart-v1`; canonical `price-action-v1` is untouched.

## 2. Documents compared

- `2026-12-02_durable_observation_independent_verifier_report_outline_v1.md` — blob `29b2b618f991370262b40f51c02aab9cf1998f54`
- `2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md` — blob `89cd72cc0819954e46e90e268482bbe34a693b4c`
- `2026-12-02_durable_observation_decision_verifier_acceptance_traceability_map_v1.md` — blob `1ce138ce50133b2f857c5431952f0ffde2621444`
- `2026-12-02_durable_observation_unresolved_decision_by_decision_register_v1.md` — blob `cc370892d045a507fec1c83e1db8fb839bc0bcf0`

The review is based on document content only. It did not run the verifier, inspect a live store, execute tests, or validate any runtime artifact.

## 3. Overall assessment

The outline already has the correct major report domains: report identity, scope, inputs, authority, source ledger, source resolution, envelopes, checkpoint, state reconstruction, journal, reconciliation, durability, non-mutation, coverage, findings, disposition and report integrity. It also has a multi-state vocabulary (PASS/FAIL/BLOCKED/NOT_RUN/NOT_APPLICABLE) and explicitly rejects treating a report self-hash as an external signature.

The check inventory adds stable check IDs IV-LED-001 through IV-RPT-001 and defines a minimum row per check. The traceability map links decisions to checks, fixtures and blockers.

**Main finding:** the outline is a sound section-level skeleton, but it is not yet a complete report contract. The key remaining gap is a normalized, machine-auditable result record for every check and every source reference, plus explicit snapshot, provenance, coverage and limitation records. Some fields are present only as broad section names or in the separate check inventory; that is not enough to guarantee a future report will expose them consistently.

No existing field or status should be silently promoted to a frozen requirement by this review.

## 4. Coverage matrix

| Report area | Existing outline coverage | Review result | Required clarification before schema freeze |
|---|---|---|---|
| Report/verifier identity | report schema/version, verifier version/source commit, run identifier | PARTIAL | Add build/artifact digest, configuration/contract bundle IDs, runtime/dependency identity where relevant, and reproducibility fields; decide verifier trust/independence criteria |
| Scope | store root, source mode, assets, event families, expected range, read-only assertion | PARTIAL | Record requested vs actually examined scope, exclusions, per-source-mode coverage and explicit scope-policy reference |
| Input inventory | paths/IDs, byte lengths, SHA-256, schema, presence/absence | PARTIAL | Include stable input object ID, file type, exact byte range/record count, pre/post digest, metadata/inventory status, symlink/alias resolution and missing/unexpected input disposition |
| Authority | policy ID, decision reference, trusted genesis/head, authority status | PARTIAL | Record anchor type, exact anchor value and provenance, controller/rotation epoch, verification result and whether authority is absent, stale, invalid or substituted |
| Raw parser/ledger | syntax, strict schema, duplicate keys, chain and trusted-head binding | PARTIAL | Per-check results must expose raw-byte framing, parser version, duplicate-key count/locations, type violations, size/resource limits and exact failing record references |
| Source resolution | per-event/reference result and zero/multiple/wrong-kind matches | PARTIAL | Require one result row per reference with expected tuple, resolver version, candidate match count, selected row reference only when unique, cross-check results and unresolved reason |
| Envelope checks | schema, identity projection, digest, family counts and route coverage | PARTIAL | Record projection/canonicalization version and byte-contract ID, event-level identity/digest result, conflict classification, family mapping and explicit unsupported/excluded event disposition |
| Checkpoint/ancestry | self-hash, generation, parent linkage, ancestry and cursors | PARTIAL | Record every traversed generation/parent edge, trusted root, missing/fork/gap/rollback results, cursor-to-row match and semantic state comparison by component |
| State reconstruction | prefix start/end, aggregators, pending Phase 3 and contexts | PARTIAL | Report reconstruction algorithm/version, exact prefix boundary, source rows consumed, gaps/partial buckets, per-asset/context comparison digests and mismatch paths |
| Journal/reconciliation | canonicalization, digest/chain, committed range, expected-vs-persisted identities | PARTIAL | Identify expected-stream derivation, exact committed range, per-record one-to-one result, ordering, duplicate/extra/missing/conflict classes and manifest linkage |
| Durability/recovery | generation, journal/checkpoint references, orphan/tail classification, ambiguity | PARTIAL | Separate observed filesystem facts from inferred state; record evidence and confidence for every classification; keep UNKNOWN/HOLD distinct from confirmed old/new commit |
| Non-mutation | pre/post hashes and sizes for inspected artifacts | PARTIAL | Include full root inventory before/after, directory entries and metadata policy, files created/deleted/renamed, inspection errors and explicit inability to prove non-mutation |
| Coverage | assets, routes, families, modes, intervals and gaps | PARTIAL | Add expected-vs-observed denominators, per-asset/timeframe/family intervals, missing intervals, source-end/censoring, exclusions and reason codes |
| Findings | stable codes, severity, object, evidence, owner | PARTIAL | Define finding schema, evidence links/digests, affected check IDs/blockers, first/last occurrence, deterministic ordering and remediation status without implying automatic remediation |
| Disposition | status by proof obligation, overall disposition, prohibited claims | PARTIAL | Require one result per inventory check ID; define aggregation rules, policy-blocked/not-run counts, mandatory/optional scope decision reference and explicit downstream claim prohibitions |
| Report integrity | canonicalization ID and report SHA-256 | PARTIAL | Separate checksum from authenticity; record exact report bytes/digest, optional external attestation as undecided, signer/anchor status only if policy later selects it |

## 5. Missing cross-cutting report contracts

### 5.1 One normalized result row per check

The outline names sections but does not explicitly require every inventory check ID to appear exactly once. The check inventory does require a minimum row containing check ID/version/status, blockers, inputs, source refs, expected contract, observed result, match count, evidence digest, finding codes, blocked/not-run reason and verifier version.

Before freeze, the report contract should explicitly address:
- exactly one authoritative result row per check ID and check version;
- whether repeated executions or per-object checks are represented as child result rows;
- status transition semantics (for example POLICY_BLOCKED before a decision, NOT_RUN after no attempt, BLOCKED when required evidence is unavailable);
- no implicit PASS from absent result rows;
- stable ordering and deterministic serialization;
- aggregation from per-object results to check-level and overall disposition.

This is a schema gap, not a request to create or run a verifier.

### 5.2 Per-reference resolution evidence

A single source-resolution summary is insufficient for auditability. Each reference result needs an exact reference ID/family, expected identity tuple, resolver/schema version, searched authority interval, candidate count, matched row identity and digest when unique, cross-check outcomes, and failure reason. The report must distinguish:
- no candidate found;
- multiple candidates;
- matching ID with wrong event type/asset/instrument/time;
- matching ID with conflicting digest or provenance;
- source interval incomplete or not trusted;
- resolver not applicable under an explicitly selected source-mode contract.

The report must not expose a selected match when cardinality is not exactly one.

### 5.3 Snapshot consistency and moving-input detection

The outline inventories input hashes, and the decision register identifies stable input snapshot as unresolved. It does not yet define a report record for how the verifier knows all inputs came from one coherent point in time.

The eventual schema needs to record the selected snapshot method, capture start/end, root inventory identity, per-file before/after observations, consistency result, concurrent-change detection and any separate-read race. Whether this is an atomic filesystem snapshot/copy or another approved method remains undecided. A before/after digest check must not be described as equivalent to an atomic snapshot unless a future contract proves that equivalence.

### 5.4 Source coverage, absence and censoring

The report outline asks for intervals and gaps, but does not require explicit interval semantics. The report must distinguish an observed gap from a source that simply ends, a source interval that is not authoritative, delayed/out-of-order arrival, a not-yet-available row and a deliberately excluded interval. First-eligible and first-later-after-gap claims require a complete authoritative search interval and a stated boundary. The source-end/censoring policy remains undecided.

### 5.5 Verifier independence and provenance

The report identity section names verifier version and source commit, but not the full evidence needed to assess independence. The eventual contract must decide how to identify the verifier build/artifact, contract bundle, configuration, dependencies, and any reused producer code. It must distinguish:
- verifier source identity;
- verifier executable/build identity;
- inputs and trust anchors;
- independent reviewer/reproduction evidence;
- report checksum;
- external report attestation, if any.

No attestation model is selected here. A report checksum alone remains only an integrity checksum.

### 5.6 Resource and parser limits

The inventory includes record size, framing and strict types. The report should also expose the effective approved parser/resource bounds and whether they were actually enforced: total bytes, record count, maximum record size, nesting/depth or equivalent parser bounds, number of files, time/memory budget if specified, and early termination reason. Exact bounds depend on the unresolved capacity and parser contract.

### 5.7 Non-mutation scope

A boolean `non_mutation=true` is not sufficient. The report should identify the complete inspected root and its inventory boundary, pre/post file and directory observations, created/deleted/renamed entries, metadata considered in-scope, read errors and any inaccessible subtree. If full inventory was not possible, the result must be BLOCKED or otherwise explicitly non-passing under the future status contract—not a blanket PASS.

## 6. Additional report fields to consider (not approved schema)

The following are candidate field groups for future contract drafting only:

- `run_environment`: operating system/runtime, verifier build digest, dependency lock or environment identity, resource limits.
- `contract_bundle`: exact decision IDs, schema versions, source-mode registry, identity/projection registry and canonicalization IDs applied.
- `snapshot`: snapshot method, root inventory digest, capture interval, consistency and concurrent-change result.
- `check_results[]`: stable check ID/version, status, scope, input refs, expected/observed values, evidence refs/digests, findings, blocked/not-run reason.
- `reference_results[]`: source reference family, expected tuple, resolver version, search interval, match count, unique matched row or failure classification.
- `coverage_matrix[]`: expected and observed counts/intervals by asset, timeframe, route, event family and source mode; gaps and exclusions.
- `ancestry_edges[]`: generation, checkpoint digest, parent generation/digest, trust-root relation and edge status.
- `reconstruction_components[]`: component identity/version, source range, expected and observed digest, parity status and mismatch locator.
- `reconciliation_rows[]`: expected/persisted identity, order, digest/provenance comparison and missing/extra/duplicate/conflict status.
- `non_mutation_inventory`: before/after entry set, byte digests/sizes and observation completeness.
- `limitations[]`: stable limitation code, affected checks, missing authority/input, consequence and whether overall disposition is blocked.
- `disposition`: explicit mandatory scope, excluded scope, status counts and deterministic aggregation explanation.

These names and structures are illustrative only. They do not establish a final JSON schema.

## 7. Status and aggregation gaps requiring explicit decisions

The outline's PASS/FAIL/BLOCKED/NOT_RUN/NOT_APPLICABLE vocabulary is appropriate as a starting point, but several distinctions need contract-level treatment:
- `POLICY_BLOCKED` in the inventory versus `BLOCKED` in the outline;
- missing input versus check not attempted;
- excluded optional scope versus missing mandatory evidence;
- per-object failure versus aggregate check failure;
- durability-unknown versus confirmed failed commit;
- partial coverage versus a valid PASS for a narrower, explicitly authorized scope;
- an overall PASS when any mandatory check is NOT_APPLICABLE;
- verifier crash/interruption and incomplete report generation.

No status aggregation rule is selected. Overall PASS must remain unavailable when mandatory proof is blocked, not run or failed; optional-scope behavior requires an explicit policy decision.

## 8. Traceability conclusions

1. The current outline covers all major proof domains represented by the inventory, at a high-level section level.
2. The inventory's minimum per-check result row is not yet stated as a mandatory repeated structure in the outline.
3. Source-reference cardinality, snapshot coherence, source coverage/censoring, ancestry edge evidence, semantic reconstruction parity and complete non-mutation inventory need more explicit report representation.
4. Verifier build/provenance and external report attestation must be distinct; the latter remains undecided.
5. The report schema cannot be frozen before source authority, event scope, identity/canonicalization, genesis, transaction, filesystem and capacity decisions reach the required dependency stage.
6. A complete schema document still would not prove B1–B7; empirical and independent acceptance evidence remains necessary.

## 9. Recommended next D0 review boundary

A further documentation-only pass may produce a field-level mapping from each IV check ID to the exact report result fields and evidence references, highlighting any check that cannot be reported without an unresolved policy decision.

It must not:
- select source modes, source trust anchors or historical-source admissibility;
- decide cluster-finalized scope, identity projections or journal digest;
- select genesis, recovery authority, filesystem, capacity or retention policy;
- freeze the report schema or attestation model;
- edit source code, run tests/workflows, create fixtures, start a collector, inspect/write the VPS, begin paper observation, interact with an exchange, merge branches or change canonical Price Action controls.

## 10. Current disposition

D0 report-schema coverage review only. No owner decision selected, no report schema frozen, no verifier implemented or run, no acceptance fixture created or executed, and no blocker closed.

- B1–B7: OPEN.
- Tests/workflows: NOT RUN.
- Collector/VPS/runtime/paper observation: NOT RUN.
- Exchange/orders/fills/PnL: NOT RUN.
- Canonical `price-action-v1`: untouched.
