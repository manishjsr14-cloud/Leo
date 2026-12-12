"""Calendar objects (iCalendar text) to and from Leo's event dicts (M2.6).

Leo's calendar tools speak plain dicts: {"id", "title", "start", "end"} with
ISO times. Here they are turned into VEVENTs for Radicale and back:
  - every time Leo writes carries TZID Asia/Kolkata (language.timezone) and
    a VTIMEZONE, so phones and Thunderbird show it right; every time Leo
    reads is turned into IST (a floating time is taken as IST, a UTC or other
    zone is converted);
  - an all-day event (DTSTART is a date) stays all-day: it is read as
    midnight to midnight IST with "all_day": True, never as a 00:00 event;
  - an occurrence of a repeating event (expanded by caldav: it has a
    RECURRENCE-ID) gets its own id "<uid>#<occurrence start>" and
    "recurring": True; a repeating event is never written (the user's rule);
  - every event read from the server is marked "untrusted": True, because
    its title may come from a phone or an imported .ics file; titles are
    wrapped in the untrusted-data markers where they enter a model prompt.
M2.9: a birthday is one all-day yearly series "<name>'s birthday", marked
X-LEO-KIND:birthday and X-LEO-CONTACT:<contact id>; the only repeating
series Leo writes (the user's rule 4), and only through the birthday tools.
29 February repeats on the last day of February (BYMONTHDAY=-1), so it falls
on 28 February in a non-leap year.
"""

import uuid
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from icalendar import Calendar, Event

from leo.config import load_config

ZONE = ZoneInfo(load_config().language.timezone)
PRODID = "-//Leo//Leo calendar//EN"


# A DTSTART / DTEND value as an IST datetime (dates as midnight IST).
def to_ist(value) -> datetime:
    if isinstance(value, datetime):
        return value.replace(tzinfo=ZONE) if value.tzinfo is None else value.astimezone(ZONE)
    return datetime.combine(value, time(0), ZONE)


# True when the iCalendar component holds a repeating event or one of its occurrences.
def repeats(component) -> bool:
    return any(component.get(key) is not None for key in ("rrule", "rdate", "recurrence-id"))


# One expanded VEVENT as Leo's event dict.
def event_dict(component) -> dict:
    start = component.decoded("dtstart")
    end = component.decoded("dtend") if component.get("dtend") is not None else None
    all_day = not isinstance(start, datetime)
    if end is None:
        end = start + (timedelta(days=1) if all_day else timedelta(0))
    uid = str(component.get("uid"))
    event = {"id": uid, "title": str(component.get("summary", "")),
             "start": to_ist(start).isoformat(), "end": to_ist(end).isoformat(),
             "untrusted": True}
    if all_day:
        event["all_day"] = True
    if repeats(component):
        occurrence = component.get("recurrence-id")
        if occurrence is not None:
            event["id"] = f"{uid}#{to_ist(component.decoded('recurrence-id')).isoformat()}"
        event["recurring"] = True
    return event


# True when an event id names an occurrence of a repeating event.
def is_occurrence_id(event_id: str) -> bool:
    return "#" in event_id


# The iCalendar text for a new event, with a fresh uid. Returns (uid, text).
def new_event_ics(title: str, start: datetime, end: datetime) -> tuple[str, str]:
    uid = f"{uuid.uuid4()}@leo"
    event = Event()
    event.add("uid", uid)
    event.add("summary", title)
    event.add("dtstamp", datetime.now(UTC))
    event.add("dtstart", start.astimezone(ZONE))
    event.add("dtend", end.astimezone(ZONE))
    calendar = Calendar()
    calendar.add("prodid", PRODID)
    calendar.add("version", "2.0")
    calendar.add_component(event)
    calendar.add_missing_timezones()
    return uid, calendar.to_ical().decode("utf-8")


# The stored object's iCalendar text with its one VEVENT moved to start..end
# (same UID, a fresh DTSTAMP). The caller has checked it does not repeat.
def moved_ics(text: str, start: datetime, end: datetime) -> str:
    calendar = Calendar.from_ical(text)
    for component in calendar.walk("VEVENT"):
        for key in ("dtstart", "dtend", "dtstamp", "duration"):
            component.pop(key, None)
        component.add("dtstart", start.astimezone(ZONE))
        component.add("dtend", end.astimezone(ZONE))
        component.add("dtstamp", datetime.now(UTC))
    calendar.add_missing_timezones()
    return calendar.to_ical().decode("utf-8")


# The stored object's VEVENTs (one, or a series with its overrides).
def vevents(text: str) -> list:
    return list(Calendar.from_ical(text).walk("VEVENT"))


# True when the stored event is all-day (its DTSTART is a date).
def stored_all_day(text: str) -> bool:
    return any(isinstance(c.decoded("dtstart"), date) and not isinstance(
        c.decoded("dtstart"), datetime) for c in vevents(text))


# The RRULE of a yearly birthday on `day` `month` (29 February: February's last day).
def birthday_rule(day: int, month: int) -> dict:
    return {"freq": "yearly", "bymonth": month, "bymonthday": -1 if (month, day) == (2, 29)
            else day}


# The iCalendar text of a Leo-marked yearly all-day birthday series that starts
# on `first` (its next occurrence).
def birthday_ics(uid: str, name: str, day: int, month: int, first: date,
                 contact_id: int) -> str:
    event = Event()
    event.add("uid", uid)
    event.add("summary", f"{name}'s birthday")
    event.add("dtstamp", datetime.now(UTC))
    event.add("dtstart", first)
    event.add("dtend", first + timedelta(days=1))
    event.add("rrule", birthday_rule(day, month))
    event.add("x-leo-kind", "birthday")
    event.add("x-leo-contact", str(contact_id))
    calendar = Calendar()
    calendar.add("prodid", PRODID)
    calendar.add("version", "2.0")
    calendar.add_component(event)
    return calendar.to_ical().decode("utf-8")


# True when the stored object is a Leo-marked birthday series.
def is_leo_birthday(text: str) -> bool:
    return any(str(c.get("x-leo-kind", "")).lower() == "birthday" for c in vevents(text))
