"""Generic security scenario execution engine."""

from collections.abc import Callable, Iterable
from contextlib import AbstractContextManager

from security_toolkit.core.models import (
    CheckResult,
    DataState,
    Observation,
    Verdict,
)
from security_toolkit.evidence.models import (
    ScenarioEvidence,
    SuiteEvidence,
)
from security_toolkit.scenarios.base import (
    ScenarioContext,
    SecurityScenario,
)

ContextFactory = Callable[[], AbstractContextManager[ScenarioContext]]


class SecurityRunner:
    def __init__(
        self,
        adapter_name: str,
        context_factory: ContextFactory,
    ):
        self.adapter_name = adapter_name
        self.context_factory = context_factory

    def run(
        self,
        scenarios: Iterable[SecurityScenario],
    ) -> SuiteEvidence:
        results = []

        for scenario in scenarios:
            checks = []

            try:
                with self.context_factory() as context:
                    checks = scenario.run(context)

            except Exception as error:  # noqa: BLE001
                # A failed execution must not become a PASS.
                checks.append(
                    CheckResult(
                        check_id="execution_error",
                        verdict=Verdict.INCONCLUSIVE,
                        expected="Successful scenario execution",
                        observed=Observation(
                            subject_id="unknown",
                            state=DataState.UNKNOWN,
                            source="runner",
                            scope="execution",
                        ),
                        message=(f"Scenario execution failed: {type(error).__name__}"),
                    )
                )

            results.append(
                ScenarioEvidence(
                    test_id=scenario.test_id,
                    name=scenario.name,
                    checks=tuple(checks),
                )
            )

        return SuiteEvidence(
            adapter_name=self.adapter_name,
            scenarios=tuple(results),
        )
