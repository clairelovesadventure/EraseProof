"""Common interfaces for reusable security scenarios."""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass

from security_toolkit.adapters.base import TestingAdapter
from security_toolkit.core.models import CheckResult
from security_toolkit.core.oracle import TestOracle


@dataclass(frozen=True)
class ScenarioContext:
    adapter: TestingAdapter
    oracle: TestOracle
    active_target: str
    register_candidate: Callable[[str], str] | None = None


class SecurityScenario(ABC):
    test_id: str
    name: str

    @abstractmethod
    def run(self, context: ScenarioContext) -> list[CheckResult]:
        """Execute a security scenario."""
        raise NotImplementedError
