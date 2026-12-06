"""The audit log of pending actions (M2.5, the user's rule).

One append-only row per pending action that was approved, rejected or
dropped (leo/graph/approval.py): its kind, the tool calls with their ids, the
user's answer and the time. The table refuses UPDATE and DELETE (triggers in
schema.sql). Written through its own connection to Leo's database (leo/memory/storage.py).
"""

import json
import sqlite3
from collections.abc import Callable
from datetime import datetime


# A function that appends one audit row on `conn`.
def audit_writer(conn: sqlite3.Connection,
                 now: Callable[[], datetime] = lambda: datetime.now().astimezone()
                 ) -> Callable[[dict], None]:
    # Append one row: {"kind", "outcome", "calls", "answer"}.
    def write(row: dict) -> None:
        conn.execute("INSERT INTO audit_log (at, kind, outcome, calls, answer) "
                     "VALUES (?, ?, ?, ?, ?)",
                     (now().isoformat(), row["kind"], row["outcome"],
                      json.dumps(row["calls"], ensure_ascii=False), row["answer"]))
        conn.commit()
    return write


# Every audit row, oldest first, as dicts (calls parsed back from JSON).
def audit_rows(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute("SELECT at, kind, outcome, calls, answer FROM audit_log ORDER BY id")
    return [{**dict(r), "calls": json.loads(r["calls"])} for r in rows]
