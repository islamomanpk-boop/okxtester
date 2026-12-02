# Durable observation verifier D1 ledger source and identity contract — draft v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D1 — documentation-only, owner-review draft  
Status: WORKING DRAFT under delegated authority; not a frozen contract

## 1. Purpose and boundary

This draft translates the recorded B1 decision into a narrow initial source contract: the initial verifier considers ledger evidence only. Historical-file and REST modes are deferred, not rejected. This draft does not close B1 or B6 and does not authorize implementation, tests, fixtures, workflows, collector/VPS/runtime activity, paper observation, exchange activity, gate promotion, merge, or canonical project-control changes.

The B2 decision also applies: an empty store is valid only when explicitly initialized with a recorded genesis marker; missing or damaged storage is BLOCKED, never treated as empty. A trusted, independently preserved anchor is required, and PASS requires complete-history reconstruction. Ambiguous history is not automatically repaired or recovered.

## 2. Initial source mode

**Admitted for this initial scope:** the durable observation ledger, subject to the identity, provenance, integrity, and completeness requirements below.

**Deferred:** historical CSV/file inputs and REST-derived observations. Their deferral does not imply invalidity. They require separately reviewed identity, provenance, temporal semantics, and comparison contracts before admission.

A verifier run must declare its source mode and scope. It must not silently substitute a deferred source, combine source modes, or describe ledger-only results as full cross-source reconciliation.

## 3. Trusted-anchor evidence boundary — working guidance

“Independently preserved” must mean the verifier does not establish trust solely by reading an anchor from the same ledger/store whose history is being checked. A self-hash, internally consistent chain, checkpoint supplied alongside the ledger, or successful replay may support integrity/reconstruction but does not independently establish the trusted starting point or current head.

For any anchor used, the evidence should identify its exact scope (store/ledger instance and covered position or range), value/representation, provenance, preservation location or control boundary, and the basis on which it is treated as trusted. If that basis or scope cannot be established, the anchor is unresolved and the affected result cannot PASS.

The independent preservation mechanism, responsible authority, anchor rotation/current-head procedure, and exact evidence format remain open under B2/B6/B7. This paragraph does not select an external service, signature scheme, key custody model, or operational procedure.

## 4. Declared verification scope and coverage — working guidance

Before interpreting a result, the run should identify the exact ledger/store instance, declared source mode, instrument/product scope, event-family scope, history interval or anchor range, verifier build/schema support, and the trusted anchor(s) used. Any omitted or unavailable scope dimension must be explicit; it must not be inferred from whatever records happen to be present.

A result may describe only the declared and actually examined scope. It must distinguish:
- records observed and successfully examined;
- records present but unsupported, malformed, or unresolved;
- expected coverage that is unknown or not independently established; and
- scope explicitly excluded from this run.

A count of records successfully read is not, by itself, a completeness denominator. PASS must not be stated when the expected population, required event families, anchor range, or applicable version support is unknown. The exact scope manifest, coverage denominator, and report vocabulary remain open under B6.

## 5. Observation identity — candidate proposal, unresolved

Candidate tuple for owner/review discussion only; it is not selected or approved:

`source_mode + venue + instrument_id + product_type + event_type + source_event_time + source_sequence_or_explicit_missing_marker + deterministic_disambiguator`

Rules for this draft:

- Represent venue/source identity using an explicit namespace (not a display label alone); represent the instrument using the exact source instrument identifier and product type, preserving distinctions such as spot versus derivatives.
- Represent event type using a declared event-family/type namespace; unknown or future types must remain explicit and must not be coerced into a known type.
- Use the source-provided sequence/cursor when present; record its namespace, scope, and reset/epoch boundary where known. A sequence value alone is not assumed globally unique.
- If a sequence/cursor is reused within the same declared scope without an evidenced reset/epoch distinction, treat the identity as conflicting/ambiguous and BLOCKED; do not resolve it by arrival order.
- If it is absent, mark it explicitly absent. Do not substitute receipt time, ledger position, filename, or a locally generated random identifier.
- Use a deterministic payload-derived disambiguator only when its canonical input contract is defined. If two distinct observations remain indistinguishable, classify identity as ambiguous/BLOCKED rather than inventing an ordering or silently deduplicating them.
- Producer/build and schema version, receipt/collection time, durable-write time, and verification time belong in provenance, not the identity tuple.
- Source event time must retain its time basis and precision; do not normalize away distinctions before the canonicalization contract is approved.

