"""The code-written replies for birthday messages (M2.9), with no LLM call.

The calendar outcome's "birthday" entry (leo/agents/birthday_request.py)
says what happened; the words are in prompts/replies.yaml (birthday_*), in
the user's language:
  - offer: names the person, the date and "every year", and the reminder times;
  - saved: the date, "every year" and each reminder's day and time; a
    birthday that is today says so (the user's addition);
  - known: "already saved"; ask_date; none_saved; answer (the date and the
    next occurrence); range (each person and day, or none);
  - change and delete: the approval question (leo/graph/pending.py writes it).
saved_text is also used after the yes to an offer (leo/graph/approval.py).
"""

from datetime import date, datetime

from leo.config import load_config
from leo.graph.pending import reply_language
from leo.graph.reminder_reply import say_due
from leo.graph.state import LeoState
from leo.language.birthday_words import range_kind
from leo.language.say_time import say_clock, say_day
from leo.llm.prompts import load_prompt
from leo.tools.birthday_dates import say_birthday


# "Thu 11 Mar, 8:00 pm and Fri 12 Mar, 8:00 am" (the template's "and").
def say_reminders(reminders: list[dict], templates: dict) -> str:
    said = [say_due(r["due"]) for r in reminders]
    return f" {templates['and']} ".join(said) if said else "-"


# The reply after save_birthday ran: its result, or the "could not be saved" text.
def saved_text(result, name: str, templates: dict) -> str:
    if not isinstance(result, dict) or "error" in result:
        return templates["birthday_save_failed"].format(name=name)
    key = "birthday_saved_today" if result.get("today") else "birthday_saved"
    return templates[key].format(name=result["name"],
                                 date=say_birthday(result["day"], result["month"]),
                                 reminders=say_reminders(result["reminders"], templates))


# "Wed 2 Dec 2026" for a next occurrence (ISO date).
def say_next(iso: str) -> str:
    day = date.fromisoformat(iso)
    return f"{say_day(datetime.combine(day, datetime.min.time()))} {day.year}"


# The offer after a birthday statement, with the configured reminder times.
def offer_text(entry: dict, templates: dict) -> str:
    cfg = load_config().birthdays
    eve, morning = (datetime.combine(date.today(), t) for t in (cfg.eve_time, cfg.day_time))
    return templates["birthday_offer"].format(
        name=entry["name"], date=say_birthday(entry["day"], entry["month"]),
        eve=say_clock(eve), morning=say_clock(morning))


# The answer to a question by range.
def range_text(entry: dict, templates: dict) -> str:
    label = templates[f"birthday_range_{range_kind(entry['text'])}"]
    if not entry["found"]:
        return templates["birthday_range_none"].format(range=label)
    items = [f"{b['name']} ({say_day(datetime.fromisoformat(b['next']))})"
             for b in entry["found"]]
    joined = items[0] if len(items) == 1 else (
        f"{', '.join(items[:-1])} {templates['and']} {items[-1]}")
    return templates["birthday_range"].format(range=label, items=joined)


# The code-written reply for a birthday outcome, or None (no birthday outcome,
# or one the approval question answers: change, delete).
def birthday_reply(state: LeoState) -> str | None:
    outcome = (state.get("agent_results") or {}).get("calendar")
    entry = outcome.get("birthday") if isinstance(outcome, dict) else None
    if entry is None or entry["kind"] in ("change", "delete"):
        return None
    templates = load_prompt("replies").extra(reply_language(state))
    kind = entry["kind"]
    if kind == "offer":
        return offer_text(entry, templates)
    if kind == "saved":
        step = outcome["steps"][-1]
        return saved_text(step.get("result"), step["args"].get("name", ""), templates)
    if kind in ("known", "answer"):
        saved = entry["saved"]
        return templates[f"birthday_{kind}"].format(
            name=saved["name"], date=say_birthday(saved["day"], saved["month"]),
            next=say_next(saved["next"]))
    if kind in ("ask_date", "none_saved"):
        return templates[f"birthday_{kind}"].format(name=entry["name"])
    if kind == "range":
        return range_text(entry, templates)
    return templates["birthday_failed"]
