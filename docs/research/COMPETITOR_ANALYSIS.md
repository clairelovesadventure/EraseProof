# EraseProof — Competitor Analysis and Related Work

**Version:** 1.0  
**Last reviewed:** 2026-11-29  
**Status:** Initial research baseline  
**Reference:** PROJECT_SPEC.md v1.0

## 1. Purpose

This document examines existing open-source software and research relevant to EraseProof, identifies overlapping capabilities, and establishes the rationale for its proposed development.

EraseProof investigates how deletion decisions can remain effective across application backup and recovery operations, combining runtime recovery protection with independent security testing.

The project targets developers of small open-source applications and aims to provide reusable security infrastructure rather than a complete privacy compliance platform.

## 2. Problem Context

Application backups may contain data and cryptographic keys that are no longer available in the current application state. Restoring an earlier snapshot can therefore reintroduce previously deleted information or revoked access capabilities.

The European Data Protection Board's 2026 report on the coordinated enforcement action concerning the right to erasure identifies inconsistent practices and practical difficulties in handling personal data deletion in backup environments [1].

This establishes a documented societal and technical motivation for investigating deletion safety across recovery operations.

It does not establish a specific prevalence of data resurrection among open-source applications.

## 3. Existing Open-Source Solutions

### 3.1 Django GDPR Assist

- Repository: https://github.com/wildfish/django-gdpr-assist
- Licence: BSD, according to PyPI metadata
- Latest published version: 1.4.2
- Release date: 2022-04-28
- Repository status: Archived on 2025-05-21
- Relationship: Directly related recovery mechanism

Django GDPR Assist provides model-level privacy management, anonymisation, deletion-event logging and replay of previous deletion decisions following restoration.

Its documented configuration includes a dedicated logging database and a management command for replaying recorded events.

This establishes that deletion-event replay after backup restoration is an existing technique.

**Relevance to EraseProof**

EraseProof should study this implementation rather than claim that deletion-event replay is novel.

Its proposed additional focus is controlled cryptographic access, recovery isolation, activation checks and independent lifecycle testing through reusable application interfaces.

The reviewed documentation does not establish whether Django GDPR Assist offers equivalent security properties.

**Reuse decision**

Use as an architectural reference and potential integration research candidate. Avoid making an archived, Django-specific package a mandatory core dependency.

### 3.2 Fides

- Repository: https://github.com/ethyca/fides
- Licence: Apache-2.0, according to the repository README
- Observed release: v2.86.2
- Repository status: Archived on 2026-08-28
- Relationship: Adjacent privacy engineering platform

Fides addresses privacy request fulfilment, privacy policies and integration with application data infrastructure.

Its public repository demonstrates approaches to managing privacy-related operations across connected systems.

**Relevance to EraseProof**

Fides provides useful reference material for privacy request execution and application integration.

EraseProof instead focuses on independently evaluating whether deletion decisions remain effective throughout application recovery operations.

Equivalent recovery-specific security testing was not established in the reviewed materials.

**Reuse decision**

Consider interoperability and relevant integration patterns. Do not adopt the entire privacy management platform as a mandatory dependency.

The archived repository status does not establish whether other Fides products or repositories remain maintained.

### 3.3 Hypothesis

- Repository: https://github.com/HypothesisWorks/hypothesis
- Licence: MPL-2.0
- Observed version: 6.170.24
- Release date: 2026-11-29
- Maintenance status: Active release activity observed
- Relationship: Candidate testing dependency

Hypothesis provides property-based testing, generated action sequences, rule-based state machines and failure reduction.

Its documentation demonstrates comparisons between application behaviour and independent reference models.

**Relevance to EraseProof**

Hypothesis provides important foundations for automated lifecycle exploration.

It can support the generation of deletion, backup, recovery and access operations, but the application-specific semantics and expected security properties must be supplied by the developer.

EraseProof should therefore not recreate generic property-based testing machinery.

**Reuse decision**

Evaluate Hypothesis for stateful test generation and counterexample shrinking during funded development.

Retain EraseProof-specific safety properties, application interfaces and independent observation logic.

### 3.4 Jepsen

