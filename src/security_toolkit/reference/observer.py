"""Independent SQLite state inspection."""

import sqlite3
from contextlib import closing
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from security_toolkit.core.models import DataState, Observation
from security_toolkit.core.oracle import StateObserver
from security_toolkit.reference.crypto import associated_data
from security_toolkit.reference.database import open_readonly


class SQLiteStateObserver(StateObserver):
    def __init__(
        self,
        targets: dict[str, Path],
        key_store_path: Path,
    ):
        self.targets = dict(targets)
        self.key_store_path = key_store_path

    def observe(self, subject_id: str, target: str) -> Observation:
        state = self._inspect(subject_id, target)

        return Observation(
            subject_id=subject_id,
            state=state,
            source="sqlite_direct_inspection",
            scope=target,
        )

    def _inspect(self, subject_id: str, target: str) -> DataState:
        path = self.targets.get(target)

        if path is None:
            return DataState.UNKNOWN

        try:
            with closing(open_readonly(path)) as connection:
                row = connection.execute(
                    """
                    SELECT key_id, nonce, ciphertext
                    FROM records
                    WHERE subject_id = ?
                    """,
                    (subject_id,),
                ).fetchone()

            if row is None:
                return DataState.ABSENT

            key_id, nonce, ciphertext = row

            with closing(open_readonly(self.key_store_path)) as connection:
                key_row = connection.execute(
                    """
                    SELECT key_material FROM subject_keys
                    WHERE subject_id = ? AND key_id = ?
                    """,
                    (subject_id, key_id),
                ).fetchone()

            if key_row is None:
                return DataState.INACCESSIBLE

            AESGCM(key_row[0]).decrypt(
                nonce,
                ciphertext,
                associated_data(subject_id, key_id),
            )

            return DataState.ACCESSIBLE

        except (sqlite3.Error, InvalidTag, ValueError, OSError):
            return DataState.UNKNOWN