This tuple is a working draft, not a frozen schema or encoding. Canonical field serialization, sequence namespace/reuse behavior, and payload disambiguator rules remain open. A missing-sequence marker is not itself unique: absent-sequence records that collide on the remaining fields require a separately approved deterministic disambiguator or remain ambiguous/BLOCKED. Identity is distinct from content integrity: same identity with differing content is a conflict, not an overwrite or a new identity. Content, chain/checkpoint, and report digests remain separate domains.

## 6. Source-time and arrival-time handling — working rules

- Preserve source event time exactly as received, alongside parsed value, declared timezone/offset or time basis, and precision when those are available. The final canonical representation remains open.
- Keep source event time, receipt/collection time, durable-write/commit time, and verifier observation time as distinct fields. Never substitute one for another or present local receipt time as exchange event time.
- Preserve late, backfilled, out-of-order, and repeated timestamps as observed. Do not reorder or rewrite ledger history to make timestamps monotonic.
- Distinguish when evidence was collected live from when it was retrieved or backfilled later. A historical record appended today must not be described as live-observed at its source-event time; retain the collection/retrieval mode and time when available, and mark the distinction unresolved when it cannot be established.
- Represent source-mode transitions, known gaps, overlaps, and late arrivals as explicit provenance/coverage facts. Do not rewrite earlier records to make a transition appear continuous; the exact transition and gap-reporting contract remains open under B1/B6.
- If source event time is absent or cannot be interpreted, do not fabricate it. The event is BLOCKED for identity/replay unless an event-family-specific, independently reviewable identity rule explicitly permits an alternative.
- Record clock basis and uncertainty where known. Do not infer clock synchronization or precision from formatting alone.

## 7. Minimum provenance envelope — proposed

Each admitted ledger record should be traceable to:

- declared source mode and source/venue, including the source namespace;
- exact instrument identifier, product type, and event family/type;
- field-level origin/provenance classification (source-supplied, collector/producer-generated, derived, or unavailable);
- source event timestamp and time basis, if supplied;
- receipt/collection timestamp and clock basis;
- producer/build and record-schema version;
- source-provided sequence/cursor or an explicit indication that it is unavailable;
- durable ledger location/reference and append/commit linkage;
- immutable reference to the retained raw source payload or exact source representation, where the ledger contract says one is retained; otherwise an explicit statement that it is not retained;
- where retained, distinguish original source bytes/raw representation from parsed or normalized payload; record any known encoding, parser/decoder version, or transformation that could affect interpretation. A parsed representation must not be described as byte-for-byte source evidence. If the original representation is unavailable, state that limitation rather than reconstructing or implying it;
- integrity evidence linking the record to its ledger ancestry;
- any transformation/aggregation lineage, with constituent references where applicable.

For derived or aggregated observations (including higher-timeframe contexts), lineage should identify the exact source-record references, declared interval boundaries and time basis, transformation/aggregation implementation version, and relevant parameters. Missing, duplicated, late, or otherwise excluded constituents must be represented explicitly with the reason; do not silently fill gaps, fabricate constituents, or claim a complete derived observation from partial inputs. This is proposed guidance only: the required constituent set, boundary convention, and treatment of partial aggregates remain open for review under B6.

This list is a minimum proposal for review, not an approved schema. Provenance should distinguish source-supplied values from collector/producer-generated values and explicitly mark unavailable fields; unknown must not be encoded as an empty string or a guessed value. The verifier must not infer upstream source authenticity merely from a matching hash, internally consistent chain, or successful replay. The run evidence should also bind the exact verifier revision/build, configuration and policy version used, plus the input snapshot/anchor references, so a result can be tied to the reviewed execution context. Where producer and verifier share parsers, canonicalizers, schemas, or other code/configuration, record that shared dependency as a common-mode limitation; shared implementation is not independent corroboration. The independence boundary and any required independent parser/oracle remain open under B6/B7.

## 8. Durability and append/commit evidence — working guidance

