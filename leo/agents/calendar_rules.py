"""Which calendar tools a message is offered, and when a run ends (split out of calendar.py).

Moved out of leo/agents/calendar.py before M2.5 with no change in behaviour:
offered_tools (cancel_event only when the message asks to cancel, move_event
only when it asks to move or holds two times, no create_event with two
times), ends_run and asked_writes (after a clear), asks_change, and by_name
(when code finds the event to move by its name, calendar_lookup.py).
M2.5: cancels_by_name (when code finds the event to cancel, calendar_cancel.py).
M2.6: unsupported (no move or cancel of a repeating event, no move of an all-day one).
"""

from leo.language.calendar_words import (
    asks_to_cancel,
    asks_to_clear,
    asks_to_create,
    asks_to_move,
)
from leo.language.event_names import event_words
from leo.language.normalize import has_joiner
from leo.language.time_spans import CalendarTimes
from leo.tools.base import Tool

# A run ends in code after one of these succeeds (not cancel: "clear" may need several).
ENDS_RUN = {"create_event", "move_event"}


# The tools offered for this message: cancel_event only when it asks to
# cancel, move_event only when it asks to move or holds two times, and no
# create_event when it holds two times.
def offered_tools(tools: dict[str, Tool], text: str, times: CalendarTimes) -> dict[str, Tool]:
    left_out = {"create_event"} if times.move_from is not None else set()
    if not asks_to_cancel(text):
        left_out.add("cancel_event")
    if not (asks_to_move(text) or times.move_from is not None):
        left_out.add("move_event")
    return {name: tool for name, tool in tools.items() if name not in left_out}


# After a clear, the run ends once the add or move asked for has been done.
def ends_run(tool: str) -> bool:
    return tool in ENDS_RUN


# After a clear: only the writes the message also asks for (add, move).
def asked_writes(tools: dict[str, Tool], text: str) -> dict[str, Tool]:
    wanted = {"move_event"} | ({"create_event"} if asks_to_create(text) else set())
    return {name: tool for name, tool in tools.items() if name in wanted}


# True when the message asks to add, move or cancel (a read then does not end the run).
def asks_change(text: str, times: CalendarTimes) -> bool:
    return (asks_to_create(text) or asks_to_move(text) or asks_to_cancel(text)
            or times.move_from is not None)


# True when code finds the event to move by its name (calendar_lookup.py): a
# move with at most one time, name words, and no add, cancel (or clear) or
# second request.
def by_name(offered: dict[str, Tool], text: str, times: CalendarTimes) -> bool:
    return ("move_event" in offered and times.move_from is None and bool(event_words(text))
            and not (asks_to_create(text) or asks_to_cancel(text) or has_joiner(text)))


# True when code finds the event to cancel by its name (calendar_cancel.py,
# M2.5): a cancel with name words, and no clear, add, move or second request.
def cancels_by_name(offered: dict[str, Tool], text: str) -> bool:
    return ("cancel_event" in offered and bool(event_words(text))
            and not (asks_to_clear(text) or asks_to_create(text) or asks_to_move(text)
                     or has_joiner(text)))


# The "not_supported" entry for these matches, or None: any repeating event
# (move or cancel), or one all-day event to move (M2.6).
def unsupported(found: list[dict], moving: bool) -> dict | None:
    repeating = list(dict.fromkeys(e["title"] for e in found if e.get("recurring")))
    if repeating:
        return {"what": "repeating", "titles": repeating}
    if moving and len(found) == 1 and found[0].get("all_day"):
        return {"what": "all_day", "titles": [found[0]["title"]]}
    return None
