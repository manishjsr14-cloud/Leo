"""The pending actions a birthday reply leaves (M2.9, with leo/graph/pending.py).

  - "offer_birthday": after a birthday statement's offer, the person, day,
    month and year; the user's yes runs save_birthday (leo/graph/approval.py),
    a no or any other message saves nothing;
  - an "approve" entry for a date change: the change_birthday call (🔴) with
    its exact contact id and new day, made by code with no tool call (the
    statement's one read stays its only call), named "'Neha's birthday' from
    12 March to 15 March". A delete's refused delete_birthday call becomes an
    "approve" entry the usual way (pending.approve_entry); its name comes
    from the listed birthdays (birthday_item).
"""

from leo.graph.state import LeoState
from leo.llm.prompts import load_prompt
from leo.tools.birthday_dates import say_birthday


# The calendar outcome's birthday entry, or None.
def birthday_entry_of(state: LeoState) -> dict | None:
    outcome = (state.get("agent_results") or {}).get("calendar")
    return outcome.get("birthday") if isinstance(outcome, dict) else None


# "'Neha's birthday' (12 March, every year)" for a listed birthday.
def birthday_item(saved: dict) -> str:
    return f"'{saved['name']}'s birthday' ({say_birthday(saved['day'], saved['month'])}, every year)"


# The pending entry a birthday reply leaves (offer or date change), or None.
def birthday_pending(state: LeoState, language: str) -> dict | None:
    entry = birthday_entry_of(state)
    if entry is None:
        return None
    if entry["kind"] == "offer":
        return {"kind": "offer_birthday", "name": entry["name"], "day": entry["day"],
                "month": entry["month"], "year": entry["year"], "language": language}
    if entry["kind"] != "change":
        return None
    saved, templates = entry["saved"], load_prompt("replies").extra(language)
    title = f"{saved['name']}'s birthday"
    item = templates["birthday_change_item"].format(
        title=title, old=say_birthday(saved["day"], saved["month"]),
        new=say_birthday(entry["day"], entry["month"]))
    args = {"contact_id": saved["id"], "day": entry["day"], "month": entry["month"],
            "year": entry["year"]}
    return {"kind": "approve", "calls": [{"tool": "change_birthday", "args": args}],
            "items": [item], "titles": [title], "language": language}
