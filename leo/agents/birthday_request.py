"""Birthdays, all in code with no model call (M2.9, the user's rules).

The calendar agent hands a birthday message here (leo/language/birthday_words.py)
after reminders (M2.7). Every outcome starts with one read, list_birthdays,
called by code; it is the only call a birthday statement makes (the user's
narrow exception to M2.3c, architecture section 9.1):
  - "offer" (a statement): the name already saved with that date ->
    "already saved"; with another date -> the date-change question (no call:
    the reply leaves change_birthday as the pending approval); a new name ->
    the code-written offer, and only the user's yes saves (leo/graph/approval.py);
  - "save" (a request): the same, except a new name is saved at once
    (save_birthday, 🟡);
  - "ask_date": no write; the reply asks the date;
  - "delete": the saved birthday gets delete_birthday, which is 🔴 and
    refused until the user's yes; none saved: no call, the reply says so;
  - "ask_name": the saved birthday answers; none saved -> None, and the
    message goes on as before (the named-event and memory paths);
  - "ask_range": the birthdays whose next occurrence is in the range.
The outcome's "birthday" entry tells the reply what happened
(leo/graph/birthday_reply.py).
"""

from datetime import date, datetime

from leo.agents.tool_steps import code_step
from leo.language.birthday_words import BirthdayIntent, birthday_intent, question_range
from leo.tools.base import Tool


# The outcome of a turn that made only the read: the reply comes from `entry`.
def answered(steps: list[dict], entry: dict, stopped: str = "done") -> dict:
    return {"steps": steps, "summary": "", "stopped": stopped, "birthday": entry}


# The saved birthday for this name (case ignored), or None.
def saved_for(listed: list[dict], name: str) -> dict | None:
    return next((b for b in listed if b["name"].lower() == name.lower()), None)


# A new or known birthday: "known", the change question, the offer or the save.
def offer_or_save(tools: dict[str, Tool], intent: BirthdayIntent, listed: list[dict],
                  steps: list[dict]) -> dict:
    when, known = intent.when, saved_for(listed, intent.name)
    if known is not None:
        if (known["day"], known["month"]) == (when.day, when.month):
            return answered(steps, {"kind": "known", "saved": known})
        return answered(steps, {"kind": "change", "saved": known,
                                "day": when.day, "month": when.month, "year": when.year})
    if intent.kind == "offer":
        return answered(steps, {"kind": "offer", "name": intent.name, "day": when.day,
                                "month": when.month, "year": when.year})
    step = code_step(tools, "save_birthday", {"name": intent.name, "day": when.day,
                                              "month": when.month, "year": when.year})
    return answered([*steps, step], {"kind": "saved"})


# The calendar outcome for a birthday message, or None when it is none (or a
# question about a name with no saved birthday). `kind` is the turn kind.
def birthday_outcome(tools: dict[str, Tool], text: str, kind: str | None,
                     now: datetime) -> dict | None:
    intent = birthday_intent(text, kind)
    if intent is None:
        return None
    read = code_step(tools, "list_birthdays", {})
    listed = read["result"] if isinstance(read["result"], list) else None
    extra = {"today": now.date().isoformat()}
    if listed is None:  # the read failed: say so, write nothing
        return {**extra, **answered([read], {"kind": "failed"})}
    if intent.kind in ("offer", "save"):
        return {**extra, **offer_or_save(tools, intent, listed, [read])}
    if intent.kind == "ask_date":
        return {**extra, **answered([read], {"kind": "ask_date", "name": intent.name}, "ask")}
    if intent.kind == "delete":
        known = saved_for(listed, intent.name)
        if known is None:
            return {**extra, **answered([read], {"kind": "none_saved", "name": intent.name})}
        step = code_step(tools, "delete_birthday", {"contact_id": known["id"]})
        return {**extra, **answered([read, step], {"kind": "delete", "saved": known})}
    if intent.kind == "ask_name":
        known = saved_for(listed, intent.name)
        if known is None:
            return None
        return {**extra, **answered([read], {"kind": "answer", "saved": known})}
    first, last = question_range(text, now.date())
    found = [b for b in listed if first <= date.fromisoformat(b["next"]) <= last]
    return {**extra, **answered([read], {"kind": "range", "found": found,
                                         "first": first.isoformat(), "last": last.isoformat(),
                                         "text": text})}


# True when the question names a person whose birthday is saved (the
# supervisor's code-run read, M2.9): such a question is answered here.
def birthday_saved(tools: dict[str, Tool], name: str) -> bool:
    read = code_step(tools, "list_birthdays", {})
    return isinstance(read["result"], list) and saved_for(read["result"], name) is not None
