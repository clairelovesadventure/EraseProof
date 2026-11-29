"""Controlled comparison of guarded and unguarded restoration."""

from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from security_toolkit.adapters.sqlite import SQLiteAdapter
from security_toolkit.core.models import DataState
from security_toolkit.core.oracle import TestOracle
from security_toolkit.reference.observer import SQLiteStateObserver
from security_toolkit.restore.controller import RestoreController


def prepare_environment(adapter: SQLiteAdapter) -> str:
    adapter.create_data("synthetic-alice", b"Alice data")
    adapter.create_data("synthetic-bob", b"Bob data")

    backup_id = adapter.create_backup()

    adapter.delete_data("synthetic-alice")

    return backup_id


def run_case(*, guarded: bool) -> dict:
    with TemporaryDirectory(prefix="eraseproof-guard-") as directory:
        adapter = SQLiteAdapter(Path(directory))
        backup_id = prepare_environment(adapter)

        observer = SQLiteStateObserver(
            targets={"active": adapter.database_path},
            key_store_path=adapter.key_store_path,
        )

        oracle = TestOracle(observer)

        def register_candidate(candidate_id: str) -> str:
            observer.targets[candidate_id] = adapter.candidates[candidate_id]
            return candidate_id

        before = oracle.verify(
            check_id="before_restore",
            subject_id="synthetic-alice",
            target="active",
            expected={DataState.ABSENT},
        )

        if guarded:
            controller = RestoreController(
                adapter=adapter,
                oracle=oracle,
                ledger=adapter.ledger,
                register_candidate=register_candidate,
                validate_candidate=adapter.validate_candidate,
            )

            result = controller.restore(backup_id)
            restore_result = asdict(result)

        else:
            adapter.restore_backup(backup_id)

            restore_result = {
                "decision": "unguarded_restore",
                "reason": "Direct restoration without policy validation.",
            }

        after = oracle.verify(
            check_id="after_restore",
            subject_id="synthetic-alice",
            target="active",
            expected={DataState.ABSENT},
        )

        other_user = oracle.verify(
            check_id="other_user_preserved",
            subject_id="synthetic-bob",
            target="active",
            expected={DataState.ACCESSIBLE},
        )

        return {
            "guarded": guarded,
            "restore_result": restore_result,
            "before": asdict(before),
            "after": asdict(after),
            "other_user": asdict(other_user),
        }


def run_comparison() -> dict:
    return {
        "schema_version": "0.1.0",
        "report_type": "restore_guard_comparison",
        "run_id": str(uuid4()),
        "baseline": run_case(guarded=False),
        "protected": run_case(guarded=True),
        "limitations": [
            "Synthetic SQLite test environments only.",
            "Sequential execution only.",
            "Strict record-absence policy.",
            "Not proof of permanent data erasure.",
            "No guarantee against concurrent or malicious modification.",
        ],
    }