- Repository: https://github.com/jepsen-io/jepsen
- Licence: Eclipse Public License, according to published API documentation; exact terms of selected components require confirmation
- Observed release: v0.3.14
- Maintenance status: Recent release activity observed
- Relationship: Verification methodology reference

Jepsen provides distributed-system testing through operation generation, fault injection, recorded execution histories and correctness checking.

**Relevance to EraseProof**

Its separation of workload generation, system interaction, fault injection and checking provides a relevant architectural reference.

EraseProof targets application deletion and recovery semantics, initially within a lightweight Python-based environment rather than a distributed-system test cluster.

**Reuse decision**

Study its testing methodology and evaluate relevant techniques for future fault-injection research.

Direct integration is not currently required.

## 4. Complementary Infrastructure

The following technologies are additional candidates for technical reuse and integration research.

| Technology | Relevant capability | Proposed relationship |
|---|---|---|
| OpenBao | Cryptographic key management | Evaluate key management integration |
| restic | Backup and snapshot management | Study external backup workflows |
| SQLite | Embedded database and backup mechanisms | Reference application infrastructure |
| Established cryptographic libraries | Authenticated encryption | Reuse existing cryptographic primitives |

These technologies are not treated as direct competitors.

Version-specific functionality, licence compatibility and integration feasibility should be evaluated before adoption.

## 5. Comparative Overview

| Project | Primary focus | Established contribution | Relationship |
|---|---|---|---|
| Django GDPR Assist | Application privacy management | Deletion-event replay after restoration | Direct prior art |
| Fides | Privacy engineering | Privacy request execution and management | Adjacent solution |
| Hypothesis | Property-based testing | Generated tests and failure reduction | Reuse candidate |
| Jepsen | Distributed-system verification | Fault injection and history checking | Methodological reference |
| EraseProof | Application deletion safety | Proposed shared safety semantics for recovery protection and independent testing | Research and development |

The comparison describes documented capabilities and proposed contributions. It is not an exhaustive feature audit.

## 6. Related Academic Research

The following research provides additional context for EraseProof's design.

- **Lethe: Secure Deletion by Addition (2023):** A reference for fine-grained cryptographic deletion [8].
- **Enabling Timely and Persistent Deletion in LSM-Engines (2023):** Relevant to persistent deletion at the storage-engine level [9].
- **Policy-based Secure Deletion (2013):** A reference for formalising cryptographic deletion policies [10].
- **Deleting Secret Data with Public Verifiability:** Relevant to distinguishing cryptographic deletion proofs from behavioural test evidence [11].
- **ROTE (2017) and Nimble (2023):** References for investigating trusted state and rollback resistance [12, 13].

These works demonstrate that cryptographic deletion, formal deletion policies, verification and rollback protection are established research areas.

They should inform the design rather than be presented as mechanisms invented by EraseProof.

The academic references are an initial reading list, not a completed systematic literature review.

## 7. Proposed Research Gap

The reviewed solutions establish foundations for deletion replay, privacy request management, cryptographic deletion and automated system verification.

The remaining research question is whether application developers can benefit from a reusable deletion safety model that supports both recovery-time enforcement and independent lifecycle testing.

EraseProof proposes four complementary contributions:

### 7.1 Shared Deletion Safety Model

Define application-level safety properties covering:

- Continued denial of controlled access to revoked data.
- Preservation of access to retained data represented in a valid snapshot.
- Prevention of recovery activation when required deletion state cannot be established.
- Preservation of revocation decisions across repeated recovery operations.

### 7.2 Restore Guard

Investigate recovery protection mechanisms that consult deletion state outside the application rollback boundary.

The proposed approach combines controlled access restrictions, cleanup of revoked key material in isolated restored storage and checks before activation.

### 7.3 Independent Security Testing

Develop reusable interfaces for testing application deletion and recovery behaviour independently of the Restore Guard implementation.

Future development will investigate generated operation sequences, stateful testing, fault injection and counterexample reduction.

An independent test oracle should derive expected outcomes from the test model rather than from the system being evaluated.

### 7.4 Scoped Evidence

Produce machine-readable test results describing the evaluated operations, expected behaviour, observations and detected violations.

Evidence must distinguish an observed access denial from an observation error.

