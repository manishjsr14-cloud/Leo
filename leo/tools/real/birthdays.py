"""Real birthday tools: contacts, the Leo-marked yearly series and its reminders (M2.9).

Built on the `contacts`, `birthday_reminders` and `reminders` tables (their
own guarded connection, leo/memory/guarded.py) and the Radicale calendar
(leo/tools/real/calendar_server.py). Code calls them, never a model:
  - save_birthday: refused when the name is already saved (case ignored) or
    its series is already on the server, so a person never gets a second
    series. Writes the contact, then the series (uid "leo-birthday-<name>@leo",
    marked X-LEO-KIND:birthday; if the server can't be reached the contact is
    removed again and nothing is saved), then the next occurrence's reminders
    (leo/reminders/birthday_roll.py: passed ones skipped; when both have
    passed, next year's pair). on_set(reminder) hands each to the scheduler
    (its job and the phone push), as set_reminder does;
  - list_birthdays: every saved birthday with its next occurrence, soonest first;
  - change_birthday (🔴): the same series rewritten for the new day, the
    contact updated, its unfired reminders replaced;
  - delete_birthday (🔴): the series, the contact and its unfired reminders
    (on_delete cancels their jobs and pushes). Both refuse an object without
    the Leo birthday mark (the user's rule 4).
Every call is appended to `log` when one is given, as the other tools do.
"""

import sqlite3
from collections.abc import Callable
from datetime import date, datetime

from caldav.lib import error as dav_error

from leo.config import BirthdaysConfig
from leo.memory.guarded import Guarded, guarded
from leo.reminders.birthday_roll import set_pair
from leo.tools.base import NotSupported, Tool, ToolArgs, ToolCall, ToolError
from leo.tools.birthday_dates import following, next_occurrence
from leo.tools.birthday_tools import make_tools
from leo.tools.real.calendar_ics import birthday_ics, is_leo_birthday
from leo.tools.reminder_tools import ist_text


# The series uid for a person (one per name, so a second save meets the first).
def birthday_uid(name: str) -> str:
    return f"leo-birthday-{name.lower()}@leo"


# One contact row as the birthday dict the tools return, with its next occurrence.
def birthday_of(row: sqlite3.Row, today: date) -> dict:
    return {"id": row["id"], "name": row["name"], "day": row["day"], "month": row["month"],
            "year": row["year"], "uid": row["event_uid"],
            "next": next_occurrence(row["day"], row["month"], today).isoformat()}


