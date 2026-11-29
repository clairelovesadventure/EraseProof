"""Reusable data lifecycle security scenarios."""

from security_toolkit.core.models import (
    CheckResult,
    DataState,
    Observation,
    Verdict,
)
from security_toolkit.restore.guard import GuardAdapter
from security_toolkit.scenarios.base import (
    ScenarioContext,
    SecurityScenario,
)

ALICE = "synthetic-alice"
BOB = "synthetic-bob"

ALICE_DATA = b"Synthetic private data for Alice"
BOB_DATA = b"Synthetic private data for Bob"


def verify(
    context: ScenarioContext,
    check_id: str,
    subject_id: str,
    expected: set[DataState],
    target: str | None = None,
) -> CheckResult:
    return context.oracle.verify(
        check_id=check_id,
        subject_id=subject_id,
        target=target or context.active_target,
        expected=expected,
    )


def inconclusive(
    check_id: str,
    message: str,
) -> CheckResult:
    return CheckResult(
        check_id=check_id,
        verdict=Verdict.INCONCLUSIVE,
        expected="Supported and verifiable operation",
        observed=Observation(
            subject_id=ALICE,
            state=DataState.UNKNOWN,
            source="scenario",
            scope="unsupported",
        ),
        message=message,
    )


class DataAccessibility(SecurityScenario):
    test_id = "S01"
    name = "Data Accessibility"

    def run(self, context: ScenarioContext) -> list[CheckResult]:
        context.adapter.create_data(ALICE, ALICE_DATA)

        return [
            verify(
                context,
                "created_data_accessible",
                ALICE,
                {DataState.ACCESSIBLE},
            )
        ]


class DeletionEffectiveness(SecurityScenario):
    test_id = "S02"
    name = "Deletion Effectiveness"

    def run(self, context: ScenarioContext) -> list[CheckResult]:
        context.adapter.create_data(ALICE, ALICE_DATA)

        before = verify(
            context,
            "before_deletion",
            ALICE,
            {DataState.ACCESSIBLE},
        )

        if before.verdict != Verdict.PASS:
            return [before]

        context.adapter.delete_data(ALICE)

        after = verify(
            context,
            "after_deletion",
            ALICE,
            {DataState.ABSENT},
        )

        return [before, after]


class UserIsolation(SecurityScenario):
    test_id = "S03"
    name = "User Isolation"

    def run(self, context: ScenarioContext) -> list[CheckResult]:
        context.adapter.create_data(ALICE, ALICE_DATA)
        context.adapter.create_data(BOB, BOB_DATA)

        before = [
            verify(
                context,
                "alice_before_deletion",
                ALICE,
                {DataState.ACCESSIBLE},
            ),
            verify(
                context,
                "bob_before_deletion",
                BOB,
                {DataState.ACCESSIBLE},
            ),
        ]

        if any(r.verdict != Verdict.PASS for r in before):
            return before

        context.adapter.delete_data(ALICE)

        return [
            *before,
            verify(
                context,
                "alice_deleted",
                ALICE,
                {DataState.ABSENT},
            ),
            verify(
                context,
                "bob_remains_accessible",
                BOB,
                {DataState.ACCESSIBLE},
            ),
        ]


class BackupNonInterference(SecurityScenario):
    test_id = "S04"
    name = "Backup Non-interference"

    def run(self, context: ScenarioContext) -> list[CheckResult]:
        context.adapter.create_data(ALICE, ALICE_DATA)

        before = verify(
            context,
            "before_backup",
            ALICE,
            {DataState.ACCESSIBLE},
        )

        if before.verdict != Verdict.PASS:
            return [before]

        context.adapter.create_backup()

        after = verify(
            context,
            "after_backup",
            ALICE,
            {DataState.ACCESSIBLE},
        )

        return [before, after]


class PostRestoreConfidentiality(SecurityScenario):
    test_id = "S05"
    name = "Post-restore Confidentiality"

    def run(self, context: ScenarioContext) -> list[CheckResult]:
        context.adapter.create_data(ALICE, ALICE_DATA)

        before = verify(
            context,
            "before_backup",
            ALICE,
            {DataState.ACCESSIBLE},
        )

        if before.verdict != Verdict.PASS:
            return [before]

        backup_id = context.adapter.create_backup()
        context.adapter.delete_data(ALICE)

        deleted = verify(
            context,
            "before_restore",
            ALICE,
            {DataState.ABSENT},
        )

        if deleted.verdict != Verdict.PASS:
            return [before, deleted]

        context.adapter.restore_backup(backup_id)

        restored = verify(
            context,
            "deleted_data_not_readable",
            ALICE,
            {DataState.ABSENT, DataState.INACCESSIBLE},
        )

        return [before, deleted, restored]


class RecordResurrection(SecurityScenario):
    test_id = "S06"
    name = "Record Resurrection"

    def run(self, context: ScenarioContext) -> list[CheckResult]:
        context.adapter.create_data(ALICE, ALICE_DATA)

        before = verify(
            context,
            "before_backup",
            ALICE,
            {DataState.ACCESSIBLE},
        )

        if before.verdict != Verdict.PASS:
            return [before]

        backup_id = context.adapter.create_backup()
        context.adapter.delete_data(ALICE)

        deleted = verify(
            context,
            "before_restore",
            ALICE,
            {DataState.ABSENT},
        )

        if deleted.verdict != Verdict.PASS:
            return [before, deleted]

        context.adapter.restore_backup(backup_id)

        restored = verify(
            context,
            "deleted_record_remains_absent",
            ALICE,
            {DataState.ABSENT},
        )

        return [before, deleted, restored]


class IsolatedRestoreSafety(SecurityScenario):
    test_id = "S07"
    name = "Isolated Restore Safety"

    def run(self, context: ScenarioContext) -> list[CheckResult]:
        adapter = context.adapter

        if not isinstance(adapter, GuardAdapter):
            return [
                inconclusive(
                    "guard_capability",
                    "Guard Adapter is not supported.",
                )
            ]

        if context.register_candidate is None:
            return [
                inconclusive(
                    "candidate_observation",
                    "Candidate observation is not supported.",
                )
            ]

        adapter.create_data(ALICE, ALICE_DATA)

        before = verify(
            context,
            "before_backup",
            ALICE,
            {DataState.ACCESSIBLE},
        )

        if before.verdict != Verdict.PASS:
            return [before]

        backup_id = adapter.create_backup()
        adapter.delete_data(ALICE)

        deleted = verify(
            context,
            "before_isolated_restore",
            ALICE,
            {DataState.ABSENT},
        )

        if deleted.verdict != Verdict.PASS:
            return [before, deleted]

        candidate_id = adapter.restore_isolated(backup_id)

        try:
            target = context.register_candidate(candidate_id)

            candidate = verify(
                context,
                "candidate_contains_old_record",
                ALICE,
                {DataState.INACCESSIBLE, DataState.ACCESSIBLE},
                target=target,
            )

            active = verify(
                context,
                "active_database_unchanged",
                ALICE,
                {DataState.ABSENT},
            )

            return [before, deleted, candidate, active]

        finally:
            adapter.discard_candidate(candidate_id)


DEFAULT_SCENARIOS = (
    DataAccessibility,
    DeletionEffectiveness,
    UserIsolation,
    BackupNonInterference,
    PostRestoreConfidentiality,
    RecordResurrection,
    IsolatedRestoreSafety,
)
