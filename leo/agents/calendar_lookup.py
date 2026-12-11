"""Find the event a move names, and move it, all in code (M2.3c follow-up, W04).

"Move my dentist appointment to 5 pm" names no day, so the old search of
today missed an event on Tuesday. Now code decides the search range and
picks the event; the model is not asked:
  1. the range: the event's day when the message names it (day_roles in
     leo/language/event_names.py), else now through calendar.lookup_days;
  2. get_events on that range, then the events whose titles share the most
     content words with the message (best_matches);
  3. one match: move_event on it. The new time keeps the event's day unless
     the message names a new day, keeps its start clock unless the message
     gives a time, and keeps its length. Several matches, or none: no write;
     the outcome's "lookup" entry tells the reply (leo/graph/lookup_reply.py).
Both calls go through the calendar guard and code fill, as if the model had
made them, and use only the calendar tools' interface (get_events,
move_event), so this carries over to the Radicale calendar (M2.6);
find_events can serve cancels too (M2.5).
A question about a named event ("When is my dentist appointment?",
leo/language/event_question.py) uses the same range and matching
(find_by_question): only get_events runs, and the outcome's "lookup" entry
has "question": True, so the reply says where the event is (lookup_reply.py).
In a question every day word names the event's day ("Gym kal kab hai?").
M2.6: a move whose matches include a repeating event, or whose one match is
an all-day event, makes no write: the outcome's "not_supported" entry
({"what", "titles"}) tells the reply (leo/graph/calendar_notice.py). The
same check (calendar_rules.unsupported) serves cancels (calendar_cancel.py).
"""

from datetime import datetime, time, timedelta

from leo.agents.calendar_fill import Range, fill_calendar_tools
from leo.agents.calendar_guard import ASK_TIME, guard_calendar_tools
from leo.agents.calendar_rules import unsupported
from leo.agents.tool_steps import code_step
from leo.config import CalendarConfig
from leo.language.event_names import (
    DAY_WORDS,
    best_matches,
    day_roles,
    event_words,
    keep_one_day,
    plain_words,
)
from leo.language.event_question import question_name_words
from leo.language.time_parser import parse_time
from leo.language.time_spans import CalendarTimes
from leo.tools.base import Tool
from leo.tools.registry import tools_for_turn


# The date the day word at `index` names, or the parser's question about it.
def date_at(text: str, index: int, now: datetime):
    parsed = parse_time(keep_one_day(text, index), now)
    return parsed.question if parsed.status == "ask" else parsed.date


# The guarded and code-filled tools for one set of times.
def ready_tools(tools: dict[str, Tool], times: CalendarTimes, minutes: int,
                ranges: dict[str, Range], seen: dict) -> dict[str, Tool]:
    guarded = guard_calendar_tools(tools, times, minutes, ranges, seen=seen)
    return fill_calendar_tools(guarded, times, ranges, minutes, seen=seen)


# List the events in `span` and pick those the message names. Returns the
# get_events step and the best matches (empty when the read failed).
def find_events(tools: dict[str, Tool], words: list[str], span: Range, minutes: int,
                seen: dict) -> tuple[dict, list[dict]]:
    times = CalendarTimes(status="ok")
    step = code_step(ready_tools(tools, times, minutes, {"lookup": span}, seen),
                     "get_events", {"range": "lookup"})
    listed = step["result"]
    return step, best_matches(listed, words) if isinstance(listed, list) else []


# Where to look: the event's day when the message names it, else now through
# calendar.lookup_days.
def search_span(event_day, now: datetime, config: CalendarConfig) -> Range:
    if event_day is None:
        return (now, now + timedelta(days=config.lookup_days))
    start = datetime.combine(event_day, time(0), now.tzinfo)
    return (start, start + timedelta(days=1))


