"""Command-line entry point for EraseProof."""

import argparse
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from security_toolkit.adapters.sqlite import SQLiteAdapter
from security_toolkit.core.oracle import TestOracle
from security_toolkit.core.runner import SecurityRunner
from security_toolkit.evidence.writer import write_evidence
from security_toolkit.reference.observer import SQLiteStateObserver
from security_toolkit.scenarios.base import ScenarioContext
from security_toolkit.scenarios.lifecycle import DEFAULT_SCENARIOS


@contextmanager
def sqlite_context() -> Iterator[ScenarioContext]:
    """Create a fresh SQLite test environment."""

    with TemporaryDirectory(prefix="eraseproof-") as directory:
        adapter = SQLiteAdapter(Path(directory))

        observer = SQLiteStateObserver(
            targets={"active": adapter.database_path},
            key_store_path=adapter.key_store_path,
        )

        def register_candidate(candidate_id: str) -> str:
            observer.targets[candidate_id] = adapter.candidates[candidate_id]
            return candidate_id

        yield ScenarioContext(
            adapter=adapter,
            oracle=TestOracle(observer),
            active_target="active",
            register_candidate=register_candidate,
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="EraseProof security testing toolkit")

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("evidence-output"),
        help="Directory for JSON evidence reports",
    )

    args = parser.parse_args()

    runner = SecurityRunner(
        adapter_name="sqlite",
        context_factory=sqlite_context,
    )

    report = runner.run(scenario() for scenario in DEFAULT_SCENARIOS)

    path = write_evidence(report, args.output)

    print("\nEraseProof Security Test Report")
    print("=" * 50)

    for scenario in report.scenarios:
        print(
            f"{scenario.test_id} {scenario.name:<32} {scenario.verdict.value.upper()}"
        )

    summary = report.to_dict()["summary"]

    print("=" * 50)
    print(f"Total:        {summary['total']}")
    print(f"Passed:       {summary['pass']}")
    print(f"Failed:       {summary['fail']}")
    print(f"Inconclusive: {summary['inconclusive']}")
    print(f"\nEvidence: {path}")

    if summary["fail"]:
        return 1

    if summary["inconclusive"] or not summary["total"]:
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
