"""Mock reminder tools for tests and the older checks (M2.7). Nothing is saved.

The reminders live in a list for the life of the tools; every call is
appended to the call log, as the other mocks do. The M2.7 check itself uses
the real SQLite tools on a temporary database (the user's OK), because its
reminders must survive a restart.
"""

import copy
from datetime import datetime

from leo.tools.base import Tool, ToolArgs, ToolCall, ToolError, plain
from leo.tools.reminder_tools import ist_text, make_tools


# Build the 4 mock reminder tools on `reminders` ([{id, text, due}], none unless given).
def mock_reminder_tools(log: list[ToolCall], reminders: list[dict] | None = None) -> list[Tool]:
    saved = copy.deepcopy(reminders or [])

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

    # Keep a new reminder and return it.
    def set_reminder(args) -> dict:
        reminder = {"id": max([r["id"] for r in saved], default=0) + 1, "text": args.text,
                    "due": ist_text(args.due)}
        saved.append(reminder)
        return dict(reminder)

    # Every reminder kept, soonest first.
    def list_reminders(args) -> list[dict]:
        return sorted(copy.deepcopy(saved), key=lambda r: datetime.fromisoformat(r["due"]))

    # Move one reminder to a new due time (the mock has no firing, so none is refused).
    def move_reminder(args) -> dict:
        for reminder in saved:
            if reminder["id"] == args.reminder_id:
                reminder["due"] = ist_text(args.due)
                return dict(reminder)
        raise ToolError(f"no reminder with id {args.reminder_id}")

    # Remove one reminder by id (🔴: only after approval).
    def delete_reminder(args) -> dict:
        for reminder in saved:
            if reminder["id"] == args.reminder_id:
                saved.remove(reminder)
                return {"deleted": reminder["id"], "text": reminder["text"],
                        "due": reminder["due"]}
        raise ToolError(f"no reminder with id {args.reminder_id}")

    functions = {"set_reminder": set_reminder, "list_reminders": list_reminders,
                 "move_reminder": move_reminder, "delete_reminder": delete_reminder}
    return make_tools({name: logged(name, fn) for name, fn in functions.items()})
