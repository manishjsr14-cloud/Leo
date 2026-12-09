"""The reminder scheduler (M2.7, section 9.1).

The `reminders` table (leo/memory/schema.sql) is the store, the user's choice:
APScheduler keeps its jobs in memory only, and they are rebuilt from the
table at every start (a departure from the plan row's "job store in SQLite":
APScheduler's SQLite store needs SQLAlchemy and its own connection). The
scheduler has its own connection from open_db, guarded by its own lock
(leo/memory/guarded.py), as every part has.
fire_one claims a reminder with one UPDATE ... WHERE claimed_at IS NULL, so it
fires at most once, even across a restart or two jobs at once; the claim is
logged, then the notifier runs, then notified_at is set. A crash between the
claim and the notifier loses that reminder (a known limit): lost_reminders
finds it. A deleted reminder (approved delete_reminder) has no row to claim.
fire_due fires every unclaimed reminder due by `now` (the catch-up at start,
and the checks' clock); a reminder fired more than late_after seconds after its
due time is marked late.
"""

import logging
from collections.abc import Callable
from datetime import datetime
from typing import NamedTuple

from apscheduler.schedulers.background import BackgroundScheduler

from leo.memory.guarded import Guarded
from leo.reminders.catchup import catch_up
from leo.tools.reminder_tools import ZONE, ist_text

log = logging.getLogger("leo.reminders")


class Scheduler(NamedTuple):
    """The running scheduler: add a reminder's job, or stop it."""

    add: Callable[[dict], None]
    stop: Callable[[], None]


# Claim reminder `rid` and show it, at `now`. Returns the fired reminder, or
# None when it is gone (deleted) or already claimed.
def fire_one(db: Guarded, notify: Callable[[dict], None], rid: int, now: datetime,
             late_after: int) -> dict | None:
    with db.write() as c:
        row = c.execute("SELECT id, text, due_at FROM reminders WHERE id = ? "
                        "AND claimed_at IS NULL", (rid,)).fetchone()
        if row is None:
            return None
        late = (now - datetime.fromisoformat(row["due_at"])).total_seconds() > late_after
        c.execute("UPDATE reminders SET claimed_at = ?, late = ? WHERE id = ? "
                  "AND claimed_at IS NULL", (ist_text(now), int(late), rid))
    log.info("reminder %s claimed at %s (due %s, late %s)", rid, ist_text(now),
             row["due_at"], late)
    fired = {"id": rid, "text": row["text"], "due": row["due_at"],
             "fired_at": ist_text(now), "late": late}
    notify(fired)
    with db.write() as c:
        c.execute("UPDATE reminders SET notified_at = ? WHERE id = ?", (ist_text(now), rid))
    return fired


# Fire every unclaimed reminder due at or before `now`, soonest first.
def fire_due(db: Guarded, notify: Callable[[dict], None], now: datetime,
             late_after: int) -> list[dict]:
    with db.read() as c:
        rows = c.execute("SELECT id, due_at FROM reminders WHERE claimed_at IS NULL").fetchall()
    due = sorted((datetime.fromisoformat(r["due_at"]), r["id"]) for r in rows)
    fired = [fire_one(db, notify, rid, now, late_after) for when, rid in due if when <= now]
    return [f for f in fired if f is not None]


# Reminders claimed but never shown (a crash between the claim and the notifier).
def lost_reminders(db: Guarded) -> list[dict]:
    with db.read() as c:
        rows = c.execute("SELECT id, text, due_at, claimed_at FROM reminders "
                         "WHERE claimed_at IS NOT NULL AND notified_at IS NULL").fetchall()
    return [dict(r) for r in rows]


# Start the real-time scheduler: the catch-up first (missed reminders fire once,
# marked late), then one APScheduler job per reminder still to come. `clock`
# gives the real time (a test may swap it).
def start_scheduler(db: Guarded, notify: Callable[[dict], None], late_after: int,
                    clock: Callable[[], datetime] = lambda: datetime.now(ZONE)) -> Scheduler:
    catch_up(db, notify, clock(), late_after, fire_due, lost_reminders)
    scheduler = BackgroundScheduler(timezone=ZONE)

    # Add the job that fires this reminder at its due time (late if Leo slept).
    def add(reminder: dict) -> None:
        scheduler.add_job(lambda: fire_one(db, notify, reminder["id"], clock(), late_after),
                          "date", run_date=datetime.fromisoformat(reminder["due"]),
                          id=f"reminder-{reminder['id']}", replace_existing=True,
                          misfire_grace_time=None)

    with db.read() as c:
        rows = c.execute("SELECT id, due_at FROM reminders WHERE claimed_at IS NULL").fetchall()
    for row in rows:
        add({"id": row["id"], "due": row["due_at"]})
    scheduler.start()
    return Scheduler(add=add, stop=lambda: scheduler.shutdown(wait=False))
