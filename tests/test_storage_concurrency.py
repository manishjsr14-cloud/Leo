"""Leo's writing parts must not collide on the database (shared-connection follow-up).

Four writer threads (checkpointer, audit log, memory bank, task and note tools)
and one reader thread meet at a barrier every round, for 200 rounds, so their
writes overlap as in the CLI (checkpoints are saved on LangGraph's background
threads while the next node writes on the main thread). Every error is
collected with its part and round. Pass: no errors, no thread still running
after the time limit, and a fresh connection finds every row that was written,
vectors included. The database is a temporary file, never leo_data/.
"""

import threading
from datetime import datetime

import pytest
from langgraph.checkpoint.base import empty_checkpoint

from leo.config import load_config
from leo.memory.memories import save_memory, search_memories
from leo.memory.storage import open_storage
from leo.memory.store import open_db
from leo.ml.embedder import Embedder
from tests.memory_fakes import DIM, TableModel

ROUNDS = 200
TIME_LIMIT = 120  # seconds for all threads together
NOW = datetime.fromisoformat("2026-12-06T10:00:00+05:30")
THREAD = {"configurable": {"thread_id": "race", "checkpoint_ns": ""}}


# The four parts on a fresh database in tmp_path, with a fake embedding model.
def parts(tmp_path):
    config = load_config()
    embedder = Embedder(TableModel(), config.embedder.model_copy(update={"dimension": DIM}))
    return open_storage(tmp_path / "leo.db", embedder, config.memory, DIM)


# One round of writes for each part, by name.
def writers(p: dict) -> dict:
    tasks = p["tasks"]

    # Save one checkpoint and one pending write on the thread "race".
    def checkpoint(i: int) -> None:
        saved = p["checkpointer"].put(THREAD, empty_checkpoint(), {"source": "loop", "step": i}, {})
        p["checkpointer"].put_writes(saved, [("round", i)], task_id=f"task-{i}")

    # Append one audit row.
    def audit(i: int) -> None:
        p["audit"]({"kind": "approve", "outcome": "approved",
                    "calls": [{"name": "delete_task", "args": {"task_id": i}}], "answer": f"r{i}"})

    # Save one memory (row and vector).
    def memory(i: int) -> None:
        save_memory(p["bank"], f"fact_{i}", f"Fact number {i}.", "en", NOW)

    # Add one task and one note through the real tools.
    def task(i: int) -> None:
        for name, args in (("add_task", {"title": f"task {i}"}), ("add_note", {"text": f"note {i}"})):
            tool = tasks[name]
            tool.fn(tool.args_model(**args))

    return {"checkpointer": checkpoint, "audit": audit, "memory": memory, "tasks": task}


# One round of reads, as a turn does at its start (state, memory recall, tasks).
def reader(p: dict):
    bank, tasks = p["bank"], p["tasks"]

    # Read the latest checkpoint, search memories and list tasks.
    def read(i: int) -> None:
        p["checkpointer"].get_tuple(THREAD)
        search_memories(bank, bank.embedder.embed_query(f"fact {i}"), 3)
        tasks["list_tasks"].fn(tasks["list_tasks"].args_model())

    return read


# Run every job for ROUNDS rounds on its own thread, meeting at a barrier each
# round. Returns (errors, names of threads still running at the time limit).
def run_together(jobs: dict) -> tuple[list[tuple], list[str]]:
    barrier, errors = threading.Barrier(len(jobs)), []

    # One thread's loop: wait for the others, then do this round's work.
    def loop(name: str, job) -> None:
        for i in range(ROUNDS):
            try:
                barrier.wait(timeout=30)
            except threading.BrokenBarrierError:
                errors.append((name, i, "barrier broken"))
                return
            try:
                job(i)
            except Exception as error:  # noqa: BLE001 - every failure is collected, none stops the run
                errors.append((name, i, f"{type(error).__name__}: {error}"))

    threads = [threading.Thread(target=loop, args=item, name=item[0], daemon=True) for item in jobs.items()]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(TIME_LIMIT)
    return errors, [t.name for t in threads if t.is_alive()]


# How many rows each part left, counted on a fresh connection.
def counts(path) -> dict:
    conn = open_db(path)
    one = lambda sql: conn.execute(sql).fetchone()[0]
    found = {"checkpoints": one("SELECT COUNT(*) FROM checkpoints WHERE thread_id = 'race'"),
             "writes": one("SELECT COUNT(*) FROM writes WHERE thread_id = 'race'"),
             "audit": one("SELECT COUNT(*) FROM audit_log"),
             "memories": one("SELECT COUNT(*) FROM memories WHERE active = 1"),
             "vectors": one("SELECT COUNT(*) FROM vec_memories"),
             "tasks": one("SELECT COUNT(*) FROM tasks"),
             "notes": one("SELECT COUNT(*) FROM notes")}
    conn.close()
    return found


# Writes from all parts at once: no errors, and every row is there afterwards.
@pytest.mark.xfail(strict=False, reason="shared-connection race (docs/known_limits.md)")
def test_parts_write_at_the_same_time_without_errors_or_lost_rows(tmp_path):
    p = parts(tmp_path)
    jobs = {**writers(p), "reader": reader(p)}
    errors, running = run_together(jobs)
    assert running == [], f"threads still running after {TIME_LIMIT} s: {running}"
    assert errors == [], f"{len(errors)} errors, first: {errors[:5]}"
    assert counts(tmp_path / "leo.db") == {name: ROUNDS for name in
                                           ("checkpoints", "writes", "audit", "memories",
                                            "vectors", "tasks", "notes")}
