"""The calendar agent: see events, find free time, create, move, cancel (section 4.2).

Runs the shared step loop (leo/agents/loop.py) on the calendar tools it is given
(Radicale or the mock, M2.6). Dates and times come from code, not the model:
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
Which tools a message is offered: leo/agents/calendar_rules.py (split out before M2.5).
M2.5: a cancel that names its event is looked up in code (calendar_cancel.py);
its cancel waits for the user's yes.
M2.7: a message with a reminder word goes to the reminder tools, all in code
(leo/agents/reminder_request.py); the model is never offered them.
M2.9: a birthday message the supervisor planned by code (after reminders)
goes to the birthday tools, all in code (leo/agents/birthday_request.py); the
model is never offered them.
"""

from collections.abc import Callable
from datetime import datetime

from leo.agents.birthday_request import birthday_outcome
from leo.agents.calendar_cancel import cancel_by_name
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
from leo.agents.calendar_rules import (
    ENDS_RUN,
    asked_writes,
    asks_change,
    by_name,
    cancels_by_name,
    ends_run,
    offered_tools,
)
from leo.agents.finish import finish_rule
from leo.agents.loop import agent_node, describe_tools, run_steps
from leo.agents.reminder_request import reminder_outcome
from leo.config import CalendarConfig
from leo.graph.state import LeoState, latest_user_text
from leo.graph.supervisor import BIRTHDAY_TASK
from leo.language.calendar_words import ADD_OR_MOVE, asks_to_clear, asks_to_create
from leo.language.event_question import asks_about_event
from leo.language.reminder_words import asks_reminder
from leo.language.time_parser import current_time
from leo.language.time_spans import read_calendar_times
from leo.llm.prompts import load_prompt
from leo.tools.base import Tool
from leo.tools.registry import tools_for_turn

NAME = "calendar"
PROMPT = load_prompt("calendar")  # prompts/calendar.yaml
VERSION = PROMPT.tag              # tags this agent's spans
READS = {"get_events", "find_free_slots"}


# Run the agent for the supervisor's latest task, with `now` in IST.
# Returns {"steps": [...], "summary": str, "stopped": why, "assumed_ampm": bool,
# "today": ISO date the responder uses for "tomorrow" etc.}.
def run_agent(state: LeoState, chat: Callable, tools: dict[str, Tool], max_steps: int,
              now: datetime, config: CalendarConfig, force_cloud: bool = False,
              reminders: dict[str, Tool] | None = None,
              birthdays: dict[str, Tool] | None = None) -> dict:
    text, kind = latest_user_text(state), state.get("turn_kind")
    if reminders and asks_reminder(text):  # M2.7: code sets, lists or cancels it
        return reminder_outcome(tools_for_turn(reminders, kind), text, kind, now)
    if birthdays and (state.get("plan") or [""])[-1] == BIRTHDAY_TASK:  # M2.9: planned by code
        outcome = birthday_outcome(tools_for_turn(birthdays, kind), text, kind, now)
        if outcome is not None:
            return outcome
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
    if cancels_by_name(offered, text):  # M2.5: code finds the event; cancel waits for yes
        return {**extra, **cancel_by_name(offered, text, now, config)}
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
# `now` gives the current IST time (a test or eval can fix it); `reminders`
# are the reminder tools (M2.7), `birthdays` the birthday tools (M2.9).
def calendar_agent(chat: Callable, tools: dict[str, Tool], max_steps: int,
                   config: CalendarConfig, now: Callable[[], datetime] = current_time,
                   reminders: dict[str, Tool] | None = None,
                   birthdays: dict[str, Tool] | None = None) -> Callable:
    return agent_node(NAME, lambda state, cloud: run_agent(state, chat, tools, max_steps,
                                                           now(), config, cloud, reminders,
                                                           birthdays))
