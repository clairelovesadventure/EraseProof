"""SQLite storage and backup utilities."""

import sqlite3
from contextlib import closing
from pathlib import Path


def initialize_database(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("""
                CREATE TABLE IF NOT EXISTS records (
                    subject_id TEXT PRIMARY KEY NOT NULL,
                    key_id TEXT NOT NULL UNIQUE,
                    nonce BLOB NOT NULL,
                    ciphertext BLOB NOT NULL
                )
            """)


def open_readonly(path: Path) -> sqlite3.Connection:
    """Open an existing database without creating or modifying it."""
    uri = path.resolve().as_uri() + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def backup_database(source: Path, destination: Path) -> None:
    """Create a consistent SQLite snapshot."""

    if source.resolve() == destination.resolve():
        raise ValueError("Source and destination must differ")

    destination.parent.mkdir(parents=True, exist_ok=True)

    if destination.exists():
        raise FileExistsError(destination)

    with (
        closing(open_readonly(source)) as source_connection,
        closing(sqlite3.connect(destination)) as target_connection,
    ):
        source_connection.backup(target_connection)
