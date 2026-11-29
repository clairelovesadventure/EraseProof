"""SQLite implementation of the application adapter interfaces."""

import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from security_toolkit.reference.application import (
    ReferenceApplication,
)
from security_toolkit.reference.database import (
    backup_database,
    open_readonly,
)
from security_toolkit.restore.guard import GuardAdapter
from security_toolkit.restore.ledger import DeletionLedger


class SQLiteAdapter(GuardAdapter):
    """Reference adapter for isolated test environments only."""

    def __init__(self, root: Path):

        ledger_path = root / "deletions.db"

        existing_environment = (root / "application.db").exists() or (
            root / "keys.db"
        ).exists()

        self.ledger = DeletionLedger(ledger_path)

        if not ledger_path.exists():
            if existing_environment:
                raise RuntimeError("Deletion ledger missing from existing environment")

            self.ledger.initialize()

        # Verify that the ledger is readable.
        self.ledger.deleted_subjects()

        self.application = ReferenceApplication(root)

        self.backup_dir = root / "backups"
        self.candidate_dir = root / "candidates"

        self.backup_dir.mkdir(exist_ok=True)
        self.candidate_dir.mkdir(exist_ok=True)

        self.backups: dict[str, Path] = {}
        self.candidates: dict[str, Path] = {}

    @property
    def database_path(self) -> Path:
        return self.application.database_path

    @property
    def key_store_path(self) -> Path:
        return self.application.key_store.path

    def create_data(self, subject_id: str, payload: bytes) -> None:
        if self.ledger.is_deleted(subject_id):
            raise ValueError("Deleted subject identifiers cannot be reused")

        self.application.create_data(subject_id, payload)

    def read_data(self, subject_id: str) -> bytes | None:
        return self.application.read_data(subject_id)

    def delete_data(self, subject_id: str) -> None:
        # Persist the deletion policy before changing application state.
        self.ledger.record_deletion(subject_id)

        self.application.delete_data(subject_id)

    def create_backup(self) -> str:
        backup_id = str(uuid4())
        path = self.backup_dir / f"{backup_id}.db"

        backup_database(self.database_path, path)

        self.backups[backup_id] = path
        return backup_id

    def restore_backup(self, backup_id: str) -> None:
        """Exercise unguarded restoration for testing only."""
        source = self.backups[backup_id]

        with (
            closing(open_readonly(source)) as source_connection,
            closing(sqlite3.connect(self.database_path)) as target_connection,
        ):
            source_connection.backup(target_connection)

    def restore_isolated(self, backup_id: str) -> str:
        candidate_id = str(uuid4())
        path = self.candidate_dir / f"{candidate_id}.db"

        backup_database(self.backups[backup_id], path)

        self.candidates[candidate_id] = path
        return candidate_id

    def activate_candidate(self, candidate_id: str) -> None:
        """Low-level activation for sequential test environments."""

        source = self.candidates[candidate_id]

        with (
            closing(open_readonly(source)) as source_connection,
            closing(sqlite3.connect(self.database_path)) as target_connection,
        ):
            source_connection.backup(target_connection)

    def discard_candidate(self, candidate_id: str) -> None:
        path = self.candidates[candidate_id]
        path.unlink()
        del self.candidates[candidate_id]

    def validate_candidate(self, candidate_id: str) -> bool:
        path = self.candidates[candidate_id]

        with closing(open_readonly(path)) as connection:
            integrity = connection.execute("PRAGMA integrity_check").fetchall()

            if integrity != [("ok",)]:
                return False

            columns = connection.execute("PRAGMA table_info(records)").fetchall()

            actual_columns = {column[1] for column in columns}

            required_columns = {
                "subject_id",
                "key_id",
                "nonce",
                "ciphertext",
            }

            return required_columns.issubset(actual_columns)
