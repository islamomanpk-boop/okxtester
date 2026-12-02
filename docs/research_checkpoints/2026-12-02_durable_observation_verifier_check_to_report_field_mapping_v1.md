# Durable observation verifier check-to-report field mapping v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation/inventory only  
Status: proposed traceability mapping; no report schema freeze or acceptance run

## 1. Purpose and boundary

This document maps every stable check ID in the independent-verifier check inventory to the minimum report evidence needed to make its result auditable. It follows the report-schema coverage review and is intended to expose checks whose evidence cannot yet be reported because policy, source authority or empirical proof is unresolved.

This is a documentation mapping only. Field names below are descriptive candidate labels, not an approved JSON schema. No source mode, identity contract, journal digest, genesis protocol, recovery authority, filesystem, capacity ceiling, retention policy, report attestation or optional-scope rule is selected.

All B1–B7 remain OPEN. No implementation, test, fixture, workflow, collector, VPS, runtime, paper observation, exchange or trading activity is authorized. Canonical `price-action-v1` remains untouched.

## 2. Source documents

- `2026-12-02_durable_observation_independent_verifier_check_inventory_v1.md` — blob `89cd72cc0819954e46e90e268482bbe34a693b4c`
- `2026-12-02_durable_observation_independent_verifier_report_outline_v1.md` — blob `29b2b618f991370262b40f51c02aab9cf1998f54`
- `2026-12-02_durable_observation_independent_verifier_report_schema_coverage_review_v1.md` — blob `b0f2ee27753a502b3a60e4c3d79a2dd69d3a88fc`
- `2026-12-02_durable_observation_decision_verifier_acceptance_traceability_map_v1.md` — blob `1ce138ce50133b2f857c5431952f0ffde2621444`

## 3. Common result envelope

Every check result should eventually be representable with a common record. These are candidate semantic fields, not frozen names:

| Field group | Minimum content |
|---|---|
| Check identity | Stable check ID, check version, verifier version/build identity |
| Result | PASS / FAIL / BLOCKED / NOT_RUN / POLICY_BLOCKED / NOT_APPLICABLE, with reason code |
| Scope | Object/reference range, asset, instrument, route, event family, timeframe and source mode where relevant |
| Inputs | Exact input IDs, paths, byte ranges, digests, schemas and source commit/blob references |
| Contract | Applicable decision IDs, contract/schema version, expected rule and canonicalization/projection ID |
| Observation | Actual value, match count, comparison result and deterministic ordering |
| Evidence | Evidence object IDs, byte digests, source row references and finding codes |
| Limitation | Missing authority/input, excluded scope, incomplete snapshot, resource limit or not-run reason |
| Blocker mapping | Affected B1–B7 IDs and whether this check is mandatory under the still-to-be-approved scope |

A check-level summary must not hide failed per-object rows. The report should preserve child results and derive the aggregate deterministically. An absent result must never be interpreted as PASS. Exact treatment of POLICY_BLOCKED versus BLOCKED remains to be frozen.

## 4. Check-by-check mapping

### 4.1 Input and ledger checks

