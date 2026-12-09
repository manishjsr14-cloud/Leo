"""The user's answer to Leo's "when?" questions (M2.7 follow-up, the user's rules).

Three questions are kept as the pending action (leo/graph/pending.py), with the
same 10-minute expiry, dropped notice and audit rows as M2.5:
  - "remind_when": a reminder with no time asked when;
  - "offer_time": an offer with no clock time asked what time to add it;
  - "remind_ampm": a reminder was set with an assumed am/pm, and Leo asked
    to confirm it ("Did you mean 1:00 pm?").
The approval node (leo/graph/approval.py) checks expiry first, then hands the
answer here. All in code, no model call:
  - a time answer with a clock time (leo/language/answer_time.py) completes
    it: set_reminder; create_event (a time given to "what time?" is the yes);
    move_reminder to the corrected time (no call when the time is the same,
    and none when the reminder has already fired). The reply names the date
    and time. A reminder set with an assumed am/pm asks again, as M2.7 does;
  - "haan" to the am/pm question keeps the reminder as set;
  - an answer with no clock time ("haan" to "when?", "nahi" to an offer,
    "kal" alone) makes no write, and the reply says what was not done;
  - a time already past (with a day word) makes no write; for a reminder
    Leo asks when again (the question stays, with a fresh time);
  - the parser's own question (a weekday or midnight) is asked, and the
    question stays;
  - any other message drops it, with the not-done line (leo/graph/pending_end.py).
Audit rows (outcomes as in M2.5): approved (completed, with the write that ran,
or the am/pm kept), rejected (a no), dropped (no time, or another message);
expired is written by the approval node.
"""

from collections.abc import Callable
from datetime import date, datetime, timedelta

from leo.graph.pending_end import answered, handled_as_new
from leo.graph.reminder_reply import say_due
from leo.language.answer_time import answer_moment, is_time_answer
from leo.language.say_time import say_clock, say_iso_span
from leo.llm.prompts import load_prompt
from leo.tools.base import Tool, ToolError
from leo.tools.registry import UnknownToolError, call_tool

TIME_KINDS = {"remind_when", "offer_time", "remind_ampm"}


# Run one write call; its result, or None when the tool refused it.
def run_call(tools: dict[str, Tool], tool: str, args: dict):
    try:
        return call_tool(tools, tool, args)
    except (ToolError, UnknownToolError, ValueError):
        return None


# The question's day and part of the day, for reading the answer.
def context_of(pending: dict) -> tuple[date | None, str | None]:
    if pending["kind"] == "offer_time":
        return date.fromisoformat(pending["date"]), pending.get("period")
    if pending["kind"] == "remind_ampm":
        return datetime.fromisoformat(pending["reminder"]["due"]).date(), None
    return None, None


# Set the reminder at `due`; asks about the am/pm again when it was assumed.
def set_at(pending: dict, due: datetime, assumed: bool, tools: dict, now: datetime,
           templates: dict, record: Callable) -> dict:
    if due <= now:
        return answered(templates["reminder_ask_past"].format(text=pending["text"]),
                        pending={**pending, "at": now.isoformat()})
    args = {"text": pending["text"], "due": due.isoformat()}
    result = run_call(tools, "set_reminder", args)
    if result is None:
        record("dropped", [])
        return answered(templates["reminder_failed"])
    record("approved", [{"tool": "set_reminder", "args": args}])
    text = templates["reminder_set"].format(text=result["text"], when=say_due(result["due"]))
    left = None
    if assumed:
        text += templates["assumed"].format(clock=say_clock(due))
        left = {"kind": "remind_ampm", "reminder": result, "language": pending["language"],
                "at": now.isoformat()}
    action = f"set_reminder '{result['text']}' {say_due(result['due'])}"
    return answered(text, pending=left, actions=[action])


