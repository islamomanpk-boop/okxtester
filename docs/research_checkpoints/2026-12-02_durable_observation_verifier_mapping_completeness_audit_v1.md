# Durable observation verifier mapping completeness audit v1

Date: 2026-12-02  
Branch: `detector-warmstart-v1`  
Stage: D0 — documentation-only audit  
Status: mapping audit complete; corrections identified; no schema freeze or acceptance

## 1. Scope

Compared the stable independent-verifier check inventory, the check-to-report field mapping, and the blocker resolution register. The purpose was to verify identifier coverage, blocker traceability and whether mapped fields falsely imply unresolved policies have been settled.

Sources:
- Check inventory blob: `89cd72cc0819954e46e90e268482bbe34a693b4c`
- Check-to-report mapping blob: `304f6487002b12e58845199b64384c069d72f7d1`
- Blocker resolution register blob: `08214cf89a0e496915e9b2309db55d37feef9b97`

No source code was changed or executed. No tests, workflows, fixtures, collector, VPS, runtime, paper observation, exchange or trading activity occurred.

## 2. Check-ID completeness

The inventory contains 30 stable check IDs:

- IV-LED-001 through IV-LED-007: 7
- IV-SRC-001 through IV-SRC-006: 6
- IV-ENV-001 through IV-ENV-003: 3
- IV-CKP-001 through IV-CKP-006: 6
- IV-JRN-001 through IV-JRN-003: 3
- IV-DUR-001 through IV-DUR-003: 3
- IV-NON-001: 1
- IV-RPT-001: 1

The mapping contains a dedicated row for each of these 30 IDs. No missing or extra check ID was identified in the field-mapping tables.

**Result: DOCUMENTARY COVERAGE COMPLETE (30/30).** This means only that each inventory identifier has a mapping row. It does not mean the proof exists, the fields are final, or any check has passed.

## 3. Blocker traceability

| Blocker | Required proof domain | Mapped check IDs | Audit result |
|---|---|---|---|
| B1 | Identity, strict parsing, source binding, canonicalization and journal projection | IV-LED-002/003/005; IV-SRC-001–006; IV-ENV-001/002; IV-JRN-001; IV-CKP-006 | COVERED; empirical golden vectors and independent reproduction still absent |
| B2 | Trusted genesis and complete ancestry | IV-LED-007; IV-CKP-001/002/003/005 | COVERED; genesis artifacts, trusted anchor and crash evidence absent |
| B3 | Commit-manifest linkage and durability-unknown recovery | IV-JRN-003; IV-DUR-001 | COVERED; approved recovery policy and fault/restart evidence absent |
| B4 | Bounded records, measured workload and safe exhaustion | IV-LED-004; IV-DUR-003 | COVERED; measured growth, approved bounds and ENOSPC/short-write evidence absent |
| B5 | Target filesystem, atomicity and writer lock | IV-DUR-002; IV-DUR-001 as related recovery dependency | COVERED; target VPS and reboot/lock evidence absent |
| B6 | Independent verifier and report contract | All check IDs; especially IV-RPT-001 | COVERED at field-map level; verifier independence, frozen schema, trusted authority and reproduction absent |
| B7 | Full reconciliation, non-mutation and crash acceptance | IV-ENV-003; IV-CKP-003/005/006; IV-JRN-002/003; IV-DUR-001/002/003; IV-NON-001 | COVERED at report-field level; end-to-end fixtures and exact-commit CI absent |

The mapping covers all seven blockers, but several closure requirements are cross-cutting and cannot be reduced to one check. In particular, B7 requires the integrated crash/reconciliation suite across upstream contracts, not merely the listed report rows.

## 4. Findings requiring correction or clarification

### F-01 — Untraceable reference in IV-LED-001

The field-mapping row for IV-LED-001 refers to `FS/IV-02 decisions`, but that identifier is not defined in the compared check inventory or blocker register. It is therefore not traceable from the reviewed documents.

