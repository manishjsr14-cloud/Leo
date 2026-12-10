"""The reply written by code for a move whose event code looked up by name (M2.3c follow-up).

When the calendar agent looked the event up itself (leo/agents/calendar_lookup.py)
and only the calendar agent ran, the reply comes from prompts/replies.yaml, in
English or Hinglish, with no LLM call:
  - one match, moved: the move_event reply ("Done! Moved 'Dentist' to ...");
  - several matches: each with its date and time, and "which one?";
  - no match: no such event on that day, or in the next calendar.lookup_days
    days; nothing was changed.
For a cancel ("lookup" has "action": "cancel", M2.5): several matches get
"which one should I cancel?"; one match is left to the approval question
(leo/graph/pending.py); none gets the not-found reply.
For a question about a named event ("lookup" has "question": True) the reply
says only where the event is, never whether it was moved or changed:
  - one match: its day and time; several: each with its day and time;
  - none: not found on that day, or in the next calendar.lookup_days days;
    but when recalled memories hold every word that names the thing
    (leo/language/memory_match.py, M2.3 memory paths), the reply quotes each
    of them as what the user told Leo. A calendar match still wins.
Anything else (a failed read or move, other agents, Hindi in Devanagari) goes
on to the other replies or the LLM responder.
"""

from datetime import date, datetime

from leo.graph.quick_reply import template_values
from leo.graph.state import LeoState, latest_user_text
from leo.language.memory_match import answering_memories
from leo.language.say_time import say_clock, say_day, say_iso_span
from leo.llm.prompts import load_prompt


# "'Team standup' (Mon 30 Nov, 10:00-10:30 am) and ..." for the matched events.
def matched_events(outcome: dict, joiner: str) -> str:
    listed = {e["id"]: e for e in outcome["steps"][0]["result"]}
    named = [f"'{listed[i]['title']}' ({say_iso_span(listed[i]['start'], listed[i]['end'])})"
             for i in outcome["lookup"]["ids"]]
    return f" {joiner} ".join(named)


# The reply after a successful move of the one matched event.
def moved_reply(outcome: dict, templates: dict) -> str | None:
    result = outcome["steps"][-1]["result"]
    if outcome["steps"][-1]["tool"] != "move_event" or "error" in result:
        return None
    text = templates["move_event"].format(**template_values("move_event", result))
    if outcome.get("assumed_ampm"):
        text += templates["assumed"].format(clock=say_clock(datetime.fromisoformat(result["start"])))
    return text


# The reply to a question about a named event: where it is, what the user told
# Leo about it (`facts`, when the calendar has nothing), or that it was not found.
def question_reply(outcome: dict, templates: dict, facts: list[str]) -> str:
    lookup = outcome["lookup"]
    if len(lookup["ids"]) == 1:
        event = next(e for e in outcome["steps"][0]["result"] if e["id"] == lookup["ids"][0])
        return templates["question_one"].format(
            title=event["title"], when=say_iso_span(event["start"], event["end"]))
    if lookup["ids"]:
        return templates["question_several"].format(
            events=matched_events(outcome, templates["and"]))
    if facts:  # M2.3 memory paths: every matching memory, never one picked
        quoted = f" {templates['and']} ".join(f'"{fact}"' for fact in facts)
        return templates["question_memory"].format(facts=quoted)
    return not_found(lookup, templates, "question")


# The not-found reply ("lookup" for a move, "question" for a question).
def not_found(lookup: dict, templates: dict, kind: str) -> str:
    if lookup["day"]:
        day = say_day(datetime.combine(date.fromisoformat(lookup["day"]), datetime.min.time()))
        return templates[f"{kind}_none_day"].format(name=lookup["name"], day=day)
    return templates[f"{kind}_none"].format(name=lookup["name"], days=lookup["days"])


# The code-written reply, or None when another reply must answer.
def lookup_reply(state: LeoState) -> str | None:
    language, results = state.get("language"), state.get("agent_results") or {}
    outcome = results.get("calendar")
    if (language not in ("en", "hinglish") or set(results) != {"calendar"}
            or not isinstance(outcome, dict) or "lookup" not in outcome):
        return None
    templates, lookup = load_prompt("replies").extra(language), outcome["lookup"]
    if lookup.get("question"):
        facts = answering_memories(latest_user_text(state), state.get("memories") or [])
        return question_reply(outcome, templates, facts)
    if lookup.get("action") == "cancel" and lookup["ids"]:  # M2.5
        if len(lookup["ids"]) == 1:
            return None  # the approval question answers (leo/graph/pending.py)
        return templates["lookup_several_cancel"].format(
            events=matched_events(outcome, templates["and"]))
    if len(lookup["ids"]) == 1:
        return moved_reply(outcome, templates)
    if lookup["ids"]:
        return templates["lookup_several"].format(events=matched_events(outcome, templates["and"]))
    return not_found(lookup, templates, "lookup")