The verifier must distinguish an observed record from evidence that the record was durably committed to the declared ledger. A visible file, filename, directory entry, or locally plausible append sequence is not sufficient on its own to resolve an uncertain write, rename, or fsync outcome.

- Preserve append/commit linkage and any available commit/anchor evidence without treating a missing link as proof that the record was never committed.
- If durability is uncertain, retain the evidence and classify the affected verification as durability-unknown/BLOCKED; do not guess whether the old or new state committed.
- Keep confirmed prior state, confirmed committed state, orphan/uncommitted material, referenced corruption, and unresolved durability ambiguity conceptually distinct. These are descriptive evidence conditions, not approved status enum values.
- Do not repair, truncate, rename, remove, replay into, or otherwise recover the store as part of verification. Recovery authority and procedures remain outside this draft.
- The verifier's read-only/non-mutation proof, filesystem/mount identity, stable snapshot, and before/after inventory requirements remain governed by the unresolved B5/B6 contract; this draft does not claim those properties are established.

This section carries forward the recorded D0 B3 policy. Exact evidence sufficient to distinguish these conditions remains open for B3/B5/B7 review.

## 9. Capacity and incomplete-run handling — working guidance

Carry forward the preliminary D0 B4 failure policy without selecting unmeasured limits or retention rules:

- On a short write, ENOSPC, or equivalent evidence-capacity failure, stop accepting new evidence for the affected run.
- Preserve existing evidence; do not automatically prune, rotate, overwrite, or delete to make room.
- Mark the run INCOMPLETE/BLOCKED and retain the failure evidence. Do not report PASS from a partial evidence set.
- Capacity thresholds, reserves, workload measurements, retention, and any archival/pruning authority remain open. This draft does not infer a safe horizon or authorize cleanup.

These are working policy notes, not finalized statuses or implementation instructions. Acceptance of the failure behavior remains subject to B4/B6/B7.

## 10. Stable-read boundary — working guidance

A verification result must be tied to a stable, declared ledger view. If the verifier cannot establish that the examined history and anchor references belong to one coherent view—or if the target changes during the bounded examination—the run must remain BLOCKED/INCOMPLETE. Record the available before/after inventory and the observed change; do not infer that the verifier caused it, silently retry against a different view, or combine observations from different views into one PASS.

The snapshot/stability mechanism and exact inventory evidence remain open under B5/B6. This guidance does not claim that a stable snapshot or non-mutation has been implemented or proven.

## 11. Result interpretation boundary — working guidance

A report should separate the verifier's observed findings from any overall disposition, and state the exact scope and unresolved limitations alongside it. A clean result within a narrow examined scope must not be generalized to excluded, unsupported, or unexamined records. If any mandatory prerequisite for the declared scope is unresolved, the report must not present an unqualified PASS; exact disposition labels and precedence remain open under B6.

## 12. Completeness and comparison boundaries

- A supplied checkpoint or internally consistent suffix is insufficient by itself to establish complete history.
- Verification must establish trusted genesis/current-head anchors and reconstruct the complete declared ledger history before PASS.
- Missing, damaged, inaccessible, ambiguous, or unanchored history is BLOCKED/INCOMPLETE, not an empty ledger and not PASS.
- A source disagreement, duplicate identity with differing content, missing constituent, or unsupported event type must remain visible as a finding or blocked condition; it must not be silently normalized away.
- Ledger-only verification does not establish agreement with historical files, REST responses, or upstream exchange truth.

The precise mandatory coverage denominator, lifecycle event inventory, cross-context constituent rules, status vocabulary, aggregation, and report fields remain B6 decisions. A record lacking required provenance or retained source material must not be upgraded to PASS merely because its ledger chain is internally consistent.

## 13. Duplicate, conflict, and unsupported-record disposition — working guidance

The following is conservative review guidance, not a frozen status vocabulary or acceptance rule:

