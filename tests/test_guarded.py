"""leo/memory/guarded.py: one part's connection, its own lock held for a whole transaction."""

import threading

import pytest

from leo.memory.guarded import Guarded, guarded
from leo.memory.store import open_db


# How many tasks a separate connection to the same file sees (committed rows only).
def committed_tasks(path) -> int:
    other = open_db(path)
    try:
        return other.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    finally:
        other.close()


# A nested write block does not commit; the outermost one commits once at its end.
def test_only_the_outermost_write_commits(tmp_path):
    db = guarded(open_db(tmp_path / "leo.db"))
    with db.write() as c:
        c.execute("INSERT INTO tasks (title, created_at) VALUES ('a', 'x')")
        with db.write() as inner:
            inner.execute("INSERT INTO tasks (title, created_at) VALUES ('b', 'x')")
        assert committed_tasks(tmp_path / "leo.db") == 0
    assert committed_tasks(tmp_path / "leo.db") == 2


# An error anywhere in the block rolls the whole transaction back.
def test_an_error_rolls_the_whole_block_back(tmp_path):
    db = guarded(open_db(tmp_path / "leo.db"))
    with pytest.raises(RuntimeError), db.write() as c:
        c.execute("INSERT INTO tasks (title, created_at) VALUES ('a', 'x')")
        raise RuntimeError("stop")
    assert committed_tasks(tmp_path / "leo.db") == 0
    with db.write() as c:  # the connection is usable again afterwards
        c.execute("INSERT INTO tasks (title, created_at) VALUES ('b', 'x')")
    assert committed_tasks(tmp_path / "leo.db") == 1


# While one thread is inside a write block, another thread waits for the lock.
def test_another_thread_waits_for_the_whole_block(tmp_path):
    db = guarded(open_db(tmp_path / "leo.db"))
    inside, seen = threading.Event(), []

    # Try to read on the same guarded connection from a second thread.
    def other() -> None:
        inside.wait()
        with db.read():
            seen.append("read")

    thread = threading.Thread(target=other)
    thread.start()
    with db.write() as c:
        c.execute("INSERT INTO tasks (title, created_at) VALUES ('a', 'x')")
        inside.set()
        thread.join(0.3)
        assert seen == [] and thread.is_alive()
    thread.join(5)
    assert seen == ["read"]


# A Guarded passed to guarded() is kept, so a part never wraps it twice.
def test_guarded_keeps_a_guarded_connection(tmp_path):
    db = Guarded(open_db(tmp_path / "leo.db"))
    assert guarded(db) is db and db.path == str(tmp_path / "leo.db")
