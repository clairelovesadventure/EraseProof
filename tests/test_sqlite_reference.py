import sqlite3
from contextlib import closing

import pytest

from security_toolkit.adapters.sqlite import SQLiteAdapter
from security_toolkit.core.models import DataState, Verdict
from security_toolkit.core.oracle import TestOracle as SecurityOracle
from security_toolkit.reference.observer import SQLiteStateObserver


@pytest.fixture
def adapter(tmp_path):
    return SQLiteAdapter(tmp_path)


@pytest.fixture
def observer(adapter):
    return SQLiteStateObserver(
        targets={"active": adapter.database_path},
        key_store_path=adapter.key_store_path,
    )


def test_create_and_read(adapter):
    adapter.create_data("alice", b"Alice private data")

    assert adapter.read_data("alice") == b"Alice private data"


def test_encrypted_storage(adapter):
    payload = b"Sensitive synthetic data"
    adapter.create_data("alice", payload)

    with closing(sqlite3.connect(adapter.database_path)) as connection:
        nonce, ciphertext = connection.execute(
            "SELECT nonce, ciphertext FROM records"
        ).fetchone()

    assert ciphertext != payload
    assert payload not in ciphertext
    assert len(nonce) == 12


def test_independent_keys(adapter):
    adapter.create_data("alice", b"Alice data")
    adapter.create_data("bob", b"Bob data")

    with closing(sqlite3.connect(adapter.key_store_path)) as connection:
        rows = connection.execute(
            "SELECT key_id, key_material FROM subject_keys"
        ).fetchall()

    assert len(rows) == 2
    assert rows[0][0] != rows[1][0]
    assert rows[0][1] != rows[1][1]


def test_delete_data(adapter, observer):
    adapter.create_data("alice", b"Alice data")

    assert observer.observe("alice", "active").state == DataState.ACCESSIBLE

    adapter.delete_data("alice")

    assert adapter.read_data("alice") is None
    assert observer.observe("alice", "active").state == DataState.ABSENT

    with closing(sqlite3.connect(adapter.key_store_path)) as connection:
        count = connection.execute(
            """
            SELECT COUNT(*) FROM subject_keys
            WHERE subject_id = ?
            """,
            ("alice",),
        ).fetchone()[0]

    assert count == 0


def test_deletion_preserves_other_users(adapter):
    adapter.create_data("alice", b"Alice data")
    adapter.create_data("bob", b"Bob data")

    adapter.delete_data("alice")

    assert adapter.read_data("alice") is None
    assert adapter.read_data("bob") == b"Bob data"


def test_backup_excludes_key_store(adapter):
    adapter.create_data("alice", b"Alice data")
    backup_id = adapter.create_backup()

    with closing(sqlite3.connect(adapter.backups[backup_id])) as connection:
        tables = connection.execute(
            """
            SELECT name FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

    assert ("records",) in tables
    assert ("subject_keys",) not in tables


def test_old_backup_cannot_restore_deleted_key(adapter, observer):
    adapter.create_data("alice", b"Alice data")
    adapter.create_data("bob", b"Bob data")

    backup_id = adapter.create_backup()

    adapter.delete_data("alice")
    adapter.restore_backup(backup_id)

    assert adapter.read_data("alice") is None
    assert adapter.read_data("bob") == b"Bob data"

    assert observer.observe("alice", "active").state == DataState.INACCESSIBLE


def test_isolated_restore(adapter):
    adapter.create_data("alice", b"Alice data")
    backup_id = adapter.create_backup()

    adapter.delete_data("alice")

    candidate_id = adapter.restore_isolated(backup_id)

    observer = SQLiteStateObserver(
        targets={
            "active": adapter.database_path,
            candidate_id: adapter.candidates[candidate_id],
        },
        key_store_path=adapter.key_store_path,
    )

    assert observer.observe("alice", "active").state == DataState.ABSENT

    assert observer.observe("alice", candidate_id).state == DataState.INACCESSIBLE

    adapter.discard_candidate(candidate_id)

    assert candidate_id not in adapter.candidates


def test_oracle_detects_record_resurrection(adapter, observer):
    adapter.create_data("alice", b"Alice data")
    backup_id = adapter.create_backup()

    adapter.delete_data("alice")
    adapter.restore_backup(backup_id)

    oracle = SecurityOracle(observer)

    result = oracle.verify(
        check_id="deleted_record_must_remain_absent",
        subject_id="alice",
        target="active",
        expected={DataState.ABSENT},
    )

    assert result.verdict == Verdict.FAIL


def test_missing_database_is_unknown(adapter, tmp_path):
    observer = SQLiteStateObserver(
        targets={"missing": tmp_path / "missing.db"},
        key_store_path=adapter.key_store_path,
    )

    result = observer.observe("alice", "missing")

    assert result.state == DataState.UNKNOWN
    assert not (tmp_path / "missing.db").exists()
