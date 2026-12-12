"""Mock birthday tools for tests and the checks (M2.9). Nothing is saved.

Birthdays live in a list for the life of the tools (none unless given);
every call is appended to the call log, as the other mocks do. The mock has
no calendar and no reminders table: save_birthday returns the reminders it
would set (ids None). Every check gets these, empty (the user's decision), so
it runs the CLI's graph; the M2.9 check uses the real tools.
"""

import copy
from collections.abc import Callable
from datetime import datetime

from leo.config import load_config
from leo.tools.base import Tool, ToolArgs, ToolCall, ToolError, plain
from leo.tools.birthday_dates import next_occurrence, reminder_times
from leo.tools.birthday_tools import make_tools
from leo.tools.real.productivity import local_now
from leo.tools.reminder_tools import ist_text

CFG = load_config().birthdays


# Build the 4 mock birthday tools on `birthdays` ([{id, name, day, month, year}]).
def mock_birthday_tools(log: list[ToolCall], birthdays: list[dict] | None = None,
                        now: Callable[[], datetime] = local_now) -> list[Tool]:
    saved = copy.deepcopy(birthdays or [])

    # Run `fn`, log the call and its result (or error), and return the result.
    def logged(name: str, fn):
        def run(args: ToolArgs):
            try:
                result = fn(args)
            except ToolError as error:
                log.append(ToolCall(tool=name, args=plain(args), result={"error": str(error)}))
                raise
            log.append(ToolCall(tool=name, args=plain(args), result=result))
            return result
        return run

    # One saved birthday with its next occurrence.
    def shown(entry: dict) -> dict:
        nxt = next_occurrence(entry["day"], entry["month"], now().date())
        return {**entry, "year": entry.get("year"), "uid": f"mock-{entry['id']}",
                "next": nxt.isoformat()}

    # The saved entry with this id, or a ToolError.
    def find(contact_id: int) -> dict:
        for entry in saved:
            if entry["id"] == contact_id:
                return entry
        raise ToolError(f"no contact with id {contact_id}")

    # Keep a new birthday (refused when the name is saved) and say what it would set.
    def save_birthday(args) -> dict:
        name = args.name.capitalize()
        if any(e["name"].lower() == name.lower() for e in saved):
            raise ToolError(f"{name}'s birthday is already saved")
        entry = {"id": max([e["id"] for e in saved], default=0) + 1, "name": name,
                 "day": args.day, "month": args.month, "year": args.year}
        saved.append(entry)
        first = next_occurrence(args.day, args.month, now().date())
        due = [ist_text(t) for _, t in reminder_times(first, CFG.eve_time, CFG.day_time)
               if t > now()]
        return {"contact_id": entry["id"], **{k: entry[k] for k in ("name", "day", "month")},
                "year": args.year, "next": first.isoformat(), "today": first == now().date(),
                "uid": f"mock-{entry['id']}",
                "reminders": [{"id": None, "text": f"{name}'s birthday", "due": d} for d in due]}

    # Every saved birthday, soonest first.
    def list_birthdays(args) -> list[dict]:
        return sorted((shown(e) for e in saved), key=lambda b: (b["next"], b["name"]))

    # Change one birthday's day (🔴: only after approval).
    def change_birthday(args) -> dict:
        entry = find(args.contact_id)
        entry.update(day=args.day, month=args.month, year=args.year)
        return {"contact_id": entry["id"], **shown(entry), "reminders": []}

    # Remove one birthday (🔴: only after approval).
    def delete_birthday(args) -> dict:
        entry = find(args.contact_id)
        saved.remove(entry)
        return {"deleted": entry["id"], "name": entry["name"], "day": entry["day"],
                "month": entry["month"], "reminders": []}

    functions = {"save_birthday": save_birthday, "list_birthdays": list_birthdays,
                 "change_birthday": change_birthday, "delete_birthday": delete_birthday}
    return make_tools({name: logged(name, fn) for name, fn in functions.items()})
