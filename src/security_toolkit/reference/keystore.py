"""Experimental per-subject key storage."""

import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class KeyStore:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)

        with closing(sqlite3.connect(path)) as connection, connection:
            connection.execute("""
                    CREATE TABLE IF NOT EXISTS subject_keys (
                        key_id TEXT PRIMARY KEY NOT NULL,
                        subject_id TEXT NOT NULL UNIQUE,
                        key_material BLOB NOT NULL
                    )
                """)

    def create_key(self, subject_id: str) -> tuple[str, bytes]:
        key_id = str(uuid4())
        key = AESGCM.generate_key(bit_length=256)

        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute(
                """
                    INSERT INTO subject_keys
                    (key_id, subject_id, key_material)
                    VALUES (?, ?, ?)
                    """,
                (key_id, subject_id, key),
            )

        return key_id, key

    def get_key(self, subject_id: str, key_id: str) -> bytes | None:
        with closing(sqlite3.connect(self.path)) as connection:
            row = connection.execute(
                """
                SELECT key_material FROM subject_keys
                WHERE subject_id = ? AND key_id = ?
                """,
                (subject_id, key_id),
            ).fetchone()

        return row[0] if row else None

    def delete_key(self, subject_id: str) -> None:
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute(
                """
                    DELETE FROM subject_keys
                    WHERE subject_id = ?
                    """,
                (subject_id,),
            )
