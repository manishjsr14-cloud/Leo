"""Open the parts of Leo that write to its database (shared-connection follow-up).

open_storage gives the checkpointer, the audit writer, the memory bank and the
real task and note tools, all on the one SQLite file at `path`, wired the way
the CLI's graph uses them. tests/test_storage_concurrency.py writes through
these parts from several threads at once.

As of this commit the wiring is the CLI's current one: one shared connection,
with audit rows written under the checkpointer's lock (what leo/graph/assemble.py
adds). Memory and the task tools take no lock (docs/known_limits.md).
"""

from collections.abc import Callable
from pathlib import Path

from leo.config import MemoryConfig
from leo.graph.assemble import locked
from leo.memory.audit import audit_writer
from leo.memory.checkpoints import open_checkpointer
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.tools.real.productivity import real_productivity_tools
from leo.tools.registry import by_name


# The four writing parts on the database at `path`: {"checkpointer", "audit",
# "bank", "tasks"} (tasks by tool name). schedule rings start_timer's timers.
def open_storage(path: Path, embedder, memory_cfg: MemoryConfig, dim: int,
                 schedule: Callable[[float, str], None] | None = None) -> dict:
    conn = open_db(path)
    saver = open_checkpointer(conn)
    return {"checkpointer": saver,
            "audit": locked(audit_writer(conn), saver.lock),
            "bank": open_bank(conn, embedder, memory_cfg, dim),
            "tasks": by_name(real_productivity_tools(conn, schedule=schedule))}
