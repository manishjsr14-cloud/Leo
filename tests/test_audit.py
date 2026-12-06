"""Tests for leo/memory/audit.py: one append-only row per decided pending action (M2.5)."""

import sqlite3
from datetime import datetime

import pytest

from leo.memory.audit import audit_rows, audit_writer
from leo.memory.store import open_db

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")
ROW = {"kind": "approve", "outcome": "approved", "answer": "haan",
       "calls": [{"tool": "cancel_event", "args": {"event_id": "dentist"}}]}


def test_rows_are_written_in_order(tmp_path):
    conn = open_db(tmp_path / "leo.db")
    write = audit_writer(conn, now=lambda: NOW)
    write(ROW)
    write({**ROW, "outcome": "rejected", "answer": "nahi"})
    rows = audit_rows(conn)
    assert [r["outcome"] for r in rows] == ["approved", "rejected"]
    assert rows[0]["calls"] == ROW["calls"] and rows[0]["at"] == NOW.isoformat()
    conn.close()


def test_rows_cannot_be_changed_or_deleted(tmp_path):
    conn = open_db(tmp_path / "leo.db")
    audit_writer(conn, now=lambda: NOW)(ROW)
    for sql in ("UPDATE audit_log SET outcome = 'rejected'", "DELETE FROM audit_log"):
        with pytest.raises(sqlite3.DatabaseError, match="append-only"):
            conn.execute(sql)
    conn.rollback()  # end the raw attempts' open transaction before the writer's own
    with pytest.raises(sqlite3.IntegrityError):
        audit_writer(conn)({**ROW, "outcome": "maybe"})
    conn.close()


# The follow-up's outcome: an expired pending action gets its own row.
def test_expired_is_an_outcome(tmp_path):
    conn = open_db(tmp_path / "leo.db")
    audit_writer(conn, now=lambda: NOW)({**ROW, "outcome": "expired"})
    assert [r["outcome"] for r in audit_rows(conn)] == ["expired"]
    conn.close()
