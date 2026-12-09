"""The catch-up at start (M2.7, the user's rule 5).

A reminder that came due while Leo was off (or asleep) fires once at the next
start, marked late: catch_up runs the scheduler's fire_due at the start time,
before any job is scheduled; the claim makes it fire once only. Reminders lost
by a crash between their claim and the notifier are logged here at start, so
they can be found (they are never fired again: never twice).
The functions are passed in by leo/reminders/scheduler.py.
"""

import logging
from collections.abc import Callable
from datetime import datetime

log = logging.getLogger("leo.reminders")


# Fire the reminders missed while Leo was off, and log any lost ones. Returns the fired ones.
def catch_up(db, notify: Callable[[dict], None], now: datetime, late_after: int,
             fire_due: Callable, lost_reminders: Callable) -> list[dict]:
    for lost in lost_reminders(db):
        log.warning("reminder %s (%r, due %s) was claimed at %s but never shown",
                    lost["id"], lost["text"], lost["due_at"], lost["claimed_at"])
    fired = fire_due(db, notify, now, late_after)
    if fired:
        log.info("catch-up at %s fired %d reminder(s)", now.isoformat(), len(fired))
    return fired
