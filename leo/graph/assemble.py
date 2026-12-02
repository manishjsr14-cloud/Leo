"""Leo's whole graph, built one way for the CLI and for every check (M2.5 follow-up).

leo_graph builds the three agents (productivity, research, calendar) on the
tools it is given and calls build_graph with all of those tools, so the
approval node (leo/graph/approval.py) is always first in the graph. The CLI
passes the real tools (leo/cli_setup.py); the checks pass mock tools
(evals/eval_graph.py). What may differ between them is passed in: long-term
memory, the checkpointer, the rolling summary (conversation), the audit log,
a fixed clock (`now` for the calendar and the responder, `today` for the
research agent) and `wrap`, which a check uses to record which agents ran.
The checkpointer saves state from another thread through the same database
connection, holding its own lock; audit rows are written under that same lock,
so the two never use the connection at once (a test run saw "no more rows
available" without it).
"""

from collections.abc import Callable
from datetime import datetime

from leo.agents.calendar import calendar_agent
from leo.agents.productivity import productivity_agent
from leo.agents.research import research_agent
from leo.config import ConversationConfig, LeoConfig
from leo.graph.builder import build_graph
from leo.language.time_parser import current_time
from leo.memory.memories import MemoryBank
from leo.tools.base import Tool


# Leave an agent node as it is (the CLI records nothing).
def unwrapped(name: str, node: Callable) -> Callable:
    return node


# The audit writer, run under `lock` (the checkpointer's) when there is one.
def locked(audit: Callable[[dict], None] | None, lock) -> Callable[[dict], None] | None:
    if audit is None or lock is None:
        return audit

    # Write one row while holding the lock.
    def write(row: dict) -> None:
        with lock:
            audit(row)
    return write


# The compiled graph. `tools` maps "productivity", "research" and "calendar"
# to each agent's tools by name; all of them are also the approval node's tools.
def leo_graph(chat: Callable, tools: dict[str, dict[str, Tool]], config: LeoConfig, *,
              memory: MemoryBank | None = None, checkpointer=None,
              conversation: ConversationConfig | None = None,
              audit: Callable[[dict], None] | None = None,
              now: Callable[[], datetime] | None = None,
              wrap: Callable[[str, Callable], Callable] = unwrapped):
    steps, clock = config.agent.max_steps, now or current_time
    research_args = {} if now is None else {"today": lambda: clock().date()}
    agents = {
        "productivity": productivity_agent(chat, tools["productivity"], steps),
        "research": research_agent(chat, tools["research"], steps, **research_args),
        "calendar": calendar_agent(chat, tools["calendar"], steps, config.calendar, now=clock)}
    agents = {name: wrap(name, node) for name, node in agents.items()}
    every_tool = {**tools["productivity"], **tools["research"], **tools["calendar"]}
    return build_graph(chat, agents=agents, config=config, memory=memory, now=now,
                       checkpointer=checkpointer, conversation=conversation,
                       tools=every_tool, audit=locked(audit, getattr(checkpointer, "lock", None)))