| Check ID | Minimum report-specific evidence | Required detail / unresolved dependency |
|---|---|---|
| IV-LED-001 | `input_inventory[]`, `raw_input_digest`, `byte_length`, `record_count`, `schema_id`, `presence_status` | Hash exact bytes before parsing; identify path/object and capture interval. Full-root inventory and snapshot consistency depend on a separately approved store-root inventory boundary, snapshot-consistency method and input-capture policy; IV-NON-001 supplies related non-mutation evidence but does not itself select those policies. |
| IV-LED-002 | `parser_contract_id`, `duplicate_key_count`, `duplicate_key_locations[]`, `parse_status` | Evidence must come from raw bytes before dictionary conversion; report exact record/byte offset without silently canonicalizing duplicates. Parser behavior is not yet implemented or tested. |
| IV-LED-003 | `type_validation_results[]`, `field_path`, `expected_type`, `observed_type`, `bool_as_int_rejected` | Explicitly distinguish booleans from integers and record every schema field's type result. Full strict-schema policy remains a specification gap. |
| IV-LED-004 | `framing_results[]`, `newline_termination`, `record_size_bytes`, `approved_size_limit`, `limit_enforced` | Include exact boundary and over-limit disposition, malformed/truncated record location, and total bytes. Maximum record/batch bounds depend on B4 workload and capacity decisions. |
| IV-LED-005 | `schema_validation_results[]`, `event_type`, `field_validation_results[]`, `timestamp_parse_result` | Record schema version, allowed/unknown field behavior, identity formats, timezone and scalar/object/array checks. Compatibility and timestamp semantics remain unresolved. |
| IV-LED-006 | `ledger_sequence_range`, `row_hash_results[]`, `previous_hash_results[]`, `duplicate_event_ids[]`, `computed_head` | Report internal chain consistency separately from source authenticity. Include exact first/last row and any discontinuity. |
| IV-LED-007 | `genesis_anchor_ref`, `head_anchor_ref`, `anchor_controller`, `anchor_epoch`, `anchor_match_status` | Include independently obtained anchor provenance and stale/substituted/missing classifications. No trusted anchor model is selected; absent authority must not pass. |

### 4.2 Source-reference and envelope checks

| Check ID | Minimum report-specific evidence | Required detail / unresolved dependency |
|---|---|---|
| IV-SRC-001 | `reference_results[]`, `expected_identity_tuple`, `resolver_id/version`, `candidate_match_count`, `unique_match_ref` | One result per reference; include event type, asset/instrument, timestamps, sequence, receipt, digest and provenance cross-checks. Exact tuple depends on admitted source mode. |
| IV-SRC-002 | `manifest_id`, `expected_constituent_count=240`, `resolved_constituents[]`, `ordered_manifest_digest`, `recomputed_digest` | Identify all 240 confirmed minute rows and ordering, gaps, duplicate/missing rows, instrument and time boundaries. Phase-state envelope does not currently carry all constituent references. |
| IV-SRC-003 | `daily_manifest_id`, `expected_constituent_count=1440`, `resolved_daily_constituents[]`, `recomputed_daily_digest` | Emit only where daily context is in scope; state explicitly if absent/not applicable under a frozen policy. Exact daily source proof remains missing. |
| IV-SRC-004 | `phase3_observation_ref`, `minute_refs[15]`, `minute_match_counts[]`, `15m_manifest_recompute` | Resolve all 15 minute IDs/hashes uniquely, verify contiguous ordering and same asset/instrument, then recompute. |
| IV-SRC-005 | `signal_refs[]`, `first_eligible_ref`, `first_later_after_gap_ref`, `temporal_rule_results[]` | Report row match and proof that the selected row is earliest in the complete authoritative interval. Source-end, censoring and delayed/out-of-order semantics remain undecided. |
| IV-SRC-006 | `context_manifest_id`, `context_bar_refs[13]`, `context_match_counts[]`, `context_digest_recompute` | Current evidence retains 13 timestamps/digest but not exact per-bar source identities. Whether to add constituent refs or a separate immutable context artifact is undecided. |
| IV-ENV-001 | `envelope_schema_id`, `identity_projection_id`, `canonicalization_id`, `event_id_recompute`, `event_sha256_recompute` | Keep logical identity and complete-content digest distinct; report golden-vector/version result and exact canonical bytes/digest. Preserve envelope-v1 byte compatibility. |
| IV-ENV-002 | `producer_event_families[]`, `adapter_event_families[]`, `verifier_event_families[]`, `unsupported_or_excluded_events[]` | Explicitly classify cluster-finalized and schema evolution. No inclusion, exclusion or auxiliary-record policy selected. |
| IV-ENV-003 | `expected_vs_observed_coverage[]`, `missing_extra_duplicate_conflict_events[]`, `asset_route_family_counts[]` | Report expected denominator and observed numerator by asset, route and lifecycle family, including event order and exclusion reason. Mandatory scope remains a policy decision. |

