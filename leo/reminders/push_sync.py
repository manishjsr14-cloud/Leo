"""Keep ntfy's delayed messages in step with the reminders table (M2.8, section 9.1).

The `reminders` table says which pushes should exist: one for every reminder
not yet fired that is due within push.ahead_days (3) and at least
push.min_delay_seconds (10) from now. The `reminder_pushes` table records the
pushes handed to ntfy. sync_pushes compares the two:
  - a push whose reminder is gone (cancelled) or now further out than 3 days
    is cancelled (DELETE); a push whose delivery time has passed is only
    forgotten (ntfy has delivered it);
  - a reminder with no push, or with a push at another time (moved), is
    published; the same sequence id replaces the old message on ntfy.
So a reminder never has two pushes, also after a restart: the table survives,
and a publish again would only replace the message. A request that fails
(ntfy can't be reached, or refuses) leaves the row as it was and is tried
again at the next sync; nothing else changes (the laptop toast still fires).
The scheduler runs a sync at start, after every set, move or delete (in the
background), and every push.sync_minutes (leo/reminders/scheduler.py).
One lock keeps two syncs from running at once. The sync has its own database
connection, guarded by its own lock (leo/memory/guarded.py).
"""

import logging
import threading
from collections.abc import Callable
from datetime import datetime, timedelta

from leo.config import PushConfig, Secrets
from leo.memory.guarded import Guarded
from leo.reminders.push import (
    Ntfy,
    PushFailed,
    ntfy_client,
    push_words,
    sequence_id,
    topic_problem,
)
from leo.tools.reminder_tools import ist_text

log = logging.getLogger("leo.reminders")


# The pushes that should exist at `now`: {sequence id: reminder {id, text, due, created}}.
def wanted_pushes(db: Guarded, cfg: PushConfig, now: datetime) -> dict[str, dict]:
    with db.read() as c:
        rows = c.execute("SELECT id, text, due_at, created_at FROM reminders "
                         "WHERE claimed_at IS NULL").fetchall()
    first = now + timedelta(seconds=cfg.min_delay_seconds)
    last = now + timedelta(days=cfg.ahead_days)
    wanted = {}
    for row in rows:
        reminder = {"id": row["id"], "text": row["text"], "due": row["due_at"],
                    "created": row["created_at"]}
        if first <= datetime.fromisoformat(row["due_at"]) <= last:
            wanted[sequence_id(reminder)] = reminder
    return wanted


# The pushes handed to ntfy: {sequence id: {reminder_id, deliver_at, sent_at}}.
def handed_pushes(db: Guarded) -> dict[str, dict]:
    with db.read() as c:
        rows = c.execute("SELECT sequence_id, reminder_id, deliver_at, sent_at "
                         "FROM reminder_pushes").fetchall()
    return {row["sequence_id"]: dict(row) for row in rows}


# Build the sync for one database and one ntfy client. sync(now) returns what it
# did: {"published": [...], "cancelled": [...], "failed": [...]} (sequence ids).
def push_syncer(db: Guarded, ntfy: Ntfy, cfg: PushConfig) -> Callable[[datetime], dict]:
    lock = threading.Lock()

    # Forget one handed push.
    def forget(sequence: str) -> None:
        with db.write() as c:
            c.execute("DELETE FROM reminder_pushes WHERE sequence_id = ?", (sequence,))

    # Cancel the pushes no reminder wants any more; forget the delivered ones.
    def cancel_unwanted(wanted: dict, handed: dict, now: datetime, done: dict) -> None:
        for sequence, row in handed.items():
            if sequence in wanted:
                continue
            if datetime.fromisoformat(row["deliver_at"]) <= now:
                forget(sequence)
                continue
            try:
                ntfy.cancel(sequence)
            except PushFailed as error:
                log.warning("push for reminder %s not cancelled yet (%s); retried at the "
                            "next sync", row["reminder_id"], error)
                done["failed"].append(sequence)
                continue
            forget(sequence)
            done["cancelled"].append(sequence)

    # Publish every wanted push that ntfy does not hold at its due time.
    def publish_missing(wanted: dict, handed: dict, now: datetime, done: dict) -> None:
        for sequence, reminder in wanted.items():
            if sequence in handed and handed[sequence]["deliver_at"] == reminder["due"]:
                continue
            due = datetime.fromisoformat(reminder["due"])
            try:
                ntfy.publish(sequence, due, *push_words(reminder, cfg.privacy))
            except PushFailed as error:
                log.warning("push for reminder %s not handed to ntfy yet (%s); retried at "
                            "the next sync", reminder["id"], error)
                done["failed"].append(sequence)
                continue
            with db.write() as c:
                c.execute("INSERT INTO reminder_pushes (sequence_id, reminder_id, deliver_at, "
                          "sent_at) VALUES (?, ?, ?, ?) ON CONFLICT (sequence_id) DO UPDATE "
                          "SET deliver_at = excluded.deliver_at, sent_at = excluded.sent_at",
                          (sequence, reminder["id"], reminder["due"], ist_text(now)))
            done["published"].append(sequence)

    # One sync at `now`: cancels first, then publishes.
    def sync(now: datetime) -> dict:
        with lock:
            done = {"published": [], "cancelled": [], "failed": []}
            wanted, handed = wanted_pushes(db, cfg, now), handed_pushes(db)
            cancel_unwanted(wanted, handed, now, done)
            publish_missing(wanted, handed, now, done)
            return done

    return sync


# The CLI's push sync on `db` from config and .env, or None (push off) with the reason.
def phone_push(cfg: PushConfig, secrets: Secrets, db: Guarded) -> tuple[Callable | None, str]:
    topic = secrets.ntfy_topic.get_secret_value()
    problem = topic_problem(topic)
    if problem:
        return None, f"Phone push: off ({problem})."
    ntfy = ntfy_client(cfg.ntfy_url, topic, secrets.ntfy_token.get_secret_value(),
                       cfg.timeout_seconds)
    return push_syncer(db, ntfy, cfg), f"Phone push: on (ntfy, privacy {cfg.privacy})."
