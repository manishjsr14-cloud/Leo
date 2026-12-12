"""The approval node: the user's next message answers the pending action (M2.5).

The user's rules, all in code (no model call):
  - only the very next message can answer a pending action (leo/graph/pending.py);
  - a yes (leo/language/answer_words.py) runs exactly the stored calls, same
    ids, through call_tool with approved=True; for an offer it adds exactly
    the offered event (create_event);
  - a no drops it and says nothing was deleted (for an offer: not added);
  - "which one?" (choose): a weekday or day word that leaves exactly one
    candidate ("Wednesday wala") makes it an approval question; nothing is
    deleted until the yes. A yes or no names none, so nothing runs;
  - anything else drops it, and the message is handled as a new one; its
    reply gets one line saying what was not done (leo/graph/pending_end.py).
How a pending action ends (follow-up, the user's rules): expiry is checked
first, with the graph's `now`. An expired action runs nothing: an answer to
it gets the expired reply, any other message is handled as a new one and its
reply says what was not done "because the request expired". A yes or no
with nothing pending gets "nothing is waiting for an answer" (no tool call,
no model call, no audit row); "ok" / "thanks" alone gets the short
"acknowledged" reply instead (language cleanup).
M2.9: a yes to a birthday offer ("offer_birthday") runs save_birthday and
says what was saved; a no saves nothing.
M2.7 follow-up: the three "when?" questions (remind_when, offer_time,
remind_ampm) are answered in leo/graph/time_answer.py, after the same expiry
check; an expired one gets the expired reply when the answer is a time answer
or a yes/no.
A clear is approved or rejected as a whole. Every approved, rejected, dropped
or expired pending action gets one audit row (leo/memory/audit.py). The node
runs first in the graph; when it answered, the turn ends there.
"""

from collections.abc import Callable
from datetime import datetime

from pydantic import ValidationError

from leo.graph.birthday_reply import saved_text
from leo.graph.pending import approval_text, item_name
from leo.graph.pending_end import (
    acknowledged_text,
    answered,
    expired_text,
    handled_as_new,
    is_expired,
    nothing_pending_text,
)
from leo.graph.result_words import result_in_words
from leo.graph.state import LeoState, latest_user_text
from leo.graph.time_answer import TIME_KINDS, answer_time_question
from leo.language.answer_time import is_time_answer
from leo.language.answer_words import answer_of, is_thanks
from leo.language.say_time import say_iso_span
from leo.language.time_parser import parse_time, split_words
from leo.language.time_words import WEEKDAY_OF
from leo.llm.prompts import load_prompt
from leo.tools.base import Tool, ToolError
from leo.tools.registry import UnknownToolError, call_tool


# The tool calls a pending action stands for, as stored in the audit log
# (none for a "when?" question: its row holds the write that ran, if any).
def calls_of(pending: dict) -> list[dict]:
    if pending["kind"] in TIME_KINDS:
        return []
    if pending["kind"] == "approve":
        return pending["calls"]
    if pending["kind"] == "offer":
        return [{"tool": "create_event", "args": pending["event"]}]
    if pending["kind"] == "offer_birthday":  # M2.9
        return [{"tool": "save_birthday", "args": birthday_args(pending)}]
    return [{"tool": pending["tool"], "args": {"event_id": e["id"]}}
            for e in pending["candidates"]]


# save_birthday's arguments for an offered birthday (M2.9).
def birthday_args(pending: dict) -> dict:
    return {key: pending[key] for key in ("name", "day", "month", "year")}


# Save the offered birthday and say so (M2.9: the yes to a birthday offer).
def save_offered(pending: dict, tools: dict[str, Tool], templates: dict) -> dict:
    try:
        result = call_tool(tools, "save_birthday", birthday_args(pending))
    except (ToolError, ValidationError, UnknownToolError) as error:
        result = {"error": str(error)}
    actions = [] if "error" in result else [f"save_birthday {pending['name']}"]
    return answered(saved_text(result, pending["name"], templates), actions=actions)


