"""Leo's whole graph, built one way for the CLI and for every check (M2.5 follow-up).

leo_graph builds the three agents (productivity, research, calendar) on the
tools it is given and calls build_graph with all of those tools, so the
approval node (leo/graph/approval.py) is always first in the graph. The CLI
passes the real tools (leo/cli_setup.py); the checks pass mock tools
(evals/eval_graph.py). What may differ between them is passed in: long-term
memory, the checkpointer, the rolling summary (conversation), the audit log,
a fixed clock (`now` for the calendar and the responder, `today` for the
research agent) and `wrap`, which a check uses to record which agents ran.
The checkpointer, the audit log, memory and the task tools each come with
their own database connection (leo/memory/storage.py), so no lock is taken here.
"""

from collections.abc import Callable
from datetime import datetime

from leo.agents.birthday_request import birthday_saved
from leo.agents.calendar import calendar_agent
from leo.agents.calendar_lookup import calendar_answers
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


# The compiled graph. `tools` maps "productivity", "research" and "calendar"
# to each agent's tools by name, "reminders" (M2.7, optional) to the
# reminder tools the calendar agent uses, and "birthdays" (M2.9, optional) to
# the birthday tools; all of them are also the approval node's tools.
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
        "calendar": calendar_agent(chat, tools["calendar"], steps, config.calendar, now=clock,
                                   reminders=tools.get("reminders", {}),
                                   birthdays=tools.get("birthdays", {}))}
    agents = {name: wrap(name, node) for name, node in agents.items()}
    every_tool = {**tools["productivity"], **tools["research"], **tools["calendar"],
                  **tools.get("reminders", {}), **tools.get("birthdays", {})}

    # Named-event fix round: does the calendar answer this named-event question?
    def find_event(text: str) -> bool:
        return calendar_answers(tools["calendar"], text, clock(), config.calendar)

    # M2.9: is a birthday saved for this name? (one code-run read; None without the tools)
    def find_birthday(name: str) -> bool:
        return birthday_saved(tools["birthdays"], name)

    return build_graph(chat, agents=agents, config=config, memory=memory, now=now,
                       checkpointer=checkpointer, conversation=conversation,
                       tools=every_tool, audit=audit, find_event=find_event,
                       find_birthday=find_birthday if tools.get("birthdays") else None)
