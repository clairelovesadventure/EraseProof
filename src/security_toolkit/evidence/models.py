"""Machine-readable security test evidence."""

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from uuid import uuid4

from security_toolkit.core.models import CheckResult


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