### 4.3 Checkpoint and reconstruction checks

| Check ID | Minimum report-specific evidence | Required detail / unresolved dependency |
|---|---|---|
| IV-CKP-001 | `checkpoint_schema_result`, `self_hash_result`, `generation`, `parent_shape_result`, `five_context_validation[]` | Structural validity only; clearly label it as distinct from trusted ancestry and semantic state correctness. |
| IV-CKP-002 | `store_initialization_state`, `genesis_artifact_refs[]`, `initial_bytes_digests[]`, `atomic_install_evidence` | Distinguish absent store from deliberately initialized empty store. Genesis representation and first-install recovery are undecided and require empirical fault evidence. |
| IV-CKP-003 | `ancestry_edges[]`, `trusted_root_ref`, `generation_sequence`, `fork_gap_rollback_results[]` | One row per parent edge, including expected/observed parent digest and generation. A supplied checkpoint's immediate parent pointer is not complete ancestry proof. |
| IV-CKP-004 | `global_cursor_match`, `phase3_route_cursor_matches[]`, `ledger_row_refs[]` | Bind global and each asset route cursor to exactly one verified row, with sequence/event ID/hash/receipt comparisons. |
| IV-CKP-005 | `prefix_reconstruction_range`, `source_rows_consumed`, `aggregator_rebuilds[]`, `phase3_pending_state_rebuild`, `context_rebuilds[]` | Must start at trusted genesis, not a supplied checkpoint. Include all five assets, Phase 3 pending lifecycle and all five incremental contexts; no such full-prefix proof currently exists. |
| IV-CKP-006 | `state_projection_id`, `component_comparison_results[]`, `expected_state_digest`, `observed_checkpoint_digest`, `mismatch_paths[]` | Compare canonical reconstructed state with stored checkpoint component by component. Self-hash/structural validation is not semantic parity. |

### 4.4 Journal, durability and non-mutation checks

| Check ID | Minimum report-specific evidence | Required detail / unresolved dependency |
|---|---|---|
| IV-JRN-001 | `journal_schema_id`, `journal_projection_id`, `journal_canonicalization_id`, `journal_digest_results[]`, `committed_range` | State separately whether journal digest/chain is selected or explicitly not used. No journal digest policy is selected. |
| IV-JRN-002 | `expected_stream_range`, `persisted_stream_range`, `reconciliation_rows[]`, `missing_extra_duplicate_conflict_counts` | One-to-one comparison with ordering and provenance; distinguish expected stream generated from trusted prefix from suffix replay. Current replay says persisted reconciliation NOT_PERFORMED. |
| IV-JRN-003 | `manifest_generation`, `manifest_journal_ref`, `manifest_checkpoint_ref`, `committed_sequence_range`, `manifest_binding_result` | Prove exact manifest-to-journal/checkpoint linkage. Schema and commit protocol are not frozen. |
| IV-DUR-001 | `recovery_classification`, `artifact_inventory[]`, `ambiguity_evidence[]`, `repair_performed=false` | Distinguish confirmed old/new commit, orphan, uncommitted tail, referenced corruption and durability-unknown hold. No inference or repair from visible filenames. |
| IV-DUR-002 | `target_filesystem_identity`, `mount_options`, `rename_fsync_results[]`, `lock_test_evidence_ref`, `reboot_test_result` | Report only actual target evidence; local POSIX/flock design notes are not VPS proof. Target inspection/test is not authorized. |
| IV-DUR-003 | `measured_workload`, `capacity_limits`, `free_space_inode_reserve`, `growth_rate`, `enospc_short_write_results[]`, `horizon_estimate` | Include all journal/checkpoint/temp/orphan/report bytes and inodes. Horizon cannot be asserted before measured workload and approved capacity/retention policy. |
| IV-NON-001 | `root_inventory_before`, `root_inventory_after`, `entry_deltas[]`, `file_digest_deltas[]`, `inspection_completeness` | Record inaccessible paths, symlinks, metadata scope and created/deleted/renamed entries. A boolean claim alone is insufficient. |
| IV-RPT-001 | `report_schema_version`, `verifier_source_commit`, `verifier_build_digest`, `input_inventory_digest`, `report_canonicalization_id`, `report_sha256`, `attestation_status` | Keep report checksum separate from authenticity. External signing/anchoring is undecided; do not imply attestation if absent. |

