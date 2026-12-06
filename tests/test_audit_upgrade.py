"""Tests for leo/memory/audit_upgrade.py: an older audit_log is backed up, then rebuilt."""

import sqlite3
from datetime import date

import pytest

from leo.memory.audit import audit_rows, audit_writer
from leo.memory.store import open_db

TODAY = date(2026, 12, 6)
OLD_TABLE = """
CREATE TABLE audit_log (
    id      INTEGER PRIMARY KEY,
    at      TEXT    NOT NULL,
    kind    TEXT    NOT NULL,
    outcome TEXT    NOT NULL CHECK (outcome IN ('approved', 'rejected', 'dropped')),
    calls   TEXT    NOT NULL,
    answer  TEXT    NOT NULL
);
CREATE TRIGGER audit_log_no_update BEFORE UPDATE ON audit_log
BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;
CREATE TRIGGER audit_log_no_delete BEFORE DELETE ON audit_log
BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;
"""
ROWS = [(3, "2026-12-01T09:00:00+05:30", "approve", "approved", "[]", "haan"),
        (7, "2026-12-01T09:05:00+05:30", "offer", "rejected", "[]", "no"),
        (8, "2026-12-02T10:00:00+05:30", "choose", "dropped", "[]", "Add bread")]


# A database made before the follow-up: the M2.5 audit_log with three rows (ids with gaps).
def old_database(path):
    conn = sqlite3.connect(path)
    conn.executescript(OLD_TABLE)
    conn.executemany("INSERT INTO audit_log VALUES (?, ?, ?, ?, ?, ?)", ROWS)
    conn.commit()
    conn.close()


# The rows as tuples, in id order.
def rows_of(conn) -> list[tuple]:
    return [tuple(r) for r in conn.execute(
        "SELECT id, at, kind, outcome, calls, answer FROM audit_log ORDER BY id")]


def test_old_table_is_backed_up_then_rebuilt(tmp_path, monkeypatch):
    path = tmp_path / "leo.db"
    old_database(path)
    monkeypatch.setattr("leo.memory.audit_upgrade.date",
                        type("FixedDate", (), {"today": staticmethod(lambda: TODAY)}))
    conn = open_db(path)
    backup = tmp_path / "leo.db.bak-2026-12-06"
    assert backup.exists()
    copy = sqlite3.connect(backup)
    assert rows_of(copy) == ROWS  # the copy holds the old table as it was
    copy.close()
    assert rows_of(conn) == ROWS  # every row and id kept
    triggers = {r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'trigger' AND tbl_name = 'audit_log'")}
    assert triggers == {"audit_log_no_update", "audit_log_no_delete"}
    for sql in ("UPDATE audit_log SET outcome = 'rejected'", "DELETE FROM audit_log"):
        with pytest.raises(sqlite3.DatabaseError, match="append-only"):
            conn.execute(sql)
    conn.rollback()
    audit_writer(conn)({"kind": "approve", "outcome": "expired", "calls": [], "answer": "haan"})
    assert [r["outcome"] for r in audit_rows(conn)][-1] == "expired"
    assert audit_rows(conn)[-1]["at"]  # a new row after the kept ones
    conn.close()


# Opening it again (or opening a new database) makes no further copy.
def test_rebuild_happens_once(tmp_path, caplog):
    path = tmp_path / "leo.db"
    old_database(path)
    with caplog.at_level("WARNING", logger="leo.memory"):
        open_db(path).close()
    assert "copied to" in caplog.text and str(tmp_path) in caplog.text
    open_db(path).close()
    open_db(tmp_path / "new.db").close()
    assert len(list(tmp_path.glob("*.bak-*"))) == 1


# A second upgrade on the same day never overwrites the first copy.
def test_backup_name_never_overwrites(tmp_path):
    from leo.memory.audit_upgrade import backup_path

    (tmp_path / "leo.db.bak-2026-12-06").write_text("x")
    assert backup_path(tmp_path / "leo.db", TODAY).name == "leo.db.bak-2026-12-06-2"


# The backup copy is personal data: git ignores it in leo_data/ and anywhere else.
def test_backup_files_are_git_ignored():
    import shutil
    import subprocess
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    if shutil.which("git") is None or not (root / ".git").exists():
        pytest.skip("not a git checkout")
    samples = ["leo_data/leo.db.bak-2026-12-06", "leo_data/leo.db.bak-2026-12-06-2",
               "elsewhere/leo.db.bak-2026-12-06"]
    out = subprocess.run(["git", "check-ignore", "--no-index", *samples], cwd=root, check=False,
                         capture_output=True, text=True)
    assert out.stdout.split() == samples
