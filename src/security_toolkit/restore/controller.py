"""Fail-closed restore orchestration."""

from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from typing import Protocol

from security_toolkit.core.models import (
    CheckResult,
    Verdict,
)
from security_toolkit.core.oracle import TestOracle
from security_toolkit.restore.guard import GuardAdapter
from security_toolkit.restore.policy import RestorePolicy


class DeletionSource(Protocol):
    def deleted_subjects(self) -> tuple[str, ...]: ...


class RestoreDecision(str, Enum):
    ACTIVATED = "activated"
    BLOCKED = "blocked"
    ERROR = "error"


@dataclass(frozen=True)
class RestoreResult:
    backup_id: str
    candidate_id: str | None
    decision: RestoreDecision
    policy: str
    checks: tuple[CheckResult, ...]
    reason: str
    cleanup_error: bool = False


class RestoreController:
    def __init__(
        self,
        adapter: GuardAdapter,
        oracle: TestOracle,
        ledger: DeletionSource,
        register_candidate: Callable[[str], str],
        validate_candidate: Callable[[str], bool],
        policy: RestorePolicy | None = None,
    ):
        self.adapter = adapter
        self.oracle = oracle
        self.ledger = ledger
        self.register_candidate = register_candidate
        self.validate_candidate = validate_candidate
        self.policy = policy or RestorePolicy()

    def restore(self, backup_id: str) -> RestoreResult:
        candidate_id = None
        checks: list[CheckResult] = []
        decision = RestoreDecision.ERROR
        reason = "Restore did not complete."
        cleanup_error = False

        try:
            subjects = self.ledger.deleted_subjects()
            allowed = self.policy.allowed_states()

            candidate_id = self.adapter.restore_isolated(backup_id)

            if not self.validate_candidate(candidate_id):
                decision = RestoreDecision.BLOCKED
                reason = "Candidate integrity check failed."

            else:
                target = self.register_candidate(candidate_id)

                for subject_id in subjects:
                    checks.append(
                        self.oracle.verify(
                            check_id="restore_deletion_policy",
                            subject_id=subject_id,
                            target=target,
                            expected=allowed,
                        )
                    )

                if any(check.verdict != Verdict.PASS for check in checks):
                    decision = RestoreDecision.BLOCKED
                    reason = "Deletion policy validation failed."

                elif subjects != self.ledger.deleted_subjects():
                    decision = RestoreDecision.BLOCKED
                    reason = "Deletion policy changed during restore."

                else:
                    self.adapter.activate_candidate(candidate_id)

                    decision = RestoreDecision.ACTIVATED
                    reason = "Candidate passed restore policy checks."

        except Exception as error:  # noqa: BLE001
            decision = RestoreDecision.ERROR
            reason = f"Restore operation failed: {type(error).__name__}"

        finally:
            if candidate_id is not None:
                try:
                    self.adapter.discard_candidate(candidate_id)
                except Exception:  # noqa: BLE001
                    cleanup_error = True

        return RestoreResult(
            backup_id=backup_id,
            candidate_id=candidate_id,
            decision=decision,
            policy=self.policy.mode.value,
            checks=tuple(checks),
            reason=reason,
            cleanup_error=cleanup_error,
        )