# Add the offered event at `start` (the time answer is the yes).
def add_at(pending: dict, start: datetime, tools: dict, now: datetime, templates: dict,
           record: Callable) -> dict:
    if start <= now:
        record("dropped", [])
        return answered(templates["offer_past"].format(title=pending["title"]))
    end = start + timedelta(minutes=pending["minutes"])
    args = {"title": pending["title"], "start": start.isoformat(), "end": end.isoformat()}
    result = run_call(tools, "create_event", args)
    if result is None:
        record("dropped", [])
        return answered(templates["approval_failed"].format(items=f"'{pending['title']}'"))
    record("approved", [{"tool": "create_event", "args": args}])
    when = say_iso_span(args["start"], args["end"])
    return answered(templates["create_event"].format(title=pending["title"], when=when),
                    actions=[f"create_event '{pending['title']}' {when}"])


# Move the reminder just set to `due`, unless it has fired, the time is the
# same, or the time has passed.
def move_to(pending: dict, due: datetime, tools: dict, now: datetime, templates: dict,
            record: Callable) -> dict:
    reminder = pending["reminder"]
    fields = {"text": reminder["text"], "when": say_due(reminder["due"])}
    if due == datetime.fromisoformat(reminder["due"]):
        record("approved", [])
        return answered(templates["reminder_kept"].format(**fields))
    waiting = run_call(tools, "list_reminders", {})
    if not isinstance(waiting, list):
        record("dropped", [])
        return answered(templates["reminder_move_failed"].format(**fields))
    if all(r["id"] != reminder["id"] for r in waiting):
        record("dropped", [])
        return answered(templates["reminder_fired"].format(text=reminder["text"]))
    if due <= now:
        record("dropped", [])
        return answered(templates["reminder_move_past"].format(**fields))
    args = {"reminder_id": reminder["id"], "due": due.isoformat()}
    result = run_call(tools, "move_reminder", args)
    if result is None:
        record("dropped", [])
        return answered(templates["reminder_move_failed"].format(**fields))
    record("approved", [{"tool": "move_reminder", "args": args}])
    when = say_due(result["due"])
    return answered(templates["reminder_moved"].format(text=result["text"], when=when),
                    actions=[f"move_reminder '{result['text']}' {when}"])


# The reply to an answer with no clock time: nothing is written.
def without_time(pending: dict, answer: str | None, templates: dict,
                 record: Callable) -> dict:
    kind = pending["kind"]
    if kind == "remind_ampm":
        reminder = pending["reminder"]
        fields = {"text": reminder["text"], "when": say_due(reminder["due"])}
        if answer == "yes":
            record("approved", [])
            return answered(templates["reminder_kept"].format(**fields))
        record("rejected" if answer == "no" else "dropped", [])
        return answered(templates["reminder_unchanged"].format(**fields))
    if answer == "no":
        record("rejected", [])
        return answered(templates["offer_rejected"] if kind == "offer_time"
                        else templates["reminder_not_set"].format(text=pending["text"]))
    record("dropped", [])
    if kind == "offer_time":
        return answered(templates["offer_no_time"].format(title=pending["title"]))
    return answered(templates["reminder_no_time"].format(text=pending["text"]))


# Answer a "when?" question (pending kind in TIME_KINDS, not expired). `answer`
# is "yes", "no" or None (leo/language/answer_words.py); `record(outcome, calls)`
# writes the question's audit row.
def answer_time_question(pending: dict, text: str, answer: str | None,
                         tools: dict[str, Tool], now: datetime, record: Callable) -> dict:
    templates = load_prompt("replies").extra(pending["language"])
    if not is_time_answer(text):
        if answer is not None:
            return without_time(pending, answer, templates, record)
        record("dropped", [])
        return handled_as_new(pending)
    day, period = context_of(pending)
    parsed = answer_moment(text, now, day, period)
    if parsed.status == "ask":
        return answered(parsed.question, pending={**pending, "at": now.isoformat()})
    if parsed.time is None:
        return without_time(pending, answer, templates, record)
    moment = datetime.combine(parsed.date, parsed.time, now.tzinfo)
    if pending["kind"] == "remind_when":
        return set_at(pending, moment, parsed.assumed_ampm, tools, now, templates, record)
    if pending["kind"] == "offer_time":
        return add_at(pending, moment, tools, now, templates, record)
    return move_to(pending, moment, tools, now, templates, record)
