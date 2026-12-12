"""Tests for keeping ntfy's delayed messages in step with the reminders (M2.8), on a temporary database.

The ntfy client is an in-memory stand-in that records every publish and
cancel and can be made to fail; tests/test_push.py tests the real client.
"""

from datetime import datetime, timedelta

import pytest

from leo.config import Secrets, load_config
from leo.memory.guarded import guarded
from leo.memory.store import open_db
from leo.reminders.push import Ntfy, PushFailed
from leo.reminders.push_sync import handed_pushes, phone_push, push_syncer

T = datetime.fromisoformat("2026-11-30T09:00:00+05:30")
CFG = load_config().push


class StandIn:
    """An ntfy stand-in: records calls; `down` makes every call fail."""

    def __init__(self):
        self.calls: list[tuple] = []
        self.down = False

    # The two calls as an Ntfy client.
    def client(self) -> Ntfy:
        def publish(sequence, deliver, title, text):
            if self.down:
                raise PushFailed("ConnectError")
            self.calls.append(("publish", sequence, deliver.isoformat(), text))

        def cancel(sequence):
            if self.down:
                raise PushFailed("ConnectError")
            self.calls.append(("cancel", sequence))
        return Ntfy(publish=publish, cancel=cancel)


# A database, a stand-in and a sync on them (privacy from `privacy`).
@pytest.fixture
def setup(tmp_path):
    db, ntfy = guarded(open_db(tmp_path / "leo.db")), StandIn()

    # Build the sync with this privacy setting.
    def make(privacy: str = "full"):
        return push_syncer(db, ntfy.client(), CFG.model_copy(update={"privacy": privacy}))
    return db, ntfy, make


# Add a reminder created at T; returns its id.
def add(db, text: str, due: datetime) -> int:
    with db.write() as c:
        return c.execute("INSERT INTO reminders (text, due_at, created_at) VALUES (?, ?, ?)",
                         (text, due.isoformat(), T.isoformat())).lastrowid


# Move a reminder's due time in the table.
def move(db, rid: int, due: datetime) -> None:
    with db.write() as c:
        c.execute("UPDATE reminders SET due_at = ? WHERE id = ?", (due.isoformat(), rid))


# Within 3 days: one publish at its due time; a second sync publishes nothing.
def test_publishes_once(setup):
    db, ntfy, make = setup
    rid = add(db, "call mom", T + timedelta(hours=9))
    sync = make()
    assert len(sync(T)["published"]) == 1
    assert ntfy.calls == [("publish", f"leo-reminder-{rid}-20261130T090000",
                           (T + timedelta(hours=9)).isoformat(), "call mom")]
    assert sync(T + timedelta(minutes=10)) == {"published": [], "cancelled": [], "failed": []}
    assert len(ntfy.calls) == 1


# Further than 3 days: nothing until it is exactly 3 days away.
def test_three_day_window(setup):
    db, _ntfy, make = setup
    due = T + timedelta(days=4, hours=1)
    add(db, "pay rent", due)
    sync = make()
    assert sync(T)["published"] == []
    assert sync(due - timedelta(days=3, seconds=1))["published"] == []
    assert len(sync(due - timedelta(days=3))["published"]) == 1


# Under ntfy's 10 s minimum: no push (the laptop toast still fires).
def test_too_soon(setup):
    db, ntfy, make = setup
    add(db, "now-ish", T + timedelta(seconds=9))
    assert make()(T)["published"] == [] and ntfy.calls == []


# A move inside the window republishes with the same sequence id; out of it, cancels.
def test_moves(setup):
    db, ntfy, make = setup
    rid, sync = add(db, "call mom", T + timedelta(hours=9)), make()
    sync(T)
    move(db, rid, T + timedelta(hours=10))
    assert len(sync(T)["published"]) == 1
    assert ntfy.calls[0][1] == ntfy.calls[1][1] and ntfy.calls[1][2].endswith("19:00:00+05:30")
    move(db, rid, T + timedelta(days=5))
    assert len(sync(T)["cancelled"]) == 1 and ntfy.calls[-1][0] == "cancel"
    assert handed_pushes(db) == {}


