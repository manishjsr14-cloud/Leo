"""Rebuild an older audit_log table so it accepts the 'expired' outcome.

The audit log of M2.5 allowed only approved, rejected and dropped (a CHECK in
the table). SQLite cannot change a CHECK, so a database made before the
follow-up on how a pending action ends gets its audit_log rebuilt once, when
open_db opens it (leo/memory/store.py), the user's rule:
  1. first a copy of the whole database is written next to it,
     "<file>.bak-<date>" (SQLite's backup API, so the WAL's latest rows are in
     it), and the copy's path is logged;
  2. then, in one transaction: the old triggers are dropped, the old table is
     renamed, the table and triggers of audit_schema.sql are created, every
     row is copied with its id, and the old table is dropped.
A table that already accepts 'expired' (or no table yet) is left alone.
"""

import logging
import sqlite3
from datetime import date
from pathlib import Path

log = logging.getLogger("leo.memory")
AUDIT_SCHEMA_PATH = Path(__file__).with_name("audit_schema.sql")
COLUMNS = "id, at, kind, outcome, calls, answer"


# True when the database has an audit_log whose CHECK does not allow 'expired'.
def needs_upgrade(conn: sqlite3.Connection) -> bool:
    row = conn.execute("SELECT sql FROM sqlite_master WHERE type = 'table' "
                       "AND name = 'audit_log'").fetchone()
    return row is not None and "'expired'" not in row[0]


# A backup path that does not exist yet: <file>.bak-<date>, then -2, -3, ...
def backup_path(path: Path, today: date) -> Path:
    first = path.with_name(f"{path.name}.bak-{today.isoformat()}")
    candidate, n = first, 2
    while candidate.exists():
        candidate, n = first.with_name(f"{first.name}-{n}"), n + 1
    return candidate


# Copy the whole database on `conn` to `target` and log where it went.
def back_up(conn: sqlite3.Connection, target: Path) -> None:
    copy = sqlite3.connect(target)
    try:
        conn.backup(copy)
    finally:
        copy.close()
    log.warning("audit_log upgrade: database copied to %s before the rebuild", target)


# Rebuild the audit_log on `conn` (the database file at `path`) if it is the
# older one. Returns the backup's path, or None when nothing was needed.
def upgrade_audit_log(conn: sqlite3.Connection, path: Path, today: date | None = None
                      ) -> Path | None:
    if not needs_upgrade(conn):
        return None
    target = backup_path(path, today or date.today())
    back_up(conn, target)
    script = ("BEGIN IMMEDIATE;\n"
              "DROP TRIGGER IF EXISTS audit_log_no_update;\n"
              "DROP TRIGGER IF EXISTS audit_log_no_delete;\n"
              "ALTER TABLE audit_log RENAME TO audit_log_old;\n"
              + AUDIT_SCHEMA_PATH.read_text(encoding="utf-8")
              + f"\nINSERT INTO audit_log ({COLUMNS}) SELECT {COLUMNS} FROM audit_log_old;\n"
              "DROP TABLE audit_log_old;\nCOMMIT;")
    try:
        conn.executescript(script)
    except sqlite3.Error:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    return target
