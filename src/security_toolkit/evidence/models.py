"""Machine-readable security test evidence."""

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from uuid import uuid4

from security_toolkit.core.models import CheckResult, Verdict


@dataclass(frozen=True)
class Evidence:
    test_id: str
    adapter_name: str
    result: CheckResult

    run_id: str = field(default_factory=lambda: str(uuid4()))

    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())

    schema_version: str = "0.1.0"

    limitations: tuple[str, ...] = (
        "Evidence is limited to the observed test scope.",
        "Evidence does not prove permanent data erasure.",
    )

    def to_dict(self) -> dict:
        """Convert evidence into a serializable dictionary."""
        return asdict(self)


def aggregate_verdict(
    checks: list[CheckResult] | tuple[CheckResult, ...],
) -> Verdict:
    """Aggregate individual security checks."""

    if not checks:
        return Verdict.INCONCLUSIVE

    if any(check.verdict == Verdict.FAIL for check in checks):
        return Verdict.FAIL

    if any(check.verdict == Verdict.INCONCLUSIVE for check in checks):
        return Verdict.INCONCLUSIVE

    if all(check.verdict == Verdict.PASS for check in checks):
        return Verdict.PASS

    return Verdict.INCONCLUSIVE


@dataclass(frozen=True)
class ScenarioEvidence:
    test_id: str
    name: str
    checks: tuple[CheckResult, ...]

    @property
    def verdict(self) -> Verdict:
        return aggregate_verdict(self.checks)

    def to_dict(self) -> dict:
        return {
            "test_id": self.test_id,
            "name": self.name,
            "verdict": self.verdict.value,
            "checks": [asdict(check) for check in self.checks],
        }


@dataclass(frozen=True)
class SuiteEvidence:
    adapter_name: str
    scenarios: tuple[ScenarioEvidence, ...]

    run_id: str = field(default_factory=lambda: str(uuid4()))

    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())

    schema_version: str = "0.2.0"

    def to_dict(self) -> dict:
        summary = {
            "total": len(self.scenarios),
            "pass": sum(s.verdict == Verdict.PASS for s in self.scenarios),
            "fail": sum(s.verdict == Verdict.FAIL for s in self.scenarios),
            "inconclusive": sum(
                s.verdict == Verdict.INCONCLUSIVE for s in self.scenarios
            ),
        }

        return {
            "schema_version": self.schema_version,
            "run_id": self.run_id,
            "timestamp": self.timestamp,
            "adapter_name": self.adapter_name,
            "summary": summary,
            "scenarios": [scenario.to_dict() for scenario in self.scenarios],
            "limitations": [
                "Results are limited to the tested scenarios.",
                "Only synthetic data should be used.",
                "Evidence does not prove permanent data erasure.",
                "Evidence is not cryptographically authenticated.",
            ],
        }