## 5. Cross-checks and consistency rules

The eventual report contract should enforce these consistency rules:

1. Every check ID in the frozen inventory appears in the report exactly once at check-summary level; repeated object/reference results are nested or separately keyed deterministically.
2. A check with missing mandatory evidence cannot be PASS.
3. A unique source match is reportable only when match count is exactly one and all tuple dimensions pass.
4. Expected and observed counts must include denominators; omitted assets, intervals, event families and sources must be explicit.
5. A checkpoint self-hash, internal ledger chain or report self-hash must never be labelled trusted authenticity.
6. Suffix replay must never be described as full-prefix reconstruction.
7. A non-mutation claim requires complete defined inventory coverage; inaccessible or moving inputs must be visible.
8. A durability-unknown state cannot be coerced into confirmed old/new commit.
9. NOT_APPLICABLE requires a policy reference; it cannot be inferred from absent data.
10. Overall disposition must be deterministically derived from per-check results and the frozen mandatory-scope policy. That policy is not selected.
11. The report must preserve distinct identity/digest domains and canonicalization IDs; no implicit hash equivalence.
12. Report generation interruption or incomplete output must not leave a partial report looking like a completed PASS.

## 6. Checks whose report fields remain policy-blocked

The following cannot be fully specified until upstream decisions are made:

- Source authority, source-mode identity tuple and historical CSV/REST admissibility: IV-LED-007, IV-SRC-001–006, IV-ENV-002.
- Cluster-finalized event handling and family coverage: IV-ENV-002/003, IV-JRN-002.
- Envelope and journal projection/canonicalization: IV-ENV-001, IV-JRN-001/002.
- Genesis and trusted ancestry: IV-LED-007, IV-CKP-002/003/005.
- Snapshot method and full-root boundary: IV-LED-001, IV-NON-001 and IV-RPT-001 are related verifier checks; the governing store-root boundary, snapshot-consistency method and input-capture policy remain undecided.
- Capacity and maximum input bounds: IV-LED-004, IV-DUR-003.
- Target filesystem and lock evidence: IV-DUR-002.
- Report attestation and optional-scope aggregation: IV-RPT-001 and overall disposition.

A field mapping does not resolve these decisions.

## 7. Remaining report-contract gaps after this mapping

1. A formal schema still needs types, required/optional rules, enumerations, cardinalities, versioning and canonical serialization.
2. The exact granularity for check-level versus per-object result rows remains to be decided.
3. The stable input snapshot contract and root inventory semantics remain unresolved.
4. Source coverage and first/next-row absence proof require authoritative interval and censoring rules.
5. The verifier independence model and permissible code reuse need an explicit contract.
6. Report attestation and trust-anchor rotation are undecided.
7. Overall PASS aggregation and optional-scope semantics are undecided.
8. Resource budgets and report size bounds depend on measured workload and capacity policy.

These are specification gaps, not accepted implementation tasks.

## 8. Safe next D0 work

A subsequent documentation-only pass may perform a completeness audit: confirm that every check inventory ID appears once in this mapping, that each blocker has mapped report evidence, and that no report field falsely implies an unresolved decision has been settled.

No source changes, tests, workflows, fixtures, collector, VPS operations, runtime writes, paper observation, exchange interaction, trading, merge or canonical Price Action control changes are permitted by this document.

## 9. Current disposition

D0 check-to-report field mapping only. No policy decision selected, no schema frozen, no verifier implemented or run, no fixture created or executed, and no blocker closed.

- B1–B7: OPEN.
- Tests/workflows: NOT RUN.
- Collector/VPS/runtime/paper observation: NOT RUN.
- Exchange/orders/fills/PnL: NOT RUN.
- Canonical `price-action-v1`: untouched.
