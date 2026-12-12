"""The supervisor node: plans, once per request, which agents run and in what order.

One LLM call returns {agents, task}: an ordered list of up to 2 known agent
names with no duplicates (empty for plain chat), and one short task for them.
The graph then runs those agents in order and goes to the responder; the
supervisor is not asked again (architecture section 4.3, decision M1.5: the
4B model kept choosing the remaining agent when asked after each agent).
graph.max_hops still caps how many agents run.
M1 exit check (K07): a plain "what is on my calendar then?" question
(leo/language/query_words.py) is planned to the calendar agent by code, with
no LLM call, whenever the calendar agent is on offer.
M2.3c (the user's rule): the message's kind is read by code first
(leo/language/turn_kind.py) and kept in the state. A plain statement plans
no agent and makes no LLM call, so no tool can run; a question's agents are
offered only read tools (leo/tools/registry.tools_for_turn).
M2.5: a request to clear the task list ("Clear my tasks.") is planned to the
productivity agent by code (leo/language/task_words.py), with no LLM call.
M2.7 (the user's rule): a message with a reminder word is planned to the
calendar agent by code (it sets, lists or cancels the reminder in code), and
a timer message with no reminder word to the productivity agent, with no LLM
call; a reminder never becomes a timer (leo/language/reminder_words.py).
M2.3 memory paths (the user's rules), with no LLM call: an explicit memory
request ("Yaad rakhna, ...", "Remember that ...") plans no agent, so no tool
runs (memory_recall has stored it); a personal named-event question ("When
is my sister's birthday?", "Behen ka birthday kab hai?",
leo/language/memory_match.py) is planned to the calendar agent. Other
named-event questions ("When is Diwali?") stay with the model.
Named-event fix round (the user's rules): for every named-event question
(leo/language/event_question.py), with or without "my", code first runs the
calendar lookup (`find_event`, reads only) and the memory match (the hints
memory_recall found, leo/language/memory_match.py). If either finds the named
thing, the calendar agent is planned by code and its code-written reply
answers (calendar first, then the matching memories). If neither does, a
personal question still goes to the calendar agent (its not-found reply, as
before); any other goes to the model, with the calendar agent left out of the
agents it may pick. Without `find_event` (a graph built with no tools) only
the memory match is checked.
M2.9 (the user's rules): a birthday message (leo/language/birthday_words.py)
with no reminder word is planned to the calendar agent by code, with no LLM
call, when the birthday tools are on offer (`find_birthday`): a statement
with a name and a date (its offer; the agent runs only the list_birthdays
read), a request (save, ask the date, delete) and a question by range; a
question by name only when `find_birthday` (a code-run read) finds it saved,
else it goes on as before.
"""

import logging
from collections.abc import Callable
from typing import Literal

from pydantic import BaseModel, Field, create_model, field_validator

from leo.graph.state import LeoState, chat_messages, latest_user_text
from leo.language.birthday_words import birthday_intent
from leo.language.event_question import asks_about_event
from leo.language.memory_match import answering_memories, personal_event_question
from leo.language.memory_words import asks_to_remember
from leo.language.query_words import is_calendar_query
from leo.language.reminder_words import asks_reminder, asks_timer
from leo.language.task_words import asks_to_clear_tasks
from leo.language.turn_kind import STATEMENT_KIND, turn_kind
from leo.llm.prompts import load_prompt

log = logging.getLogger("leo.graph")

MAX_PLANNED_AGENTS = 2
CALENDAR_QUERY_TASK = "List the user's calendar events for the time in the message."
CLEAR_TASKS_TASK = "Delete every open task, after the user's yes."
REMINDER_TASK = "Handle the user's reminder request."
TIMER_TASK = "Start the timer the user asks for."
EVENT_QUESTION_TASK = "Find the event the user asks about."
BIRTHDAY_TASK = "Handle the user's birthday message."
PROMPT = load_prompt("supervisor")  # prompts/supervisor.yaml: text, agents and examples


# The agent list for the prompt: "- name: what it does", one per line, then
# example requests for the agents on offer (agents not in the file show by name).
def describe_agents(agents: list[str]) -> str:
    known = PROMPT.extra("agents", {})
    lines = [f"- {name}: {known[name]['does']}" if name in known else f"- {name}"
             for name in agents]
    examples = [f'- "{text}" -> ["{name}"]' for name in agents
                for text in known.get(name, {}).get("examples", [])]
    return "\n".join(lines + (["Examples:", *examples] if examples else []))


class SupervisorPlan(BaseModel):
    """The supervisor's structured reply: agents to run in order, and their task."""

    agents: list[str] = Field(max_length=MAX_PLANNED_AGENTS)
    task: str

    # The same agent may not appear twice in one plan.
    @field_validator("agents")
    @classmethod
    def no_duplicates(cls, agents: list[str]) -> list[str]:
        if len(set(agents)) != len(agents):
            raise ValueError("an agent may appear only once in the plan")
        return agents