# A deleted reminder's push is cancelled; a delivered push is only forgotten.
def test_delete_and_delivered(setup):
    db, ntfy, make = setup
    gone, done = add(db, "gone", T + timedelta(hours=2)), add(db, "done", T + timedelta(hours=1))
    sync = make()
    sync(T)
    with db.write() as c:
        c.execute("DELETE FROM reminders WHERE id = ?", (gone,))
        c.execute("UPDATE reminders SET claimed_at = ? WHERE id = ?",
                  ((T + timedelta(hours=1)).isoformat(), done))
    result = sync(T + timedelta(hours=1))
    assert result["cancelled"] == [f"leo-reminder-{gone}-20261130T090000"]
    assert [c for c in ntfy.calls if c[0] == "cancel"] == [("cancel", result["cancelled"][0])]
    assert handed_pushes(db) == {}


# ntfy down: nothing recorded, no crash; the next sync publishes; a failed cancel is retried.
def test_retries(setup):
    db, ntfy, make = setup
    rid, sync = add(db, "stretch", T + timedelta(hours=8)), make()
    ntfy.down = True
    assert len(sync(T)["failed"]) == 1 and handed_pushes(db) == {}
    ntfy.down = False
    assert len(sync(T + timedelta(minutes=10))["published"]) == 1
    with db.write() as c:
        c.execute("DELETE FROM reminders WHERE id = ?", (rid,))
    ntfy.down = True
    assert len(sync(T + timedelta(minutes=20))["failed"]) == 1 and len(handed_pushes(db)) == 1
    ntfy.down = False
    assert len(sync(T + timedelta(minutes=30))["cancelled"]) == 1 and handed_pushes(db) == {}


# After a restart (a new connection and a new sync), nothing is published again.
def test_restart(setup, tmp_path):
    db, ntfy, make = setup
    add(db, "call mom", T + timedelta(hours=9))
    make()(T)
    again = push_syncer(guarded(open_db(tmp_path / "leo.db")), ntfy.client(), CFG)
    assert again(T + timedelta(minutes=5))["published"] == [] and len(ntfy.calls) == 1


# A reused reminder id (a deleted one's) gets a new sequence id: the old push is
# cancelled, the new one published, never mixed up.
def test_reused_id(setup):
    db, _ntfy, make = setup
    rid, sync = add(db, "old", T + timedelta(hours=2)), make()
    sync(T)
    with db.write() as c:
        c.execute("DELETE FROM reminders WHERE id = ?", (rid,))
        c.execute("INSERT INTO reminders (id, text, due_at, created_at) VALUES (?, ?, ?, ?)",
                  (rid, "new", (T + timedelta(hours=3)).isoformat(),
                   (T + timedelta(minutes=1)).isoformat()))
    result = sync(T + timedelta(minutes=1))
    assert result["cancelled"] == [f"leo-reminder-{rid}-20261130T090000"]
    assert result["published"] == [f"leo-reminder-{rid}-20261130T090100"]


# Generic privacy: the published text has no word of the reminder.
def test_generic(setup):
    db, ntfy, make = setup
    add(db, "call the bank", T + timedelta(hours=7))
    make("generic")(T)
    assert ntfy.calls[0][3] == "Leo reminder, 4:00 pm"


# No topic, or a short one: push off with the reason; a good topic: on.
def test_phone_push(tmp_path):
    db = guarded(open_db(tmp_path / "leo.db"))
    sync, line = phone_push(CFG, Secrets(_env_file=None), db)
    assert sync is None and "off" in line and "NTFY_TOPIC" in line
    sync, line = phone_push(CFG, Secrets(_env_file=None, ntfy_topic="short"), db)
    assert sync is None and "32-64" in line
    sync, line = phone_push(CFG, Secrets(_env_file=None, ntfy_topic="t" * 40), db)
    assert callable(sync) and line == f"Phone push: on (ntfy, privacy {CFG.privacy})."
    assert "t" * 40 not in line
