"""Shared pytest setup.

Guard: the test run must never create leo_data/ (the real database folder).
If it did not exist when the run started, it must not exist when it ends.
Guard (after M2.7, the user's): a test fails if it opens a path under the
real leo_data/ folder or the configured db_path (with its -wal / -shm files),
through sqlite3.connect, open() or pathlib (io.open). The call itself raises
pytest's Failed (not an Exception, so no `except Exception` can hide it), and
the test also fails at teardown. `opened_real_data` lists what was blocked.
Guard (M2.8): the phone push client may send only to 127.0.0.1 or localhost
(the fake ntfy server); a request to any other host (ntfy.sh) fails the test
before it is sent.
"""

import builtins
import io
import os
import sqlite3

import pytest

from leo.config import PROJECT_ROOT, load_config

LEO_DATA = PROJECT_ROOT / "leo_data"
DB_PATH = load_config().storage.resolved_db_path()


# A path (or sqlite "file:" URI) as a normalised absolute string, or None for
# ":memory:", file descriptors and empty names.
def plain_path(target) -> str | None:
    if isinstance(target, int) or target in ("", ":memory:", b""):
        return None
    text = os.fsdecode(target) if isinstance(target, (bytes, os.PathLike)) else str(target)
    if text.startswith("file:"):
        text = text.removeprefix("file:").split("?")[0]
    return os.path.normcase(os.path.abspath(text))


# True when `target` is under the real leo_data/ folder or is the configured database.
def is_real_data(target) -> bool:
    path = plain_path(target)
    if path is None:
        return False
    folder = os.path.normcase(os.path.abspath(LEO_DATA))
    db = os.path.normcase(os.path.abspath(DB_PATH))
    return (path == folder or path.startswith(folder + os.sep)
            or path in (db, db + "-wal", db + "-shm", db + "-journal"))


# Check leo_data/ once around the whole test session.
@pytest.fixture(scope="session", autouse=True)
def leo_data_is_not_created():
    existed_before = LEO_DATA.exists()
    yield
    if not existed_before:
        assert not LEO_DATA.exists(), "the test run created leo_data/"


# Every test: opening the real leo_data/ folder or db_path fails the test.
@pytest.fixture(autouse=True)
def opened_real_data(monkeypatch):
    blocked: list[str] = []

    # Wrap an opener so it refuses the real data and records the attempt.
    def guard(opener):
        def guarded_open(target, *args, **kwargs):
            if is_real_data(target):
                blocked.append(str(target))
                pytest.fail(f"a test opened Leo's real data: {target}", pytrace=False)
            return opener(target, *args, **kwargs)
        return guarded_open

    monkeypatch.setattr(sqlite3, "connect", guard(sqlite3.connect))
    monkeypatch.setattr(builtins, "open", guard(builtins.open))
    monkeypatch.setattr(io, "open", guard(io.open))
    yield blocked
    if blocked:
        pytest.fail(f"a test opened Leo's real data: {blocked}", pytrace=False)


# Every test: the push client sends only to the fake ntfy server on this machine.
@pytest.fixture(autouse=True)
def push_only_to_localhost(monkeypatch):
    from urllib.parse import urlsplit

    from leo.reminders import push

    real_send = push.send_request

    # Refuse any host but 127.0.0.1 / localhost, then send.
    def local_send(method, url, *args, **kwargs):
        if urlsplit(url).hostname not in ("127.0.0.1", "localhost"):
            pytest.fail(f"a test sent a push to another host: {urlsplit(url).hostname}",
                        pytrace=False)
        return real_send(method, url, *args, **kwargs)

    monkeypatch.setattr(push, "send_request", local_send)


# Every test starts and ends with tracing off (the do-nothing tracer).
@pytest.fixture(autouse=True)
def tracing_off():
    from leo.ops import tracing

    tracing.set_tracer(tracing.NullTracer())
    tracing.reset_warning()
    yield
    tracing.set_tracer(tracing.NullTracer())
    tracing.reset_warning()


# No background model load (M2.3 fix) may outlive a test.
@pytest.fixture(autouse=True)
def no_background_load():
    from leo.llm import background_load

    yield
    background_load.wait(5)
    background_load._state["thread"] = None


# One throwaway Radicale server (temporary folder, free port on 127.0.0.1) for
# the tests that need a real CalDAV server (M2.6, the user's rule 6). Each test
# empties the calendar first with `fresh_calendar`.
@pytest.fixture(scope="session")
def radicale(tmp_path_factory):
    from evals.radicale_server import start_server

    server = start_server(tmp_path_factory.mktemp("radicale"))
    yield server
    server.stop()


# The throwaway server with an empty calendar, seeded with `events` when asked.
@pytest.fixture
def fresh_calendar(radicale):
    from evals.radicale_seed import seed

    def reset(events: list[dict] | None = None):
        if radicale.process is None:
            radicale.start()
        seed(radicale, events or [])
        return radicale

    return reset
