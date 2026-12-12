"""Which calendar the CLI uses: config.yaml calendar.backend (M2.6).

  - "radicale": the real calendar on the local Radicale server
    (leo/tools/real/calendar.py), logged in with RADICALE_USER and
    RADICALE_PASSWORD from .env; without them Leo refuses to start rather
    than run on something else. If the server is down later, each calendar
    request says the calendar can't be reached: never a fallback to the mock;
  - "mock": the fixed mock calendar (nothing saved), as before M2.6.
M2.9: birthday_tools gives the birthday tools on the same backend: the real
ones (contacts and reminders in the database, the series on Radicale) or the
mock ones (nothing saved).
The checks never come here: they build their own tools (evals/eval_graph.py),
so every earlier check set keeps running on the mock.
"""

import sqlite3
from collections.abc import Callable

import caldav

from leo.config import BirthdaysConfig, CalendarConfig, Secrets
from leo.tools.base import Tool, ToolCall
from leo.tools.mock.birthdays import mock_birthday_tools
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.real.birthdays import real_birthday_tools
from leo.tools.real.calendar import radicale_calendar_tools
from leo.tools.real.calendar_server import calendar_server
from leo.tools.real.productivity import local_now
from leo.tools.registry import by_name


class CalendarNotSetUp(RuntimeError):
    """The Radicale calendar is chosen but its login is missing from .env."""


# The calendar tools for `config.backend`, by name, and a line saying which it is.
def calendar_tools(config: CalendarConfig, secrets: Secrets,
                   log: list[ToolCall] | None = None) -> tuple[dict[str, Tool], str]:
    log = [] if log is None else log
    if config.backend == "mock":
        note = ("Note: the calendar is the MOCK (fixed events, nothing saved): "
                "config.yaml calendar.backend is 'mock'.")
        return by_name(mock_calendar_tools(log)), note
    password = secrets.radicale_password.get_secret_value()
    if not secrets.radicale_user or not password:
        raise CalendarNotSetUp("calendar.backend is 'radicale' but RADICALE_USER or "
                               "RADICALE_PASSWORD is empty in .env (deploy/radicale/README.md)")
    tools = radicale_calendar_tools(config.radicale, secrets.radicale_user, password, log)
    return by_name(tools), f"Calendar: Radicale at {config.radicale.url}"


# The birthday tools for `config.backend`, by name (M2.9): real on Radicale and
# the database `conn`, or the mock. on_set / on_delete reach the scheduler.
def birthday_tools(config: CalendarConfig, secrets: Secrets, conn: sqlite3.Connection,
                   cfg: BirthdaysConfig, on_set: Callable[[dict], None] | None = None,
                   on_delete: Callable[[int], None] | None = None) -> dict[str, Tool]:
    if config.backend == "mock":
        return by_name(mock_birthday_tools([]))
    server = calendar_server(config.radicale, secrets.radicale_user,
                             secrets.radicale_password.get_secret_value(), caldav.DAVClient)
    return by_name(real_birthday_tools(server, conn, cfg, local_now, on_set=on_set,
                                       on_delete=on_delete))
