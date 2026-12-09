"""leo/memory/storage.py: one connection per part, all on the same file, each set up by open_db."""

from leo.config import load_config
from leo.memory import storage
from leo.memory.store import open_db


# The five parts (M2.7: the reminder tools) get five different connections to the same file, each in WAL
# mode with a 5 s busy timeout and sqlite-vec loaded (memory needs it).
def test_each_part_has_its_own_connection_with_wal_busy_timeout_and_sqlite_vec(
        tmp_path, monkeypatch):
    opened = []

    # Record every connection open_storage opens.
    def recording_open_db(path):
        opened.append(open_db(path))
        return opened[-1]

    monkeypatch.setattr(storage, "open_db", recording_open_db)
    config = load_config()
    parts = storage.open_storage(tmp_path / "leo.db", None, config.memory, 4)
    assert len(opened) == 5 and len({id(c) for c in opened}) == 5
    assert parts["checkpointer"].conn in opened
    with parts["bank"].db.read() as bank_conn:
        assert bank_conn in opened
    for conn in opened:
        assert conn.execute("PRAGMA database_list").fetchone()[2] == str(tmp_path / "leo.db")
        assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert conn.execute("PRAGMA busy_timeout").fetchone()[0] == 5000
        assert conn.execute("SELECT vec_version()").fetchone()[0]