| Observed condition | Required handling in this draft |
|---|---|
| Same proposed identity and same canonical content, with identity/content comparison rules not yet approved | Preserve both evidence occurrences and report a duplicate candidate; do not silently discard either occurrence. |
| Same proposed identity but differing content | Record an identity/content conflict; BLOCKED pending an independently reviewable explanation. Never overwrite or mint a second identity to evade the conflict. |
| Required identity/provenance field absent, malformed, or uninterpretable | Preserve the observed evidence and classify the record/run as BLOCKED or INCOMPLETE; do not fill by inference. |
| Event type or schema version not recognized by the verifier | Preserve and surface it as unsupported/unknown. Do not coerce, skip, or claim complete coverage for it; the declared run cannot PASS while in-scope evidence is unresolved. |
| A version is recognized but its compatibility or migration semantics are not explicitly supported | Treat as unsupported for that run; do not assume forward/backward compatibility. |
| A reset, epoch, or source namespace boundary is suspected but not evidenced | Keep the collision ambiguous/BLOCKED; do not infer a boundary from timing or arrival order. |

A later approved contract may define exact duplicate equivalence, retention, status labels, or compatibility behavior. Until then, this guidance favors preserving evidence and making uncertainty visible over deduplication, coercion, repair, or omission.

## 14. Open owner/review questions

1. What canonical field encoding applies to the working identity tuple, and are any event-family-specific fields needed?
2. Which source sequence/cursor namespaces and reset/epoch boundaries are authoritative, and how are absent-sequence collisions resolved?
3. Which source timestamp and clock-basis fields are mandatory, and which event families may use an alternative identity rule when source time is absent?
4. What provenance fields and lineage are mandatory for derived 15m/4H/daily contexts, including missing or partial constituents?
5. Which event families, including lifecycle/finalization events, are in the initial declared scope?
6. What independently preserved mechanism establishes trusted genesis and current head?
7. What is the accepted behavior for duplicate identity, conflicting content, unknown event types, and unsupported versions?
8. What independent evidence distinguishes ledger integrity from upstream source authenticity?

## 15. Explicit non-decisions

The identity tuple and source-time handling above are candidate guidance for review, not owner-approved decisions or a frozen schema/canonical encoding. D0 continues to list identity selection and canonicalization as unresolved; this draft does not close that question. This draft does not freeze a digest/canonicalization algorithm, enum, source-authenticity claim, reconciliation authority, report format, or acceptance suite. It does not authorize implementation or tests. B1–B7 remain OPEN, and `price-action-v1` remains untouched.

## 16. D0 traceability crosswalk — non-decision

This crosswalk records where the working D1 guidance relates to the D0 owner register. It does not resolve any dependency or change blocker status.

| D1 topic | D0 decision cluster / supplemental question | Boundary retained |
|---|---|---|
| Ledger-only source mode, identity, source time, transitions, and provenance | D1; source-transition and canonicalization questions | Historical-file/REST modes remain deferred; identity encoding and source authority remain open. |
| Trusted anchors, complete ancestry, and replay | D2 | Anchor mechanism and evidence sufficiency remain open; no automatic recovery. |
| Durability uncertainty and stable-read/target-change evidence | D3 and D5; inventory/race semantics | No commit inference from visible artifacts; snapshot and inventory proof remain open. |
| Capacity failures and incomplete runs | D4 | No measured limits, retention, rotation, or pruning authority is selected. |
| Scope, coverage, findings, and result interpretation | D6–D8 | Denominators, exclusions, status vocabulary, aggregation, and scoped-PASS semantics remain open. |
| Verifier/build/configuration binding and common-mode limitations | D1/D6/D9 supplemental questions | Binding fields and independence/oracle requirements are proposals, not an acceptance contract. |

If D0 is revised, this crosswalk and the relevant D1 wording should be reconciled before either is treated as a basis for implementation. B1–B7 remain OPEN.

## 17. D0 consistency correction — identity remains unresolved

The candidate tuple in section 5 is presented solely to make review concrete. It must not be read as an approved identity decision: D0 explicitly leaves the identity tuple and canonicalization contract open. No implementation or acceptance work should treat the candidate as normative until the owner decision and dependent B1/B6/B7 evidence are recorded.

## 18. Draft force and interpretation — clarification

Unless a statement explicitly identifies itself as carrying forward a recorded D0 owner policy, the prescriptive wording in this document (including “must,” “should,” “required,” and candidate BLOCKED/INCOMPLETE handling) is proposed review guidance only. It is not an approved verifier contract, status vocabulary, acceptance criterion, or implementation instruction. Where this draft appears more specific than D0, D0's unresolved owner questions and dependencies control; record a decision before treating the wording as normative. This clarification does not weaken or expand the recorded D0 policies and does not close B1–B7.

