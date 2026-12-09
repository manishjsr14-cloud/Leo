"""The productivity agent: tasks, notes, timers and the calculator (section 4.2).

Runs the shared step loop (leo/agents/loop.py) with its prompt from
prompts/productivity.yaml. Choosing the right agent is the supervisor's job.
After one successful write the run ends in code, unless the message links
more requests (leo/agents/finish.py, M1.8). Reads (list_tasks, list_notes)
never end a run early: a list may be the first step of a change.
M1 exit check (K05): an "X% of Y" question with nothing else asked is
calculated by code (leo/agents/percent.py builds the expression), with no
LLM call; the code reply then answers.
M2.3c: on a question only the read-only tools are offered.
M2.5: "Clear my tasks." is done by code (leo/agents/task_clear.py); every
delete waits for the user's yes. delete_task is never offered to the model.
M2.7: start_timer is not offered on a message with a reminder word, so a
reminder never becomes a timer (the supervisor sends those to the calendar).
"""

from collections.abc import Callable

from leo.agents.calculate_guard import guard_calculate
from leo.agents.finish import finish_rule
from leo.agents.loop import agent_node, describe_tools, run_steps, step_model
from leo.agents.percent import percent_expression
from leo.agents.task_clear import clear_tasks
from leo.agents.tool_steps import code_step, run_tool
from leo.graph.result_words import result_in_words
from leo.graph.state import LeoState, latest_user_text
from leo.language.normalize import has_joiner
from leo.language.reminder_words import asks_reminder
from leo.language.task_words import asks_to_clear_tasks
from leo.llm.prompts import load_prompt
from leo.tools.base import Tool
from leo.tools.registry import tools_for_turn

NAME = "productivity"
PROMPT = load_prompt("productivity")  # prompts/productivity.yaml
VERSION = PROMPT.tag                  # tags this agent's spans
ENDS_RUN = {"add_task", "complete_task", "add_note", "start_timer", "calculate"}

__all__ = ["NAME", "productivity_agent", "run_agent", "run_tool", "step_model"]


# Run the loop for the supervisor's latest task.
# Returns {"steps": [...], "summary": str, "stopped": why}.
def run_agent(state: LeoState, chat: Callable, tools: dict[str, Tool],
              max_steps: int, force_cloud: bool = False) -> dict:
    task, text = (state.get("plan") or [""])[-1], latest_user_text(state)
    tools = tools_for_turn(tools, state.get("turn_kind"))  # a question: reads only (M2.3c)
    if "delete_task" in tools and asks_to_clear_tasks(text):  # M2.5: code, then approval
        return clear_tasks(tools)
    left_out = {"delete_task"} | ({"start_timer"} if asks_reminder(text) else set())
    tools = {name: tool for name, tool in tools.items() if name not in left_out}
    tools = guard_calculate(tools, text)  # numbers must come from the message (M1.8)
    expression = percent_expression(text)
    if expression is not None and "calculate" in tools and not has_joiner(text):
        step = code_step(tools, "calculate", {"expression": expression})
        if "error" not in step["result"]:  # done by code; else the model tries as before
            return {"steps": [step], "stopped": "done",
                    "summary": result_in_words("calculate", step["result"]) or ""}
    prompt = PROMPT.render(tools=describe_tools(tools), task=task)
    finish = finish_rule(text, ENDS_RUN)
    return run_steps(prompt, VERSION, state, chat, tools, max_steps, force_cloud, finish)


# Build the graph node for this agent. Its result goes in agent_results["productivity"].
def productivity_agent(chat: Callable, tools: dict[str, Tool], max_steps: int) -> Callable:
    return agent_node(NAME, lambda state, cloud: run_agent(state, chat, tools,
                                                           max_steps, cloud))
