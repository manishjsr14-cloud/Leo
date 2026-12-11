"""Replies for reminders, written by code with no LLM call (M2.7).

Reads the calendar outcome's "reminder" entry (leo/agents/reminder_request.py):
  - set: the reminder's text and its day and time, always with the date
    ("Reminder set: 'stretch', Tue 1 Dec, 8:00 am."), plus the am/pm question
    when the am/pm was assumed; a refused call says nothing was saved;
  - ask_when / ask_what / ask_time / ask_noon: the question; nothing was
    saved (ask_noon, language cleanup: a bare 12, noon or midnight?);
  - list: every reminder with its own day and time, one after the other;
  - cancel with several or no matches: which one, or not found. A cancel
    with one match is left to the approval question (leo/graph/pending.py).
Templates: prompts/replies.yaml (reminder_*), in the user's language.
"""

from datetime import datetime

from leo.graph.state import LeoState
from leo.language.say_time import say_clock, say_day
from leo.llm.prompts import load_prompt


# "Tue 1 Dec, 8:00 am" for an ISO time.
def say_due(iso: str) -> str:
    moment = datetime.fromisoformat(iso)
    return f"{say_day(moment)}, {say_clock(moment)}"


# "'check-in', Mon 30 Nov, 1:00 pm; 'dawai', Tue 1 Dec, 8:00 am".
def say_reminders(reminders: list[dict]) -> str:
    return "; ".join(f"'{r['text']}', {say_due(r['due'])}" for r in reminders)


# The reply for a set: the saved reminder, or the failure line.
def set_reply(outcome: dict, templates: dict) -> str:
    step = outcome["steps"][0]
    result = step["result"]
    if not isinstance(result, dict) or "error" in result:
        return templates["reminder_failed"]
    text = templates["reminder_set"].format(text=result["text"], when=say_due(result["due"]))
    if outcome["reminder"].get("assumed_ampm"):
        text += templates["assumed"].format(clock=say_clock(datetime.fromisoformat(
            result["due"])))
    return text


# The reply for a list question.
def list_reply(outcome: dict, templates: dict) -> str:
    result = outcome["steps"][0]["result"]
    if not isinstance(result, list):
        return templates["reminder_list_failed"]
    if not result:
        return templates["no_reminders"]
    return templates["reminder_list"].format(items=say_reminders(result))


# The code-written reply for a reminder outcome, or None (the approval question).
def reminder_reply(state: LeoState) -> str | None:
    outcome = (state.get("agent_results") or {}).get("calendar")
    reminder = outcome.get("reminder") if isinstance(outcome, dict) else None
    if reminder is None:
        return None
    language = "hinglish" if state.get("language") in ("hinglish", "hi") else "en"
    templates = load_prompt("replies").extra(language)
    kind = reminder["kind"]
    if kind == "set":
        return set_reply(outcome, templates)
    if kind == "list":
        return list_reply(outcome, templates)
    if kind == "ask_time":
        return reminder["question"]
    if kind == "ask_what":
        return templates["reminder_ask_what"]
    if kind == "ask_noon":
        return templates["reminder_ask_noon"].format(text=reminder["text"])
    if kind == "ask_when":
        key = "reminder_ask_past" if reminder.get("past") else "reminder_ask_when"
        return templates[key].format(text=reminder["text"])
    if kind == "cancel" and len(reminder["found"]) > 1:
        return templates["reminder_cancel_several"].format(items=say_reminders(reminder["found"]))
    if kind == "cancel" and not reminder["found"]:
        return templates["reminder_cancel_none"].format(name=reminder["name"])
    return None