# The plan schema for this request: list items may only be the given agent names.
def plan_model(agents: list[str]) -> type[SupervisorPlan]:
    names = Literal[tuple(agents)]  # type: ignore[valid-type]
    return create_model("SupervisorPlan", __base__=SupervisorPlan,
                        agents=(list[names], Field(max_length=MAX_PLANNED_AGENTS)))


# (agent, task) planned by code for a reminder or timer message, or None (M2.7).
def code_planned(text: str, agents: list[str]) -> tuple[str, str] | None:
    if "calendar" in agents and asks_reminder(text):
        return "calendar", REMINDER_TASK
    if "productivity" in agents and asks_timer(text):
        return "productivity", TIMER_TASK
    return None


# True when code plans this birthday message to the calendar agent (M2.9).
def birthday_planned(text: str, kind: str, agents: list[str],
                     find_birthday: Callable[[str], bool] | None) -> bool:
    if find_birthday is None or "calendar" not in agents or asks_reminder(text):
        return False
    intent = birthday_intent(text, kind)
    if intent is None:
        return False
    return find_birthday(intent.name) if intent.kind == "ask_name" else True


# "found" when code found the named thing (calendar or memory), "personal"
# when it did not but the question is personal, "model" when it goes to the
# model without the calendar agent, or None when it is no named-event question.
def event_question_route(text: str, state: LeoState,
                         find_event: Callable[[str], bool] | None) -> str | None:
    if not asks_about_event(text):
        return None
    if answering_memories(text, state.get("memories") or []):
        return "found"
    if find_event is not None and find_event(text):
        return "found"
    return "personal" if personal_event_question(text) else "model"


# Plan the request. Returns the state update: agent_queue (the agents to run,
# in order), the task added to plan, hops reset to 0 and turn_kind (M2.3c).
# With no agents registered, a plain statement, or a reply that fails the
# schema, the queue is empty and the responder answers directly.
def supervisor_node(
    state: LeoState,
    chat: Callable,
    agents: list[str],
    force_cloud: bool = False,
    find_event: Callable[[str], bool] | None = None,
    find_birthday: Callable[[str], bool] | None = None,
) -> dict:
    text = latest_user_text(state)
    kind = turn_kind(text)
    if agents and not asks_to_remember(text) and birthday_planned(text, kind, agents,
                                                                   find_birthday):
        log.info("supervisor: birthday planned by code")
        return {"agent_queue": ["calendar"], "hops": 0, "turn_kind": kind,
                "plan": [*state.get("plan", []), BIRTHDAY_TASK]}
    if not agents or kind == STATEMENT_KIND or asks_to_remember(text):
        # a statement runs no agent (M2.3c), nor does an explicit memory request
        return {"agent_queue": [], "hops": 0, "turn_kind": kind}
    if "productivity" in agents and kind != "question" and asks_to_clear_tasks(text):
        log.info("supervisor: task clear planned by code")
        return {"agent_queue": ["productivity"], "hops": 0, "turn_kind": kind,
                "plan": [*state.get("plan", []), CLEAR_TASKS_TASK]}
    code_plan = code_planned(text, agents)  # M2.7: reminders and timers
    if code_plan is not None:
        log.info("supervisor: %s planned by code", code_plan[0])
        return {"agent_queue": [code_plan[0]], "hops": 0, "turn_kind": kind,
                "plan": [*state.get("plan", []), code_plan[1]]}
    event_route = event_question_route(text, state, find_event) if "calendar" in agents else None
    if event_route in ("found", "personal"):  # M2.3 memory paths, named-event fix round
        log.info("supervisor: named-event question planned by code (%s)", event_route)
        return {"agent_queue": ["calendar"], "hops": 0, "turn_kind": kind,
                "plan": [*state.get("plan", []), EVENT_QUESTION_TASK]}
    if event_route == "model":  # nothing found: the model picks, never the calendar
        agents = [name for name in agents if name != "calendar"]
    if "calendar" in agents and is_calendar_query(text):
        log.info("supervisor: calendar query planned by code")
        return {"agent_queue": ["calendar"], "hops": 0, "turn_kind": kind,
                "plan": [*state.get("plan", []), CALENDAR_QUERY_TASK]}
    prompt = PROMPT.render(agents=describe_agents(agents))
    result = chat(chat_messages(prompt, state), plan_model(agents), force_cloud)
    if not result.valid:
        log.warning("supervisor plan invalid, answering directly: text=%r", result.text)
        return {"agent_queue": [], "hops": 0, "turn_kind": kind}
    plan = result.parsed
    update = {"agent_queue": list(plan.agents), "hops": 0, "turn_kind": kind}
    if plan.agents:
        update["plan"] = [*state.get("plan", []), plan.task]
    return update
