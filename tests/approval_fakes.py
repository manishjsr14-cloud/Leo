"""Helpers for the M2.5 approval tests: Leo's graph on mock tools and a temporary database.

The mock calendar and tasks are the M2.5 check set's (fictional). The chat is
scripted: the supervisor's plan is looked up by the user's latest message, and
every other call (an agent step or the responder) gets a fixed text. Every
call is recorded, so a test can check that a turn made no LLM call.
"""

import json
from datetime import datetime

from leo import cli
from leo.agents.calendar import calendar_agent
from leo.agents.productivity import productivity_agent
from leo.config import load_config
from leo.graph.builder import build_graph
from leo.memory.audit import audit_writer
from leo.memory.checkpoints import open_checkpointer
from leo.memory.store import open_db
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.mock.productivity import mock_productivity_tools
from leo.tools.registry import by_name
from tests.graph_fakes import llm_result

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")  # Monday
CONFIG = load_config()


# One mock event on 2026-mm-dd with hh:mm start and end.
def event(id_: str, title: str, day: str, start: str, end: str) -> dict:
    return {"id": id_, "title": title, "start": f"2026-{day}T{start}:00+05:30",
            "end": f"2026-{day}T{end}:00+05:30"}


CALENDAR = [event("standup-mon", "Team standup", "11-30", "10:00", "10:30"),
            event("standup-wed", "Team standup", "12-02", "10:00", "10:30"),
            event("dentist", "Dentist", "12-01", "16:00", "17:00"),
            event("gym", "Gym", "12-03", "07:00", "08:00")]
TASKS = [{"id": 1, "title": "Buy milk", "done": False},
         {"id": 2, "title": "Call plumber", "done": False},
         {"id": 3, "title": "Pay electricity bill", "done": False}]


class ScriptChat:
    """A fake gateway.chat: supervisor plans by message, a fixed text for the rest."""

    def __init__(self, plans: dict[str, list[str]], text: str = "Okay."):
        self.plans, self.text, self.calls = plans, text, []

    # Record the call; plan the agents for the latest message, or reply with the text.
    def __call__(self, messages, output_model=None, force_cloud=False):
        self.calls.append(output_model.__name__ if output_model else "text")
        if output_model is not None and output_model.__name__ == "SupervisorPlan":
            user = [m["content"] for m in messages if m["role"] == "user"][-1]
            plan = {"agents": self.plans.get(user, []), "task": user}
            return llm_result(json.dumps(plan), output_model.model_validate(plan))
        if output_model is not None:
            return llm_result("not json", valid=False)
        return llm_result(self.text)


# Leo's graph on `path` with fresh mock tools; returns (graph, log, connection).
def approval_graph(path, chat: ScriptChat, log: list | None = None):
    log = [] if log is None else log
    conn = open_db(path)
    calendar = by_name(mock_calendar_tools(log, CALENDAR))
    tasks = by_name(mock_productivity_tools(log, TASKS))
    steps = CONFIG.agent.max_steps
    agents = {"calendar": calendar_agent(chat, calendar, steps, CONFIG.calendar, now=lambda: NOW),
              "productivity": productivity_agent(chat, tasks, steps)}
    graph = build_graph(chat, agents=agents, config=CONFIG, now=lambda: NOW,
                        checkpointer=open_checkpointer(conn), tools={**calendar, **tasks},
                        audit=audit_writer(conn, now=lambda: NOW))
    return graph, log, conn


# Send one message on thread "t"; returns (reply text, tool calls this turn, LLM calls this turn).
def say(graph, log: list, chat: ScriptChat, text: str) -> tuple[str, list[tuple], int]:
    before_log, before_chat = len(log), len(chat.calls)
    reply, _ = cli.run_turn(graph, [], text, False, thread_id="t")
    calls = [(c.tool, c.args) for c in log[before_log:]]
    return str(reply.content), calls, len(chat.calls) - before_chat


# The pending action saved in the thread's checkpoint.
def pending(graph):
    return graph.get_state({"configurable": {"thread_id": "t"}}).values.get("pending_action")

