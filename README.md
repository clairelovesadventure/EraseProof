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
- [ ] Define core interfaces
- [ ] Implement SQLite Reference Adapter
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


