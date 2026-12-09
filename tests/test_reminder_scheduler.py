"""Tests for the reminder scheduler, catch-up and notifiers (M2.7), on a temporary database."""

import sys
import threading
import time
import types
from datetime import datetime, timedelta

import pytest

from leo.memory.guarded import guarded
from leo.memory.store import open_db
from leo.reminders import notify as notify_mod
from leo.reminders.catchup import catch_up
from leo.reminders.notify import mock_notifier, pick_notifier, toast_words
from leo.reminders.scheduler import fire_due, fire_one, lost_reminders, start_scheduler
from leo.tools.reminder_tools import ZONE

T = datetime.fromisoformat("2026-11-30T09:00:00+05:30")


# A guarded connection to the test database, with reminders (text, due) inserted.
def db_with(tmp_path, *reminders):
    db = guarded(open_db(tmp_path / "leo.db"))
    with db.write() as c:
        for text, due in reminders:
            c.execute("INSERT INTO reminders (text, due_at, created_at) VALUES (?, ?, ?)",
                      (text, due.isoformat(), T.isoformat()))
    return db


# A due reminder fires once, on time (not late); a second pass fires nothing.
def test_fires_once(tmp_path):
    db, log = db_with(tmp_path, ("call the plumber", T + timedelta(minutes=20))), []
    assert fire_due(db, mock_notifier(log), T + timedelta(minutes=19), 60) == []
    fired = fire_due(db, mock_notifier(log), T + timedelta(minutes=20), 60)
    assert [f["text"] for f in fired] == ["call the plumber"] and not fired[0]["late"]
    assert fire_due(db, mock_notifier(log), T + timedelta(minutes=30), 60) == []
    assert len(log) == 1 and lost_reminders(db) == []


# A deleted reminder never fires.
def test_deleted_never_fires(tmp_path):
    db, log = db_with(tmp_path, ("check-in", T + timedelta(hours=4))), []
    with db.write() as c:
        c.execute("DELETE FROM reminders")
    assert fire_due(db, mock_notifier(log), T + timedelta(hours=4), 60) == [] and log == []
    assert fire_one(db, mock_notifier(log), 1, T + timedelta(hours=4), 60) is None


# Missed while off: fires once at start, marked late; not again five minutes later.
def test_catch_up_late_once(tmp_path):
    db, log = db_with(tmp_path, ("stretch", T + timedelta(hours=1))), []
    start = T + timedelta(hours=2)

    fired = catch_up(db, mock_notifier(log), start, 60, fire_due, lost_reminders)
    assert len(fired) == 1 and fired[0]["late"] and fired[0]["fired_at"] == start.isoformat()
    assert fire_due(db, mock_notifier(log), start + timedelta(minutes=5), 60) == []
    assert len(log) == 1
    assert toast_words(fired[0]) == ("Leo reminder (late)", "stretch (was due 10:00 am)")


# A restart (a second connection to the same file) never fires it twice.
def test_restart_fires_once(tmp_path):
    first, log = db_with(tmp_path, ("bill", T + timedelta(hours=9))), []
    second = guarded(open_db(tmp_path / "leo.db"))
    assert len(fire_due(first, mock_notifier(log), T + timedelta(hours=9), 60)) == 1
    assert fire_due(second, mock_notifier(log), T + timedelta(hours=9), 60) == []
    assert len(log) == 1


# Two threads on two connections claiming at the same moment: one firing.
def test_two_threads_fire_once(tmp_path):
    db_with(tmp_path, ("x", T))
    log, barrier = [], threading.Barrier(2)

    # Wait for the other thread, then try to fire reminder 1.
    def claim():
        db = guarded(open_db(tmp_path / "leo.db"))
        barrier.wait()
        fire_one(db, mock_notifier(log), 1, T, 60)

    threads = [threading.Thread(target=claim) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(log) == 1


# A crash between the claim and the notifier loses it: logged, never fired again.
def test_lost_reminder_is_found_not_refired(tmp_path):
    db, log = db_with(tmp_path, ("x", T)), []

    # A notifier that fails like a crash would.
    def broken(fired):
        raise RuntimeError("crash")

    with pytest.raises(RuntimeError):
        fire_due(db, broken, T, 60)
    assert [r["text"] for r in lost_reminders(db)] == ["x"]
    assert fire_due(db, mock_notifier(log), T + timedelta(minutes=1), 60) == [] and log == []


# Real clock, real APScheduler: one set while running and one already in the
# table at start (rebuilt from the table) both fire once, within 60 s of due.
def test_real_apscheduler(tmp_path):
    now = datetime.now(ZONE)
    db, log = db_with(tmp_path, ("from the table", now + timedelta(seconds=1))), []
    scheduler = start_scheduler(db, mock_notifier(log), 60)
    try:
        due = now + timedelta(seconds=1.5)
        with db.write() as c:
            cur = c.execute("INSERT INTO reminders (text, due_at, created_at) VALUES (?, ?, ?)",
                            ("added", due.isoformat(), now.isoformat()))
        scheduler.add({"id": cur.lastrowid, "due": due.isoformat()})
        deadline = time.monotonic() + 10
        while len(log) < 2 and time.monotonic() < deadline:
            time.sleep(0.1)
    finally:
        scheduler.stop()
    assert sorted(f["text"] for f in log) == ["added", "from the table"]
    for fired in log:
        late_by = datetime.fromisoformat(fired["fired_at"]) - datetime.fromisoformat(fired["due"])
        assert timedelta(seconds=-1) <= late_by <= timedelta(seconds=60) and not fired["late"]


# The notifier config picks: the mock records; windows loads deploy/windows/toast.py.
def test_notifiers(monkeypatch):
    log = []
    pick_notifier("mock", log)({"text": "a"})
    assert log == [{"text": "a"}]
    shown = []
    fake = types.ModuleType("win11toast")
    fake.notify = lambda title, body: shown.append((title, body))
    monkeypatch.setitem(sys.modules, "win11toast", fake)
    show = notify_mod.windows_notifier()
    show({"text": "stretch", "late": False, "due": T.isoformat()})
    assert shown == [("Leo reminder", "stretch")]