# Build the 4 birthday tools. `server` is the calendar context manager; `now`
# gives the time; on_set / on_delete reach the scheduler (M2.7, M2.8).
def real_birthday_tools(server: Callable, conn: sqlite3.Connection | Guarded,
                        cfg: BirthdaysConfig, now: Callable[[], datetime],
                        on_set: Callable[[dict], None] | None = None,
                        on_delete: Callable[[int], None] | None = None,
                        log: list[ToolCall] | None = None) -> list[Tool]:
    db = guarded(conn)

    # The contact row with this id, or a ToolError.
    def contact(contact_id: int) -> sqlite3.Row:
        with db.read() as c:
            row = c.execute("SELECT * FROM contacts WHERE id = ?", (contact_id,)).fetchone()
        if row is None:
            raise ToolError(f"no contact with id {contact_id}")
        return row

    # The stored series for `uid` (None when it is gone), refused without the mark.
    def marked_series(calendar, uid: str):
        try:
            obj = calendar.event_by_uid(uid)
            if not obj.data:  # caldav may return it unloaded
                obj.load()
        except dav_error.NotFoundError:
            return None
        if not is_leo_birthday(obj.data):
            raise NotSupported("repeating", uid)
        return obj

    # Set the reminders of the first occurrence still to come (two years at most).
    def first_reminders(c, person: dict, first: date) -> list[dict]:
        made = set_pair(c, person, first, now(), cfg.eve_time, cfg.day_time)
        if not made:  # both have passed: next year's pair
            made = set_pair(c, person, following(person["day"], person["month"], first), now(),
                            cfg.eve_time, cfg.day_time)
        return made

    # Remove the contact's unfired reminders and every link; returns their ids.
    def drop_reminders(c, contact_id: int) -> list[int]:
        ids = [r["id"] for r in c.execute(
            "SELECT r.id FROM reminders r JOIN birthday_reminders b ON b.reminder_id = r.id "
            "WHERE b.contact_id = ? AND r.claimed_at IS NULL", (contact_id,)).fetchall()]
        c.executemany("DELETE FROM reminders WHERE id = ?", [(i,) for i in ids])
        c.execute("DELETE FROM birthday_reminders WHERE contact_id = ? AND reminder_id IN "
                  f"({','.join('?' * len(ids)) or 'NULL'})", (contact_id, *ids))
        return ids

    # Save a new birthday: contact, series, reminders.
    def save_birthday(args) -> dict:
        name, today = args.name.capitalize(), now().date()
        with db.read() as c:
            if c.execute("SELECT 1 FROM contacts WHERE lower(name) = ?",
                         (name.lower(),)).fetchone():
                raise ToolError(f"{name}'s birthday is already saved")
        first, uid = next_occurrence(args.day, args.month, today), birthday_uid(name)
        with db.write() as c:
            contact_id = c.execute(
                "INSERT INTO contacts (name, day, month, year, event_uid, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (name, args.day, args.month, args.year, uid, ist_text(now()))).lastrowid
        try:
            with server() as calendar:
                if marked_series(calendar, uid) is not None:
                    raise ToolError(f"{name}'s birthday is already on the calendar")
                calendar.save_event(birthday_ics(uid, name, args.day, args.month, first,
                                                 contact_id))
        except ToolError:
            with db.write() as c:  # nothing is saved without its series
                c.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
            raise
        person = {"id": contact_id, "name": name, "day": args.day, "month": args.month}
        with db.write() as c:
            made = first_reminders(c, person, first)
        for reminder in made:
            if on_set is not None:
                on_set(reminder)
        return {"contact_id": contact_id, "name": name, "day": args.day, "month": args.month,
                "year": args.year, "next": first.isoformat(), "today": first == today,
                "uid": uid, "reminders": made}

    # Every saved birthday, soonest first.
    def list_birthdays(args) -> list[dict]:
        with db.read() as c:
            rows = c.execute("SELECT * FROM contacts").fetchall()
        today = now().date()
        return sorted((birthday_of(r, today) for r in rows), key=lambda b: (b["next"], b["name"]))

    # Change a birthday's day (🔴): the same series rewritten, new reminders.
    def change_birthday(args) -> dict:
        row, today = contact(args.contact_id), now().date()
        first = next_occurrence(args.day, args.month, today)
        with server() as calendar:
            obj = marked_series(calendar, row["event_uid"])
            text = birthday_ics(row["event_uid"], row["name"], args.day, args.month, first,
                                row["id"])
            if obj is None:
                calendar.save_event(text)
            else:
                obj.data = text
                obj.save()
        person = {"id": row["id"], "name": row["name"], "day": args.day, "month": args.month}
        with db.write() as c:
            c.execute("UPDATE contacts SET day = ?, month = ?, year = ? WHERE id = ?",
                      (args.day, args.month, args.year, row["id"]))
            dropped = drop_reminders(c, row["id"])
            made = first_reminders(c, person, first)
        for reminder_id in dropped:
            if on_delete is not None:
                on_delete(reminder_id)
        for reminder in made:
            if on_set is not None:
                on_set(reminder)
        return {"contact_id": row["id"], "name": row["name"], "day": args.day,
                "month": args.month, "next": first.isoformat(), "today": first == today,
                "reminders": made}

    # Remove a birthday (🔴): its series, contact and unfired reminders.
    def delete_birthday(args) -> dict:
        row = contact(args.contact_id)
        with server() as calendar:
            obj = marked_series(calendar, row["event_uid"])
            if obj is not None:
                obj.delete()
        with db.write() as c:
            dropped = drop_reminders(c, row["id"])
            c.execute("DELETE FROM birthday_reminders WHERE contact_id = ?", (row["id"],))
            c.execute("DELETE FROM contacts WHERE id = ?", (row["id"],))
        for reminder_id in dropped:
            if on_delete is not None:
                on_delete(reminder_id)
        return {"deleted": row["id"], "name": row["name"], "day": row["day"],
                "month": row["month"], "reminders": dropped}

    # Run `fn`, add the call (or its error) to the log, return its result.
    def logged(name: str, fn: Callable) -> Callable:
        def run(args: ToolArgs):
            try:
                result = fn(args)
            except ToolError as error:
                if log is not None:
                    log.append(ToolCall(tool=name, args=args.model_dump(mode="json"),
                                        result={"error": str(error)}))
                raise
            if log is not None:
                log.append(ToolCall(tool=name, args=args.model_dump(mode="json"), result=result))
            return result
        return run

    functions = {"save_birthday": save_birthday, "list_birthdays": list_birthdays,
                 "change_birthday": change_birthday, "delete_birthday": delete_birthday}
    return make_tools({name: logged(name, fn) for name, fn in functions.items()})
