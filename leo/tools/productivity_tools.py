"""Names, descriptions and tiers of the 8 productivity tools (section 9).

All are 🟢 except delete_task (M2.5), which is 🔴: it runs only after the
user's yes (leo/graph/approval.py) and is never offered to the model; only
code calls it (leo/agents/task_clear.py).
list_tasks, list_notes and calculate change nothing: they are read-only (M2.3c).

The real and mock versions use this one list, so they can never drift apart.
"""

from leo.tools.base import Tier, Tool, ToolError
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

# name -> (description, argument schema)
SPECS = {
    "add_task": ("Add a to-do task with a short title.", AddTaskArgs),
    "list_tasks": ("List to-do tasks with their ids (open ones unless include_done).",
                   ListTasksArgs),
    "complete_task": ("Mark one open task done, by its title (e.g. 'milk') or its id.",
                      CompleteTaskArgs),
    "delete_task": ("Delete one task by its id (only after the user's yes).", DeleteTaskArgs),
    "add_note": ("Save a note.", AddNoteArgs),
    "list_notes": ("List the newest notes.", ListNotesArgs),
    "start_timer": ("Start a countdown timer for some minutes, with a label.", StartTimerArgs),
    "calculate": (
        ("Work out arithmetic. Copy the user's expression exactly, e.g. "
         "'18% of 2450'. Never compute it yourself."),
        CalculateArgs,
    ),
}


READ_ONLY = {"list_tasks", "list_notes", "calculate"}  # offered on a question (M2.3c)
CONFIRM = {"delete_task"}  # 🔴 (M2.5)


# Find the one open task whose title contains `title` (case-insensitive).
# `tasks` are dicts with id, title and done. Errors (ToolError) list the
# candidates with their ids so the agent can ask the user:
# more than one open match, only done matches ("already done"), or no match.
def pick_task_by_title(tasks: list[dict], title: str) -> dict:
    wanted = title.strip().casefold()
    matches = [t for t in tasks if wanted in t["title"].casefold()]
    open_matches = [t for t in matches if not t["done"]]

    # Only id and title, for the error messages.
    def ids(rows):
        return [{"id": t["id"], "title": t["title"]} for t in rows]

    if len(open_matches) == 1:
        return open_matches[0]
    if open_matches:
        raise ToolError(f"{len(open_matches)} open tasks match {title!r}: "
                        f"{ids(open_matches)}; ask the user which one")
    if matches:
        raise ToolError(f"task {title!r} is already done: {ids(matches)}")
    open_tasks = [t for t in tasks if not t["done"]]
    raise ToolError(f"no open task matches {title!r}; open tasks: {ids(open_tasks)}")


# Turn a name -> function dict into Tool objects: 🔴 CONFIRM for delete_task, else 🟢 SAFE.
def make_tools(functions: dict) -> list[Tool]:
    if set(functions) != set(SPECS):
        raise ValueError(f"functions must be exactly {sorted(SPECS)}")
    return [
        Tool(name=name, description=description, args_model=args_model,
             tier=Tier.CONFIRM if name in CONFIRM else Tier.SAFE,
             fn=functions[name], read_only=name in READ_ONLY)
        for name, (description, args_model) in SPECS.items()
    ]
