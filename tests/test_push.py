"""Tests for the ntfy client and the push's words (M2.8), against the fake ntfy server on 127.0.0.1."""

import logging
from datetime import datetime, timedelta

import pytest

from evals.fake_ntfy import FakeNtfy
from leo.reminders.push import (
    PushFailed,
    ntfy_client,
    push_words,
    reminder_id_of,
    sequence_id,
    topic_problem,
)

T = datetime.fromisoformat("2026-11-30T09:00:00+05:30")
TOPIC = "leo-test-" + "a1B2c3D4e5" * 3
REMINDER = {"id": 7, "text": "call the bank", "due": "2026-11-30T16:00:00+05:30",
            "created": "2026-11-30T09:00:00+05:30"}


# A started fake server on the fixed clock T; stopped after the test.
@pytest.fixture
def fake():
    server = FakeNtfy(TOPIC, lambda: T)
    server.start()
    yield server
    server.stop()


# Full: the reminder text; generic: only "Leo reminder" and the time, no reminder word.
def test_push_words():
    assert push_words(REMINDER, "full") == ("Leo reminder", "call the bank")
    title, text = push_words(REMINDER, "generic")
    assert (title, text) == ("Leo reminder", "Leo reminder, 4:00 pm")
    for word in ("call", "the", "bank"):
        assert word not in f"{title} {text}".lower().split()


# The sequence id carries the reminder id and its creation time; a reused id differs.
def test_sequence_id():
    sequence = sequence_id(REMINDER)
    assert sequence == "leo-reminder-7-20261130T090000"
    assert reminder_id_of(sequence) == 7 and reminder_id_of("other-7") is None
    assert sequence_id({**REMINDER, "created": "2026-12-01T10:00:00+05:30"}) != sequence


# The topic must be 32-64 letters, digits, - or _; empty means push off.
def test_topic_problem():
    assert topic_problem(TOPIC) == ""
    assert "not set" in topic_problem("")
    assert topic_problem("leo") != "" and topic_problem("a" * 65) != ""
    assert topic_problem("x" * 31 + "/") != "" and topic_problem("x" * 40 + " ") != ""


# A publish sends the delivery time, title, tag and text; a cancel removes it.
def test_publish_and_cancel(fake):
    ntfy = ntfy_client(fake.url, TOPIC, "", 5)
    due = T + timedelta(hours=9)
    ntfy.publish("leo-reminder-7-20261130T090000", due, "Leo reminder", "call mom")
    assert fake.publishes == [{"sent": T.isoformat(), "deliver": due.isoformat(),
                               "sequence": "leo-reminder-7-20261130T090000",
                               "title": "Leo reminder", "message": "call mom",
                               "tags": "leo-reminder"}]
    assert len(fake.pending()) == 1
    ntfy.cancel("leo-reminder-7-20261130T090000")
    assert fake.pending() == [] and fake.cancels[0]["found"]


# Refused (over 3 days) and unreachable (port closed) both raise PushFailed.
def test_failures(fake):
    ntfy = ntfy_client(fake.url, TOPIC, "", 5)
    with pytest.raises(PushFailed, match="HTTP 400"):
        ntfy.publish("s1", T + timedelta(days=3, seconds=1), "Leo reminder", "x")
    fake.stop()
    with pytest.raises(PushFailed, match="ConnectError"):
        ntfy.publish("s1", T + timedelta(hours=1), "Leo reminder", "x")
    with pytest.raises(PushFailed):
        ntfy.cancel("s1")


# A failure names only its kind: the topic never reaches the error or the log.
def test_topic_not_in_errors(fake, tmp_path, caplog):
    from leo.config import load_config
    from leo.memory.guarded import guarded
    from leo.memory.store import open_db
    from leo.reminders.push_sync import push_syncer

    fake.stop()
    ntfy = ntfy_client(fake.url, TOPIC, "", 5)
    with pytest.raises(PushFailed) as error:
        ntfy.publish("s1", T + timedelta(hours=1), "Leo reminder", "x")
    assert TOPIC not in str(error.value) and error.value.__suppress_context__
    db = guarded(open_db(tmp_path / "leo.db"))
    with db.write() as c:
        c.execute("INSERT INTO reminders (text, due_at, created_at) VALUES (?, ?, ?)",
                  ("x", "2026-11-30T18:00:00+05:30", T.isoformat()))
    with caplog.at_level(logging.DEBUG):
        done = push_syncer(db, ntfy, load_config().push)(T)
    assert len(done["failed"]) == 1 and "not handed to ntfy yet" in caplog.text
    assert TOPIC not in caplog.text and fake.url not in caplog.text


# The conftest guard: a push to any host but this machine fails the test before it is sent.
def test_guard_blocks_real_servers():
    ntfy = ntfy_client("https://ntfy.sh", TOPIC, "", 5)
    with pytest.raises(pytest.fail.Exception, match="another host"):
        ntfy.publish("s1", T + timedelta(hours=1), "Leo reminder", "x")


# A connection reset mid-answer (httpx.ReadError, e.g. WinError 10053) counts as
# "unreachable": PushFailed, the sync lists it as failed, and the next sync sends it.
def test_read_error_is_retried(fake, tmp_path, monkeypatch):
    import httpx

    from leo.config import load_config
    from leo.memory.guarded import guarded
    from leo.memory.store import open_db
    from leo.reminders import push
    from leo.reminders.push_sync import push_syncer

    real_send, reset = push.send_request, [True]

    # Fail with a reset while `reset` is set, else send for real (to the fake).
    def flaky(method, url, timeout, **kwargs):
        if reset[0]:
            raise httpx.ReadError("[WinError 10053] connection aborted")
        return real_send(method, url, timeout, **kwargs)

    monkeypatch.setattr(push, "send_request", flaky)
    ntfy = ntfy_client(fake.url, TOPIC, "", 5)
    with pytest.raises(PushFailed, match="ReadError"):
        ntfy.publish("s1", T + timedelta(hours=1), "Leo reminder", "x")
    with pytest.raises(PushFailed, match="ReadError"):
        ntfy.cancel("s1")
    db = guarded(open_db(tmp_path / "leo.db"))
    with db.write() as c:
        c.execute("INSERT INTO reminders (text, due_at, created_at) VALUES (?, ?, ?)",
                  ("x", "2026-11-30T18:00:00+05:30", T.isoformat()))
    sync = push_syncer(db, ntfy, load_config().push)
    first = sync(T)
    assert len(first["failed"]) == 1 and first["published"] == [] and fake.publishes == []
    reset[0] = False
    assert sync(T)["published"] == first["failed"] and len(fake.publishes) == 1


# A token is sent as a Bearer login when given.
def test_token_header(monkeypatch):
    from leo.reminders import push

    seen = {}

    # Record the request instead of sending it.
    def record(method, url, timeout, **kwargs):
        seen.update(kwargs.get("headers", {}))

        class Answer:
            status_code = 200
        return Answer()

    monkeypatch.setattr(push, "send_request", record)
    ntfy_client("http://127.0.0.1:1", TOPIC, "tk_secret", 5).cancel("s1")
    assert seen == {"Authorization": "Bearer tk_secret"}
