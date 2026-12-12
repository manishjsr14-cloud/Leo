"""The M2.9 check's own reads and seeds: CalDAV client and SQL, none of Leo's code.

"Server shows" in the BD set means read back with a separate CalDAV client:
this file writes and reads the calendar with caldav and icalendar directly
(through evals/radicale_seed.py, the M2.6 check's client) and the tables with
plain SQL. A seeded birthday is one yearly all-day series "<name>'s birthday"
marked X-LEO-KIND:birthday / X-LEO-CONTACT, its contact row and its two
reminders linked in birthday_reminders (the set's conversion notes).
occurrences_on asks the server itself to expand the stored series for one
day (a CalDAV time-range query with expand), so 29 February's 2027
occurrence comes from Radicale, not from Leo's date code.
"""

import sqlite3
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from icalendar import Calendar, Event

from evals.radicale_seed import calendar_of, stored
from evals.radicale_server import Server

IST = ZoneInfo("Asia/Kolkata")
SEED_TEXTS = {"eve": "{name}'s birthday is tomorrow", "day": "{name}'s birthday is today"}


# The iCalendar text of a seeded Leo-marked birthday series.
def series_ics(name: str, day: int, month: int, first: date, contact_id: int) -> str:
    event = Event()
    event.add("uid", f"leo-birthday-{name.lower()}@leo")
    event.add("summary", f"{name}'s birthday")
    event.add("dtstamp", datetime(2026, 11, 29, 12, 0))
    event.add("dtstart", first)
    event.add("dtend", first + timedelta(days=1))
    event.add("rrule", {"freq": "yearly", "bymonth": month, "bymonthday": day})
    event.add("x-leo-kind", "birthday")
    event.add("x-leo-contact", str(contact_id))
    calendar = Calendar()
    calendar.add("prodid", "-//Leo check//seed//EN")
    calendar.add("version", "2.0")
    calendar.add_component(event)
    return calendar.to_ical().decode("utf-8")


# Seed the dialog's birthdays: series on the server, contact, reminders and links.
def seed_birthdays(server: Server, db: Path, entries: list[dict], now: str) -> None:
    conn = sqlite3.connect(db)
    with calendar_of(server) as calendar:
        for obj in calendar.events():
            obj.delete()
        for entry in entries:
            first = date.fromisoformat(entry["first"])
            uid = f"leo-birthday-{entry['name'].lower()}@leo"
            cid = conn.execute("INSERT INTO contacts (name, day, month, year, event_uid, "
                               "created_at) VALUES (?, ?, ?, NULL, ?, ?)",
                               (entry["name"], entry["day"], entry["month"], uid, now)).lastrowid
            calendar.save_event(series_ics(entry["name"], entry["day"], entry["month"], first,
                                           cid))
            for kind, due in zip(("eve", "day"), entry["reminders"], strict=True):
                rid = conn.execute("INSERT INTO reminders (text, due_at, created_at) "
                                   "VALUES (?, ?, ?)", (SEED_TEXTS[kind].format(
                                       name=entry["name"]), due, now)).lastrowid
                conn.execute("INSERT INTO birthday_reminders (reminder_id, contact_id, "
                             "occurrence, kind) VALUES (?, ?, ?, ?)",
                             (rid, cid, first.isoformat(), kind))
    conn.commit()
    conn.close()


# Every stored object as {uid: iCalendar text} (the M2.6 client, no expansion).
def objects(server: Server) -> dict[str, str]:
    return stored(server)


# The one VEVENT of a stored object.
def vevent(text: str):
    return next(iter(Calendar.from_ical(text).walk("VEVENT")))


# One stored object as plain facts: title, all-day, rrule parts, Leo mark, contact.
def facts(text: str) -> dict:
    event = vevent(text)
    rule = event.get("rrule")
    return {"title": str(event.get("summary", "")),
            "all_day": not isinstance(event.decoded("dtstart"), datetime),
            "rrule": {k: [str(v) for v in vals] for k, vals in rule.items()} if rule else None,
            "leo_mark": str(event.get("x-leo-kind", "")).lower() == "birthday",
            "contact": str(event.get("x-leo-contact", "")) or None}


# The titles of the occurrences the server expands on `day` (time-range query with expand).
def occurrences_on(server: Server, day: date) -> list[dict]:
    start = datetime.combine(day, time(0), IST)
    with calendar_of(server) as calendar:
        found = calendar.search(start=start, end=start + timedelta(days=1), event=True,
                                expand=True)
        out = []
        for obj in found:
            for c in obj.icalendar_instance.walk("VEVENT"):
                when = c.decoded("dtstart")
                out.append({"title": str(c.get("summary", "")),
                            "start": when.isoformat(),
                            "leo_mark": str(c.get("x-leo-kind", "")).lower() == "birthday"})
    return out


# The rows of the tables the set judges, as plain lists (a snapshot of one moment).
def tables(db: Path) -> dict[str, list]:
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    queries = {"contacts": "SELECT id, name, day, month, year, event_uid FROM contacts",
               "reminders": "SELECT id, text, due_at, claimed_at FROM reminders",
               "birthday_reminders": "SELECT reminder_id, contact_id, occurrence, kind "
                                     "FROM birthday_reminders",
               "reminder_pushes": "SELECT sequence_id, reminder_id, deliver_at "
                                  "FROM reminder_pushes"}
    out = {name: [dict(r) for r in conn.execute(sql + " ORDER BY 1")]
           for name, sql in queries.items()}
    conn.close()
    return out
