"""Long-term memory for an eval suite run (M2.3b regression: the M1.10 suite with
memory on). The run works on a COPY of the given database, so the database a
check left behind is never changed; "empty" gives a new empty one. Copies live
in <temp>/leo_evals/ (evals/eval_paths.py, never leo_data/) and are never overwritten.
"""

import sqlite3
import sys
from pathlib import Path

from evals.eval_paths import EVAL_DB_DIR
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder

DB_DIR = EVAL_DB_DIR


# A memory bank on a copy of `source` ("empty": a new database) named after the report.
def memory_copy(source: str, stem: Path, config):
    target = DB_DIR / f"{stem.name}_memory.db"
    if target.exists():
        sys.exit(f"{target} already exists; never overwritten.")
    DB_DIR.mkdir(parents=True, exist_ok=True)
    if source != "empty":
        if not Path(source).exists():
            sys.exit(f"{source} not found.")
        src, dst = sqlite3.connect(source), sqlite3.connect(target)
        src.backup(dst)
        src.close()
        dst.close()
    return open_bank(open_db(target), load_embedder(config.embedder), config.memory,
                     config.embedder.dimension)


# The number of memory rows (active or not), or None without memory.
def memory_count(bank) -> int | None:
    if bank is None:
        return None
    with bank.db.read() as db:
        return db.execute("SELECT count(*) FROM memories").fetchone()[0]
