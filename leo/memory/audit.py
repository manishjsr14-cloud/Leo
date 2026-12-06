"""The audit log of pending actions (M2.5, the user's rule).

One append-only row per pending action that was approved, rejected, dropped
or expired (leo/graph/approval.py): its kind, the tool calls with their ids,
the user's answer and the time. The table refuses UPDATE and DELETE (triggers
in audit_schema.sql; an older table is rebuilt once, leo/memory/audit_upgrade.py). Written through its own connection to Leo's database (leo/memory/storage.py),
guarded by the audit log's own lock (leo/memory/guarded.py).
"""

import json
import sqlite3
from collections.abc import Callable
from datetime import datetime

from leo.memory.guarded import Guarded, guarded


# A function that appends one audit row on `conn` (guarded by the audit log's lock).
def audit_writer(conn: sqlite3.Connection | Guarded,
                 now: Callable[[], datetime] = lambda: datetime.now().astimezone()
                 ) -> Callable[[dict], None]:
    db = guarded(conn)

    # Append one row: {"kind", "outcome", "calls", "answer"}.
    def write(row: dict) -> None:
        values = (now().isoformat(), row["kind"], row["outcome"],
                  json.dumps(row["calls"], ensure_ascii=False), row["answer"])
        with db.write() as c:
            c.execute("INSERT INTO audit_log (at, kind, outcome, calls, answer) "
                      "VALUES (?, ?, ?, ?, ?)", values)
    return write


# Every audit row, oldest first, as dicts (calls parsed back from JSON).
def audit_rows(conn: sqlite3.Connection | Guarded) -> list[dict]:
    with guarded(conn).read() as c:
        rows = c.execute("SELECT at, kind, outcome, calls, answer FROM audit_log "
                         "ORDER BY id").fetchall()
    return [{**dict(r), "calls": json.loads(r["calls"])} for r in rows]
