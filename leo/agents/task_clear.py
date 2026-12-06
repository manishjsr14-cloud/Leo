"""Clearing the task list, done by code (M2.5, the user's rules).

"Clear my tasks." / "Saare tasks hata do." (leo/language/task_words.py): code
lists the open tasks, then calls delete_task once per task, in list order.
delete_task is 🔴, so each call is refused until the user says yes; the
refused calls become one pending action (leo/graph/pending.py), approved or
rejected as a whole (leo/graph/approval.py). No LLM call.
"""

from leo.agents.tool_steps import code_step
from leo.tools.base import Tool


# List the open tasks and propose a delete for each. Returns the agent outcome
# {"steps", "summary", "stopped"}; every delete waits for approval.
def clear_tasks(tools: dict[str, Tool]) -> dict:
    steps = [code_step(tools, "list_tasks", {})]
    listed = steps[0]["result"]
    if isinstance(listed, list):
        steps += [code_step(tools, "delete_task", {"task_id": task["id"]}) for task in listed]
    return {"steps": steps, "summary": "", "stopped": "done"}
