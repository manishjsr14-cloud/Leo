"""One M2.7 dialog through Leo's real graph (evals/scenarios/m2_7_reminder_set.yaml).

Each dialog gets a fresh temporary database (mocks reset per dialog): the
real SQLite reminder tools, the checkpointer and the audit log on it; the
calendar, tasks and research are mocks; the notifier is the mock, which logs
every firing. The check's clock drives the scheduler: at every turn's "at",
before the message, fire_due runs at that time (the scheduler's own fire
step); a "start" turn runs the start's catch-up instead; a "restart" turn is
a new process (evals/m2_7_child.py) on the same database.
M2.7 follow-up: each record also holds "reminders_after", the due times of the
reminders not yet fired after the turn, read from the table (no tool call).
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from evals import check_tracing
from evals.eval_graph import mock_graph
from evals.m2_3b_check_turns import MemoryTimedChat, mock_data
from leo import cli
from leo.llm.gateway import LLMUnavailable
from leo.memory.checkpoints import open_checkpointer
from leo.memory.guarded import guarded
from leo.memory.store import open_db
from leo.reminders.catchup import catch_up
from leo.reminders.notify import mock_notifier
from leo.reminders.scheduler import fire_due, lost_reminders
from leo.tools.real.reminders import real_reminder_tools
from leo.tools.registry import by_name


# Insert the dialog's seeded reminders into its database.
def seed(db: Path, reminders: list[dict], now: str) -> None:
    conn = guarded(open_db(db))
    with conn.write() as c:
        for r in reminders:
            c.execute("INSERT INTO reminders (text, due_at, created_at) VALUES (?, ?, ?)",
                      (r["text"], r["due"], now))


# The due times of the reminders not yet fired, soonest first, read from the table.
def waiting_dues(db: Path) -> list[str]:
    with guarded(open_db(db)).read() as c:
        rows = c.execute("SELECT due_at FROM reminders WHERE claimed_at IS NULL").fetchall()
    return sorted((r["due_at"] for r in rows), key=datetime.fromisoformat)


# The scheduler's step at `at`: the start's catch-up, or fire_due; fired reminders.
def scheduler_step(db: Path, at: datetime, late_after: int, start: bool) -> list[dict]:
    fired: list[dict] = []
    conn = guarded(open_db(db))
    if start:
        return catch_up(conn, mock_notifier(fired), at, late_after, fire_due, lost_reminders)
    return fire_due(conn, mock_notifier(fired), at, late_after)


# Run a restart in a new process: start at `start`, then the scheduler at `at`.
def restart(db: Path, start: datetime, at: datetime, late_after: int) -> list[dict]:
    out = db.with_suffix(".child.json")
    job = {"db": str(db), "start": start.isoformat(), "at": at.isoformat(),
           "late_after": late_after, "out": str(out)}
    job_file = db.with_suffix(".job.json")
    job_file.write_text(json.dumps(job), encoding="utf-8")
    subprocess.run([sys.executable, "-m", "evals.m2_7_child", str(job_file)], check=True)
    return json.loads(out.read_text(encoding="utf-8"))


# Run one dialog; one record per turn.
def run_dialog(dialog: dict, db: Path, bank, config, data: dict) -> list[dict]:
    chat, log, runs = MemoryTimedChat(), [], []
    late_after = config.reminders.late_after_seconds
    clock = [datetime.fromisoformat(data["now"])]
    seed(db, dialog.get("seed_reminders", []), data["now"])
    reminders = by_name(real_reminder_tools(open_db(db), now=lambda: clock[0], log=log))
    graph = mock_graph(chat, config, lambda: clock[0], {**mock_data(), "mock_tasks": None},
                       log, runs, memory=bank, checkpointer=open_checkpointer(open_db(db)),
                       audit_conn=open_db(db), reminders=reminders)
    records = []
    for number, turn in enumerate(dialog["turns"], 1):
        before, at = (len(log), len(runs), len(chat.calls)), datetime.fromisoformat(turn["at"])
        if turn.get("restart"):
            fired = restart(db, clock[0], at, late_after)
        else:
            fired = scheduler_step(db, at, late_after, bool(turn.get("start")))
        clock[0], reply = at, ""
        if turn.get("text"):
            try:
                with check_tracing.line(f"{dialog['id']} turn {number}"):
                    reply = str(cli.run_turn(graph, [], turn["text"], False,
                                             thread_id=dialog["id"])[0].content)
            except LLMUnavailable as error:
                reply = f"FAILED: {error!r}"
        records.append({"at": at.isoformat(), "text": turn.get("text"), "reply": reply,
                        "restart": bool(turn.get("restart")), "start": bool(turn.get("start")),
                        "fired": fired, "reminders_after": waiting_dues(db),
                        "tool_log": [c.model_dump(mode="json") for c in log[before[0]:]],
                        "agents": [name for name, _ in runs[before[1]:]],
                        "llm_calls": len(chat.calls) - before[2]})
        print(f"{dialog['id']} {at:%H:%M}: {turn.get('text')!r} -> "
              f"{[c.tool for c in log[before[0]:]]}; fired {[f['text'] for f in fired]}",
              flush=True)
    return records
