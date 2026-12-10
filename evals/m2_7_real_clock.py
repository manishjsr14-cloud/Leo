"""The M2.7 check's real-clock part (the plan row's check; counts toward the pass rule).

Real clock, real APScheduler, mock notifier, a fresh temporary database. The
message goes through Leo's real graph (local model, mock calendar and tasks,
the real reminder tools, whose set_reminder hands the reminder to the running
scheduler, as in the CLI). The check then waits real time (real_clock.wait_seconds)
and reads the notifier log. Met when set_reminder ran with a due time
minutes_ahead after the message (within 60 s), and the reminder fired exactly
once, within 60 s of that due time.
"""

import time
from datetime import datetime, timedelta
from pathlib import Path

from evals import check_tracing
from evals.eval_graph import mock_graph
from evals.m2_3b_check_turns import MemoryTimedChat, mock_data
from evals.m2_7_scoring import calls
from leo import cli
from leo.memory.checkpoints import open_checkpointer
from leo.memory.guarded import guarded
from leo.memory.store import open_db
from leo.reminders.notify import mock_notifier
from leo.reminders.scheduler import start_scheduler
from leo.tools.real.reminders import real_reminder_tools
from leo.tools.registry import by_name
from leo.tools.reminder_tools import ZONE

WINDOW = timedelta(seconds=60)


# The real clock in IST.
def real_now() -> datetime:
    return datetime.now(ZONE)


# Run the part; returns its record with "misses" ([] = met).
def run_real_clock(spec: dict, db: Path, bank, config) -> dict:
    fired: list[dict] = []
    scheduler = start_scheduler(guarded(open_db(db)), mock_notifier(fired),
                                config.reminders.late_after_seconds)
    chat, log, runs = MemoryTimedChat(), [], []
    reminders = by_name(real_reminder_tools(open_db(db), on_set=scheduler.add, log=log))
    graph = mock_graph(chat, config, real_now, {**mock_data(), "mock_tasks": None}, log, runs,
                       memory=bank, checkpointer=open_checkpointer(open_db(db)),
                       audit_conn=open_db(db), reminders=reminders)
    sent = real_now()
    try:
        with check_tracing.line("real clock"):
            reply = str(cli.run_turn(graph, [], spec["text"], False, thread_id="real")[0]
                        .content)
        print(f"real clock: sent {sent:%H:%M:%S}, reply {reply!r}; waiting", flush=True)
        while (real_now() - sent).total_seconds() < spec["wait_seconds"]:
            time.sleep(1)
    finally:
        scheduler.stop()
    record = {"text": spec["text"], "sent": sent.isoformat(timespec="seconds"),
              "reply": reply, "tool_log": [c.model_dump(mode="json") for c in log],
              "fired": fired, "agents": [name for name, _ in runs]}
    record["misses"] = real_clock_misses(spec, record)
    return record


# The misses of the real-clock part.
def real_clock_misses(spec: dict, record: dict) -> list[str]:
    misses, sent = [], datetime.fromisoformat(record["sent"])
    wanted = sent + timedelta(minutes=spec["minutes_ahead"])
    sets = calls(record, "set_reminder")
    due = datetime.fromisoformat(sets[0]["result"]["due"]) if sets else None
    if due is None or abs(due - wanted) > WINDOW:
        misses.append("set_reminder due time")
    fired = record["fired"]
    if len(fired) != 1 or spec["fires"].lower() not in fired[0]["text"].lower():
        misses.append(f"fired exactly once ({len(fired)} firings)")
    elif due is not None and abs(datetime.fromisoformat(fired[0]["fired_at"]) - due) > WINDOW:
        misses.append("fired within 60 s of its due time")
    return misses
