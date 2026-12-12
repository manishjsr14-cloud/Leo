"""The pending action a reply leaves for the user's next message (M2.5, the user's rules).

The responder stores at most one pending action in the state field
`pending_action` (saved in the thread's checkpoint, so it survives a restart).
Code decides it, never the model:
  - "approve": the 🔴 calls refused for lack of approval in this turn
    (cancel_event, delete_task, delete_reminder from M2.7), with their exact arguments and ids, and the
    names of what they would delete ("'Dentist' (Tue 1 Dec, 4:00-5:00 pm)",
    "'Buy milk'"). Stored only when every item can be named;
  - "choose": a cancel whose event matched several (the candidates, in full);
  - "offer": the event a code-written offer with a clock time would add;
  - M2.7 follow-up, the three "when?" questions (answered in
    leo/graph/time_answer.py): "remind_when" (a reminder with no time: its
    text), "offer_time" (an offer with no clock time: title, date, part of the
    day, length) and "remind_ampm" (a reminder set with an assumed am/pm: the
    saved reminder, id, text and due).
  - M2.9: "offer_birthday" (a birthday statement's offer) and the approval
    of a birthday's date change or delete (leo/graph/birthday_pending.py).
Every entry also keeps "at", the time of the reply that asked (the graph's
clock), for its expiry (leo/graph/pending_end.py), and an "approve" entry the
plain titles of its items ("Dentist"), for the "was not cancelled" line.
The user's next message answers it (leo/graph/approval.py).
approval_reply writes the approval question that names every item, in the
user's language (prompts/replies.yaml), with no LLM call.
"""

from datetime import datetime

from leo.graph.birthday_pending import birthday_item, birthday_pending
from leo.graph.offer_reply import offer_event, offer_question
from leo.graph.reminder_reply import say_due
from leo.graph.result_words import listed_events
from leo.graph.state import LeoState
from leo.language.say_time import say_iso_span
from leo.llm.prompts import load_prompt

# Which template group each 🔴 tool's question uses.
GROUPS = {"cancel_event": "cancel", "delete_task": "delete_tasks",
          "delete_reminder": "delete_reminders", "delete_birthday": "delete_birthdays",
          "change_birthday": "change_birthdays"}


# The reply language for code-written approval texts ("hi" uses Hinglish).
def reply_language(state: LeoState) -> str:
    return "hinglish" if state.get("language") in ("hinglish", "hi") else "en"


# Every step of every agent this turn, in order.
def all_steps(results: dict) -> list[dict]:
    return [s for o in results.values() if isinstance(o, dict) for s in o.get("steps", [])]


# The calls refused only for lack of approval: [{"tool", "args"}, ...].
def refused_calls(results: dict) -> list[dict]:
    return [{"tool": s["tool"], "args": s["args"]} for s in all_steps(results)
            if isinstance(s.get("result"), dict) and s["result"].get("needs_approval") is True]


# The name of what one call would delete, or None when it is not known.
# tasks holds the listed tasks and, under ("reminder", id), the listed reminders.
def item_name(call: dict, events: dict, tasks: dict) -> str | None:
    birthday = tasks.get(("birthday", call["args"].get("contact_id")))
    if call["tool"] == "delete_birthday" and birthday is not None:  # M2.9
        return birthday_item(birthday)
    reminder = tasks.get(("reminder", call["args"].get("reminder_id")))
    if call["tool"] == "delete_reminder" and reminder is not None:
        return f"'{reminder['text']}' ({say_due(reminder['due'])})"
    if call["tool"] == "cancel_event" and call["args"].get("event_id") in events:
        event = events[call["args"]["event_id"]]
        return f"'{event['title']}' ({say_iso_span(event['start'], event['end'])})"
    if call["tool"] == "delete_task" and call["args"].get("task_id") in tasks:
        return f"'{tasks[call['args']['task_id']]['title']}'"
    return None


# The plain title of what one call would delete ("Dentist"), or None.
def item_title(call: dict, events: dict, tasks: dict) -> str | None:
    birthday = tasks.get(("birthday", call["args"].get("contact_id")))
    if call["tool"] == "delete_birthday" and birthday is not None:  # M2.9
        return f"{birthday['name']}'s birthday"
    reminder = tasks.get(("reminder", call["args"].get("reminder_id")))
    if call["tool"] == "delete_reminder" and reminder is not None:
        return reminder["text"]
    if call["tool"] == "cancel_event" and call["args"].get("event_id") in events:
        return events[call["args"]["event_id"]]["title"]
    if call["tool"] == "delete_task" and call["args"].get("task_id") in tasks:
        return tasks[call["args"]["task_id"]]["title"]
    return None


