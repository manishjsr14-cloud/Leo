"""Which calendar the CLI uses: config.yaml calendar.backend (M2.6).

  - "radicale": the real calendar on the local Radicale server
    (leo/tools/real/calendar.py), logged in with RADICALE_USER and
    RADICALE_PASSWORD from .env; without them Leo refuses to start rather
    than run on something else. If the server is down later, each calendar
    request says the calendar can't be reached: never a fallback to the mock;
  - "mock": the fixed mock calendar (nothing saved), as before M2.6.
The checks never come here: they build their own tools (evals/eval_graph.py),
so every earlier check set keeps running on the mock.
"""

from leo.config import CalendarConfig, Secrets
from leo.tools.base import Tool, ToolCall
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.real.calendar import radicale_calendar_tools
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