# Look up the event a question names, with reads only. Returns the calendar
# outcome: {"steps", "summary", "stopped", "lookup": {..., "question": True}}.
def find_by_question(tools: dict[str, Tool], text: str, now: datetime,
                     config: CalendarConfig) -> dict:
    days = [i for i, word in enumerate(plain_words(text)) if word in DAY_WORDS]
    event_day = date_at(text, days[0], now) if days else None
    if isinstance(event_day, str):
        return {"steps": [], "summary": event_day, "stopped": "ask"}
    words = question_name_words(text)
    step, found = find_events(tools, words, search_span(event_day, now, config),
                              config.default_event_minutes, {})
    if not isinstance(step["result"], list):  # the read failed: the responder says so
        return {"steps": [step], "summary": "", "stopped": "done"}
    lookup = {"name": " ".join(words), "day": event_day and event_day.isoformat(),
              "days": config.lookup_days, "ids": [e["id"] for e in found], "question": True}
    return {"steps": [step], "summary": "", "stopped": "done", "lookup": lookup}


# True when the calendar agent should answer a named-event question (the
# named-event fix round): the lookup finds the event, asks about the day, or
# its read fails (the agent's reply says so). False only for a clean "not found".
def calendar_answers(tools: dict[str, Tool], text: str, now: datetime,
                     config: CalendarConfig) -> bool:
    outcome = find_by_question(tools_for_turn(tools, "question"), text, now, config)
    lookup = outcome.get("lookup")
    return lookup is None or bool(lookup["ids"])


# The event's new start: the new day (or the event's own day) at the
# message's time (or the event's own start clock).
def new_start(event_start: datetime, new_day, times: CalendarTimes) -> datetime | None:
    if new_day is None and times.start is None:
        return None
    day = new_day or event_start.date()
    clock = times.start.time() if times.start is not None else event_start.time()
    return datetime.combine(day, time(clock.hour, clock.minute), event_start.tzinfo)


# Move the event the message names. Returns the calendar outcome:
# {"steps", "summary", "stopped", "lookup": {...}}.
def move_by_name(tools: dict[str, Tool], text: str, times: CalendarTimes, now: datetime,
                 config: CalendarConfig) -> dict:
    words, (event_at, new_at) = event_words(text), day_roles(text)
    event_day = date_at(text, event_at, now) if event_at is not None else None
    new_day = date_at(text, new_at, now) if new_at is not None else None
    for asked in (event_day, new_day):
        if isinstance(asked, str):
            return {"steps": [], "summary": asked, "stopped": "ask"}
    span = search_span(event_day, now, config)
    seen: dict = {}
    step, found = find_events(tools, words, span, config.default_event_minutes, seen)
    lookup = {"name": " ".join(words), "day": event_day and event_day.isoformat(),
              "days": config.lookup_days, "ids": [e["id"] for e in found]}
    if not isinstance(step["result"], list):  # the read failed: the responder says so
        return {"steps": [step], "summary": "", "stopped": "done"}
    refused = unsupported(found, moving=True)
    if refused is not None:  # M2.6: no write to a repeating or all-day event
        return {"steps": [step], "summary": "", "stopped": "done", "not_supported": refused}
    if len(found) != 1:
        stopped = "ask" if len(found) > 1 else "done"
        return {"steps": [step], "summary": "", "stopped": stopped, "lookup": lookup}
    event = found[0]
    start, end = (datetime.fromisoformat(event[k]) for k in ("start", "end"))
    moved_to = new_start(start, new_day, times)
    if moved_to is None:
        return {"steps": [step], "summary": ASK_TIME, "stopped": "ask"}
    minutes = int((end - start).total_seconds() // 60)
    move_times = CalendarTimes(status="ok", start=moved_to, move_from=start)
    move = code_step(ready_tools(tools, move_times, minutes, {"lookup": span}, seen),
                     "move_event", {"event_id": event["id"]})
    result = move["result"]
    if isinstance(result, dict) and "ask" in result:
        return {"steps": [step, move], "summary": result["ask"], "stopped": "ask"}
    return {"steps": [step, move], "summary": "", "stopped": "done",
            "lookup": lookup, "assumed_ampm": times.start is not None and times.assumed_ampm}