# The tasks list_tasks returned this turn, by id, the reminders
# list_reminders returned, by ("reminder", id) (M2.7), and the birthdays
# list_birthdays returned, by ("birthday", id) (M2.9).
def listed_tasks(steps: list[dict]) -> dict:
    lists = {"list_tasks": lambda t: t["id"], "list_reminders": lambda r: ("reminder", r["id"]),
             "list_birthdays": lambda b: ("birthday", b["id"])}
    return {lists[s["tool"]](t): t for s in steps if s["tool"] in lists
            and isinstance(s.get("result"), list) for t in s["result"]}


# The "approve" entry for this turn's refused calls, or None.
def approve_entry(state: LeoState) -> dict | None:
    results = state.get("agent_results") or {}
    calls, steps = refused_calls(results), all_steps(results)
    if not calls or any(c["tool"] not in GROUPS for c in calls):
        return None
    events, tasks = listed_events(steps), listed_tasks(steps)
    items = [item_name(c, events, tasks) for c in calls]
    if None in items:
        return None
    return {"kind": "approve", "calls": calls, "items": items,
            "titles": [item_title(c, events, tasks) for c in calls],
            "language": reply_language(state)}


# The "choose" entry for a cancel that matched several events, or None.
def choose_entry(state: LeoState) -> dict | None:
    outcome = (state.get("agent_results") or {}).get("calendar")
    lookup = outcome.get("lookup") if isinstance(outcome, dict) else None
    if not lookup or lookup.get("action") != "cancel" or len(lookup["ids"]) < 2:
        return None
    events = listed_events(outcome["steps"])
    return {"kind": "choose", "tool": "cancel_event",
            "candidates": [events[i] for i in lookup["ids"]], "language": reply_language(state)}


# The "remind_when" or "remind_ampm" question a reminder reply asked, or None.
def reminder_entry(state: LeoState) -> dict | None:
    outcome = (state.get("agent_results") or {}).get("calendar")
    reminder = outcome.get("reminder") if isinstance(outcome, dict) else None
    if reminder is None:
        return None
    if reminder["kind"] in ("ask_when", "ask_noon"):  # ask_noon: language cleanup
        return {"kind": "remind_when", "text": reminder["text"],
                "language": reply_language(state)}
    result = outcome["steps"][0].get("result") if outcome.get("steps") else None
    if (reminder["kind"] == "set" and reminder.get("assumed_ampm")
            and isinstance(result, dict) and "error" not in result):
        return {"kind": "remind_ampm", "reminder": result, "language": reply_language(state)}
    return None


# The pending action this turn leaves, asked at `now`, or None.
def pending_from(state: LeoState, now: datetime, minutes: int) -> dict | None:
    entry = (approve_entry(state) or choose_entry(state) or reminder_entry(state)
             or birthday_pending(state, reply_language(state)))
    if entry is None:
        event = offer_event(state, now, minutes)
        question = offer_question(state, now, minutes)
        if event is not None:
            entry = {"kind": "offer", "event": event, "language": reply_language(state)}
        elif question is not None:
            entry = {**question, "language": reply_language(state)}
        else:
            return None
    return {**entry, "at": now.isoformat()}


# "a", "a and b", "a, b and c" with the template's word for "and".
def joined(items: list[str], word: str) -> str:
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} {word} {items[-1]}"


# The sentences for an "approve" entry, one per tool, from templates `<prefix>_<group>`.
def approval_text(entry: dict, prefix: str, templates: dict) -> str:
    parts = []
    for tool, group in GROUPS.items():
        names = [n for c, n in zip(entry["calls"], entry["items"]) if c["tool"] == tool]
        if names:
            parts.append(templates[f"{prefix}_{group}"].format(
                items=joined(names, templates["and"])))
    return " ".join(parts)


# The approval question for this turn's refused calls, or None when there are none.
def approval_reply(state: LeoState) -> str | None:
    entry = approve_entry(state) or birthday_pending(state, reply_language(state))
    if entry is None or entry["kind"] != "approve":
        return None
    return approval_text(entry, "approve", load_prompt("replies").extra(entry["language"]))
