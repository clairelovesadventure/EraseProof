# EraseProof” Project Specification

Version: 1.0
Status: SESSION 01 and SESSION 02 confirmed; SESSION 03 Research & Innovation open; detailed implementation choices remain provisional
Updated: 2026-11-29

## 1. Project identity
- Name: EraseProof (working title)
- Funding application: Prototype Fund, Innovation track
- Funding focus: Data Security; reusable Software Infrastructure approach
- Direct users: developers of small open-source applications
- Indirect beneficiaries: privacy-sensitive end users
- Reference scenario: open-source community management platform (demo only, not the product)

## 2. Confirmed SESSION 01 decisions
- Core problem: data that was deleted may become accessible again after restoration of an older backup (data resurrection).
- Initial scope: encrypted user data and associated encryption keys.
- Later extension: ordinary/unencrypted data; **not part of initial MVP security guarantees**.
- Core capabilities: automated security testing and Restore Guard for controlled recovery workflows.
- Deliverable: reusable open-source developer toolkit, not a bespoke community platform.

## 3. Example scenario
Alice and Bob have separately encrypted private data in a community platform. An old backup contains both encrypted records and recoverable key material. Alice requests deletion; the active system revokes her key. A subsequent restore of the old backup may restore Alice's key and make her data readable again. EraseProof tests for this regression and guards the restore process, while preserving Bob's access.

## 4. Architecture” core direction and decision 01 confirmed; implementation details proposed
Application/demo -> adapters -> Deletion Safety Model -> [Security Testing, Restore Guard] -> data store/backup/key store.

### Confirmed core innovation direction (2026-11-29)
Deletion Safety Model is the shared semantic core driving both Security Testing and Restore Guard. Testing must be usable independently of the guard, including against developer-owned deletion/recovery implementations. The guard retains the confirmed dual mechanism: controlled decryption denial and restored-key cleanup. Innovation is a hypothesis, not a verified novelty claim.
Independent Deletion Ledger records revocation events outside the application backup rollback boundary. Evidence Generator produces scoped, machine-readable test reports.

Proposed components:
1. Key Manager: per-user data encryption keys; use vetted cryptographic library, no custom crypto.
2. Deletion Ledger: append-only revocation records, independent of application restores.
3. Security Testing: create -> backup -> revoke -> restore -> test that deleted user's data is inaccessible and unaffected users' data remains accessible.
4. Restore Guard: restore into quarantine, consult independently trusted latest revocations, reconcile restored keys, validate, then publish; fail closed if validation fails.
5. Evidence Generator: report test setup, checks, outcomes and limitations.

### SESSION 02” Decision 01 (confirmed)
- Restore Guard combines controlled decryption denial and cleanup of revoked keys in quarantined restored storage.
- Consult independently trusted current revocation state before decrypting or publishing restored storage; fail closed on unavailable or unverifiable state.
- Cleanup is logical removal, not proof of physical erasure; historical backups and bypass paths remain outside the guarantee.
- MVP assumes quiescent recovery; concurrent revocation and decryption require synchronization in later implementations.
- Revocation Registry is the operational view of the Deletion Ledger, not a separate required database.

### Confirmed staged model development (2026-11-29)
- Application-stage prototype: fixed shared safety rules and deterministic test sequences; validate baseline failure and guarded recovery using independent expected state.
- Funding period: research and implement a stateful deletion model, generated operation sequences and fault injection; evaluate Hypothesis as a candidate, not a confirmed dependency.
- Preserve independent testing of third-party recovery implementations and shared policy semantics with Restore Guard.
- Exact rule definitions, test coverage and detailed implementation remain pending; no claim of completed tests or formal proof.

### Confirmed Deletion Ledger architecture (2026-11-29)
- Option D: independent SQLite ledger for the application-stage prototype, a standardized replaceable storage interface, and subsequent security enhancements during funding.
- Application snapshot and restore operations must exclude the ledger. Local prototype assumes the current ledger is trusted and not rolled back; separate files alone do not establish freshness.
- Funding-period work will evaluate alternative trusted storage backends and necessary integrity/freshness and anti-rollback mechanisms. No specific remote service or cryptographic checkpoint mechanism is committed yet.
- Ledger is supporting infrastructure, not the primary innovation. Missing or unverifiable current revocation state blocks controlled decryption and recovery activation.
- Proposed interface (pending detailed approval): record_revocation(key_id), read_trusted_state(); immutable key generation identifiers and durable revocation acknowledgement. Do not store raw keys or personal profile data in the ledger.

