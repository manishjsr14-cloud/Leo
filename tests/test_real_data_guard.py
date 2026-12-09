"""The conftest guard: a test may not open Leo's real leo_data/ folder or db_path."""

import sqlite3

import pytest

from leo.memory.store import open_db
from tests.conftest import DB_PATH, LEO_DATA, is_real_data


# Which paths count as the real data, and which do not.
def test_is_real_data(tmp_path):
    assert is_real_data(DB_PATH) and is_real_data(f"{DB_PATH}-wal")
    assert is_real_data(LEO_DATA / "other.db") and is_real_data(f"file:{DB_PATH}?mode=ro")
    assert not is_real_data(tmp_path / "leo.db") and not is_real_data(":memory:")


# sqlite3, open_db and open() on the real data fail; the attempt is recorded.
# The fixture's list is emptied so this test itself passes at teardown.
def test_opening_real_data_fails(opened_real_data):
    with pytest.raises(pytest.fail.Exception):
        sqlite3.connect(DB_PATH)
    with pytest.raises(pytest.fail.Exception):
        open_db(DB_PATH)
    with pytest.raises(pytest.fail.Exception):
        (LEO_DATA / "notes.txt").read_text(encoding="utf-8")
    assert len(opened_real_data) == 3
    opened_real_data.clear()


# A temporary database is opened as usual.
def test_temporary_database_is_fine(tmp_path):
    assert open_db(tmp_path / "leo.db").execute("SELECT 1").fetchone()[0] == 1
