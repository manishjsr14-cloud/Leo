"""Leo's graph for the checks: the CLI's graph (leo/graph/assemble.py) on mock tools.

Every check builds its graph here, so it is the graph the CLI chats with,
approval node included (M2.5 follow-up, the user's rule). Only the tools are
mocks, built on the check's own data; each check keeps its own memory,
checkpoint and summary settings. Every mock tool call that runs goes to
`log`, and every agent that runs goes to `runs` as (name, outcome). The audit
log goes to `audit_conn` (the check's own temporary database) when given,
else to the list `audit_rows` (kept in memory, not reported).
M2.6: `calendar` replaces the mock calendar with other calendar tools (the
M2.6 check passes the Radicale tools on its throwaway server); every other
check leaves it out and stays on the mock.
M2.7: `reminders` replaces the mock reminder tools (the M2.7 check passes the
real SQLite ones on its temporary database); every other check gets the mock
reminders, none unless its data has mock_reminders.
M2.9 (the user's decision): every check gets the mock birthday tools, empty
unless its data has mock_birthdays, on the check's clock, so each runs the
CLI's graph; `birthdays` replaces them (the M2.9 check passes the real ones).
"""

from collections.abc import Callable
from datetime import datetime

from evals.m1_5_check_helpers import tagged
from leo.graph.assemble import leo_graph
from leo.memory.audit import audit_writer
from leo.tools.mock.birthdays import mock_birthday_tools
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.mock.productivity import mock_productivity_tools
from leo.tools.mock.reminders import mock_reminder_tools
from leo.tools.mock.research import mock_research_tools
from leo.tools.registry import by_name


# The graph on fresh mock tools built from `data` (mock_calendar, mock_weather,
# and mock_tasks if given), with a fixed `now`, or a clock function that a
# check moves per turn (the pending-action ending set's "at").
def mock_graph(chat: Callable, config, now: datetime | Callable[[], datetime], data: dict,
               log: list, runs: list, *,
               memory=None, checkpointer=None, conversation=None, audit_conn=None,
               audit_rows: list | None = None, calendar: dict | None = None,
               reminders: dict | None = None, birthdays: dict | None = None):
    clock = now if callable(now) else (lambda: now)
    tools = {"productivity": by_name(mock_productivity_tools(log, data.get("mock_tasks"))),
             "research": by_name(mock_research_tools(log, data["mock_weather"])),
             "calendar": calendar if calendar is not None
             else by_name(mock_calendar_tools(log, data["mock_calendar"])),
             "reminders": reminders if reminders is not None
             else by_name(mock_reminder_tools(log, data.get("mock_reminders"))),
             "birthdays": birthdays if birthdays is not None
             else by_name(mock_birthday_tools(log, data.get("mock_birthdays"), now=clock))}
    rows = [] if audit_rows is None else audit_rows
    audit = audit_writer(audit_conn, now=clock) if audit_conn is not None else rows.append
    return leo_graph(chat, tools, config, memory=memory, checkpointer=checkpointer,
                     conversation=conversation, audit=audit, now=clock,
                     wrap=lambda name, node: tagged(node, name, runs))
