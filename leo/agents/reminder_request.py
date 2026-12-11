"""Reminders, all in code with no model call (M2.7, the user's rules).

The calendar agent hands a message with a reminder word here
(leo/language/reminder_words.py); the supervisor plans such messages to the
calendar agent by code. No model is offered set_reminder or delete_reminder:
  - a question ("What reminders do I have?"): list_reminders;
  - a cancel ("Cancel the check-in reminder."): list_reminders, then the
    reminder whose text shares the most content words with the message gets
    delete_reminder, which is 🔴 and refused until the user's yes (the
    pending action, leo/graph/pending.py); several or none: no call;
  - a request: the text from reminder_text, the due time from the time parser
    (leo/language/time_parser.py). No text or no clock time: no call, the reply
    asks. A time already past today means the same time tomorrow (the reply
    names the date); a day already past: no call, the reply asks when.
    Language cleanup (J07): a clock that is a bare 12 (no am/pm, no part of
    the day: "at 12") is not set at an assumed noon: no call, the reply asks
    noon or midnight. The time parser itself still reads it as 12:00 with the
    am/pm assumed (evals/scenarios/m1_6_indian_phrases.yaml).
The outcome's "reminder" entry tells the reply what happened
(leo/graph/reminder_reply.py).
"""

from datetime import datetime, timedelta

from leo.agents.tool_steps import code_step
from leo.language.calendar_words import asks_to_cancel
from leo.language.event_names import event_words, title_words
from leo.language.reminder_words import reminder_text
from leo.language.time_parser import parse_time
from leo.tools.base import Tool

NOT_NAME = {"reminder", "reminders", "remind", "yaad", "dila", "dilana"}


# The outcome for an agent that made no call: the reply comes from `reminder`.
def no_call(reminder: dict, stopped: str = "ask") -> dict:
    return {"steps": [], "summary": "", "stopped": stopped, "reminder": reminder}


# The listed reminders whose text shares the most content words with the message.
def matching(reminders: list[dict], text: str) -> list[dict]:
    words = {w for w in event_words(text) if w not in NOT_NAME}
    scored = [(len(words & title_words(r["text"])), r) for r in reminders]
    best = max((score for score, _ in scored), default=0)
    return [r for score, r in scored if best and score == best]


# Look up the reminder a cancel names and propose its delete (🔴, waits for yes).
def cancel_reminder(tools: dict[str, Tool], text: str) -> dict:
    step = code_step(tools, "list_reminders", {})
    if not isinstance(step["result"], list):
        return {"steps": [step], "summary": "", "stopped": "done"}
    found = matching(step["result"], text)
    reminder = {"kind": "cancel", "found": found,
                "name": " ".join(w for w in event_words(text) if w not in NOT_NAME)}
    steps = [step]
    if len(found) == 1:
        steps.append(code_step(tools, "delete_reminder", {"reminder_id": found[0]["id"]}))
    return {"steps": steps, "summary": "", "stopped": "done" if len(found) == 1 else "ask",
            "reminder": reminder}


# Set the reminder the message asks for, or ask for what is missing.
def set_reminder(tools: dict[str, Tool], text: str, now: datetime) -> dict:
    what = reminder_text(text)
    if what is None:
        return no_call({"kind": "ask_what"})
    parsed = parse_time(text, now)
    if parsed.status == "ask":
        return no_call({"kind": "ask_time", "question": parsed.question})
    if parsed.status != "ok" or parsed.time is None:
        return no_call({"kind": "ask_when", "text": what})
    if parsed.assumed_ampm and parsed.time.hour == 12:  # "at 12": noon or midnight?
        return no_call({"kind": "ask_noon", "text": what})
    due = datetime.combine(parsed.date, parsed.time, now.tzinfo)
    if due <= now and due.date() == now.date():
        due += timedelta(days=1)  # rule 3: a time already past today is tomorrow's
    if due <= now:
        return no_call({"kind": "ask_when", "text": what, "past": True})
    step = code_step(tools, "set_reminder", {"text": what, "due": due.isoformat()})
    return {"steps": [step], "summary": "", "stopped": "done",
            "reminder": {"kind": "set", "assumed_ampm": parsed.assumed_ampm}}


# The calendar outcome for a reminder message; `kind` is the turn kind (M2.3c).
def reminder_outcome(tools: dict[str, Tool], text: str, kind: str | None,
                     now: datetime) -> dict:
    extra = {"today": now.date().isoformat()}
    if kind == "question":
        step = code_step(tools, "list_reminders", {})
        return {**extra, "steps": [step], "summary": "", "stopped": "done",
                "reminder": {"kind": "list"}}
    if asks_to_cancel(text):
        return {**extra, **cancel_reminder(tools, text)}
    return {**extra, **set_reminder(tools, text, now)}
