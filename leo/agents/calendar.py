"""The calendar agent: see events, find free time, create, move, cancel (section 4.2).

Runs the shared step loop (leo/agents/loop.py) on mock calendar tools until
Radicale arrives in M2.6. Dates and times come from code, not the model:
read_calendar_times reads the user's latest message, calendar_fill adds the
exact times to every call (the model gives only a title, an event id or a
range name), and calendar_guard checks each filled call again.
When the words are unclear (e.g. "kal" with no tense) the agent asks the
user and makes no LLM call. Cancelling is 🔴: refused until approval (M2.5).
cancel_event is offered only when the message asks to cancel, and move_event
only when it asks to move or holds two times (leo/language/calendar_words.py).
Two times mean a move: create_event is then not offered, and with a create
word as well ("3 se 5 baje tak workshop add karo") the agent asks instead.
Only the latest message is read (a follow-up "4 baje" alone is not joined).
M1.8: the prompt is prompts/calendar.yaml; a single create or move, or a read
when nothing is to change, ends the run in code (leo/agents/finish.py); free
time is looked for in waking hours only; the result says whether the am/pm
of the time was assumed, so the reply can ask about it.
M1 exit check: a clear command is done by code first (calendar_clear.py);
the model then only adds or moves an event if the message asks for that.
An "agar"/"if" condition on adding an event is checked by code
(calendar_condition.py): when it holds the event back, create_event is not
offered and the outcome carries "held". M2.3c: a question gets reads only.
M2.3c follow-up (W04): a move with at most one time that names its event
("Move my dentist appointment to 5 pm") is done in code by calendar_lookup.py:
code picks the search range and the event, with no LLM call. A question
about a named event ("When is my dentist appointment?") is looked up the
same way, with reads only (find_by_question).
"""

from collections.abc import Callable
from datetime import datetime

from leo.agents.calendar_clear import clear_range
from leo.agents.calendar_condition import create_hold
from leo.agents.calendar_fill import (
    fill_calendar_tools,
    named_ranges,
    times_lines,
    waking_ranges,
)
from leo.agents.calendar_guard import guard_calendar_tools
from leo.agents.calendar_lookup import find_by_question, move_by_name
from leo.agents.finish import finish_rule
from leo.agents.loop import agent_node, describe_tools, run_steps
from leo.config import CalendarConfig
from leo.graph.state import LeoState, latest_user_text
from leo.language.calendar_words import (
    ADD_OR_MOVE,
    asks_to_cancel,
    asks_to_clear,
    asks_to_create,
    asks_to_move,
)
from leo.language.event_names import event_words
from leo.language.event_question import asks_about_event
from leo.language.normalize import has_joiner
from leo.language.time_parser import current_time
from leo.language.time_spans import CalendarTimes, read_calendar_times
from leo.llm.prompts import load_prompt
from leo.tools.base import Tool
from leo.tools.registry import tools_for_turn

NAME = "calendar"
PROMPT = load_prompt("calendar")  # prompts/calendar.yaml
VERSION = PROMPT.tag              # tags this agent's spans
# A run ends in code after one of these succeeds (not cancel: "clear" may need several).
ENDS_RUN = {"create_event", "move_event"}
READS = {"get_events", "find_free_slots"}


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


# Run the agent for the supervisor's latest task, with `now` in IST.
# Returns {"steps": [...], "summary": str, "stopped": why, "assumed_ampm": bool,
# "today": ISO date the responder uses for "tomorrow" etc.}.
def run_agent(state: LeoState, chat: Callable, tools: dict[str, Tool], max_steps: int,
              now: datetime, config: CalendarConfig, force_cloud: bool = False) -> dict:
    text = latest_user_text(state)
    times = read_calendar_times(text, now, config)
    if times.status == "ask":
        return {"steps": [], "summary": times.question, "stopped": "ask"}
    if times.move_from is not None and asks_to_create(text):
        return {"steps": [], "summary": ADD_OR_MOVE, "stopped": "ask"}
    if asks_about_event(text):  # code looks the event up and answers (reads only)
        return {"today": now.date().isoformat(),
                **find_by_question(tools_for_turn(tools, "question"), text, now, config)}
    minutes, ranges = config.default_event_minutes, named_ranges(times, now)
    free, seen = waking_ranges(ranges, config.waking_hours), {}  # seen: events listed
    offered = offered_tools(tools_for_turn(tools, state.get("turn_kind")), text, times)
    extra = {"assumed_ampm": times.assumed_ampm, "today": now.date().isoformat()}
    if by_name(offered, text, times):  # M2.3c follow-up: code finds the event
        return {**extra, **move_by_name(offered, text, times, now, config)}
    if "create_event" in offered and asks_to_create(text) and times.start is not None:
        held = create_hold(text, times.start, state.get("agent_results") or {},
                           config.rain_skip_percent)
        if held is not None:
            offered.pop("create_event")
            extra["held"] = held
    guarded = guard_calendar_tools(offered, times, minutes, ranges, free, seen)
    filled = fill_calendar_tools(guarded, times, ranges, minutes, free, seen)
    before: list[dict] = []  # steps done by code before the model is asked
    finish = finish_rule(text, ENDS_RUN, READS, asks_change(text, times))
    if asks_to_clear(text):
        cleared = clear_range(filled, ranges)
        before, extra = cleared.pop("steps"), {**extra, **cleared}
        filled = asked_writes(filled, text)
        if cleared["stopped"] == "ask" or not filled:
            return {"steps": before, **extra}
        finish = ends_run  # the clear is done; the add or move ends the run
    elif "held" in extra:
        return {"steps": [], "summary": "", "stopped": "done", **extra}
    task = (state.get("plan") or [""])[-1]
    prompt = PROMPT.render(tools=describe_tools(filled), task=task,
                           today=now.strftime("%A %d %B %Y, %H:%M"),
                           times=times_lines(times, ranges, minutes))
    out = run_steps(prompt, VERSION, state, chat, filled, max_steps, force_cloud, finish)
    return {**extra, **out, "steps": before + out["steps"]}


# Build the graph node for this agent. Its result goes in agent_results["calendar"].
# `now` gives the current IST time (a test or eval can fix it).
def calendar_agent(chat: Callable, tools: dict[str, Tool], max_steps: int,
                   config: CalendarConfig, now: Callable[[], datetime] = current_time,
                   ) -> Callable:
    return agent_node(NAME, lambda state, cloud: run_agent(state, chat, tools, max_steps,
                                                           now(), config, cloud))
