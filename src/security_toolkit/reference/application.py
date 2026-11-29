"""Minimal encrypted SQLite reference application."""

import sqlite3
from contextlib import closing
from pathlib import Path

from security_toolkit.reference.crypto import decrypt, encrypt
from security_toolkit.reference.database import (
    initialize_database,
    open_readonly,
)
from security_toolkit.reference.keystore import KeyStore


class ReferenceApplication:
    def __init__(self, root: Path):
        self.root = root
        self.database_path = root / "application.db"
        self.key_store = KeyStore(root / "keys.db")

        initialize_database(self.database_path)

    def create_data(self, subject_id: str, payload: bytes) -> None:
        with closing(open_readonly(self.database_path)) as connection:
            existing = connection.execute(
                "SELECT 1 FROM records WHERE subject_id = ?",
                (subject_id,),
            ).fetchone()

        if existing:
            raise ValueError("Subject already exists")

        key_id, key = self.key_store.create_key(subject_id)

        nonce, ciphertext = encrypt(key, payload, subject_id, key_id)

        with closing(sqlite3.connect(self.database_path)) as connection, connection:
            connection.execute(
                """
                    INSERT INTO records
                    (subject_id, key_id, nonce, ciphertext)
                    VALUES (?, ?, ?, ?)
                    """,
                (subject_id, key_id, nonce, ciphertext),
            )

    def read_data(self, subject_id: str) -> bytes | None:
        with closing(open_readonly(self.database_path)) as connection:
            row = connection.execute(
                """
                SELECT key_id, nonce, ciphertext
                FROM records
                WHERE subject_id = ?
                """,
                (subject_id,),
            ).fetchone()

        if row is None:
            return None

        key_id, nonce, ciphertext = row
        key = self.key_store.get_key(subject_id, key_id)

        if key is None:
            return None

        return decrypt(key, nonce, ciphertext, subject_id, key_id)

    def delete_data(self, subject_id: str) -> None:
        # Revoke access before deleting the encrypted record.
        self.key_store.delete_key(subject_id)

        with closing(sqlite3.connect(self.database_path)) as connection, connection:
            connection.execute(
                "DELETE FROM records WHERE subject_id = ?",
                (subject_id,),
            )
