"""EraseProof research prototype dashboard."""

import base64
import json
from html import escape
from pathlib import Path

import streamlit as st

from security_toolkit.cli import sqlite_context
from security_toolkit.core.runner import SecurityRunner
from security_toolkit.restore.experiment import run_comparison
from security_toolkit.scenarios.lifecycle import DEFAULT_SCENARIOS

BASE_DIR = Path(__file__).parent

st.set_page_config(
    page_title="EraseProof | Security Toolkit",
    page_icon=str(BASE_DIR / "assets" / "logo.svg"),
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css() -> None:
    """Load the local dashboard stylesheet."""
    css = (BASE_DIR / "styles.css").read_text(encoding="utf-8")

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True,
    )


def asset_uri(filename: str) -> str:
    """Convert a local SVG asset into a data URI."""
    asset = (BASE_DIR / "assets" / filename).read_bytes()
    encoded = base64.b64encode(asset).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def navigate(page: str) -> None:
    """Update the selected dashboard page."""
    st.session_state["page"] = page


def render_sidebar() -> str:
    """Render the EraseProof workspace navigation."""

    if "page" not in st.session_state:
        st.session_state["page"] = "Overview"

    logo_bytes = (BASE_DIR / "assets" / "logo.svg").read_bytes()
    logo_base64 = base64.b64encode(logo_bytes).decode("ascii")
    logo_uri = f"data:image/svg+xml;base64,{logo_base64}"

    pages = {
        "Overview": ":material/dashboard:",
        "Security Testing": ":material/science:",
        "Restore Guard": ":material/shield:",
        "Evidence Explorer": ":material/description:",
    }

    with st.sidebar:
        st.markdown(
            f"""
            <div class="ep-brand">
				<div class="ep-brand-icon">
					<img src="{logo_uri}" alt="EraseProof logo">
				</div>
                    <div class="ep-brand-name">
                        erase<span>proof.</span>
                    </div>
                    <div class="ep-brand-subtitle">
                        SECURITY TOOLKIT
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        st.markdown(
            '<div class="ep-nav-label">WORKSPACE</div>',
            unsafe_allow_html=True,
        )

        for page, icon in pages.items():
            selected = st.session_state["page"] == page

            st.button(
                page,
                icon=icon,
                key=f"nav_{page}",
                type="primary" if selected else "secondary",
                use_container_width=True,
                on_click=navigate,
                args=(page,),
            )

        st.divider()

        st.markdown(
            """
            <div class="ep-environment">
                <div class="ep-environment-label">
                    <span class="ep-status-dot"></span>
                    LOCAL WORKSPACE
                </div>
                <div class="ep-environment-title">
                    SQLite Reference
                </div>
                <div class="ep-environment-detail">
                    Independent Test Oracle
                </div>
                <div class="ep-environment-detail">
                    Synthetic data only
                </div>
            </div>
            <div class="ep-version">
                V0.1.0 / RESEARCH MVP
            </div>
            """,
            unsafe_allow_html=True,
        )

    return st.session_state["page"]


def render_overview() -> None:
    """Render the EraseProof workspace overview."""

    hero_uri = asset_uri("hero.svg")

    # Hero section
    st.markdown(
        f"""
        <div class="ep-hero">
            <div class="ep-hero-content">
                <div class="ep-eyebrow">
                    01 / DATA LIFECYCLE SECURITY
                </div>
                <div class="ep-hero-title">
                    Deleted means <span>deleted.</span>
                </div>
                <div class="ep-hero-description">
                    Detect lifecycle security violations.
                    Validate backup restoration.
                    Inspect independent security evidence.
                </div>
            </div>
            <div class="ep-hero-art">
                <img src="{hero_uri}"
                     alt="EraseProof pixel security shield">
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Primary actions
    action1, action2 = st.columns(2)

    with action1:
        st.button(
            "Run security tests",
            icon=":material/science:",
            type="primary",
            use_container_width=True,
            key="overview_run_tests",
            on_click=navigate,
            args=("Security Testing",),
        )

    with action2:
        st.button(
            "Explore Restore Guard",
            icon=":material/shield:",
            use_container_width=True,
            key="overview_guard",
            on_click=navigate,
            args=("Restore Guard",),
        )

    # Toolkit capabilities
    st.markdown(
        '<div class="ep-section-label">Toolkit capabilities</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Security Scenarios", "07")
    col2.metric("Reference Adapters", "01")
    col3.metric("Restore Policies", "02")

    st.caption("Implemented prototype capabilities, not live test results.")

    # Data lifecycle
    st.subheader("Data lifecycle")

    st.markdown(
        """
        <div class="ep-flow">
            <div class="ep-flow-step">
                <div class="ep-flow-icon">+</div>
                <div class="ep-flow-name">CREATE</div>
            </div>
            <div class="ep-flow-arrow">→</div>
            <div class="ep-flow-step">
                <div class="ep-flow-icon">▤</div>
                <div class="ep-flow-name">BACKUP</div>
            </div>
            <div class="ep-flow-arrow">→</div>
            <div class="ep-flow-step">
                <div class="ep-flow-icon"
                     style="color:#FF6262">×</div>
                <div class="ep-flow-name">DELETE</div>
            </div>
            <div class="ep-flow-arrow">→</div>
            <div class="ep-flow-step">
                <div class="ep-flow-icon">↻</div>
                <div class="ep-flow-name">RESTORE</div>
            </div>
            <div class="ep-flow-arrow">→</div>
            <div class="ep-flow-step">
                <div class="ep-flow-icon">✓</div>
                <div class="ep-flow-name">VERIFY</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption(
        "Can an outdated backup reintroduce a previously "
        "deleted record? EraseProof tests this lifecycle."
    )

    # Toolkit modules
    st.subheader("Toolkit modules")

    modules = [
        (
            "01 / TEST",
            "Security Testing",
            (
                "Execute seven lifecycle security scenarios "
                "using an independent test oracle."
            ),
        ),
        (
            "02 / PROTECT",
            "Restore Guard",
            (
                "Validate isolated restoration candidates "
                "against recorded deletion policies."
            ),
        ),
        (
            "03 / INSPECT",
            "Evidence Explorer",
            (
                "Inspect structured observations, verdicts "
                "and machine-readable JSON evidence."
            ),
        ),
    ]

    columns = st.columns(3)

    for column, (number, title, description) in zip(columns, modules, strict=True):
        with column:
            st.markdown(
                f"""
                <div class="ep-module">
                    <div class="ep-module-number">
                        {number}
                    </div>
                    <div class="ep-module-title">
                        {title}
                    </div>
                    <div class="ep-module-description">
                        {description}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.button(
                "Open module",
                key=f"module_{number}",
                use_container_width=True,
                on_click=navigate,
                args=(title,),
            )

    # Research boundaries
    st.markdown(
        """
        <div class="ep-research-note">
            <strong>Research prototype.</strong>
            EraseProof evaluates observable security properties
            within controlled synthetic test environments.
            Evidence does not prove permanent data erasure.
            This prototype is not intended for production
            security enforcement.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_security_testing() -> None:
    """Execute security scenarios and display real evidence."""

    st.write(
        "Execute independent data lifecycle security checks "
        "against the SQLite reference application."
    )

    st.markdown(
        '<div class="ep-section-label">01 / Test configuration</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        col1, col2 = st.columns(2)

        with col1:
            st.caption("Application adapter")
            st.write("**SQLite Reference**")

        with col2:
            st.caption("Verification engine")
            st.write("**Independent Test Oracle**")

        st.caption(
            "Each scenario runs in a fresh isolated environment using synthetic data."
        )

        run_tests = st.button(
            "Run all security tests",
            icon=":material/play_arrow:",
            type="primary",
            use_container_width=True,
            key="execute_security_suite",
        )

    if run_tests:
        st.session_state.pop("security_report", None)

        with st.spinner("Executing security scenarios..."):
            runner = SecurityRunner(
                adapter_name="sqlite",
                context_factory=sqlite_context,
            )

            evidence = runner.run(scenario() for scenario in DEFAULT_SCENARIOS)

            report = json.loads(json.dumps(evidence.to_dict()))

            st.session_state["security_report"] = report

    report = st.session_state.get("security_report")

    if report is None:
        st.info(
            "No experiment has been executed in this session. "
            "Run the security tests to generate evidence."
        )
        return

    summary = report["summary"]

    st.markdown(
        '<div class="ep-section-label">02 / Experiment results</div>',
        unsafe_allow_html=True,
    )

    # total, passed, failed, inconclusive = st.columns(4)

    # total.metric("Total", f"{summary['total']:02d}")
    # passed.metric("Passed", f"{summary['pass']:02d}")
    # failed.metric("Failed", f"{summary['fail']:02d}")
    # inconclusive.metric(
    #     "Inconclusive",
    #     f"{summary['inconclusive']:02d}",
    # )

    render_security_metrics(summary)

    colors = {
        "pass": "#D5FA38",
        "fail": "#FF6262",
        "inconclusive": "#FBBF24",
    }

    segments = "".join(
        (
            '<div style="flex:1;height:8px;'
            f"background:{colors.get(scenario['verdict'], '#71717A')};"
            'border-radius:2px"></div>'
        )
        for scenario in report["scenarios"]
    )

    st.markdown(
        f'<div style="display:flex;gap:4px">{segments}</div>',
        unsafe_allow_html=True,
    )

    st.caption(f"Run ID: {report['run_id']}")
    st.caption(f"Executed at: {report['timestamp']}")

    st.subheader("Scenario results")

    icons = {
        "pass": "🟢",
        "fail": "🔴",
        "inconclusive": "🟡",
    }

    for scenario in report["scenarios"]:
        verdict = scenario["verdict"]
        icon = icons.get(verdict, "⚪")

        title = (
            f"{icon}  {scenario['test_id']} — {scenario['name']} — {verdict.upper()}"
        )

        with st.expander(
            title,
            expanded=verdict != "pass",
        ):
            for check in scenario["checks"]:
                st.markdown(f"**{check['check_id']}**")

                expected, observed, result = st.columns(3)

                expected.caption("Expected state")
                expected.write(check["expected"])

                observed.caption("Observed state")
                observed.write(check["observed"]["state"].upper())

                result.caption("Verdict")
                result.write(check["verdict"].upper())

                st.caption(f"Observation source: {check['observed']['source']}")

                st.write(check["message"])
                st.divider()

            st.json(scenario, expanded=False)

    if summary["fail"]:
        st.error(
            f"{summary['fail']} security scenario(s) failed. "
            "Inspect the independent observations above."
        )

    if summary["inconclusive"]:
        st.warning(
            "Some observations are inconclusive. "
            "These results must not be interpreted as PASS."
        )

    if summary["total"] > 0 and not summary["fail"] and not summary["inconclusive"]:
        st.success("All executed scenarios passed within the tested scope.")

    st.markdown(
        '<div class="ep-section-label">03 / Evidence</div>',
        unsafe_allow_html=True,
    )

    download_col, guard_col = st.columns(2)

    with download_col:
        st.download_button(
            "Download JSON Evidence",
            data=json.dumps(
                report,
                indent=2,
                ensure_ascii=False,
            ),
            file_name=f"{report['run_id']}.json",
            mime="application/json",
            icon=":material/download:",
            use_container_width=True,
        )

    with guard_col:
        st.button(
            "Explore Restore Guard",
            icon=":material/shield:",
            use_container_width=True,
            key="testing_open_guard",
            on_click=navigate,
            args=("Restore Guard",),
        )

    with st.expander("Evidence limitations"):
        for limitation in report["limitations"]:
            st.write(f"- {limitation}")


def verdict_class(verdict: str) -> str:
    """Map a security verdict to its visual style."""
    return {
        "pass": "ep-verdict-pass",
        "fail": "ep-verdict-fail",
        "inconclusive": "ep-verdict-inconclusive",
    }.get(verdict, "ep-verdict-inconclusive")


def render_comparison_card(case: dict, *, guarded: bool) -> None:
    """Display actual before-and-after observations."""

    before = case["before"]
    after = case["after"]

    before_state = escape(before["observed"]["state"].upper())
    after_state = escape(after["observed"]["state"].upper())

    verdict = after["verdict"]
    verdict_text = escape(verdict.upper())

    style = verdict_class(verdict)
    before_style = verdict_class(before["verdict"])

    border_style = {
        "pass": "ep-comparison-pass",
        "fail": "ep-comparison-fail",
    }.get(verdict, "")

    if guarded:
        label = "02 / PROTECTED"
        title = "With Restore Guard"
    else:
        label = "01 / UNPROTECTED"
        title = "Without Restore Guard"

    reason = escape(case["restore_result"]["reason"])

    st.markdown(
        f"""
        <div class="ep-comparison {border_style}">
            <div class="ep-comparison-label {style}">
                {label}
            </div>
            <div class="ep-comparison-title">
                {title}
            </div>
            <div class="ep-comparison-verdict {style}">
                {verdict_text}
            </div>
            <div class="ep-state-box">
                <div class="ep-state-label">
                    Alice / Before restoration
                </div>
                <div class="ep-state-value {before_style}">
                    {before_state}
                </div>
            </div>
            <div class="ep-state-arrow">↓</div>
            <div class="ep-state-box">
                <div class="ep-state-label">
                    Alice / After restore attempt
                </div>
                <div class="ep-state-value {style}">
                    {after_state}
                </div>
            </div>
            <div class="ep-comparison-description">
                {reason}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_restore_guard() -> None:
    """Execute and display the guarded restoration experiment."""

    # st.caption("Workspace / Restore Guard")
    # st.title("Restore Guard")
    hero_uri = asset_uri("hero.svg")

    st.markdown(
        f"""
        <div class="ep-hero">
            <div class="ep-hero-content">
                <div class="ep-eyebrow">
                    02 / RESTORATION SECURITY
                </div>
                <div class="ep-hero-title">
                    Restore with <span>confidence.</span>
                </div>
                <div class="ep-hero-description">
                    Validate isolated backup candidates
                    against recorded deletion policies
                    before activation.
                </div>
            </div>
            <div class="ep-hero-art">
                <img src="{hero_uri}" alt="Restore Guard shield">
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="ep-section-label">01 / Experiment configuration</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        col1, col2 = st.columns(2)

        with col1:
            st.caption("Restore policy")
            st.write("**Strict Absence**")

        with col2:
            st.caption("Execution mode")
            st.write("**Isolated comparison**")

        st.caption(
            "Two independent SQLite environments. "
            "Identical lifecycle operations. Synthetic data only."
        )

        run_experiment = st.button(
            "Run comparison experiment",
            icon=":material/play_arrow:",
            type="primary",
            use_container_width=True,
            key="execute_guard_comparison",
        )

    if run_experiment:
        st.session_state.pop("guard_report", None)

        with st.spinner("Executing restoration comparison..."):
            try:
                report = run_comparison()
                st.session_state["guard_report"] = report
            except Exception as error:  # noqa: BLE001
                st.error(f"Experiment failed: {type(error).__name__}")

    report = st.session_state.get("guard_report")

    if report is None:
        st.info(
            "Run the comparison experiment to inspect "
            "guarded and unguarded restoration behavior."
        )
        return

    baseline = report["baseline"]
    protected = report["protected"]
    restore_result = protected["restore_result"]

    # Side-by-side comparison
    st.markdown(
        '<div class="ep-section-label">02 / Comparison results</div>',
        unsafe_allow_html=True,
    )

    st.subheader("Without Guard vs. With Guard")

    left, right = st.columns(2)

    with left:
        render_comparison_card(baseline, guarded=False)

    with right:
        render_comparison_card(protected, guarded=True)

    st.caption("Card verdicts describe Alice's record state after the restore attempt.")

    # Controller decision
    decision = restore_result["decision"]
    cleanup_error = restore_result["cleanup_error"]

    demonstrated = (
        baseline["before"]["verdict"] == "pass"
        and baseline["after"]["verdict"] == "fail"
        and baseline["after"]["observed"]["state"] == "inaccessible"
        and baseline["other_user"]["verdict"] == "pass"
        and protected["before"]["verdict"] == "pass"
        and protected["after"]["verdict"] == "pass"
        and protected["after"]["observed"]["state"] == "absent"
        and protected["other_user"]["verdict"] == "pass"
        and decision == "blocked"
        and not cleanup_error
    )

    decision_style = "ep-verdict-pass" if demonstrated else "ep-verdict-inconclusive"

    decision_text = escape(decision.upper())
    reason = escape(restore_result["reason"])
    policy = escape(restore_result["policy"])

    st.markdown(
        f"""
        <div class="ep-guard-decision">
            <div class="ep-eyebrow">
                RESTORE CONTROLLER DECISION
            </div>
            <div class="ep-decision-value {decision_style}">
                {decision_text}
            </div>
            <div class="ep-comparison-description">
                {reason}
            </div>
            <div class="ep-comparison-description">
                Policy: {policy}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if demonstrated:
        st.success(
            "Protection demonstrated: the unsafe restoration "
            "candidate was blocked, Alice remained absent, "
            "and Bob remained accessible."
        )
    else:
        st.warning(
            "The expected protection outcome was not fully "
            "demonstrated. Inspect the evidence below."
        )

    if cleanup_error:
        st.error("Candidate cleanup reported an error.")

    # Independent verification
    st.markdown(
        '<div class="ep-section-label">03 / Independent verification</div>',
        unsafe_allow_html=True,
    )

    checks = [
        ("Deletion before restore", "before"),
        ("Deletion after restore attempt", "after"),
        ("Other user accessibility", "other_user"),
    ]

    rows = []

    for label, key in checks:
        baseline_verdict = baseline[key]["verdict"]
        protected_verdict = protected[key]["verdict"]

        baseline_style = verdict_class(baseline_verdict)
        protected_style = verdict_class(protected_verdict)

        rows.append(
            f"""
            <div class="ep-verification-row">
                <div>{escape(label)}</div>
                <div class="ep-verification-value {baseline_style}">
                    {escape(baseline_verdict.upper())}
                </div>
                <div class="ep-verification-value {protected_style}">
                    {escape(protected_verdict.upper())}
                </div>
            </div>
            """
        )

    rows_html = "".join(rows)

    st.markdown(
        f"""
        <div class="ep-verification-table">
            <div class="ep-verification-row ep-verification-header">
                <div>Security property</div>
                <div class="ep-verification-value">Without Guard</div>
                <div class="ep-verification-value">With Guard</div>
            </div>
            {rows_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Candidate validation evidence
    st.subheader("Candidate policy validation")

    for check in restore_result["checks"]:
        with st.container(border=True):
            st.write(f"**{check['check_id']}**")

            expected, observed, verdict = st.columns(3)

            expected.caption("Expected state")
            expected.write(check["expected"].upper())

            observed.caption("Candidate state")
            observed.write(check["observed"]["state"].upper())

            verdict.caption("Candidate verdict")
            verdict.write(check["verdict"].upper())

            st.caption(check["message"])

    st.caption(
        "A failed candidate policy check is distinct from a failed protection outcome."
    )

    with st.expander("Restore controller details"):
        st.json(restore_result)

    # Evidence
    st.markdown(
        '<div class="ep-section-label">04 / Experiment evidence</div>',
        unsafe_allow_html=True,
    )

    st.caption(f"Run ID: {report['run_id']}")

    download_col, evidence_col = st.columns(2)

    with download_col:
        st.download_button(
            "Download comparison evidence",
            data=json.dumps(
                report,
                indent=2,
                ensure_ascii=False,
            ),
            file_name=f"guard-{report['run_id']}.json",
            mime="application/json",
            icon=":material/download:",
            use_container_width=True,
        )

    with evidence_col:
        st.button(
            "Open Evidence Explorer",
            icon=":material/description:",
            key="guard_open_evidence",
            use_container_width=True,
            on_click=navigate,
            args=("Evidence Explorer",),
        )

    with st.expander("Raw comparison evidence"):
        st.json(report)

    with st.expander("Research limitations"):
        for limitation in report["limitations"]:
            st.write(f"- {limitation}")


def render_evidence_summary(
    report: dict,
    *,
    is_guard: bool,
) -> None:
    """Display a structured summary of an experiment report."""

    if is_guard:
        baseline = report["baseline"]
        protected = report["protected"]

        rows = []

        for label, case in (
            ("Without Restore Guard", baseline),
            ("With Restore Guard", protected),
        ):
            rows.append(
                {
                    "Environment": label,
                    "Before": case["before"]["observed"]["state"].upper(),
                    "After": case["after"]["observed"]["state"].upper(),
                    "Verdict": case["after"]["verdict"].upper(),
                    "Other user": case["other_user"]["verdict"].upper(),
                }
            )

        st.dataframe(
            rows,
            hide_index=True,
            use_container_width=True,
        )

        decision = protected["restore_result"]["decision"]

        st.write(f"**Controller decision:** {decision.upper()}")

        st.caption(
            "Verdicts describe observed record states within the controlled experiment."
        )

    else:
        summary = report["summary"]

        total, passed, failed, inconclusive = st.columns(4)

        total.metric("Total", f"{summary['total']:02d}")
        passed.metric("Passed", f"{summary['pass']:02d}")
        failed.metric("Failed", f"{summary['fail']:02d}")
        inconclusive.metric(
            "Inconclusive",
            f"{summary['inconclusive']:02d}",
        )

        verdict_filter = st.selectbox(
            "Filter scenarios by verdict",
            options=["ALL", "PASS", "FAIL", "INCONCLUSIVE"],
            key="evidence_verdict_filter",
        )

        rows = [
            {
                "ID": scenario["test_id"],
                "Scenario": scenario["name"],
                "Verdict": scenario["verdict"].upper(),
                "Checks": len(scenario["checks"]),
            }
            for scenario in report["scenarios"]
            if verdict_filter == "ALL" or scenario["verdict"].upper() == verdict_filter
        ]

        if rows:
            st.dataframe(
                rows,
                hide_index=True,
                use_container_width=True,
            )
        else:
            st.info("No scenarios match the selected verdict.")


def render_evidence_explorer() -> None:
    """Inspect and export evidence from the current session."""
    st.caption("Workspace / Evidence Explorer")
    st.title("Evidence Explorer")
    hero_uri = asset_uri("evidence.svg")

    st.markdown(
        f"""
        <div class="ep-hero">
            <div class="ep-hero-content">
                <div class="ep-eyebrow">
                    03 / SECURITY EVIDENCE
                </div>
                <div class="ep-hero-title">
                    Evidence, <span>not assumptions.</span>
                </div>
                <div class="ep-hero-description">
                    Inspect independent observations,
                    explore security verdicts and export
                    machine-readable experiment reports.
                </div>
            </div>
            <div class="ep-hero-art">
                <img src="{hero_uri}" alt="Pixel evidence document">
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    security_report = st.session_state.get("security_report")
    guard_report = st.session_state.get("guard_report")

    reports = {}

    if security_report is not None:
        reports["Security Testing Report"] = security_report

    if guard_report is not None:
        reports["Restore Guard Comparison"] = guard_report

    scenario_count = (
        security_report["summary"]["total"] if security_report is not None else 0
    )

    # Evidence statistics
    col1, col2, col3 = st.columns(3)

    col1.metric("Available Reports", f"{len(reports):02d}")
    col2.metric("Security Scenarios", f"{scenario_count:02d}")
    col3.metric(
        "Guard Comparisons",
        "01" if guard_report is not None else "00",
    )

    st.caption("Latest experiment reports in the current browser session.")

    # Evidence library
    st.markdown(
        '<div class="ep-section-label">01 / Evidence library</div>',
        unsafe_allow_html=True,
    )

    if not reports:
        st.markdown(
            """
            <div class="ep-evidence-empty">
                <strong>No evidence available</strong>
                <p>
                    Execute a security test suite or restore
                    comparison to generate experiment evidence.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        left, right = st.columns(2)

        with left:
            st.button(
                "Open Security Testing",
                key="empty_evidence_testing",
                use_container_width=True,
                on_click=navigate,
                args=("Security Testing",),
            )

        with right:
            st.button(
                "Open Restore Guard",
                key="empty_evidence_guard",
                use_container_width=True,
                on_click=navigate,
                args=("Restore Guard",),
            )

        return

    selected = st.radio(
        "Select an experiment report",
        options=list(reports),
        key="selected_evidence_report",
    )

    report = reports[selected]
    is_guard = selected == "Restore Guard Comparison"

    report_type = "RESTORE GUARD COMPARISON" if is_guard else "SECURITY TEST SUITE"

    run_id = escape(str(report["run_id"]))
    schema_version = escape(str(report["schema_version"]))

    st.markdown(
        f"""
        <div class="ep-evidence-card">
            <div class="ep-evidence-type">
                {report_type}
            </div>
            <div class="ep-evidence-title">
                {escape(selected)}
            </div>
            <div class="ep-evidence-meta">
                RUN ID: {run_id}
            </div>
            <div class="ep-evidence-meta">
                SCHEMA VERSION: {schema_version}
            </div>
            <div class="ep-evidence-meta">
                FORMAT: JSON
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Report inspector
    st.markdown(
        '<div class="ep-section-label">02 / Report inspector</div>',
        unsafe_allow_html=True,
    )

    summary_tab, json_tab, limitations_tab = st.tabs(
        ["Summary", "Raw JSON", "Limitations"]
    )

    with summary_tab:
        render_evidence_summary(
            report,
            is_guard=is_guard,
        )

        if "timestamp" in report:
            st.caption(f"Executed at: {report['timestamp']}")

    with json_tab:
        st.caption("Structured evidence generated by the experiment.")
        st.json(report, expanded=False)

    with limitations_tab:
        st.subheader("Research boundaries")

        for limitation in report.get("limitations", []):
            st.write(f"- {limitation}")

        st.markdown(
            """
            <div class="ep-report-note">
                Evidence describes observations within a
                controlled synthetic experiment. It does not
                establish permanent data erasure or guarantee
                production security.
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Export
    st.markdown(
        '<div class="ep-section-label">03 / Export evidence</div>',
        unsafe_allow_html=True,
    )

    json_data = json.dumps(
        report,
        indent=2,
        ensure_ascii=False,
    )

    prefix = "guard" if is_guard else "security"

    st.download_button(
        "Download JSON Evidence",
        data=json_data,
        file_name=f"{prefix}-{report['run_id']}.json",
        mime="application/json",
        icon=":material/download:",
        type="primary",
        use_container_width=True,
        key="explorer_download",
    )

    st.caption(f"JSON document size: {len(json_data.encode('utf-8')):,} bytes")

    st.divider()

    st.caption(
        "Session-based evidence storage. Download reports "
        "before closing or resetting the browser session."
    )


def render_metric_card(
    label: str,
    value: int,
    tone: str = "neutral",
) -> None:
    """Render a metric with a semantic color."""

    color_class = {
        "neutral": "ep-neutral",
        "pass": "ep-pass",
        "fail": "ep-fail",
        "inconclusive": "ep-inconclusive",
    }.get(tone, "ep-neutral")

    st.markdown(
        f"""
        <div class="ep-metric-card">
            <div class="ep-metric-label">
                {escape(label)}
            </div>
            <div class="ep-metric-value {color_class}">
                {value:02d}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_security_metrics(summary: dict) -> None:
    """Render the shared security result metrics."""

    metrics = [
        ("Total", summary["total"], "neutral"),
        ("Passed", summary["pass"], "pass"),
        ("Failed", summary["fail"], "fail"),
        (
            "Inconclusive",
            summary["inconclusive"],
            "inconclusive",
        ),
    ]

    columns = st.columns(4)

    for column, (label, value, tone) in zip(
        columns,
        metrics,
        strict=True,
    ):
        with column:
            render_metric_card(label, value, tone)


def main() -> None:
    load_css()

    page = render_sidebar()

    st.caption(f"Workspace / {page}")

    st.title(page)

    if page == "Overview":
        render_overview()

    elif page == "Security Testing":
        render_security_testing()

    elif page == "Restore Guard":
        render_restore_guard()

    elif page == "Evidence Explorer":
        render_evidence_explorer()

    else:
        st.info("This page is under development.")

    st.divider()

    st.caption(
        "EraseProof — Experimental research prototype. "
        "Not intended for production security enforcement."
    )


if __name__ == "__main__":
    main()
