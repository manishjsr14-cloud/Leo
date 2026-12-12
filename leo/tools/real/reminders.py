"""Real reminder tools: reminders in the SQLite table `reminders` (M2.7).

Built around their own database connection (leo/memory/storage.py), reached
only through the tools' own lock (leo/memory/guarded.py). Tests and checks
pass a temporary database; only the CLI opens the real one in leo_data/.
set_reminder saves the row and calls on_set(reminder) so the scheduler adds
its job (leo/reminders/scheduler.py); a due time that has already passed is
refused (code moves "8 am" to tomorrow before it gets here). move_reminder
(M2.7 follow-up) changes the due time of a reminder not yet claimed and calls
on_set again, so the scheduler's job (same id) is replaced; a claimed
(already fired) reminder or a past time is refused. delete_reminder
(🔴) deletes the row: the scheduler's claim then finds nothing, so it never
fires; it then calls on_delete(id) (M2.8: the scheduler drops the job and
cancels the phone push). Every call is appended to `log` when one is given, as the mock does.
"""

import sqlite3
from collections.abc import Callable
from datetime import datetime

from leo.memory.guarded import Guarded, guarded
from leo.tools.base import Tool, ToolArgs, ToolCall, ToolError
from leo.tools.real.productivity import local_now
from leo.tools.reminder_args import (
    DeleteReminderArgs,
    ListRemindersArgs,
    MoveReminderArgs,
    SetReminderArgs,
)
from leo.tools.reminder_tools import ist_text, make_tools


# One reminder row as a plain dict: id, text, due.
def reminder_of(row: sqlite3.Row) -> dict:
    return {"id": row["id"], "text": row["text"], "due": row["due_at"]}


# Build the 4 tools on `conn`. `now` can be swapped (checks use the graph's clock).
def real_reminder_tools(conn: sqlite3.Connection | Guarded,
                        now: Callable[[], datetime] = local_now,
                        on_set: Callable[[dict], None] | None = None,
                        log: list[ToolCall] | None = None,
                        on_delete: Callable[[int], None] | None = None) -> list[Tool]:
    db = guarded(conn)

    # Save a new reminder and hand it to the scheduler.
    def set_reminder(args: SetReminderArgs) -> dict:
        if args.due <= now():
            raise ToolError(f"{ist_text(args.due)} has already passed")
        with db.write() as c:
            cur = c.execute("INSERT INTO reminders (text, due_at, created_at) VALUES (?, ?, ?)",
                            (args.text, ist_text(args.due), ist_text(now())))
        reminder = {"id": cur.lastrowid, "text": args.text, "due": ist_text(args.due)}
        if on_set is not None:
            on_set(reminder)
        return reminder

    # Every reminder not yet fired, soonest first.
    def list_reminders(args: ListRemindersArgs) -> list[dict]:
        with db.read() as c:
            rows = c.execute("SELECT id, text, due_at FROM reminders "
                             "WHERE claimed_at IS NULL").fetchall()
        return sorted((reminder_of(r) for r in rows),
                      key=lambda r: datetime.fromisoformat(r["due"]))

    # Move a reminder not yet fired to a new due time and hand it to the scheduler again.
    def move_reminder(args: MoveReminderArgs) -> dict:
        if args.due <= now():
            raise ToolError(f"{ist_text(args.due)} has already passed")
        with db.write() as c:
            row = c.execute("SELECT id, text, claimed_at FROM reminders WHERE id = ?",
                            (args.reminder_id,)).fetchone()
            if row is None:
                raise ToolError(f"no reminder with id {args.reminder_id}")
            if row["claimed_at"] is not None:
                raise ToolError(f"reminder {args.reminder_id} has already fired")
            c.execute("UPDATE reminders SET due_at = ? WHERE id = ? AND claimed_at IS NULL",
                      (ist_text(args.due), args.reminder_id))
        reminder = {"id": args.reminder_id, "text": row["text"], "due": ist_text(args.due)}
        if on_set is not None:
            on_set(reminder)
        return reminder

    # Delete one reminder by id (🔴: call_tool runs this only when approved).
    def delete_reminder(args: DeleteReminderArgs) -> dict:
        with db.write() as c:
            row = c.execute("SELECT id, text, due_at FROM reminders WHERE id = ?",
                            (args.reminder_id,)).fetchone()
            if row is None:
                raise ToolError(f"no reminder with id {args.reminder_id}")
            c.execute("DELETE FROM reminders WHERE id = ?", (args.reminder_id,))
        if on_delete is not None:
            on_delete(args.reminder_id)
        return {"deleted": args.reminder_id, "text": row["text"], "due": row["due_at"]}

    # Run `fn`, add the call (or its error) to the log, return its result.
    def logged(name: str, fn: Callable) -> Callable:
        def run(args: ToolArgs):
            try:
                result = fn(args)
            except ToolError as error:
                if log is not None:
                    log.append(ToolCall(tool=name, args=args.model_dump(mode="json"),
                                        result={"error": str(error)}))
                raise
            if log is not None:
                log.append(ToolCall(tool=name, args=args.model_dump(mode="json"), result=result))
            return result
        return run

    functions = {"set_reminder": set_reminder, "list_reminders": list_reminders,
                 "move_reminder": move_reminder, "delete_reminder": delete_reminder}
    return make_tools({name: logged(name, fn) for name, fn in functions.items()})
