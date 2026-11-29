import pytest

from security_toolkit.adapters.sqlite import SQLiteAdapter
from security_toolkit.core.models import DataState
from security_toolkit.core.oracle import TestOracle as SecurityOracle
from security_toolkit.reference.observer import SQLiteStateObserver
from security_toolkit.restore.controller import (
    RestoreController,
    RestoreDecision,
)
from security_toolkit.restore.experiment import run_comparison
from security_toolkit.restore.ledger import DeletionLedger
from security_toolkit.restore.policy import PolicyMode, RestorePolicy


@pytest.fixture
def adapter(tmp_path):
    return SQLiteAdapter(tmp_path)


@pytest.fixture
def observer(adapter):
    return SQLiteStateObserver(
        targets={"active": adapter.database_path},
        key_store_path=adapter.key_store_path,
    )


def make_controller(adapter, observer, policy=None):
    def register_candidate(candidate_id):
        observer.targets[candidate_id] = adapter.candidates[candidate_id]
        return candidate_id

    return RestoreController(
        adapter=adapter,
        oracle=SecurityOracle(observer),
        ledger=adapter.ledger,
        register_candidate=register_candidate,
        validate_candidate=adapter.validate_candidate,
        policy=policy,
    )


def prepare_old_backup(adapter):
    adapter.create_data("alice", b"Alice data")
    adapter.create_data("bob", b"Bob data")

    backup_id = adapter.create_backup()

    adapter.delete_data("alice")

    return backup_id


def test_deletion_is_recorded(adapter):
    adapter.create_data("alice", b"Alice data")
    adapter.delete_data("alice")

    assert adapter.ledger.is_deleted("alice")


def test_ledger_is_persistent(adapter):
    adapter.create_data("alice", b"Alice data")
    adapter.delete_data("alice")

    reopened = DeletionLedger(adapter.ledger.path)

    assert reopened.deleted_subjects() == ("alice",)


def test_duplicate_deletion_is_idempotent(adapter):
    adapter.create_data("alice", b"Alice data")

    adapter.delete_data("alice")
    adapter.delete_data("alice")

    assert adapter.ledger.deleted_subjects() == ("alice",)


def test_deleted_subject_cannot_be_reused(adapter):
    adapter.create_data("alice", b"Alice data")
    adapter.delete_data("alice")

    with pytest.raises(ValueError, match="cannot be reused"):
        adapter.create_data("alice", b"New data")


def test_unsafe_restore_is_blocked(adapter, observer):
    backup_id = prepare_old_backup(adapter)

    controller = make_controller(adapter, observer)
    result = controller.restore(backup_id)

    assert result.decision == RestoreDecision.BLOCKED
    assert observer.observe("alice", "active").state == DataState.ABSENT
    assert adapter.read_data("bob") == b"Bob data"
    assert not adapter.candidates
    assert not result.cleanup_error


def test_safe_restore_is_activated(adapter, observer):
    adapter.create_data("alice", b"Alice data")
    adapter.create_data("bob", b"Bob data")

    adapter.delete_data("alice")
    backup_id = adapter.create_backup()

    controller = make_controller(adapter, observer)
    result = controller.restore(backup_id)

    assert result.decision == RestoreDecision.ACTIVATED
    assert observer.observe("alice", "active").state == DataState.ABSENT
    assert adapter.read_data("bob") == b"Bob data"
    assert not adapter.candidates


def test_confidentiality_policy_allows_ciphertext(adapter, observer):
    backup_id = prepare_old_backup(adapter)

    policy = RestorePolicy(mode=PolicyMode.CONFIDENTIALITY_ONLY)

    controller = make_controller(adapter, observer, policy)
    result = controller.restore(backup_id)

    assert result.decision == RestoreDecision.ACTIVATED

    assert observer.observe("alice", "active").state == DataState.INACCESSIBLE


def test_unknown_observation_blocks_restore(adapter, observer):
    backup_id = prepare_old_backup(adapter)

    controller = make_controller(adapter, observer)

    # Register an observation target that does not exist.
    controller.register_candidate = lambda candidate_id: "missing-target"

    result = controller.restore(backup_id)

    assert result.decision == RestoreDecision.BLOCKED
    assert observer.observe("alice", "active").state == DataState.ABSENT
    assert not adapter.candidates


def test_missing_ledger_blocks_restore(adapter, observer):
    backup_id = prepare_old_backup(adapter)

    adapter.ledger.path.unlink()

    controller = make_controller(adapter, observer)
    result = controller.restore(backup_id)

    assert result.decision == RestoreDecision.ERROR
    assert observer.observe("alice", "active").state == DataState.ABSENT
    assert not adapter.ledger.path.exists()


def test_invalid_backup_returns_error(adapter, observer):
    controller = make_controller(adapter, observer)

    result = controller.restore("nonexistent-backup")

    assert result.decision == RestoreDecision.ERROR
    assert not adapter.candidates


def test_invalid_candidate_is_blocked(adapter, observer):
    backup_id = adapter.create_backup()

    controller = make_controller(adapter, observer)
    controller.validate_candidate = lambda candidate_id: False

    result = controller.restore(backup_id)

    assert result.decision == RestoreDecision.BLOCKED
    assert not adapter.candidates


def test_activation_not_called_for_unsafe_candidate(adapter, observer, monkeypatch):
    backup_id = prepare_old_backup(adapter)
    calls = []

    def track_activation(candidate_id):
        calls.append(candidate_id)

    monkeypatch.setattr(
        adapter,
        "activate_candidate",
        track_activation,
    )

    controller = make_controller(adapter, observer)
    result = controller.restore(backup_id)

    assert result.decision == RestoreDecision.BLOCKED
    assert calls == []


def test_guard_comparison():
    report = run_comparison()

    baseline = report["baseline"]
    protected = report["protected"]

    assert baseline["after"]["verdict"] == "fail"
    assert protected["after"]["verdict"] == "pass"

    assert protected["restore_result"]["decision"] == "blocked"

    assert baseline["other_user"]["verdict"] == "pass"
    assert protected["other_user"]["verdict"] == "pass"