### Confirmed backup and recovery mechanism (2026-11-29)
- Option D: staged B â†’ C; SQLite Backup API, quarantined recovery and validation before activation for the application-stage prototype; research concurrent safety, failure recovery and standardized interfaces during funding.
- Use SQLite online backup API to create consistent app-only snapshots; include synthetic ciphertext and recoverable demo keys, exclude ledger and trusted state.
- Restore into a separate staging database with no external access; consult current trusted ledger, deny revoked keys, remove revoked key material logically, and evaluate shared safety properties against snapshot inventory and actual probes.
- Activate only after checks pass, using a controlled application switch while writes and readers are stopped; keep current service blocked if its safety cannot be established. On failure discard or quarantine staging, never publish it.
- MVP assumes quiescent single-process operation and independently trusted ledger. Later evaluate interrupted recovery, concurrent revocations, repeated restores and crash-safe activation. No production-grade atomicity or offline backup erasure claim.

### Confirmed Application Adapter architecture (2026-11-29)
- Option B confirmed: Testing Adapter is the base interface; Guard Adapter is an optional extension. SQLite Reference Adapter first; validate cross-application reuse during funding. Exact method signatures and second integration target remain proposed.
- Separate a minimal testing interface (create_subject, erase, snapshot, restore_isolated, probe_access) from optional guard capabilities (snapshot_inventory, enforce_revocations, remove_revoked_keys, inspect_keys, activate, discard). Use explicit staging handles and immutable subject/key generation IDs.
- Testing must exercise developer-owned recovery logic independently of EraseProof Guard, in disposable isolated environments. Expected deletion state is maintained by the test oracle, not inferred from adapter observations.
- Probes distinguish ACCESSIBLE, DENIED and ERROR; verify expected retained content, not merely successful calls. Missing capabilities or ambiguous observations must not be reported as a pass. Runtime activation requires trusted ledger state and successful reconciliation and validation.
- Staged route: one SQLite reference adapter first; during funding validate portability with at least one independent application/backend adapter and document capability contracts. No universal automatic integration claim.

### Confirmed Security Testing and Evidence (2026-11-29)
- Option C confirmed: seven deterministic scenarios, independent Test Oracle and JSON Evidence for the application-stage prototype; research stateful testing, generated sequences, fault injection, counterexample shrinking and CI/CD integration during funding. Exact implementation and dependency choices remain pending.
- Independent test oracle tracks acknowledged deletion and snapshot inventory/content expectations; never derive expected deletion state from restored application or adapter observations. Use disposable synthetic environments only.
- Confirmed seven scenario categories: unguarded resurrection baseline (expected violation), guarded restore, repeated restore, unavailable ledger, erroneous retained-key cleanup, developer-owned recovery without Guard, unexpected probe error. Distinguish expected detected violations from test-runner failures.
- Outcomes: PASS, FAIL, BLOCKED, INCONCLUSIVE/ERROR, with separate expected-vs-observed test assertion; a blocked unsafe recovery may satisfy the fail-closed test but is not a successful recovery.
- Evidence JSON: schema version, run/scenario ID, adapter and policy versions, operation trace, expected and observed results, property IDs, decision, failure reasons, scope and trust assumptions; later record seed and minimized trace. No raw keys, plaintext or personal identifiers. Reports are scoped observations, not signed proof, certification or GDPR compliance.
- Funding-period evaluation: compare detection of deliberately seeded recovery faults with fixed tests, measure reproducibility and adapter reuse; exact metrics and targets pending. Hypothesis remains a candidate dependency.

### Proposed minimal implementation” pending detailed approval
- Model: track acknowledged deletion of immutable subject/key generations independently of restored application state. Test oracle tracks expected state separately from the system under test; runtime guard uses trusted current ledger state, not the test oracle.
- Shared properties: P1 revoked generations must not be accessible; P2 retained generations present in the selected snapshot must remain accessible under normal recovery; P3 unknown/untrusted deletion state blocks activation; P4 repeated recovery must not undo revocation.
- Adapter: create_subject, erase, snapshot, restore_isolated, probe_access; guard-specific reconciliation, key inspection and activation hooks. Access results distinguish ACCESSIBLE, DENIED and ERROR; arbitrary errors are not evidence of deletion.
- Minimal test runner: deterministic sequences with real AES-GCM and SQLite; compare independent expected state against actual access results. Confirmed later research: stateful testing, generated sequences and fault injection; Hypothesis is a candidate.
- Guard: stage snapshot, read trusted current revocations, reconcile keys, evaluate shared policy using runtime observations, activate only on success. MVP assumes quiescent operation and a trusted ledger outside the restore boundary; does not detect arbitrary ledger rollback without an independent freshness anchor.
- Evidence: scenario, expected and observed outcomes, policy identifiers, failure reasons and scope; no raw secrets.
- Proposed files: model.py, adapter.py, testing.py, restore_guard.py, ledger.py, demo_app.py, tests/test_recovery.py.

