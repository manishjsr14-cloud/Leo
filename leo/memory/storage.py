"""Open the parts of Leo that write to its database (shared-connection follow-up).

open_storage gives the checkpointer, the audit writer, the memory bank, the
real task and note tools and the reminder tools (M2.7), all on the one SQLite
file at `path`. The reminder scheduler opens its own connection the same way
(leo/reminders/scheduler.py). One process
writes, one connection per part, each guarded by its own lock: each part opens
its own connection with open_db (WAL mode, 5 s busy timeout, sqlite-vec
loaded), so each has its own transactions and SQLite's file lock queues the
writers; inside a part, its own lock (leo/memory/guarded.py; for the
checkpointer the SqliteSaver's lock) keeps its connection to one thread at a
time for a whole transaction. No part borrows another part's lock.
The checkpointer is written from LangGraph's background threads while the next
node writes on the main thread.
tests/test_storage_concurrency.py writes through these parts at the same time.
"""

from collections.abc import Callable
from pathlib import Path

from leo.config import MemoryConfig
from leo.memory.audit import audit_writer
from leo.memory.checkpoints import open_checkpointer
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.tools.real.productivity import real_productivity_tools
from leo.tools.real.reminders import real_reminder_tools
from leo.tools.registry import by_name


# The five writing parts on the database at `path`, each on its own connection:
# {"checkpointer", "audit", "bank", "tasks", "reminders"} (tools by name).
# schedule rings start_timer's timers; on_set hands a new or moved reminder to the
# scheduler, on_delete tells it one was deleted (M2.8: its phone push is cancelled).
def open_storage(path: Path, embedder, memory_cfg: MemoryConfig, dim: int,
                 schedule: Callable[[float, str], None] | None = None,
                 on_set: Callable[[dict], None] | None = None,
                 on_delete: Callable[[int], None] | None = None) -> dict:
    return {"checkpointer": open_checkpointer(open_db(path)),
            "audit": audit_writer(open_db(path)),
            "bank": open_bank(open_db(path), embedder, memory_cfg, dim),
            "tasks": by_name(real_productivity_tools(open_db(path), schedule=schedule)),
            "reminders": by_name(real_reminder_tools(open_db(path), on_set=on_set,
                                                         on_delete=on_delete))}
