# EraseProof

### Deleted means deleted.

**Open-source security testing infrastructure for data deletion, backup, and restoration.**

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Tests](https://img.shields.io/badge/MVP%20tests-50%20passing-brightgreen)
![Status](https://img.shields.io/badge/Status-Research%20MVP-orange)

EraseProof helps small open-source application developers identify
and prevent data lifecycle security failures, particularly when
previously deleted records reappear through backup restoration.

It combines independent security testing, policy-based restore
validation, and machine-readable experimental evidence.

> **Research prototype:** EraseProof is not intended for production
> use and does not prove permanent data erasure or legal compliance.

---
## Prototype Preview

![EraseProof Web Dashboard](docs/images/overview.png)

*Interactive research prototype for independent data lifecycle
security testing and policy-based restore validation.*

[Quick Start](#quick-start) ·
[Experimental Comparison](#experimental-comparison) ·
[Research Roadmap](docs/research/ROADMAP.md)

## The Problem

Deleting data from an application does not necessarily mean that
the data will remain deleted throughout its lifecycle.

An older backup may still contain records associated with a
deleted user. Restoring that backup can reintroduce those records,
even when the corresponding encryption keys have been removed.

This creates two distinct security questions:

- **Confidentiality:** Can previously deleted data still be accessed?
- **Record absence:** Do previously deleted records reappear?

EraseProof evaluates these properties separately instead of
treating deletion as a single successful operation.

## Core Features

| Component | Purpose |
|---|---|
| Security Testing Toolkit | Execute reproducible data lifecycle security scenarios. |
| Application Adapters | Provide reusable interfaces for application integration. |
| Independent State Observer | Inspect application state without relying on application-reported success. |
| Test Oracle | Evaluate observed states against explicit security expectations. |
| Restore Guard | Validate isolated restoration candidates before activation. |
| Evidence Generator | Produce structured, machine-readable experimental reports. |
| Web Dashboard | Execute experiments and inspect security findings interactively. |

## Architecture

```mermaid
flowchart TD
    UI[CLI / Web Dashboard]

    UI --> Runner[Security Test Runner]
    UI --> Guard[Restore Guard]

    Runner --> Testing[Testing Adapter]
    Guard --> Restoration[Guard Adapter]
    Guard --> Ledger[Deletion Ledger]

    Testing --> App[SQLite Reference Application]
    Restoration --> Candidate[Isolated Restore Candidate]

    Runner --> Oracle[Test Oracle]
    Guard --> Oracle

    Oracle --> Observer[Independent State Observer]

    Observer --> App
    Observer --> Candidate
    Observer --> Keys[Separate Key Store]

    Runner --> Evidence[JSON Evidence]
    Guard --> Evidence

    Evidence --> UI
```

The architecture separates application operations from security
verification.

Application adapters perform lifecycle operations, while the
independent observer inspects the resulting state. The Test Oracle
compares these observations against explicit security expectations.

The SQLite reference application provides the first concrete
implementation of these interfaces.

## Quick Start

### Requirements

- Python 3.11 or later
- Git

### Installation

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/clairelovesadventure/EraseProof.git
cd EraseProof

python -m venv .venv
source .venv/bin/activate

python -m pip install -e ".[dev,dashboard]"
```

On Windows PowerShell, activate the environment using:

```powershell
.venv\Scripts\Activate.ps1
```

### Launch the Web Dashboard

From the repository root:

```bash
cd dashboard
python -m streamlit run app.py
```

Open the local URL displayed in the terminal.

The dashboard runs experiments in synthetic test environments.
No real user data is required.

### Run Security Tests from the CLI

From the repository root:

```bash
eraseproof --output evidence-output
```

The current reference experiment intentionally demonstrates a
record-resurrection failure.

An exit code of `1` is therefore expected for this experiment.

### Run the Restore Guard Comparison

```bash
eraseproof --guard-demo --output evidence-output
```

This command compares guarded and unguarded backup restoration
and generates a structured JSON report.

## Security Testing Framework

Each scenario runs in a separate synthetic test environment.
Security verdicts are determined through independent state
observations.

### Implemented Security Scenarios

| ID | Security Property | Reference Result |
|---|---|---|
| S01 | Data Accessibility | PASS |
| S02 | Deletion Effectiveness | PASS |
| S03 | User Isolation | PASS |
| S04 | Backup Non-interference | PASS |
| S05 | Post-restore Confidentiality | PASS |
| S06 | Record Resurrection | FAIL |
| S07 | Isolated Restore Safety | PASS |

The current SQLite reference experiment produces:

- 7 security scenarios
- 6 passed
- 1 failed
- 0 inconclusive

The failure of S06 is an intentional experimental finding,
not an application execution error.

Restoring an older application backup reintroduces an encrypted
record belonging to a deleted subject. Its corresponding encryption
key remains unavailable.

The tested confidentiality expectation is satisfied, but the
strict record-absence expectation is violated.

### Observed Data States

| State | Meaning |
|---|---|
| `ACCESSIBLE` | The inspected data can be successfully decrypted. |
| `INACCESSIBLE` | The record exists, but its data cannot be accessed using the observed key store. |
| `ABSENT` | The subject record is absent from the inspected database. |
| `UNKNOWN` | The observer cannot reliably determine the state. |

These observations apply only to the inspected environment.
They do not establish the absence of all possible data copies.

### Security Verdicts

- `PASS`: The observed state satisfies the tested expectation.
- `FAIL`: The observed state violates the tested expectation.
- `INCONCLUSIVE`: The available observations are insufficient
  for a reliable verdict.

## Restore Guard

Restore Guard is an experimental policy-based controller that
validates restored data before it becomes active.

### Restoration Workflow

```mermaid
flowchart TD
    A[Backup Restore Request] --> B[Load Deletion Ledger]
    B --> C[Create Isolated Candidate]
    C --> D[Validate Candidate Integrity]
    D --> E[Independent State Inspection]
    E --> F{Deletion Policy Satisfied?}

    F -->|Yes| G[Recheck Deletion Ledger]
    G --> H{Ledger Unchanged?}
    H -->|Yes| I[Activate Candidate]

    F -->|No or Unknown| J[Reject Candidate]
    H -->|No| J

    I --> K[Cleanup and Report]
    J --> K
```

The controller follows a fail-closed validation approach:
unsafe or unverifiable candidates are not approved for activation.

The current implementation does not guarantee atomic activation
or protection against concurrent changes.

### Supported Deletion Policies

**Strict Record Absence**

Previously deleted subject records must not exist in the
restoration candidate.

**Confidentiality Only**

Previously deleted subject data must not be accessible using
the observed key store.

The dashboard comparison uses the strict record-absence policy.

### Experimental Comparison

The experiment creates two synthetic subjects, takes a backup,
and deletes one subject before attempting restoration.

| Observation | Unguarded Restore | Guarded Restore |
|---|---|---|
| Deleted record before restoration | ABSENT | ABSENT |
| Deleted record after restoration attempt | INACCESSIBLE | ABSENT |
| Strict absence verdict | FAIL | PASS |
| Other subject remains accessible | PASS | PASS |
| Unsafe restoration candidate | Not blocked | BLOCKED |

Without Restore Guard, the old encrypted record reappears.

With Restore Guard, the unsafe candidate is rejected before
activation, preserving the existing active database state in
the demonstrated experiment.

## Web Dashboard

The dashboard provides an interactive interface for exploring
the implemented security experiments.

| Page | Function |
|---|---|
| Overview | Project introduction and security lifecycle overview. |
| Security Testing | Execute seven scenarios and inspect independent observations. |
| Restore Guard | Compare guarded and unguarded restoration. |
| Evidence Explorer | Inspect, filter, and export experimental reports. |

The dashboard uses the actual security testing and restoration
components rather than predefined demonstration results.

Reports are retained within the current application session
and can be exported as JSON.

Persistent report storage and historical comparison are not
implemented in the current MVP.

### Security Testing

![Security Testing](docs/images/security-testing.png)

Seven reproducible lifecycle scenarios distinguish confidentiality
from strict record absence. The reference experiment detects an
intentional record-resurrection failure in scenario S06.

### Restore Guard Comparison

![Restore Guard Comparison](docs/images/restore-guard.png)

The guarded restoration workflow rejects an unsafe candidate
that would otherwise reintroduce a previously deleted record.

### Evidence Explorer

![Evidence Explorer](docs/images/evidence-explorer-1.png)
![Evidence Explorer](docs/images/evidence-explorer-2.png)
Inspect independent observations, security verdicts, restoration
decisions, and exportable JSON evidence.

## Machine-readable Evidence

EraseProof generates structured JSON evidence for security
testing and restore comparison experiments.

Reports include relevant information such as:

- Schema version and unique execution identifier
- Scenario-level and individual check verdicts
- Expected and observed data states
- Observation sources
- Restore decisions and policy validation results
- Explicit experimental limitations

The current evidence format is experimental. Reports are not
cryptographically authenticated and should not be interpreted
as formal proofs of irreversible data destruction.

### CLI Exit Codes

For the security testing command:

| Code | Meaning |
|---|---|
| `0` | All security scenarios passed. |
| `1` | At least one security property failed. |
| `2` | Verification was incomplete or no scenarios were executed. |

The Restore Guard comparison uses its own success criteria
to evaluate whether the expected guarded and unguarded
behaviors were demonstrated.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core toolkit and application interfaces |
| SQLite | Reference application and experimental persistence |
| AES-256-GCM | Authenticated encryption in the reference application |
| SQLite Backup API | Consistent application database snapshots |
| Streamlit | Interactive web dashboard |
| JSON | Structured experimental evidence |
| pytest | Automated testing |
| Ruff | Code quality and formatting |

## Development and Testing

Install the development and dashboard dependencies:

```bash
python -m pip install -e ".[dev,dashboard]"
```

Run the complete test suite:

```bash
python -m pytest -q
```

Run the dashboard integration tests separately:

```bash
python -m pytest tests/test_dashboard.py -v
```

Check code quality:

```bash
python -m ruff check .
```

### MVP Validation

The current MVP has passed 50 automated tests:

| Test Category | Count |
|---|---:|
| Backend tests | 42 |
| Dashboard integration tests | 8 |
| Total | 50 |

Dashboard integration tests use Streamlit AppTest to execute
real application workflows.

The intentional security failure reported by scenario S06 is
distinct from a failing automated software test.

The test suite verifies that EraseProof correctly detects
and reports the expected security violation.

## Project Structure

```text
EraseProof/
├── dashboard/
│   ├── .streamlit/
│   ├── assets/
│   ├── app.py
│   └── styles.css
├── docs/
│   └── research/
├── examples/
├── src/
│   └── security_toolkit/
│       ├── adapters/
│       ├── core/
│       ├── evidence/
│       ├── reference/
│       ├── restore/
│       ├── scenarios/
│       └── cli.py
├── tests/
├── PROJECT_SPEC.md
├── pyproject.toml
├── LICENSE
└── README.md
```

## Security Boundaries

EraseProof is an early-stage research prototype for controlled,
sequential experiments.

The current MVP does not provide:

- Production-grade key management.
- Guaranteed physical or irreversible data erasure.
- Complete detection of external copies, logs, or caches.
- Concurrent deletion and restoration guarantees.
- Rollback-resistant deletion metadata.
- Guaranteed atomic restoration activation.
- Comprehensive crash recovery.
- Non-bypassable production enforcement.
- Cryptographically authenticated evidence.
- Verified GDPR compliance.

The independent observer is separate from application-reported
operation results, but it still shares knowledge of the
reference application's data format and encryption scheme.

The reference deletion ledger records deletion intent and is
not proof that every deletion operation completed successfully.

Low-level unguarded restoration remains available for
controlled security experiments.

These boundaries are part of the project's research agenda,
not guarantees provided by the current implementation.

## Research and Innovation

EraseProof investigates how deletion safety can be independently
tested and enforced across application backup and restore
workflows.

The research focuses on the combination of:

1. Independent lifecycle security verification.
2. Policy-based validation of isolated restoration candidates.
3. Reusable application integration interfaces.
4. Machine-readable evidence of observed security properties.

The current SQLite MVP demonstrates the feasibility of this
approach in a controlled environment.

Its broader applicability, security guarantees, and novelty
relative to existing approaches require further evaluation.

## Research Roadmap

The next research phase aims to extend the MVP into more
reusable and robust security infrastructure.

Planned research directions include:

- Stateful lifecycle security testing.
- Automated generation of operation sequences.
- Fault injection and counterexample reduction.
- Concurrent deletion and restoration safety.
- Crash recovery and atomic activation strategies.
- Protection against deletion metadata rollback.
- Cross-application adapter validation.
- Evidence integrity and reproducibility.
- CI/CD integration and developer usability evaluation.

See the [Research Roadmap](docs/research/ROADMAP.md) for
the detailed development plan.

## Project Status

### Implemented in the MVP

- [x] Project infrastructure and core interfaces
- [x] SQLite reference application
- [x] Per-subject encryption and separate key storage
- [x] Independent state observation and Test Oracle
- [x] Seven lifecycle security scenarios
- [x] Structured JSON evidence
- [x] Experimental Restore Guard
- [x] Guarded versus unguarded restoration comparison
- [x] Interactive web dashboard
- [x] Backend and dashboard integration tests

### Future Research

- [ ] Generalized stateful testing
- [ ] Fault injection and counterexample reduction
- [ ] Concurrent lifecycle safety
- [ ] Robust restoration activation and recovery
- [ ] Rollback-resistant deletion metadata
- [ ] Cross-application integration
- [ ] Evidence authentication and integrity
- [ ] CI/CD integration

## Documentation

- [Project Specification](PROJECT_SPEC.md)
- [Research Roadmap](docs/research/ROADMAP.md)
- [Competitor Analysis](docs/research/COMPETITOR_ANALYSIS.md)

## Target Users

EraseProof is designed primarily for small open-source
application developers who need practical tools for testing
deletion and restoration behavior.

Privacy-sensitive users are the intended downstream
beneficiaries of improved application data lifecycle security.

## Contributing

EraseProof welcomes feedback, security research discussions,
bug reports, and contributions.

Please use GitHub Issues to discuss proposed changes,
experimental findings, or potential security limitations.

## License

EraseProof is released under the MIT License.

See [LICENSE](LICENSE) for details.
