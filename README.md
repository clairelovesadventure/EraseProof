# Project Name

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
- [ ] Implement basic security tests
- [ ] Generate structured test evidence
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