## 5. Confirmed core stack and delivery scope
Python, cryptography (AES-256-GCM), SQLite, pytest, JSON and CLI; Web Dashboard and independent API service included in the product scope (B + C). Exact web framework and deployment design remain proposed. Demo data only. SQLite ledger is suitable for local proof-of-concept, not by itself a production-grade anti-rollback guarantee.

## 6. Security boundaries and non-claims
- Cryptographic erasure works only if no usable key copies or plaintext copies remain accessible.
- Ledger and trusted checkpoints must survive independently of application backup rollback; a hash chain alone cannot prove freshness.
- Restore Guard must run before restored data or keys become available to users; bypassing the guard is outside MVP guarantees.
- MVP does not prove complete deletion across arbitrary backups, logs, caches, plaintext exports, or hostile administrators.
- A test report demonstrates only checks within the stated test environment and threat model; it is not proof of universal erasure or GDPR compliance.
- Recovery must handle race conditions with new deletion events before publishing; initially restrict to a controlled, quiescent demo.

## 7. MVP acceptance criteria” proposed
- Show a failing baseline: without guard, old backup restores Alice's access.
- Show passing guard: with guard, Alice remains inaccessible after restore.
- Bob remains decryptable in both scenarios.
- If ledger unavailable or integrity/freshness cannot be established, publication is blocked.
- Generate JSON evidence with explicit scope and limitations.
- Test an unguarded or developer-owned restore independently of EraseProof Guard.
- Repeat restoration of the same snapshot; revocation remains effective.
- Distinguish unexpected access errors from expected revocation denial.

## 8. Remaining implementation questions after SESSION 02
- Confirmed demo snapshots contain ciphertext and recoverable synthetic key material; production representation remains open.
- Confirmed: independent SQLite ledger outside application snapshots for MVP.
- Confirmed: layered Application Adapter; detailed signatures remain open. Final delivery scope B + C confirmed. Production ledger freshness and anti-rollback mechanisms remain open.
- Which adapter boundary and public CLI/API will be supported first?
- How to define and validate the latest revocation checkpoint at publish time?

### Confirmed encryption and key management decision (2026-11-29)
- Option D, confirmed: per-user-generation random AES-256-GCM data keys using Python cryptography; unique nonce per encryption under a key; immutable key IDs; authenticated record context.
- Synthetic local demo deliberately snapshots ciphertext and recoverable demo keys to reproduce resurrection; raw demo keys are not a production storage recommendation.
- Funding period: evaluate adapters to existing key management systems and wrapped-key storage; avoid building a general-purpose KMS. Verify whether each supported backup architecture actually permits key resurrection.
- Revocation must be durably recorded before deletion is acknowledged; controlled access denies revoked keys even if cleanup fails. No guarantee against offline access to historical raw keys.

## 9. Team workflow
This file is the shared source of truth across Research & Innovation, Prototype Development, Funding Application, and Roadmap & Budget. Update confirmed decisions here; mark proposals and unresolved questions explicitly. No GitHub repository has been modified automatically.

## 10. Decision log
- SESSION 01: target users, reference community platform and encrypted-first scope confirmed.
- SESSION 02 decision 01: dual decryption denial and restored-key cleanup confirmed.
- SESSION 02 strategic decision: option C, shared Deletion Safety Model driving Security Testing and Restore Guard, confirmed.
- SESSION 02 model development decision: option C, fixed rules and deterministic tests first, then stateful model, generated sequences and fault injection during funding, confirmed.
- SESSION 02 ledger decision: option D, independent SQLite + standardized interface + subsequent security enhancements; ledger is not the primary innovation, confirmed.
- SESSION 02 encryption decision: option D, AES-256-GCM + independent local per-user-generation keys + standardized interface + later Envelope Encryption and KMS integration, confirmed.
- SESSION 02 backup/recovery decision: option D, staged isolated SQLite recovery with validation before activation, followed by research into concurrency, failure recovery and standardized interfaces, confirmed.
- SESSION 02 adapter decision: option B, layered Testing/Guard adapters, SQLite reference first and cross-application reuse validation during funding, confirmed.
- SESSION 02 testing/evidence decision: option C, seven deterministic tests, independent oracle and JSON evidence first; stateful generation, fault injection, shrinking and CI/CD during funding, confirmed.
- SESSION 02 final decision: B + C, Developer Toolkit + Web Dashboard + Independent API Service, confirmed. SESSION 02 closed.

