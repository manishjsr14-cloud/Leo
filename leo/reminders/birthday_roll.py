"""Birthday reminders in the reminders table, and the yearly roll (M2.9, rule 3).

set_pair writes one occurrence's two reminders (the day before and the day)
into the `reminders` table, each linked to its contact in
`birthday_reminders`, inside the caller's write transaction. A reminder
whose time has passed is skipped, and a kind the occurrence already has is
not written again (one of each per occurrence, the table's UNIQUE rule).
roll_after_fire runs after a reminder fires (leo/reminders/scheduler.py): if
it was a birthday reminder, next year's pair is set, in one transaction, so
it happens exactly once even when both reminders fire in the same step. The
caller hands the new reminders to the scheduler (job and phone push), as
for any other reminder. A contact deleted meanwhile has nothing to roll.
"""

from datetime import date, datetime, time

from leo.memory.guarded import Guarded
from leo.tools.birthday_dates import following, reminder_times
from leo.tools.reminder_tools import ist_text

TEXTS = {"eve": "{name}'s birthday is tomorrow", "day": "{name}'s birthday is today"}


# Write the reminders of one occurrence not yet set and still to come, on the
# open connection `c` (inside a write). Returns them as [{id, text, due}].
def set_pair(c, contact: dict, occurrence: date, now: datetime, eve: time,
             day: time) -> list[dict]:
    made = []
    for kind, due in reminder_times(occurrence, eve, day):
        if due <= now:
            continue
        found = c.execute("SELECT 1 FROM birthday_reminders WHERE contact_id = ? AND "
                          "occurrence = ? AND kind = ?",
                          (contact["id"], occurrence.isoformat(), kind)).fetchone()
        if found is not None:
            continue
        text = TEXTS[kind].format(name=contact["name"])
        cur = c.execute("INSERT INTO reminders (text, due_at, created_at) VALUES (?, ?, ?)",
                        (text, ist_text(due), ist_text(now)))
        c.execute("INSERT INTO birthday_reminders (reminder_id, contact_id, occurrence, kind) "
                  "VALUES (?, ?, ?, ?)", (cur.lastrowid, contact["id"],
                                          occurrence.isoformat(), kind))
        made.append({"id": cur.lastrowid, "text": text, "due": ist_text(due)})
    return made


# After reminder `reminder_id` fired at `now`: next year's pair for its
# birthday, if it was one. Returns the reminders set ([] for any other reminder).
def roll_after_fire(db: Guarded, reminder_id: int, now: datetime, eve: time,
                    day: time) -> list[dict]:
    with db.write() as c:
        link = c.execute("SELECT b.occurrence, c.id, c.name, c.day, c.month "
                         "FROM birthday_reminders b JOIN contacts c ON c.id = b.contact_id "
                         "WHERE b.reminder_id = ?", (reminder_id,)).fetchone()
        if link is None:
            return []
        contact = {"id": link["id"], "name": link["name"]}
        nxt = following(link["day"], link["month"], date.fromisoformat(link["occurrence"]))
        return set_pair(c, contact, nxt, now, eve, day)
