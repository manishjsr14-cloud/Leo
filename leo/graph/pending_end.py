"""How a pending action ends without running (follow-up to M2.5, the user's rules).

All in code, no model call; the texts are in prompts/replies.yaml:
  - expiry: a pending action (approve, choose or offer) is kept for
    approval.expiry_minutes after the reply that asked it ("at", the graph's
    clock, leo/graph/pending.py). An answer after that runs nothing and gets
    the expired reply; an entry without "at" (saved before this rule) counts
    as expired. Exactly expiry_minutes old still counts as in time;
  - a pending action that ends without running because the next message is a
    new one (dropped, or expired before it) gives that message's reply one more
    line saying what was not done: "'Dentist' was not cancelled." or, when it
    had expired, "'Dentist' was not cancelled because the request expired.";
  - a message made only of yes/no words with nothing pending gets the
    "nothing is waiting for an answer" reply (English when every word is
    yes, no, ok or okay; Hinglish otherwise).
"""

from datetime import datetime, timedelta

from leo.graph.pending import GROUPS, joined, reply_language
from leo.graph.state import LeoState
from leo.language.time_parser import split_words
from leo.llm.prompts import load_prompt

ENGLISH_ANSWERS = {"yes", "no", "ok", "okay"}


# True when the pending action is older than `minutes` at `now` (or has no time).
def is_expired(pending: dict, now: datetime, minutes: int) -> bool:
    at = pending.get("at")
    return at is None or now - datetime.fromisoformat(at) > timedelta(minutes=minutes)


# The expired reply for an answer that came too late, in the pending action's language.
def expired_text(pending: dict) -> str:
    templates = load_prompt("replies").extra(pending["language"])
    return templates["offer_expired" if pending["kind"] == "offer" else "pending_expired"]


# The "nothing is waiting for an answer" reply, in the yes/no words' language.
def nothing_pending_text(text: str) -> str:
    language = "en" if set(split_words(text)) <= ENGLISH_ANSWERS else "hinglish"
    return load_prompt("replies").extra(language)["nothing_pending"]


# What a pending action would have done, by template group, in order:
# [(group, [names])], e.g. [("cancel", ["'Dentist'"])]. An "approve" entry saved
# before titles were kept falls back to its item names ("'Dentist' (Tue 1 Dec, ...)").
def not_done_groups(pending: dict) -> list[tuple[str, list[str]]]:
    if pending["kind"] == "offer":
        return [("offer", [f"'{pending['event']['title']}'"])]
    if pending["kind"] == "choose":
        titles = dict.fromkeys(e["title"] for e in pending["candidates"])
        return [("cancel", [f"'{t}'" for t in titles])]
    names = ([f"'{t}'" for t in pending["titles"]] if "titles" in pending
             else pending["items"])
    groups = []
    for tool, group in GROUPS.items():
        titles = [n for c, n in zip(pending["calls"], names) if c["tool"] == tool]
        if titles:
            groups.append((group, titles))
    return groups


# The state's note about a pending action the new message ended without running.
def ended_note(pending: dict, expired: bool = False) -> dict:
    return {"groups": not_done_groups(pending), "expired": expired}


# The update for a new message that ended the pending action without running it.
def handled_as_new(pending: dict, expired: bool = False) -> dict:
    return {"pending_action": None, "approval_answered": False,
            "ended_action": ended_note(pending, expired)}


# The one code-written line for the note, in the reply language, or "".
def ended_line(state: LeoState) -> str:
    note = state.get("ended_action")
    if not note:
        return ""
    templates = load_prompt("replies").extra(reply_language(state))
    why = templates["why_expired"] if note["expired"] else ""
    parts = []
    for group, titles in note["groups"]:
        key = f"not_done_{group}" + ("_many" if len(titles) > 1 else "")
        items = joined(titles, templates["and"])
        parts.append(templates[key].format(items=items, why=why))
    return " ".join(parts)


# The reply text with the note's line added on a line of its own.
def with_ended_line(text: str, state: LeoState) -> str:
    line = ended_line(state)
    return f"{text}\n{line}" if line else text
