"""Independent observation and security rule evaluation."""

from abc import ABC, abstractmethod

from security_toolkit.core.models import (
    CheckResult,
    DataState,
    Observation,
    Verdict,
)


class StateObserver(ABC):
    """Reads application state independently of action results."""

    @abstractmethod
    def observe(self, subject_id: str, target: str) -> Observation:
        """Inspect a subject in the specified target."""
        raise NotImplementedError


class TestOracle:
    """Evaluates observations against security expectations."""

    def __init__(self, observer: StateObserver):
        self.observer = observer

    def verify(
        self,
        check_id: str,
        subject_id: str,
        target: str,
        expected: set[DataState],
    ) -> CheckResult:
        try:
            observed = self.observer.observe(subject_id, target)
        except Exception:  # noqa: BLE001
            # Observer failures must never produce a passing verdict.
            observed = Observation(
                subject_id=subject_id,
                state=DataState.UNKNOWN,
                source="observer_error",
                scope=target,
            )

        if observed.subject_id != subject_id or observed.scope != target:
            observed = Observation(
                subject_id=subject_id,
                state=DataState.UNKNOWN,
                source="observation_mismatch",
                scope=target,
            )

        if observed.state == DataState.UNKNOWN:
            verdict = Verdict.INCONCLUSIVE
            message = "Unable to verify the security expectation."

        elif observed.state in expected:
            verdict = Verdict.PASS
            message = "Observed state matches the expectation."

        else:
            verdict = Verdict.FAIL
            message = "Security expectation violated."

        return CheckResult(
            check_id=check_id,
            verdict=verdict,
            expected=", ".join(sorted(state.value for state in expected)),
            observed=observed,
            message=message,
        )