Required correction: replace this shorthand with explicit unresolved concepts—approved store-root inventory boundary, snapshot consistency method, and input capture policy—or define the exact decision ID in the decision register before using it. No decision is selected here.

### F-02 — Check-ID references used as if they were scope decisions

The IV-LED-001 mapping refers to `IV-ENV/IV-NON scope`. IV-ENV and IV-NON are proof-check namespaces, not policy decisions defining the inventory root or snapshot boundary. The report should distinguish:
- check dependencies;
- owner decision IDs;
- evidence artifacts;
- blocker IDs.

Required correction: describe these as related verifier checks, not as the governing scope decision.

### F-03 — Blocker closure evidence is broader than report fields

The mapping provides report fields for all blockers, but the blocker register also requires empirical evidence: golden vectors, genesis crash fixtures, fault injection/restart, capacity measurements, target filesystem/lock/reboot tests, independent reproduction and exact-commit CI.

Required clarification: each check row should retain separate documentary-field coverage and empirical-acceptance status. A populated report field is not proof that the underlying test ran or passed.

### F-04 — B6 “all reportable checks” needs a frozen mandatory-scope list

B6 cannot be considered fully covered by a generic “all check IDs” statement until the contract defines mandatory, optional and policy-inapplicable checks. Missing scope must not disappear from the denominator.

Required clarification: future schema must report requested scope, mandatory scope, excluded scope and the decision reference authorizing each exclusion. No optionality decision is made here.

### F-05 — B7 integration dependencies need explicit aggregate result

The individual mappings cover B7-related checks, but a future report must also show whether the complete end-to-end reconciliation/crash suite ran against one frozen set of upstream contracts and exact source commit.

Required clarification: add a suite-level result that references all required check IDs, fixtures, fault boundaries, input snapshot and exact-commit CI evidence. It must not replace individual check results.

### F-06 — Status vocabulary is not yet normalized

The check inventory uses `POLICY_BLOCKED`; the mapping's common result envelope lists both `BLOCKED` and `POLICY_BLOCKED`, while the report outline's aggregation rules have not been frozen.

Required clarification: define status meanings and aggregation only after owner decisions. For now, keep both labels as proposed vocabulary and do not interpret them as accepted schema values.

## 5. Completeness result

| Audit dimension | Result |
|---|---|
| Inventory IDs mapped | 30/30 |
| Extra mapping IDs | 0 |
| Blockers represented | 7/7 |
| Untraceable shorthand | 1 identified (`FS/IV-02`) |
| Scope-vs-check namespace ambiguity | 1 identified |
| Empirical closure evidence present | No; not assessed/run |
| Report schema frozen | No |
| Any check passed | No acceptance checks run |

The mapping is complete as a first-pass documentary index, but it is **not yet clean enough to freeze**. F-01 and F-02 should be corrected in a small documentation revision. F-03 through F-06 should remain explicit schema/acceptance requirements for later decision stages.

## 6. Dependency and guardrail confirmation

The dependency order remains:
1. Source authority and event scope.
2. Identity, canonical bytes and source projections.
3. Genesis and trusted ancestry.
4. Transaction and durability-unknown recovery.
5. Target filesystem and locking.
6. Measured capacity and retention.
7. Independent verifier/report contract.
8. Reconciliation and crash acceptance.
9. Independent final review.

This audit does not advance the work beyond D0. It does not select policy, freeze a schema, authorize implementation, or close any blocker.

## 7. Current disposition

- B1–B7: OPEN.
- Check-ID documentary mapping: 30/30.
- Blocker documentary traceability: 7/7.
- Mapping correction required before schema-freeze consideration: YES.
- Verifier implementation/tests/fixtures/workflows: NOT RUN.
- Collector/VPS/runtime/paper observation: NOT RUN.
- Exchange/orders/fills/PnL: NOT RUN.
- Canonical `price-action-v1`: untouched.