It must not be presented as universal proof of erasure or regulatory compliance.

## 8. Proposed Evaluation Strategy

The research should evaluate:

1. Detection of deletion safety violations in a controlled SQLite reference application.
2. Behaviour under guarded and application-owned recovery workflows.
3. Detection of deliberately introduced implementation faults.
4. Comparison of fixed scenarios and generated operation sequences under comparable execution budgets.
5. Reproducibility of failures and usefulness of reduced counterexamples.
6. Portability of the safety model and testing interfaces to a second independent application.

Evaluation should determine whether the proposed abstraction is practically useful beyond the reference implementation.

## 9. Reuse Strategy

EraseProof will prioritise reuse over unnecessary reimplementation.

- Use established cryptographic libraries and database facilities.
- Evaluate Hypothesis for generic test generation and reduction.
- Study existing deletion replay implementations.
- Learn from Jepsen's separation of testing responsibilities.
- Investigate existing key management and trusted-state mechanisms.
- Keep application-specific recovery protection separate from reusable testing semantics.

Final dependency decisions require technical and licence compatibility checks.

## 10. Security Boundaries

The initial reference application assumes a trusted, current deletion ledger that is not rolled back together with application data.

Storing the ledger separately does not itself establish freshness or rollback resistance.

EraseProof does not currently claim protection against arbitrary ledger rollback, uncontrolled offline copies of historical keys, compromised execution environments or recovery paths that bypass its controls.

Its proposed evidence describes behaviour under documented test conditions.

It is not a cryptographic proof of universal erasure, a guarantee of physical data destruction or certification of GDPR compliance.

## 11. Conclusion

Existing projects address important parts of the deletion and recovery problem.

EraseProof does not claim novelty in encryption, key destruction, deletion-event replay or general-purpose automated testing.

Its proposed contribution is a specialised application-level safety abstraction connecting recovery protection with independent lifecycle verification through reusable interfaces.

Whether this combination provides meaningful additional value and generalises across applications remains a research question to be evaluated through implementation and controlled experiments.

## 12. References

1. European Data Protection Board (2026). Coordinated Enforcement Action: Implementation of the Right to Erasure by Controllers. Section 4.2.6.  
   https://www.edpb.europa.eu/system/files/documents/2026-02/edpb_cef-report_2025_right-to-erasure_en.pdf

2. Django GDPR Assist — source repository.  
   https://github.com/wildfish/django-gdpr-assist

3. Django GDPR Assist — package metadata and release history.  
   https://pypi.org/project/django-gdpr-assist/

4. Fides — source repository and releases.  
   https://github.com/ethyca/fides  
   https://github.com/ethyca/fides/releases

5. Hypothesis — documentation, licence and package metadata.  
   https://hypothesis.readthedocs.io/en/latest/stateful.html  
   https://github.com/HypothesisWorks/hypothesis/blob/master/LICENSE.txt  
   https://pypi.org/project/hypothesis/

6. Jepsen — source repository and releases.  
   https://github.com/jepsen-io/jepsen  
   https://github.com/jepsen-io/jepsen/releases

7. Jepsen — published API documentation.  
   https://jepsen-io.github.io/jepsen/index.html

8. Lethe: Secure Deletion by Addition.  
   https://www.ssrc.us/pub/chou-cheops23.html

9. Enabling Timely and Persistent Deletion in LSM-Engines.  
   https://doi.org/10.1145/3599724

10. Policy-based Secure Deletion.  
    https://doi.org/10.1145/2508859.2516690

11. Deleting Secret Data with Public Verifiability.  
    https://doi.org/10.1109/TDSC.2015.2423684

12. ROTE: Rollback Protection for Trusted Execution.  
    https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/matetic

13. Nimble: Rollback Protection for Confidential Cloud Services.  
    https://opencryptology.org/2023/761

## 13. Review Limitations

This initial review is based on publicly available repository documentation, package metadata, release records, regulatory material and selected academic references.

The compared software has not been independently installed, benchmarked or subjected to a complete source-code audit.

Undocumented capabilities must not be interpreted as absent capabilities.

The review does not establish global novelty or freedom to operate. Conclusions should be updated as additional evidence becomes available.