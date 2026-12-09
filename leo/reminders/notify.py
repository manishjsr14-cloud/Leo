"""How a fired reminder is shown (M2.7): config.yaml reminders.notifier picks it.

  - "windows": a Windows toast; the win11toast call lives in
    deploy/windows/toast.py (OS-specific code stays in deploy/, AGENTS.md),
    loaded from its file here;
  - "mock": nothing is shown; every firing is appended to a list (fire time,
    text, due time, late), which the checks and tests read.
A notifier takes the fired reminder: {id, text, due, fired_at, late}.
"""

import importlib.util
from collections.abc import Callable
from datetime import datetime

from leo.config import PROJECT_ROOT
from leo.language.say_time import say_clock
from leo.tools.reminder_tools import ZONE

TOAST_FILE = PROJECT_ROOT / "deploy" / "windows" / "toast.py"


# The toast's title and body: "Leo reminder" and the text; a late one says so
# and names its due time.
def toast_words(fired: dict) -> tuple[str, str]:
    if not fired["late"]:
        return "Leo reminder", fired["text"]
    due = datetime.fromisoformat(fired["due"]).astimezone(ZONE)
    return "Leo reminder (late)", f"{fired['text']} (was due {say_clock(due)})"


# A notifier that only records every firing in `log`.
def mock_notifier(log: list[dict]) -> Callable[[dict], None]:
    return log.append


# A notifier that shows a Windows toast (deploy/windows/toast.py).
def windows_notifier() -> Callable[[dict], None]:
    spec = importlib.util.spec_from_file_location("leo_windows_toast", TOAST_FILE)
    toast = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(toast)

    # Show one fired reminder.
    def show(fired: dict) -> None:
        toast.show(*toast_words(fired))
    return show


# The notifier config.yaml picks; `log` is the mock's list.
def pick_notifier(which: str, log: list[dict] | None = None) -> Callable[[dict], None]:
    if which == "mock":
        return mock_notifier([] if log is None else log)
    return windows_notifier()
