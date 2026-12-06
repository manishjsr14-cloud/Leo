"""Real productivity tools: tasks and notes in SQLite, timer, calculator.

Built around their own database connection (leo/memory/storage.py), reached
only through the tools' own lock (leo/memory/guarded.py). Tests pass a
temporary database; only the CLI and server open the real one in leo_data/.
A timer only computes its end time here; `schedule` (from the CLI) makes it
ring. Saved timers that survive a restart come with the scheduler in M2.7.
"""

import sqlite3
from collections.abc import Callable
from datetime import datetime, timedelta

from leo.memory.guarded import Guarded, guarded
from leo.tools.base import Tool, ToolError
from leo.tools.calculator import CalculatorError, calculate
from leo.tools.productivity_args import (
    AddNoteArgs,
    AddTaskArgs,
    CalculateArgs,
    CompleteTaskArgs,
    DeleteTaskArgs,
    ListNotesArgs,
    ListTasksArgs,
    StartTimerArgs,
)
from leo.tools.productivity_tools import make_tools, pick_task_by_title


# The current time with the laptop's time zone (IST on Leo's laptop).
def local_now() -> datetime:
    return datetime.now().astimezone()


# One task row as a plain dict for the model.
def _task(row: sqlite3.Row) -> dict:
    return {"id": row["id"], "title": row["title"], "done": bool(row["done"])}


# Build the 8 tools on `conn`, guarded by the tools' own lock. schedule(seconds,
# label) is called by start_timer so the caller can ring the timer; `now` can be
# swapped in tests.
def real_productivity_tools(
    conn: sqlite3.Connection | Guarded,
    schedule: Callable[[float, str], None] | None = None,
    now: Callable[[], datetime] = local_now,
) -> list[Tool]:
    db = guarded(conn)

    # Insert a new open task and return it.
    def add_task(args: AddTaskArgs) -> dict:
        with db.write() as c:
            cur = c.execute("INSERT INTO tasks (title, created_at) VALUES (?, ?)",
                            (args.title, now().isoformat()))
        return {"id": cur.lastrowid, "title": args.title, "done": False}

    # Return tasks, oldest first; open ones only unless include_done.
    def list_tasks(args: ListTasksArgs) -> list[dict]:
        where = "" if args.include_done else "WHERE done = 0"
        with db.read() as c:
            rows = c.execute(f"SELECT id, title, done FROM tasks {where} ORDER BY id").fetchall()
        return [_task(r) for r in rows]

    # Mark one open task done, chosen by id or by title. Raises ToolError for an
    # unknown id, an already-done task, or a title with no or several open matches.
    def complete_task(args: CompleteTaskArgs) -> dict:
        with db.write() as c:
            if args.task_id is not None:
                row = c.execute("SELECT id, title, done FROM tasks WHERE id = ?",
                                (args.task_id,)).fetchone()
                if row is None:
                    raise ToolError(f"no task with id {args.task_id}; use list_tasks for ids")
                task = _task(row)
                if task["done"]:
                    raise ToolError(f"task {task['id']} ({task['title']!r}) is already done")
            else:
                rows = c.execute("SELECT id, title, done FROM tasks ORDER BY id").fetchall()
                task = pick_task_by_title([_task(r) for r in rows], args.title)
            c.execute("UPDATE tasks SET done = 1, done_at = ? WHERE id = ?",
                      (now().isoformat(), task["id"]))
        return {**task, "done": True}

    # Save a note and return it.
    def add_note(args: AddNoteArgs) -> dict:
        with db.write() as c:
            cur = c.execute("INSERT INTO notes (text, created_at) VALUES (?, ?)",
                            (args.text, now().isoformat()))
        return {"id": cur.lastrowid, "text": args.text}

    # Return the newest notes first.
    def list_notes(args: ListNotesArgs) -> list[dict]:
        with db.read() as c:
            rows = c.execute("SELECT id, text FROM notes ORDER BY id DESC LIMIT ?",
                             (args.limit,)).fetchall()
        return [{"id": r["id"], "text": r["text"]} for r in rows]

    # Work out the end time and ask `schedule` to ring the timer.
    def start_timer(args: StartTimerArgs) -> dict:
        ends_at = now() + timedelta(minutes=args.minutes)
        if schedule is not None:
            schedule(args.minutes * 60, args.label)
        return {"label": args.label, "minutes": args.minutes,
                "ends_at": ends_at.isoformat(timespec="seconds")}

    # Let sympy work out the expression (never the LLM).
    def calculate_tool(args: CalculateArgs) -> dict:
        try:
            return calculate(args.expression)
        except CalculatorError as error:
            raise ToolError(str(error)) from error

    # Delete one task by id and return it (🔴: call_tool runs this only when approved).
    def delete_task(args: DeleteTaskArgs) -> dict:
        with db.write() as c:
            row = c.execute("SELECT id, title, done FROM tasks WHERE id = ?",
                            (args.task_id,)).fetchone()
            if row is None:
                raise ToolError(f"no task with id {args.task_id}")
            c.execute("DELETE FROM tasks WHERE id = ?", (args.task_id,))
        return {"deleted": args.task_id, "title": row["title"]}

    return make_tools({
        "add_task": add_task, "list_tasks": list_tasks, "complete_task": complete_task,
        "delete_task": delete_task,
        "add_note": add_note, "list_notes": list_notes, "start_timer": start_timer,
        "calculate": calculate_tool,
    })
