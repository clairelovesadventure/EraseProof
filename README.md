# EraseProof

**Open-source security testing infrastructure for data deletion, backup, and restoration.**

## Overview

This project aims to help small open-source application developers identify and prevent data lifecycle security failures, particularly when deleted data becomes accessible again through unsafe backup restoration.

## Core Components

- **Security Testing Toolkit** — Reproducible data lifecycle security tests.
- **Application Adapters** — Reusable interfaces for application integration.
- **Test Oracle** — Independent verification of security-related application state.
- **Restore Guard** — Validation of restored data before it becomes accessible.
- **Evidence Generator** — Machine-readable security test results.
- **Web Dashboard** — Visualization of test results and security risks.

## Technology Stack

- Python
- SQLite
- pytest
- JSON

## Project Status

Early-stage research and prototype development.

## Security Notice

This project is experimental and is not intended for production use. Test results do not constitute proof of permanent data erasure.

## Roadmap

- [ok] Initialize project infrastructure
- [ok] Define core interfaces
- [ok] Implement SQLite Reference Adapter
- [ok] Implement basic security tests
- [ok] Generate structured test evidence
- [ ] Implement experimental Restore Guard
- [ ] Develop Web Dashboard

## License

MIT


## Development Setup

Requires Python 3.11 or later.

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install the project and development dependencies:

   `python -m pip install -e ".[dev]"`

4. Run the test suite:

   `python -m pytest -v`

5. Check code quality:

   `python -m ruff check .`


## Core Architecture

The toolkit separates application operations from independent
security verification.

- Testing Adapter: common application lifecycle operations.
- Guard Adapter: optional isolated restoration capabilities.
- State Observer: independent application state inspection.
- Test Oracle: evaluation of security expectations.
- Evidence: structured JSON verification results.

The core interfaces are currently tested using simulated
observations. SQLite integration is the next development milestone.



## SQLite Reference Application

EraseProof includes an experimental SQLite reference application for evaluating data lifecycle security properties.

### Implemented Capabilities

- Per-subject AES-256-GCM encryption keys.
- Separate application database and key storage.
- Authenticated encryption with subject and key metadata.
- Data and key deletion.
- Consistent snapshots using the SQLite Backup API.
- Isolated restoration candidates.
- Independent read-only database inspection.
- Integration tests for deletion and backup restoration.

### Initial Security Experiment

Restoring an old application backup after deleting a subject can reintroduce encrypted records without restoring the corresponding encryption key.

EraseProof distinguishes between data accessibility and record absence, allowing these security properties to be evaluated separately.

## Research & Innovation Positioning

**Project:** EraseProof — Verifiable Deletion Safety Across Backup and Restore

**Core problem:** Data resurrection after backup restoration.

**Research objective:** Develop reusable mechanisms to protect and independently verify deletion safety across the data lifecycle.

**Core contributions:**
- Restore Guard: Prevent deleted data from becoming accessible after backup restoration.
- Security Testing Framework: Independently test deletion safety through automated lifecycle testing, stateful testing and fault injection.
- Evidence Model: Produce machine-readable, reproducible evidence of observed security properties.

**Funding track:** Innovation

**Primary funding priority:** Data Security

**Implementation approach:** Reusable open-source software infrastructure.

**Target users:** Small open-source application developers.

**Innovation status:** Research hypothesis pending validation through comparative analysis of existing open-source solutions.

**Security boundary:** EraseProof does not claim to prove the irreversible destruction of every data copy or guarantee GDPR compliance.

### Current Limitations

The reference application is intended for isolated research and testing environments. It does not provide production-grade key management, secure physical erasure, concurrent lifecycle guarantees, or a complete Restore Guard implementation.

## Running Security Tests

Install EraseProof in a Python virtual environment:

```bash
python -m pip install -e ".[dev]"
```

Run the security test suite:

```bash
eraseproof
```

Specify a custom evidence output directory:

```bash
eraseproof --output evidence-output
```

## Security Test Suite

| ID | Security Property |
|---|---|
| S01 | Data Accessibility |
| S02 | Deletion Effectiveness |
| S03 | User Isolation |
| S04 | Backup Non-interference |
| S05 | Post-restore Confidentiality |
| S06 | Record Resurrection |
| S07 | Isolated Restore Safety |

Each scenario runs in a separate synthetic test environment. Security verdicts are determined through independent state observations.

## Initial Experimental Finding

The SQLite reference application can restore encrypted records belonging to deleted subjects without restoring their corresponding encryption keys.

This satisfies the tested confidentiality expectation but violates a strict record-absence policy.

EraseProof distinguishes these security properties and reports them separately.

## Machine-readable Evidence

Each execution generates a structured JSON report containing:

- Unique execution identifier and timestamp
- Adapter information
- Scenario-level verdicts
- Individual security checks
- Expected and observed states
- Explicit limitations

The current evidence format is experimental and does not constitute proof of permanent data erasure.

## CLI Exit Codes

- `0`: All scenarios passed.
- `1`: At least one security property failed.
- `2`: Verification was incomplete or no scenarios were executed.


## Restore Guard

EraseProof includes an experimental Restore Guard that validates restoration candidates before they are activated.

### Restoration Workflow

1. Load persistent deletion policy records.
2. Restore an application backup into an isolated candidate.
3. Validate the candidate database structure.
4. Independently inspect candidate data using the Test Oracle.
5. Evaluate the configured deletion policy.
6. Activate only candidates that satisfy the required checks.
7. Reject unsafe or unverifiable candidates.

### Supported Policies

- **Strict Record Absence:** Deleted subject records must not exist in the restoration candidate.
- **Confidentiality Only:** Deleted subject data must not be accessible using the current key store.

### Comparison Experiment

Run the guarded versus unguarded restoration experiment:

```bash
eraseproof --guard-demo
```

The experiment compares the effects of restoring an old backup after deleting a synthetic subject.

Without Restore Guard, encrypted records may reappear. With the strict deletion policy enabled, Restore Guard rejects the unsafe restoration candidate.

The experiment generates structured JSON evidence for both execution paths.

### Security Boundaries

Restore Guard is an experimental research prototype for controlled, sequential test environments.

It does not currently guarantee concurrent safety, rollback-resistant deletion metadata, atomic activation, protection against malicious modification, or permanent physical data erasure.

Low-level unguarded restoration remains available for security testing. Production-grade enforcement and fault recovery are future research objectives.