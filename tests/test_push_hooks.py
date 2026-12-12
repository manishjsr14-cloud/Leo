"""Tests for the fake ntfy server's rules and the hooks that start a push sync (M2.8)."""

import time
from datetime import datetime, timedelta

import httpx

from evals.fake_ntfy import FakeNtfy
from leo.memory.guarded import guarded
from leo.memory.store import open_db
from leo.reminders.notify import mock_notifier
from leo.reminders.scheduler import start_scheduler
from leo.tools.real.reminders import real_reminder_tools
from leo.tools.registry import by_name
from leo.tools.reminder_args import DeleteReminderArgs, SetReminderArgs
from leo.tools.reminder_tools import ZONE

T = datetime.fromisoformat("2026-11-30T09:00:00+05:30")
TOPIC = "t" * 40


# Send one request to the fake server.
def ask(fake: FakeNtfy, method: str, sequence: str, at: datetime | None = None) -> int:
    headers = {"At": str(int(at.timestamp()))} if at else {}
    return httpx.request(method, f"{fake.url}/{TOPIC}/{sequence}", headers=headers,
                         content=b"x").status_code


# The fake follows ntfy's documented rules: 10 s to 3 days, replace by sequence
# id, cancel by DELETE, delivered when the clock reaches the time, refused when down.
def test_fake_ntfy_rules():
    clock = [T]
    fake = FakeNtfy(TOPIC, lambda: clock[0])
    fake.start()
    try:
        assert ask(fake, "POST", "a", T + timedelta(seconds=9)) == 400
        assert ask(fake, "POST", "a", T + timedelta(days=3, seconds=1)) == 400
        assert ask(fake, "POST", "a", T + timedelta(days=3)) == 200
        assert ask(fake, "POST", "a", T + timedelta(hours=1)) == 200
        assert [m["deliver"] for m in fake.pending()] == [(T + timedelta(hours=1)).isoformat()]
        assert ask(fake, "POST", "b", T + timedelta(hours=2)) == 200
        assert ask(fake, "DELETE", "b") == 200 and fake.cancels[-1]["found"]
        clock[0] = T + timedelta(hours=1)
        assert fake.pending() == []
        fake.stop()
        try:
            ask(fake, "POST", "c", T + timedelta(hours=3))
            refused = False
        except httpx.ConnectError:
            refused = True
        assert refused
        fake.start()
        assert ask(fake, "POST", "c", T + timedelta(hours=3)) == 200 and len(fake.publishes) == 4
    finally:
        fake.stop()


# delete_reminder calls on_delete with the id, after the row is gone.
def test_on_delete(tmp_path):
    seen = []
    tools = by_name(real_reminder_tools(open_db(tmp_path / "leo.db"), now=lambda: T,
                                        on_delete=seen.append))
    rid = tools["set_reminder"].fn(SetReminderArgs(text="x", due=T + timedelta(hours=1)))["id"]
    tools["delete_reminder"].fn(DeleteReminderArgs(reminder_id=rid))
    assert seen == [rid]


# The scheduler runs the push sync at start, after add and after remove, in the
# background; without push nothing changes.
def test_scheduler_runs_push(tmp_path):
    db, calls = guarded(open_db(tmp_path / "leo.db")), []
    scheduler = start_scheduler(db, mock_notifier([]), 60, push=calls.append, push_every=10)
    try:
        wait_for(calls, 1)
        due = (datetime.now(ZONE) + timedelta(hours=1)).isoformat()
        scheduler.add({"id": 1, "due": due})
        wait_for(calls, 2)
        scheduler.remove(1)
        wait_for(calls, 3)
        scheduler.remove(99)  # no job: still no error
        wait_for(calls, 4)
    finally:
        scheduler.stop()
    assert len(calls) >= 4 and all(isinstance(c, datetime) for c in calls)
    plain = start_scheduler(db, mock_notifier([]), 60)
    plain.remove(1)
    plain.stop()


# Wait up to 5 s until `calls` has `n` entries.
def wait_for(calls: list, n: int) -> None:
    deadline = time.monotonic() + 5
    while len(calls) < n and time.monotonic() < deadline:
        time.sleep(0.05)
    assert len(calls) >= n
