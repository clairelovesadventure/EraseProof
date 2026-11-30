"""Integration tests for the EraseProof Streamlit dashboard."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "dashboard" / "app.py"


def assert_no_errors(app: AppTest) -> None:
    """Reject unexpected application errors."""
    assert len(app.exception) == 0

    expected_errors = set()

    if app.session_state["page"] == "Security Testing":
        report = app.session_state.get("security_report")

        if report is not None:
            failed = report["summary"]["fail"]

            if failed > 0:
                expected_errors.add(
                    f"{failed} security scenario(s) failed. "
                    "Inspect the independent observations above."
                )

    unexpected_errors = [
        element.value for element in app.error if element.value not in expected_errors
    ]

    assert not unexpected_errors, f"Unexpected dashboard errors: {unexpected_errors}"


@pytest.fixture
def app() -> AppTest:
    """Start a fresh dashboard session."""
    dashboard = AppTest.from_file(
        str(APP_PATH),
        default_timeout=30,
    ).run()

    assert_no_errors(dashboard)
    return dashboard


def navigate(app: AppTest, page: str) -> None:
    """Navigate using the actual sidebar button."""
    app.button(key=f"nav_{page}").click().run()

    assert_no_errors(app)
    assert app.session_state["page"] == page


def execute_security_suite(app: AppTest) -> dict:
    """Execute the real security testing workflow."""
    navigate(app, "Security Testing")

    app.button(
        key="execute_security_suite",
    ).click().run()

    assert_no_errors(app)

    return app.session_state["security_report"]


def execute_guard_comparison(app: AppTest) -> dict:
    """Execute the real Restore Guard comparison."""
    navigate(app, "Restore Guard")

    app.button(
        key="execute_guard_comparison",
    ).click().run()

    assert_no_errors(app)

    return app.session_state["guard_report"]


def test_dashboard_startup(app: AppTest) -> None:
    """The dashboard starts on the Overview page."""
    assert app.session_state["page"] == "Overview"
    assert_no_errors(app)


def test_overview_navigation(app: AppTest) -> None:
    """The Overview action opens Security Testing."""
    app.button(
        key="overview_run_tests",
    ).click().run()

    assert_no_errors(app)
    assert app.session_state["page"] == "Security Testing"


def test_sidebar_navigation(app: AppTest) -> None:
    """All four dashboard pages are accessible."""
    for page in (
        "Security Testing",
        "Restore Guard",
        "Evidence Explorer",
        "Overview",
    ):
        navigate(app, page)


def test_security_testing_workflow(app: AppTest) -> None:
    """The dashboard executes seven real security scenarios."""
    report = execute_security_suite(app)

    assert report["summary"] == {
        "total": 7,
        "pass": 6,
        "fail": 1,
        "inconclusive": 0,
    }

    assert len(report["scenarios"]) == 7

    failed = [
        scenario["test_id"]
        for scenario in report["scenarios"]
        if scenario["verdict"] == "fail"
    ]

    assert failed == ["S06"]
    assert [element.value for element in app.error] == [
        "1 security scenario(s) failed. Inspect the independent observations above."
    ]


def test_restore_guard_workflow(app: AppTest) -> None:
    """Restore Guard blocks the unsafe restoration candidate."""
    report = execute_guard_comparison(app)

    baseline = report["baseline"]
    protected = report["protected"]

    assert baseline["before"]["verdict"] == "pass"
    assert baseline["after"]["verdict"] == "fail"

    assert baseline["after"]["observed"]["state"] == "inaccessible"

    assert protected["before"]["verdict"] == "pass"
    assert protected["after"]["verdict"] == "pass"

    assert protected["after"]["observed"]["state"] == "absent"

    assert protected["restore_result"]["decision"] == "blocked"

    assert baseline["other_user"]["verdict"] == "pass"
    assert protected["other_user"]["verdict"] == "pass"

    assert not protected["restore_result"]["cleanup_error"]


def test_evidence_empty_state(app: AppTest) -> None:
    """A fresh session contains no experiment reports."""
    navigate(app, "Evidence Explorer")

    assert app.session_state.get("security_report") is None
    assert app.session_state.get("guard_report") is None

    assert app.button(key="empty_evidence_testing") is not None

    assert app.button(key="empty_evidence_guard") is not None


def test_evidence_integration(app: AppTest) -> None:
    """Both experiment reports are available in the explorer."""
    execute_security_suite(app)
    execute_guard_comparison(app)

    navigate(app, "Evidence Explorer")

    selector = app.radio(
        key="selected_evidence_report",
    )

    assert set(selector.options) == {
        "Security Testing Report",
        "Restore Guard Comparison",
    }

    selector.set_value(
        "Restore Guard Comparison",
    ).run()

    assert_no_errors(app)

    assert app.session_state["selected_evidence_report"] == "Restore Guard Comparison"

    app.radio(
        key="selected_evidence_report",
    ).set_value(
        "Security Testing Report",
    ).run()

    assert_no_errors(app)

    app.selectbox(
        key="evidence_verdict_filter",
    ).set_value("FAIL").run()

    assert_no_errors(app)

    assert app.session_state["evidence_verdict_filter"] == "FAIL"

    filtered = app.dataframe[0].value

    assert filtered["ID"].tolist() == ["S06"]
    assert filtered["Verdict"].tolist() == ["FAIL"]


def test_session_persistence(app: AppTest) -> None:
    """Experiment reports survive navigation between pages."""
    security_report = execute_security_suite(app)
    guard_report = execute_guard_comparison(app)

    security_run_id = security_report["run_id"]
    guard_run_id = guard_report["run_id"]

    for page in (
        "Overview",
        "Evidence Explorer",
        "Security Testing",
        "Restore Guard",
    ):
        navigate(app, page)

        assert app.session_state["security_report"]["run_id"] == security_run_id

        assert app.session_state["guard_report"]["run_id"] == guard_run_id
