"""Find the event a cancel names, and propose its cancel, all in code (M2.5).

"Cancel my dentist appointment." names its event like a move does, so code
looks it up the same way (leo/agents/calendar_lookup.py): the event's day when
the message names one (any day word), else now through calendar.lookup_days,
and the titles that share the most content words with the message.
  - one match: cancel_event on its id. cancel_event is 🔴, so the call is
    refused until the user says yes; the refused call becomes the pending
    action (leo/graph/pending.py, leo/graph/approval.py);
  - several matches: no call; the outcome's "lookup" entry lists them, the
    reply asks which one, and the user's answer ("Wednesday wala") picks it;
  - none: no call; the reply says it was not found.
The calls go through the calendar guard and code fill, as if the model had
made them.
M2.6: when any match is a repeating event (or one of its occurrences), no
call is made at all, not even for one of several: the outcome's
"not_supported" entry tells the reply (leo/graph/calendar_notice.py).
"""

from datetime import datetime

from leo.agents.calendar_lookup import date_at, find_events, ready_tools, search_span
from leo.agents.calendar_rules import unsupported
from leo.agents.tool_steps import code_step
from leo.config import CalendarConfig
from leo.language.event_names import DAY_WORDS, event_words, plain_words
from leo.language.time_spans import CalendarTimes
from leo.tools.base import Tool


# Look up the event a cancel names and propose its cancel. Returns the calendar
# outcome: {"steps", "summary", "stopped", "lookup": {..., "action": "cancel"}}.
def cancel_by_name(tools: dict[str, Tool], text: str, now: datetime,
                   config: CalendarConfig) -> dict:
    days = [i for i, word in enumerate(plain_words(text)) if word in DAY_WORDS]
    event_day = date_at(text, days[0], now) if days else None
    if isinstance(event_day, str):
        return {"steps": [], "summary": event_day, "stopped": "ask"}
    words, span, seen = event_words(text), search_span(event_day, now, config), {}
    minutes = config.default_event_minutes
    step, found = find_events(tools, words, span, minutes, seen)
    if not isinstance(step["result"], list):  # the read failed: the responder says so
        return {"steps": [step], "summary": "", "stopped": "done"}
    refused = unsupported(found, moving=False)
    if refused is not None:  # M2.6: no write to a repeating event
        return {"steps": [step], "summary": "", "stopped": "done", "not_supported": refused}
    lookup = {"name": " ".join(words), "day": event_day and event_day.isoformat(),
              "days": config.lookup_days, "ids": [e["id"] for e in found], "action": "cancel"}
    steps = [step]
    if len(found) == 1:
        guarded = ready_tools(tools, CalendarTimes(status="ok"), minutes, {"lookup": span}, seen)
        steps.append(code_step(guarded, "cancel_event", {"event_id": found[0]["id"]}))
    stopped = "ask" if len(found) > 1 else "done"
    return {"steps": steps, "summary": "", "stopped": stopped, "lookup": lookup}
