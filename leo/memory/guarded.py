"""One part's database connection, guarded by that part's own lock.

Leo's parts that write to the database (the audit log, memory, the task and
note tools) each own one connection from open_db (leo/memory/storage.py) and
reach it only through a Guarded: read() and write() hold the part's lock for
the whole block, so two threads never use the connection at once, and no caller
can forget the lock. No part borrows another part's lock.
write() is one transaction: it starts with BEGIN IMMEDIATE (the write lock is
taken up front, waiting up to the busy timeout for other connections), commits
when the block ends and rolls back on an error. Blocks may nest on the same
thread (the lock is reentrant); only the outermost write commits.
The checkpointer is guarded the same way by the SqliteSaver's own lock on its
own connection.
"""

import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager


class Guarded:
    """A connection, its lock and how deep the current write block is."""

    # Keep the connection; its file path is read once for checks that open
    # another connection to the same file.
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn, self._lock, self._depth = conn, threading.RLock(), 0
        self.path = conn.execute("PRAGMA database_list").fetchone()[2]

    # Hold the lock while the block reads; fetch every row inside the block.
    @contextmanager
    def read(self) -> Iterator[sqlite3.Connection]:
        with self._lock:
            yield self._conn

    # Hold the lock for one whole transaction: commit at the end of the
    # outermost block, roll back if it raises.
    @contextmanager
    def write(self) -> Iterator[sqlite3.Connection]:
        with self._lock:
            outer = self._depth == 0
            if outer:
                self._conn.execute("BEGIN IMMEDIATE")
            self._depth += 1
            try:
                yield self._conn
            except BaseException:
                if outer:
                    self._conn.rollback()
                raise
            finally:
                self._depth -= 1
            if outer:
                self._conn.commit()

    # Close the connection (tests that reopen the file).
    def close(self) -> None:
        with self._lock:
            self._conn.close()


# `conn` as a Guarded: a Guarded is returned as it is, a plain connection is
# wrapped, so each part that is handed a connection guards it with its own lock.
def guarded(conn: "sqlite3.Connection | Guarded") -> Guarded:
    return conn if isinstance(conn, Guarded) else Guarded(conn)
