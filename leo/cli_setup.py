"""The real graph the CLI chats with (split out of leo/cli.py to keep it short).

The productivity agent keeps tasks and notes in leo_data/leo.db; the research
agent uses DuckDuckGo, web pages and Open-Meteo over the internet. The calendar
agent uses the calendar config.yaml calendar.backend picks (M2.6): the local
Radicale server, or the mock (leo/tools/calendar_backend.py).
Long-term memory (M2.3), the conversation checkpoints (M2.4) and the audit log
(M2.5, leo/memory/audit.py) are in the same database. One process writes, one
connection per part (leo/memory/storage.py): tasks, memory, checkpoints and
the audit log never share a connection.
M2.5: the approval node runs approved deletes and accepted offers on the same tools.
The graph is built by leo/graph/assemble.py, the same function every check uses.
M2.7: the reminder scheduler starts first, on its own connection: missed
reminders fire once, marked late, then every reminder still to come gets its
job; set_reminder hands new ones to it. A fired reminder is shown by the
configured notifier (a Windows toast) and printed in the chat.
M2.8: when .env has an NTFY_TOPIC, the scheduler also keeps the phone pushes
(ntfy delayed messages) in step with the reminders, on their own connection
(leo/reminders/push_sync.py); without one, the CLI says phone push is off.
M2.9: the birthday tools on the same calendar backend, with their own
connection; their reminders go to the scheduler like any other, and after a
birthday reminder fires the scheduler sets next year's pair (the yearly roll).
"""

import threading
from collections.abc import Callable

from leo.config import load_config, load_secrets
from leo.graph.assemble import leo_graph
from leo.llm import gateway
from leo.memory.guarded import guarded
from leo.memory.storage import open_storage
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder
from leo.reminders.notify import pick_notifier
from leo.reminders.push_sync import phone_push
from leo.reminders.scheduler import start_scheduler
from leo.tools.calendar_backend import birthday_tools, calendar_tools
from leo.tools.real.research import real_research_tools
from leo.tools.registry import by_name


# Return a schedule(seconds, label) function for start_timer: it prints a line
# when the timer is up. Timers live only while the CLI runs (saved ones: M2.7).
def timer_ringer(output_fn: Callable[[str], None], make_timer=threading.Timer):
    # Start a background timer that prints the label when it runs out.
    def schedule(seconds: float, label: str) -> None:
        timer = make_timer(seconds, lambda: output_fn(f"\n⏰ Timer '{label}' done"))
        timer.daemon = True
        timer.start()

    return schedule


# A notifier that shows the reminder with `show` and prints it in the chat.
def reminder_notifier(show: Callable[[dict], None], output_fn: Callable[[str], None]):
    # Show it, then print one line; a failed toast still prints.
    def notify(fired: dict) -> None:
        late = " (late)" if fired["late"] else ""
        output_fn(f"\n⏰ Reminder{late}: {fired['text']}")
        show(fired)
    return notify


# The real graph: the productivity agent with real tools on leo_data/leo.db,
# the research agent with the real web and weather tools, the calendar agent
# on the configured calendar (Radicale or the mock, M2.6), long-term memory, and the
# checkpointer with the rolling summary on the same database.
def default_graph(output_fn: Callable[[str], None]):
    config = load_config()
    web = by_name(real_research_tools(config.research))
    calendar, which = calendar_tools(config.calendar, load_secrets())
    output_fn(which)
    path = config.storage.resolved_db_path()
    notify = reminder_notifier(pick_notifier(config.reminders.notifier), output_fn)
    push, push_line = phone_push(config.push, load_secrets(), guarded(open_db(path)))
    output_fn(push_line)
    scheduler = start_scheduler(guarded(open_db(path)), notify,
                                config.reminders.late_after_seconds, push=push,
                                push_every=config.push.sync_minutes,
                                birthdays=config.birthdays)
    output_fn("Loading the embedder for memory...")
    parts = open_storage(path, load_embedder(config.embedder),
                         config.memory, config.embedder.dimension,
                         schedule=timer_ringer(output_fn), on_set=scheduler.add,
                         on_delete=scheduler.remove)
    birthdays = birthday_tools(config.calendar, load_secrets(), open_db(path), config.birthdays,
                               on_set=scheduler.add, on_delete=scheduler.remove)
    tools = {"productivity": parts["tasks"], "research": web, "calendar": calendar,
             "reminders": parts["reminders"], "birthdays": birthdays}
    return leo_graph(gateway.chat, tools, config, memory=parts["bank"],
                     checkpointer=parts["checkpointer"], conversation=config.conversation,
                     audit=parts["audit"])
