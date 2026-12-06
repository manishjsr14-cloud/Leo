"""The reply written by code when the calendar stopped a request (M2.6, Radicale calendar).

Two cases, in English or Hinglish (prompts/replies.yaml), with no LLM call:
  - the calendar server could not be reached (any calendar step's result has
    "unreachable": True): the reply says so and names no event, whatever
    the real reason (refused, timeout, auth; that reason is in the log and
    the step's result, not in the reply; the user's rule). No fallback to
    the mock and nothing invented;
  - a change Leo does not make yet: a move or cancel of a repeating event,
    or a move of an all-day event (the outcome's "not_supported" entry from
    calendar_lookup / calendar_cancel, or a step the calendar guard or the
    Radicale tool refused with "not_supported"): the reply names the event
    and says nothing was changed.
Only when the calendar agent is the only agent that ran; with other agents
the LLM responder answers (a known limit). A clear whose range holds a
repeating event is answered by calendar_reply.py, which adds the same line.
"""

from leo.graph.result_words import listed_events
from leo.graph.state import LeoState
from leo.llm.prompts import load_prompt


# True when a calendar step could not reach the server.
def unreachable(outcome: dict) -> bool:
    return any(isinstance(s.get("result"), dict) and s["result"].get("unreachable") is True
               for s in outcome.get("steps", []))


# The {"what", "titles"} of a change not made, from the outcome or a refused step.
def not_supported(outcome: dict) -> dict | None:
    if outcome.get("not_supported"):
        return outcome["not_supported"]
    events = listed_events(outcome.get("steps", []))
    for step in outcome.get("steps", []):
        result = step.get("result")
        if isinstance(result, dict) and result.get("not_supported") is True:
            event = events.get(result.get("event_id") or step["args"].get("event_id"))
            return {"what": result.get("what", "repeating"),
                    "titles": [event["title"]] if event else []}
    return None


# "'Team standup'" or "'Gym' and 'Call'" for the titles.
def quoted(titles: list[str], joiner: str) -> str:
    named = [f"'{t}'" for t in titles] or ["This event"]
    return named[0] if len(named) == 1 else f"{', '.join(named[:-1])} {joiner} {named[-1]}"


# The line for a change not made (also used after a clear, calendar_reply.py).
def not_supported_line(entry: dict, templates: dict) -> str:
    return templates[f"not_supported_{entry['what']}"].format(
        titles=quoted(entry["titles"], templates["and"]))


# The code-written reply, or None when another reply must answer.
def calendar_notice(state: LeoState) -> str | None:
    language, results = state.get("language"), state.get("agent_results") or {}
    outcome = results.get("calendar")
    if language not in ("en", "hinglish") or set(results) != {"calendar"} \
            or not isinstance(outcome, dict):
        return None
    templates = load_prompt("replies").extra(language)
    if unreachable(outcome):
        return templates["calendar_unreachable"]
    entry = not_supported(outcome)
    if entry is None or outcome.get("approval"):
        return None
    return not_supported_line(entry, templates)
