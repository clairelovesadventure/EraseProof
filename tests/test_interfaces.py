import json

import pytest

from security_toolkit.adapters.base import TestingAdapter
from security_toolkit.core.models import (
    DataState,
    Observation,
    Verdict,
)
from security_toolkit.core.oracle import (
    StateObserver,
)
from security_toolkit.core.oracle import (
    TestOracle as SecurityOracle,
)
from security_toolkit.evidence.models import Evidence
from security_toolkit.evidence.writer import write_evidence
from security_toolkit.restore.guard import GuardAdapter


class FakeObserver(StateObserver):
    def __init__(self, state: DataState):
        self.state = state

    def observe(self, subject_id: str, target: str) -> Observation:
        return Observation(
            subject_id=subject_id,
            state=self.state,
            source="fake_observer",
            scope=target,
        )


class BrokenObserver(StateObserver):
    def observe(self, subject_id: str, target: str) -> Observation:
        raise RuntimeError("Observation failed")


def test_adapter_is_abstract():
    with pytest.raises(TypeError):
        TestingAdapter()


def test_guard_extends_testing_adapter():
    assert issubclass(GuardAdapter, TestingAdapter)


@pytest.mark.parametrize(
    ("state", "verdict"),
    [
        (DataState.ABSENT, Verdict.PASS),
        (DataState.INACCESSIBLE, Verdict.PASS),
        (DataState.ACCESSIBLE, Verdict.FAIL),
        (DataState.UNKNOWN, Verdict.INCONCLUSIVE),
    ],
)
def test_oracle_verdict(state, verdict):
    oracle = SecurityOracle(FakeObserver(state))

    result = oracle.verify(
        check_id="deletion_check",
        subject_id="test-user",
        target="test_database",
        expected={
            DataState.ABSENT,
            DataState.INACCESSIBLE,
        },
    )

    assert result.verdict == verdict


def test_observer_failure_is_inconclusive():
    oracle = SecurityOracle(BrokenObserver())

    result = oracle.verify(
        check_id="deletion_check",
        subject_id="test-user",
        target="test_database",
        expected={DataState.ABSENT},
    )

    assert result.verdict == Verdict.INCONCLUSIVE


def test_evidence_json_output(tmp_path):
    oracle = SecurityOracle(FakeObserver(DataState.ACCESSIBLE))

    result = oracle.verify(
        check_id="restore_check",
        subject_id="test-user",
        target="restored_candidate",
        expected={DataState.ABSENT},
    )

    evidence = Evidence(
        test_id="restore_test",
        adapter_name="fake",
        result=result,
    )

    path = write_evidence(evidence, tmp_path)

    data = json.loads(path.read_text(encoding="utf-8"))

    assert data["schema_version"] == "0.1.0"
    assert data["result"]["verdict"] == "fail"
    assert data["result"]["observed"]["state"] == "accessible"
    assert data["limitations"]
    assert data["run_id"] == evidence.run_id


class WrongScopeObserver(StateObserver):
    def observe(self, subject_id: str, target: str) -> Observation:
        return Observation(
            subject_id=subject_id,
            state=DataState.ABSENT,
            source="fake_observer",
            scope="wrong_database",
        )


def test_wrong_scope_is_inconclusive():
    oracle = SecurityOracle(WrongScopeObserver())

    result = oracle.verify(
        check_id="restore_check",
        subject_id="test-user",
        target="restored_candidate",
        expected={DataState.ABSENT},
    )

    assert result.verdict == Verdict.INCONCLUSIVE