# The one candidate the answer names by its day, or None.
def pick(candidates: list[dict], text: str, now: datetime) -> dict | None:
    weekdays = {WEEKDAY_OF[w] for w in split_words(text) if w in WEEKDAY_OF}
    if weekdays:
        found = [e for e in candidates
                 if datetime.fromisoformat(e["start"]).weekday() in weekdays]
    else:
        parsed = parse_time(text, now)
        day = parsed.date if parsed.status == "ok" else None
        found = [e for e in candidates
                 if day is not None and datetime.fromisoformat(e["start"]).date() == day]
    return found[0] if len(found) == 1 else None


# Run the stored calls with approval. Returns (lines of what ran, failed item names).
def run_approved(tools: dict[str, Tool], calls: list[dict], names: list[str]):
    ran, failed = [], []
    for call, name in zip(calls, names):
        try:
            result = call_tool(tools, call["tool"], call["args"], approved=True)
            ran.append(result_in_words(call["tool"], result) or f"{call['tool']} {name}")
        except (ToolError, ValidationError, UnknownToolError):
            failed.append(name)
    return ran, failed


# The reply after a yes: run the stored action and say what was done.
def run_yes(pending: dict, tools: dict[str, Tool], templates: dict) -> dict:
    if pending["kind"] == "offer":
        event = pending["event"]
        ran, failed = run_approved(tools, calls_of(pending), [f"'{event['title']}'"])
        when = say_iso_span(event["start"], event["end"])
        text = templates["create_event"].format(title=event["title"], when=when)
    else:
        ran, failed = run_approved(tools, pending["calls"], pending["items"])
        text = approval_text(pending, "approval_done", templates)
    if failed:
        text = (text if ran else "") + templates["approval_failed"].format(
            items=", ".join(failed))
    return answered(text.strip(), actions=ran)


# The approval node. `audit` (optional) gets one row per decided pending action;
# a pending action older than `expiry_minutes` at `now` has expired.
def approval_node(state: LeoState, tools: dict[str, Tool], now: datetime,
                  audit: Callable[[dict], None] | None = None,
                  expiry_minutes: int = 10) -> dict:
    pending, text = state.get("pending_action"), latest_user_text(state)
    answer = answer_of(text)
    if not pending:
        if is_thanks(text):  # language cleanup: "ok thanks" is not a yes or no
            return answered(acknowledged_text(text))
        if answer is not None:
            return answered(nothing_pending_text(text))
        return {"pending_action": None, "approval_answered": False, "ended_action": None}
    templates = load_prompt("replies").extra(pending["language"])

    # One audit row for this pending action (`calls`: the write that ran, if given).
    def record(outcome: str, calls: list[dict] | None = None) -> None:
        if audit is not None:
            audit({"kind": pending["kind"], "outcome": outcome,
                   "calls": calls_of(pending) if calls is None else calls, "answer": text})

    timed = pending["kind"] in TIME_KINDS
    if is_expired(pending, now, expiry_minutes):
        record("expired")
        picked = pending["kind"] == "choose" and pick(pending["candidates"], text, now)
        if answer is not None or picked or (timed and is_time_answer(text)):
            return answered(expired_text(pending))
        return handled_as_new(pending, expired=True)
    if timed:
        return answer_time_question(pending, text, answer, tools, now, record)
    if answer == "no":
        record("rejected")
        rejected = {"offer": "offer_rejected", "offer_birthday": "offer_birthday_rejected"}
        return answered(templates[rejected.get(pending["kind"], "approval_rejected")])
    if pending["kind"] == "choose":
        if answer == "yes":
            record("dropped")
            return answered(templates["choose_unanswered"])
        chosen = pick(pending["candidates"], text, now)
        if chosen is None:
            record("dropped")
            return handled_as_new(pending)
        calls = [{"tool": pending["tool"], "args": {"event_id": chosen["id"]}}]
        entry = {"kind": "approve", "calls": calls, "language": pending["language"],
                 "items": [item_name(calls[0], {chosen["id"]: chosen}, {})],
                 "titles": [chosen["title"]], "at": now.isoformat()}
        return answered(approval_text(entry, "approve", templates), pending=entry)
    if answer is None:
        record("dropped")
        return handled_as_new(pending)
    record("approved")
    if pending["kind"] == "offer_birthday":
        return save_offered(pending, tools, templates)
    return run_yes(pending, tools, templates)
