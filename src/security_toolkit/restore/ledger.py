"""Persistent deletion policy records."""

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path


class DeletionLedger:
    """Stores deletion markers outside application backups."""

    def __init__(self, path: Path):
        self.path = path

    def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)

        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("""
                    CREATE TABLE IF NOT EXISTS deletions (
                        subject_id TEXT PRIMARY KEY NOT NULL,
                        deleted_at TEXT NOT NULL
                    )
                """)

    def _connect(self) -> sqlite3.Connection:
        uri = self.path.resolve().as_uri() + "?mode=rw"
        return sqlite3.connect(uri, uri=True)

    def record_deletion(self, subject_id: str) -> None:
        with closing(self._connect()) as connection, connection:
            connection.execute(
                """
                    INSERT INTO deletions
                    (subject_id, deleted_at)
                    VALUES (?, ?)
                    ON CONFLICT(subject_id) DO NOTHING
                    """,
                (
                    subject_id,
                    datetime.now(UTC).isoformat(),
                ),
            )

    def deleted_subjects(self) -> tuple[str, ...]:
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """
                SELECT subject_id FROM deletions
                ORDER BY subject_id
                """
            ).fetchall()

        return tuple(row[0] for row in rows)

    def is_deleted(self, subject_id: str) -> bool:
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT 1 FROM deletions
                WHERE subject_id = ?
                """,
                (subject_id,),
            ).fetchone()

        return row is not None
