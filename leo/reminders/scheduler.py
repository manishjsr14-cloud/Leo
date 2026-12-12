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
M2.8: with a phone push sync (leo/reminders/push_sync.py) the scheduler runs it
at start, in the background after every set, move or delete (so a slow or
unreachable ntfy never holds up a reply), and every push_every minutes, which
hands over reminders that come within 3 days and retries failed requests.
M2.9: with `birthdays` (the reminder times), after each reminder fires the
yearly roll (leo/reminders/birthday_roll.py) sets next year's pair of a
birthday reminder, exactly once, and the scheduler adds their jobs and push.
"""

import logging
from collections.abc import Callable
from datetime import datetime
from typing import NamedTuple

from apscheduler.schedulers.background import BackgroundScheduler

from leo.config import BirthdaysConfig
from leo.memory.guarded import Guarded
from leo.reminders.birthday_roll import roll_after_fire
from leo.reminders.catchup import catch_up
from leo.tools.reminder_tools import ZONE, ist_text

log = logging.getLogger("leo.reminders")


class Scheduler(NamedTuple):
    """The running scheduler: add (or replace) a reminder's job, remove one, or stop."""

    add: Callable[[dict], None]
    remove: Callable[[int], None]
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


# Next year's birthday reminders after `fired` (M2.9); [] without `birthdays`
# or for any other reminder.
def roll(db: Guarded, fired: dict | None, now: datetime,
         birthdays: BirthdaysConfig | None) -> list[dict]:
    if fired is None or birthdays is None:
        return []
    return roll_after_fire(db, fired["id"], now, birthdays.eve_time, birthdays.day_time)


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
# marked late), then one APScheduler job per reminder still to come, and the
# phone push sync when `push` is given (M2.8). `clock` gives the real time (a
# test may swap it).
def start_scheduler(db: Guarded, notify: Callable[[dict], None], late_after: int,
                    clock: Callable[[], datetime] = lambda: datetime.now(ZONE),
                    push: Callable[[datetime], object] | None = None,
                    push_every: int = 10,
                    birthdays: BirthdaysConfig | None = None) -> Scheduler:
    caught = catch_up(db, notify, clock(), late_after, fire_due, lost_reminders)
    for fired in caught:  # M2.9: their rolled reminders get jobs below, with the rest
        roll(db, fired, clock(), birthdays)
    scheduler = BackgroundScheduler(timezone=ZONE)

    # Run the phone push sync once, now, in the background (no-op without push).
    def sync_soon() -> None:
        if push is not None:
            scheduler.add_job(lambda: push(clock()), id="push-sync-now",
                              replace_existing=True, misfire_grace_time=None)

    # Fire one reminder, then add the jobs of any birthday reminders it rolled (M2.9).
    def fire(rid: int) -> None:
        for rolled in roll(db, fire_one(db, notify, rid, clock(), late_after), clock(),
                           birthdays):
            add(rolled)

    # Add the job that fires this reminder at its due time (late if Leo slept).
    def add(reminder: dict) -> None:
        scheduler.add_job(fire, "date", args=[reminder["id"]],
                          run_date=datetime.fromisoformat(reminder["due"]),
                          id=f"reminder-{reminder['id']}", replace_existing=True,
                          misfire_grace_time=None)
        sync_soon()

    # Remove a deleted reminder's job (its claim would find nothing anyway) and its push.
    def remove(reminder_id: int) -> None:
        job = scheduler.get_job(f"reminder-{reminder_id}")
        if job is not None:
            job.remove()
        sync_soon()

    with db.read() as c:
        rows = c.execute("SELECT id, due_at FROM reminders WHERE claimed_at IS NULL").fetchall()
    for row in rows:
        scheduler.add_job(fire, "date", args=[row["id"]],
                          run_date=datetime.fromisoformat(row["due_at"]),
                          id=f"reminder-{row['id']}", replace_existing=True,
                          misfire_grace_time=None)
    if push is not None:
        scheduler.add_job(lambda: push(clock()), "interval", minutes=push_every,
                          id="push-sync", coalesce=True, max_instances=1,
                          misfire_grace_time=None)
    scheduler.start()
    sync_soon()
    return Scheduler(add=add, remove=remove, stop=lambda: scheduler.shutdown(wait=False))
