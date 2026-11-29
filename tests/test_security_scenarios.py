import json
from contextlib import contextmanager

from security_toolkit.cli import sqlite_context
from security_toolkit.core.models import Verdict
from security_toolkit.core.runner import SecurityRunner
from security_toolkit.evidence.models import aggregate_verdict
from security_toolkit.evidence.writer import write_evidence
from security_toolkit.scenarios.base import SecurityScenario
from security_toolkit.scenarios.lifecycle import (
    DEFAULT_SCENARIOS,
    DataAccessibility,
    IsolatedRestoreSafety,
)


def make_runner():
    return SecurityRunner(
        adapter_name="sqlite",
        context_factory=sqlite_context,
    )


def test_all_seven_scenarios_execute():
    report = make_runner().run(scenario() for scenario in DEFAULT_SCENARIOS)

    assert len(report.scenarios) == 7

    assert report.to_dict()["summary"] == {
        "total": 7,
        "pass": 6,
        "fail": 1,
        "inconclusive": 0,
    }


def test_expected_security_violation():
    report = make_runner().run(scenario() for scenario in DEFAULT_SCENARIOS)

    results = {scenario.test_id: scenario.verdict for scenario in report.scenarios}

    assert results["S05"] == Verdict.PASS
    assert results["S06"] == Verdict.FAIL


def test_scenarios_use_fresh_environments():
    report = make_runner().run([DataAccessibility(), DataAccessibility()])

    assert all(scenario.verdict == Verdict.PASS for scenario in report.scenarios)


def test_suite_evidence_json(tmp_path):
    report = make_runner().run(scenario() for scenario in DEFAULT_SCENARIOS)

    path = write_evidence(report, tmp_path)
    data = json.loads(path.read_text(encoding="utf-8"))

    assert data["schema_version"] == "0.2.0"
    assert data["summary"]["total"] == 7
    assert data["summary"]["fail"] == 1
    assert len(data["scenarios"]) == 7


class BrokenScenario(SecurityScenario):
    test_id = "broken"
    name = "Broken Scenario"

    def run(self, context):
        raise RuntimeError("Synthetic execution error")


def test_execution_failure_is_inconclusive():
    report = make_runner().run([BrokenScenario(), DataAccessibility()])

    assert report.scenarios[0].verdict == Verdict.INCONCLUSIVE
    assert report.scenarios[1].verdict == Verdict.PASS


def test_empty_checks_are_inconclusive():
    assert aggregate_verdict([]) == Verdict.INCONCLUSIVE


def test_missing_candidate_observation():
    @contextmanager
    def limited_context():
        with sqlite_context() as context:
            yield type(context)(
                adapter=context.adapter,
                oracle=context.oracle,
                active_target=context.active_target,
            )

    runner = SecurityRunner(
        adapter_name="sqlite-limited",
        context_factory=limited_context,
    )

    report = runner.run([IsolatedRestoreSafety()])

    assert report.scenarios[0].verdict == Verdict.INCONCLUSIVE