## 11. Final stack and MVP scope” confirmed direction; implementation proposals
- Python 3.12+, standard-library sqlite3, pathlib, json, argparse and typing.Protocol; cryptography for AES-256-GCM; pytest for deterministic tests. Pin tested dependency versions. Hypothesis remains a funding-period candidate. The local demo remains runnable without a web UI, Docker, external service or KMS; dashboard and API are confirmed product scope, with staging proposed below.
- One SQLite reference adapter with synthetic data, independent ledger, shared P1â€“P4 policy, independent oracle, quarantined restore and explicit activation gate. Seven confirmed test categories and scoped JSON reports.
- Separate security-property verdict (PASS/FAIL/INCONCLUSIVE), activation decision (ALLOW/BLOCK/NOT_APPLICABLE), and test assertion outcome; expected baseline vulnerability is a successful detection test, not a secure recovery.
- Proposed CLI: python -m eraseproof demo --output evidence.json; pytest -q. Demo runs in disposable isolated storage.
- Funding-period target: stateful testing, fault injection, minimized replayable counterexamples, CI integration, at least one independent adapter and evaluation against seeded faults; research ledger freshness, concurrent recovery and existing KMS integration without promising universal production support.
- Application-stage prototype is an internal goal, not a claim of completed work or a mandatory submission requirement. Prioritize a minimal runnable vertical slice and application text if time is short.

## 12. Confirmed B + C delivery architecture (2026-11-29)
- User explicitly confirmed Developer Toolkit + Web Dashboard + Independent API Service. All prior security decisions remain in force.
- Proposed implementation: one Python core shared by CLI and API; dashboard consumes the API. FastAPI and lightweight server-rendered HTML/JS are candidates, not approved dependencies. Avoid separate implementations of safety rules.
- Proposed staging: application-stage local CLI and seven deterministic tests first; optional thin dashboard/API demo if time permits. Funding-period MVP includes independently deployable API and dashboard for initiating isolated test runs, viewing evidence and replaying failures. Exact milestones remain open.
- API service does not imply a public hosted SaaS or unrestricted remote production access. Proposed initial deployment is local/private, with synthetic disposable test environments; remote deployment requires authentication, authorization, job isolation, resource limits and secret-safe reports. No arbitrary commands, paths or production credentials accepted from untrusted clients. Guard activation must remain controlled by the trusted application integration, not a generic dashboard button.
- Research priority remains shared deletion safety semantics, generated tests and recovery enforcement; UI/API are adoption surfaces, not independent novelty claims.

## 13. SESSION 03 Research & Innovation (open)
- Research questions: documented real-world need; comparable open-source tools and research; differentiation and reuse opportunities; experimentally testable benefit over deterministic tests.
- Novelty hypothesis: a reusable deletion-specific state model with independent oracle, generated recovery/failure sequences and shared runtime recovery constraints. Neither individual components nor their combination are yet verified as novel.
- Proposed evaluation: compare fixed and generated tests against the same seeded faults and execution budget; measure detection, reproducibility, minimized traces and portability across adapters. Record negative results and limitations.
- No prevalence estimate or claim that open-source applications are disproportionately affected without evidence. Research findings and citations to be added after verification.

### 13.1 Research & Innovation Positioning (confirmed 2026-11-29)

**Project:** EraseProof — Verifiable Deletion Safety Across Backup and Restore

**Core problem:** Data resurrection after backup restoration.

**Research objective:** Develop reusable mechanisms to protect and independently verify deletion safety across the backup and restore lifecycle.

**Confirmed strategic positioning (C+):** A unified research objective with two complementary core capabilities, driven by a shared Deletion Safety Model.

**Core contributions:**

- **Deletion Safety Model:** Shared security semantics defining deletion safety properties for both runtime protection and independent testing.
- **Restore Guard:** Prevent revoked user data from becoming accessible through supported recovery and controlled access paths.
- **Security Testing Framework:** Independently verify deletion safety through lifecycle testing, with stateful testing, generated operation sequences and fault injection planned for the funding period.
- **Evidence Model:** Produce scoped, machine-readable and reproducible evidence of observed security properties.

**Funding track:** Innovation

**Primary funding priority:** Data Security

**Implementation approach:** Reusable open-source software infrastructure.

**Target users:** Developers of small open-source applications.

**Indirect beneficiaries:** Privacy-sensitive end users.

**Innovation status:** Research hypothesis pending validation through comparative analysis of existing open-source solutions and academic research.

**Security boundary:** EraseProof does not claim to prove the irreversible destruction of every data copy or guarantee GDPR compliance. All security claims remain subject to the defined threat model, trusted state assumptions and supported application interfaces.

This positioning does not supersede the technical decisions confirmed in SESSION 01 and SESSION 02.
