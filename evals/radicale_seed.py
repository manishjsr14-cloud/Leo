"""The M2.6 check's own CalDAV client: seed the throwaway calendar and read it back.

"Server shows" in the set means read back with a separate CalDAV client, not
Leo: this file uses caldav and icalendar directly and none of Leo's
calendar code. seed() empties the calendar and writes the set's events
(a weekly RRULE and an all-day DATE where the set says so); stored() reads
every object as it is stored (no expansion) as {uid: iCalendar text}.
stored_files() reads the same calendar straight from the .ics files in the
throwaway server's data folder (no HTTP at all), for the report's
cross-check of every "server shows" result (the user's request).
"""

from contextlib import contextmanager
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import caldav
from icalendar import Calendar, Event

from evals.radicale_server import TEST_PASSWORD, TEST_USER, Server

IST = ZoneInfo("Asia/Kolkata")  # seed times are stored with TZID, as a phone would


# The throwaway server's calendar "leo" (made if missing), through a fresh client
# that is closed afterwards (Radicale allows 8 open connections).
@contextmanager
def calendar_of(server: Server):
    with caldav.DAVClient(url=server.url, username=TEST_USER, password=TEST_PASSWORD,
                          timeout=10) as client:
        principal = client.principal()
        found = [c for c in principal.calendars() if str(c.url).rstrip("/").endswith("/leo")]
        yield found[0] if found else principal.make_calendar(name="leo", cal_id="leo")


# The iCalendar text for one seed entry of the set.
def seed_ics(entry: dict) -> str:
    event = Event()
    event.add("uid", entry["uid"])
    event.add("summary", entry["title"])
    event.add("dtstamp", datetime(2026, 11, 29, 12, 0))
    if "all_day" in entry:
        day = date.fromisoformat(entry["all_day"])
        event.add("dtstart", day)
        event.add("dtend", day + timedelta(days=1))
    else:
        event.add("dtstart", datetime.fromisoformat(entry["start"]).astimezone(IST))
        event.add("dtend", datetime.fromisoformat(entry["end"]).astimezone(IST))
    if "rrule" in entry:
        event.add("rrule", dict(part.split("=") for part in entry["rrule"].split(";")))
    calendar = Calendar()
    calendar.add("prodid", "-//Leo check//seed//EN")
    calendar.add("version", "2.0")
    calendar.add_component(event)
    calendar.add_missing_timezones()
    return calendar.to_ical().decode("utf-8")


# Empty the calendar, then write every seed entry.
def seed(server: Server, entries: list[dict]) -> None:
    with calendar_of(server) as calendar:
        for obj in calendar.events():
            obj.delete()
        for entry in entries:
            calendar.save_event(seed_ics(entry))


# Every stored object as {uid: iCalendar text}, read as it is (no expansion).
def stored(server: Server) -> dict[str, str]:
    out = {}
    with calendar_of(server) as calendar:
        for obj in calendar.events():
            if not obj.data:  # caldav may list objects unloaded
                obj.load()
            uid = str(next(iter(Calendar.from_ical(obj.data).walk("VEVENT"))).get("uid"))
            out[uid] = obj.data
    return out


# The one VEVENT of a stored object, decoded: (summary, start, end, has rrule).
def event_fields(text: str) -> tuple[str, object, object, bool]:
    event = next(iter(Calendar.from_ical(text).walk("VEVENT")))
    return (str(event.get("summary")), event.decoded("dtstart"), event.decoded("dtend"),
            event.get("rrule") is not None)


# The calendar's .ics files in the server's data folder, as {uid: iCalendar text}.
def stored_files(server: Server) -> dict[str, str]:
    folder = server.folder / "collections" / "collection-root" / TEST_USER / "leo"
    out = {}
    for path in sorted(folder.glob("*.ics")):
        text = path.read_text(encoding="utf-8")
        uid = str(next(iter(Calendar.from_ical(text).walk("VEVENT"))).get("uid"))
        out[uid] = text
    return out
