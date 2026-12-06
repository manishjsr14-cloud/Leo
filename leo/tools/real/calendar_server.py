"""The connection to the Radicale calendar for Leo's calendar tools (M2.6).

calendar_server() returns a context manager: inside it, the CalDAV
calendar object (logged in, and the collection made on first use if it is
missing). Any failure to reach the server inside it becomes Unreachable,
with the real reason ("auth", "timeout", "refused" or "error") logged as a
warning on the "leo.calendar" logger and kept in the error; the user's reply
is the same whatever the reason (the user's rule). After a failure the next
call connects again (the old client is closed: Radicale allows 8 open
connections). A ToolError raised inside (e.g. not supported, no such
event) passes through unchanged.
"""

import logging
from collections.abc import Callable
from contextlib import contextmanager

from caldav.lib import error as dav_error

from leo.config import RadicaleConfig
from leo.tools.base import ToolError, Unreachable

LOG = logging.getLogger("leo.calendar")


# The reason a server error stands for: "auth", "timeout", "refused" or "error".
def reason_of(problem: Exception) -> str:
    if isinstance(problem, dav_error.AuthorizationError):
        return "auth"
    name = type(problem).__name__.lower()
    if "timeout" in name:
        return "timeout"
    if "connection" in name or isinstance(problem, ConnectionError):
        return "refused"
    return "error"



# Close the client (if any) and forget it, so the next call connects again.
def close(opened: dict) -> None:
    dav = opened.pop("client", None)
    opened.clear()
    if dav is not None:
        try:
            dav.close()
        except OSError as problem:  # closing a broken connection may fail; it is gone anyway
            LOG.debug("closing the calendar client failed: %s", type(problem).__name__)


# The context manager that yields the calendar object, or raises Unreachable.
def calendar_server(config: RadicaleConfig, user: str, password: str, client: Callable):
    opened: dict = {}  # the client and the calendar object, once reached

    # Log in and find (or create) the calendar collection; one client, kept open.
    def open_calendar():
        dav = opened["client"] = client(url=config.url, username=user, password=password,
                                         timeout=config.timeout_s)
        principal = dav.principal()
        found = [c for c in principal.calendars()
                 if str(c.url).rstrip("/").endswith(f"/{config.calendar}")]
        return found[0] if found else principal.make_calendar(name=config.calendar,
                                                              cal_id=config.calendar)

    # Run the block against the server; any failure to reach it becomes Unreachable.
    @contextmanager
    def server():
        try:
            if "calendar" not in opened:
                opened["calendar"] = open_calendar()
            yield opened["calendar"]
        except ToolError:
            raise
        except Exception as problem:
            close(opened)  # connect again next time
            reason = reason_of(problem)
            LOG.warning("calendar unreachable (%s): %s: %s", reason,
                        type(problem).__name__, str(problem)[:200])
            raise Unreachable(reason, type(problem).__name__) from problem

    return server
