# EraseProof — Development Roadmap

**Status:** Proposed development roadmap; subject to research findings and available resources  
**Reference:** PROJECT_SPEC.md v1.0  
**Planned period:** June–November 2027; optional sustainability phase December 2027–March 2028

## 1. Objective

Develop and evaluate a reusable deletion safety model connecting independent lifecycle testing with recovery-time protection for encrypted user data in small open-source applications. Prioritise established libraries and reusable interfaces over reimplementing generic testing or cryptographic machinery.

## 2. Application-stage baseline

The initial prototype provides a SQLite reference application, an independent deletion ledger, an independent test oracle, seven deterministic security scenarios, a CLI producing scoped JSON evidence and a basic Restore Guard. The team has reported successful guarded versus unguarded recovery experiments, 42 passing pytest tests and successful Ruff checks. Dashboard development has started; completion of the dashboard and independent API service is not assumed here.

These are team-reported development results as of 30 November 2026, not an independent security audit. The prototype establishes an experimental baseline rather than production readiness. The planned research extends this baseline with generated lifecycle tests, fault injection, stronger recovery controls and cross-application validation.

## 3. Six-month milestones

| Month | Work | Deliverables and acceptance checks |
|---|---|---|
| M1 — June | Refine stateful deletion semantics, threat model, adapter contracts and experimental protocol. Establish deterministic baseline and seeded-fault catalogue. | Document P1–P4, trust assumptions, test oracle independence and baseline results. |
| M2 — July | Evaluate Hypothesis and implement generated lifecycle sequences and counterexample reduction. | Reproducible operation traces; independent expected state; demonstrable reduction of selected failing sequences. |
| M3 — August | Introduce fault injection; evaluate ledger integrity, freshness and trusted storage options; improve recovery checks. | Fault catalogue, documented backend trade-offs and tests for missing or unverifiable revocation state. |
| M4 — September | Investigate concurrent revocation, interrupted recovery and crash-safe activation. Implement a second independent application/backend adapter. | Recovery fault tests, documented synchronisation assumptions and portability results; unsupported capabilities reported explicitly. |
| M5 — October | Extend the existing CLI and integrate the independent API service, web dashboard and CI workflows using the shared Python core. Seek maintainer feedback. | Documented developer workflow, secret-safe reports, integration examples and feedback record. |
| M6 — November | Complete comparative evaluation, review security boundaries, address prioritised findings and publish the toolkit. | Reproducible evaluation report, documented limitations, integration guide and open-source release. |

Workstreams overlap; exact sequencing may change with experimental results and available hours.

## 4. Evaluation

Compare deterministic and generated tests against the same seeded faults under comparable execution budgets. Record detection results, reproducibility, minimised traces, observation errors and adapter-specific effort. Evaluate guarded and developer-owned recovery separately. Record negative results and limitations rather than assuming improvement. Define quantitative targets and experimental budgets in M1.

## 5. Security and scope

The initial prototype assumes a trusted current ledger outside application rollback and quiescent single-process recovery. Separate storage alone does not establish freshness. Investigate stronger mechanisms during funding without promising universal rollback resistance. Keep testing independent of the guard; distinguish access denial from observation errors. Use synthetic data, omit secrets from evidence, and restrict recovery activation to trusted application integrations. Logical key cleanup is not physical erasure. Evidence is not a cryptographic proof or GDPR certification. Unencrypted data and uncontrolled offline copies remain outside initial guarantees.

## 6. Reuse and community

Evaluate Hypothesis, existing key-management infrastructure and relevant recovery patterns before selecting dependencies. Seek feedback from Python and privacy-oriented open-source maintainers. No external partnership or pilot is assumed confirmed. Publish integration guidance, capability contracts and evaluation artefacts alongside the code.

## 7. Release criteria

- Shared safety semantics and independent testing documented and exercised across two adapters.
- Supported recovery controls evaluated against selected faults, with limitations explicit.
- Reproducible, scoped evidence and comparative evaluation published.
- Developer-facing CLI, API and dashboard documented, with CI integration examples.
- Open-source release and contribution guidance available.

If research reveals infeasible mechanisms, document the findings and narrow supported guarantees rather than weakening safety checks.


## 8. Optional sustainability phase

**Planned period:** December 2027–March 2028

Subject to subsequent funding selection, this phase would focus on adoption, community development and sustainable maintenance rather than new code milestones.

| Month | Focus | Expected outcomes |
|---|---|---|
| M7 — December | Identify adoption barriers and engage potential pilot users. | Documented user needs and community priorities. |
| M8 — January | Conduct developer workshops and structured feedback sessions. | Feedback records and improved onboarding and integration guidance. |
| M9 — February | Establish contribution processes and explore partnerships and governance models. | Proposed contribution and maintenance processes. |
| M10 — March | Consolidate adoption findings and plan post-funding maintenance. | Public sustainability roadmap and community engagement plan. |

No external partnership, pilot adoption or follow-on funding is assumed confirmed. The initial six-month development phase is intended to deliver a usable, documented open-source toolkit independently of this optional phase.
