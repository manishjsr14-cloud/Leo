"""Events in a range and the free time between them (shared by the mock and Radicale calendars).

Moved out of leo/tools/mock/calendar.py in M2.6 so both backends answer
get_events and find_free_slots with the same code. All-day events (the
event dict has "all_day": True) do not block free time (the user's M2.6
rule); find_free_slots lists them after the free gaps, as entries with a
"title" and "all_day": True, so a free-time answer can mention them. Events
without "all_day" (every mock event) give exactly the gaps they gave before.
"""

import copy
from datetime import datetime


# The events that overlap the range start..end, in start order.
def events_between(events: list[dict], start: datetime, end: datetime) -> list[dict]:
    found = [e for e in events if datetime.fromisoformat(e["start"]) < end
             and datetime.fromisoformat(e["end"]) > start]
    return sorted(copy.deepcopy(found), key=lambda e: datetime.fromisoformat(e["start"]))


# The free gaps inside start..end that no timed event covers, as {"start", "end"} dicts.
def free_gaps(events: list[dict], start: datetime, end: datetime) -> list[dict]:
    gaps, cursor = [], start
    for event in events_between(events, start, end):
        if event.get("all_day"):
            continue
        event_start = datetime.fromisoformat(event["start"])
        if event_start > cursor:
            gaps.append({"start": cursor.isoformat(), "end": event_start.isoformat()})
        cursor = max(cursor, datetime.fromisoformat(event["end"]))
    if cursor < end:
        gaps.append({"start": cursor.isoformat(), "end": end.isoformat()})
    return gaps


# find_free_slots' result: the free gaps, then each all-day event in the range.
def free_time(events: list[dict], start: datetime, end: datetime) -> list[dict]:
    all_day = [{"title": e["title"], "start": e["start"], "end": e["end"], "all_day": True,
                **({"untrusted": True} if e.get("untrusted") else {})}
               for e in events_between(events, start, end) if e.get("all_day")]
    return free_gaps(events, start, end) + all_day


# Split a find_free_slots result into (free gaps, all-day events).
def split_free(result: list[dict]) -> tuple[list[dict], list[dict]]:
    return ([s for s in result if not s.get("all_day")], [s for s in result if s.get("all_day")])
