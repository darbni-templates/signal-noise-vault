"""The SQLite database and its migrations.

The database is built from the .sql files in vault/migrations/, in name order. Each file runs
ONCE per database: create_app runs the files that are new and writes their names in the table
applied_migrations. To change the database, add a NEW file with a higher number
(0013_..., ...). Never edit a file that has already run: a database that has it would
never see the change.
"""

import sqlite3
from pathlib import Path

from flask import current_app

MIGRATIONS = Path(__file__).with_name("migrations")


def ran(conn):
    """The names of the migration files this database already ran."""
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'applied_migrations'").fetchone():
        return set()
    return {row[0] for row in conn.execute("SELECT name FROM applied_migrations")}


def migrate(path):
    conn = sqlite3.connect(path, isolation_level=None)  # we say ourselves where a transaction ends
    try:
        done = ran(conn)
        new = [script for script in sorted(MIGRATIONS.glob("*.sql")) if script.name not in done]
        if new:
            # All new files in ONE transaction: they all run, or none does, and the database is
            # written to disk once instead of once per statement. So a migration file never has
            # its own BEGIN or COMMIT.
            names = [script.name.replace("'", "''") for script in new]
            parts = [
                "CREATE TABLE IF NOT EXISTS applied_migrations (name TEXT PRIMARY KEY);",
                *(script.read_text(encoding="utf-8") for script in new),
                *(f"INSERT INTO applied_migrations (name) VALUES ('{name}');" for name in names),
            ]
            conn.executescript("\n".join(["BEGIN;", *parts, "COMMIT;"]))
    finally:
        conn.close()


def connect():
    """A connection to the app's database. Close it when you are done:

    conn = db.connect()
    try:
        ...
    finally:
        conn.close()
    """
    conn = sqlite3.connect(current_app.config["DATABASE"])
    conn.row_factory = sqlite3.Row  # rows work like dicts: row["headline"]
    return conn