## 19. Report lifecycle is distinct from verification disposition — review dependency

The report-completion review identifies two separate questions that this ledger/source draft must not collapse:

- **Report lifecycle/completeness:** whether the complete report for the declared run was finalized and durably persisted.
- **Verification disposition:** what the examined evidence establishes for the declared scope under an approved policy.

A report can be complete while its verification disposition is FAIL or BLOCKED. Conversely, passing-looking check rows, a populated summary field, a valid serialization, file existence, or process exit do not by themselves establish that the report is complete or finalized. An interrupted or partial report must not be represented as a completed verification result.

This is a traceability clarification only. It selects no lifecycle labels, finalization protocol, atomicity/durability mechanism, mandatory inventory, status precedence, or schema. Those remain subject to the report-completion and aggregation reviews and owner resolution under B3/B5/B6/B7. This draft does not add a PASS rule or close any blocker.

## 20. Keep snapshot, non-mutation, and durability proof dimensions separate

The existing failure-classification review distinguishes three independent evidence dimensions that must not be collapsed:

- **Input snapshot:** whether the verifier established exactly which input set it examined and whether that view was complete and coherent.
- **Non-mutation:** whether the declared protected scope was demonstrably unchanged during the observation window, whether a change was observed with attribution unknown, whether verifier-caused mutation was established, or whether coverage was insufficient to prove non-mutation.
- **Transaction durability:** whether the committed generation is established, or whether commit/recovery state remains uncertain.

These dimensions can legitimately disagree. For example, a complete stable read view does not establish which generation durably committed; a changed before/after inventory does not by itself prove the verifier caused the change; and an incomplete inventory does not prove mutation occurred. A D1 ledger/source finding must therefore retain the relevant evidence and limitation without substituting one dimension's state for another.

This is a cross-document consistency reminder, not a selection of status labels, precedence, mandatory scope, attribution standard, or recovery policy. Exact classifications and aggregation remain open under B3/B5/B6/B7. No new acceptance rule or implementation authority is created.

## 21. Source resolution and derived-manifest lineage remain family-specific

The verifier inventory separates several distinct source-resolution obligations: generic source-reference resolution, minute-to-higher-timeframe manifest reconstruction, daily-context reconstruction, Phase 3 observation-minute resolution, signal/first-eligible/gap linkage, and the 13-bar context lineage. These are not interchangeable instances of one already-approved universal identity tuple.

Accordingly, D1's candidate identity discussion must not be used to assume that every event family or source mode has identical identity fields, resolver behavior, or proof requirements. The eventual contract must define the applicable projection and resolver for each admitted family/source mode, including exact source-row references and uniqueness/conflict outcomes. A digest or timestamp list alone must not be described as proof that every required constituent was uniquely resolved; derived observations require independently reviewable constituent lineage or another explicitly approved immutable evidence form.

The exact family/source-mode registry, constituent denominators, boundary rules, resolver versions, and treatment of unsupported or deferred source modes remain unresolved under B1/B6/B7. This clarification does not select historical-file or REST admission, freeze a tuple, or claim that any source resolver or manifest reconstruction has passed.

## 22. D0 register reconciliation hold — source-mode authority record conflict

A cross-register consistency check found conflicting D0 status statements that must be reconciled before this draft is used as an implementation basis:

- `2026-12-02_durable_observation_verifier_d0_owner_decision_register_v1.md` records under D1 that the owner decision was approved: initial verifier is ledger-only, with historical-file and REST modes deferred.
- `2026-12-02_durable_observation_unresolved_decision_by_decision_register_v1.md` states in its opening status that no owner decisions were selected and lists SA-01 source-mode authority as UNDECIDED.

The D1 draft's ledger-only initial scope is consistent with the first register, but the second register contradicts that recorded decision. This draft does not adjudicate which register is authoritative, silently overwrite either record, or expand the approved scope. The D0 owners/reviewers must reconcile the registers and record a traceable correction or explicit precedence decision. Until then, treat the ledger-only scope as a recorded D0 owner-register statement with a document-control inconsistency, not as an independently re-approved decision in D1. B1/B6 remain OPEN; identity, source binding, trust-anchor details, canonicalization and acceptance evidence remain unresolved.
