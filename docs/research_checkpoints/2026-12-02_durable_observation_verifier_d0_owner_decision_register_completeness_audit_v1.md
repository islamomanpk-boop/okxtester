# Durable observation verifier D0 owner decision register completeness audit v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only completeness audit  
Status: supplemental gaps identified; no policy selected

## 1. Scope and boundary

Audited the consolidated D0 owner decision register for decision questions and blocker links that are not explicit enough to be safely tracked. This is a documentation-only gap audit, not an approval or change to the register's underlying decisions.

No implementation, tests, fixtures, workflows, collector, VPS/runtime inspection or writes, paper observation, exchange activity, gate promotion, merge, or canonical project-control changes were performed or authorized. B1–B7 remain OPEN. Canonical `price-action-v1` remains untouched.

## 2. Supplemental questions to add or clarify

### G1 — Independent verifier trust boundary and common-mode risk
The register mentions independent verifier contract, trust and attestation, but should explicitly ask:
- Which verifier components, parsers, canonicalizers and source adapters are independent of the producer?
- What shared code/configuration creates common-mode failure risk, and what independent evidence is required?
- What does the verifier establish versus what remains an upstream source-authenticity claim?

**Links:** B6; B1 for source authenticity/identity; B7 for independent verification acceptance.

### G2 — Source transition and temporal provenance
D1 covers source modes and D3 covers durability, but the distinct times and transition boundary deserve explicit owner questions:
- Which timestamps represent source event time, receipt time, response/collection time, durable-store time and verification time?
- What rule prevents historical/backfilled data from being represented as live-observed data?
- How are source-mode transitions, gaps, overlaps and late arrivals represented without rewriting prior evidence?

**Links:** B1; B3 for durable-store time; B7 for transition/reconciliation tests.

### G3 — Producer lifecycle coverage and event-family completeness
The register asks about full replay scope but does not explicitly call out the producer/envelope event-type mismatch:
- Which lifecycle event types are in scope, including `candidate_cluster_finalized`?
- Must every produced event type have a validated envelope and replay/verification rule?
- How are unknown, future-version and unsupported event types represented?

**Links:** B1 for identity/event-family projections; B6 for verifier coverage; B7 for acceptance.

### G4 — Cross-context source constituent completeness
D2 names full-prefix reconstruction and Phase 3 pending state, but should explicitly preserve the open question:
- What source constituents must be retained to independently rebuild each 15m/4H/daily context and each asset/phase?
- How are aggregation boundaries, missing constituents and partial intervals represented?
- What proves a derived context is reproducible from the declared raw inputs?

**Links:** B1 for source projections; B2 for complete prefix/genesis; B6 for independent reconstruction; B7 for acceptance.

### G5 — Canonicalization and golden-vector authority
D1 mentions canonicalization contracts, but a separate question should prevent accidental normalization across existing distinct byte contracts:
- Which canonicalization contract applies to each artifact type?
- Which approved golden vectors establish byte-for-byte behavior and version changes?
- How are Unicode, ordering, numeric representation, omitted/null fields and schema upgrades handled?

**Links:** B1; B6; B7.

### G6 — Root inventory, symlink and race semantics
D5 includes inventory and symlinks, but should explicitly ask:
- What happens when inventory traversal encounters unreadable paths, symlink changes, mount changes or concurrent writers?
- Is a stable snapshot required, and what is the acceptable outcome if snapshot consistency cannot be established?
- Which metadata/content changes are in the protected non-mutation boundary?

**Links:** B5; B3; B6; B7.

### G7 — Acceptance evidence and unresolved test-suite contract
B7 is linked broadly, but its required evidence should be traceable:
- Which reconciliation conflicts, crash points, restart cases, races, short writes and capacity failures must be covered?
- What constitutes independent expected results/oracles, and how are test evidence artifacts bound to the reviewed code/configuration?
- Which gaps block acceptance versus remain explicitly out of scope?

**Links:** B7; B1–B5 according to the covered failure domain; B6 for verifier/reporting.

### G8 — Artifact/version binding and report reproducibility
D9 mentions versions/provenance but should explicitly ask:
- Which exact code revision, configuration, input snapshot/root inventory, policy version and verifier build are bound to a report?
- Can a report be reproduced and independently checked from retained evidence?
- How are version mismatch or unavailable referenced artifacts reported?

**Links:** B6; B1 for digest domains; B4 for retention/capacity; B7.

## 3. Register maintenance note

These are supplemental traceability questions, not evidence that the register is invalid or that any blocker has changed. If incorporated, preserve the original nine clusters and add the questions under their existing owners rather than creating competing status vocabularies. Keep B1–B7 OPEN until their separate acceptance criteria are explicitly satisfied.

## 4. Disposition

D0 completeness audit only. No source mode, policy, scope, enum, precedence, schema or acceptance rule selected. No tests/workflows/runtime run. Canonical `price-action-v1` remains untouched.
