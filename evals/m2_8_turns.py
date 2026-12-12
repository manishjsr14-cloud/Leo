"""One M2.8 dialog through Leo's real graph (evals/scenarios/m2_8_push_set.yaml).

As the M2.7 check (evals/m2_7_turns.py): a fresh temporary database per
dialog with the real SQLite reminder tools, checkpoints and audit log; mock
calendar, tasks and research; the mock notifier. Added for M2.8: a fake ntfy
server on 127.0.0.1 (evals/fake_ntfy.py, a fresh one per dialog, with a random
throwaway topic, never the .env one) stamping every request with the check's
clock, and Leo's real push sync (leo/reminders/push_sync.py) on its own
connection with the real ntfy client pointed at it.
The check's clock drives the scheduler's steps: at every turn's "at", before
the message, the fire step (fire_due) and the push step (sync) run at that
time. set_reminder, move_reminder and delete_reminder call the sync on the
check's clock through their on_set / on_delete hooks, right away (the CLI's
scheduler runs the same sync in the background, tests/test_push_hooks.py). A
"restart" turn is a new process (evals/m2_8_child.py) on the same database and
fake server: the start's catch-up and push sync at the turn's time.
"""

import json
import secrets
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from evals import check_tracing
from evals.eval_graph import mock_graph
from evals.fake_ntfy import FakeNtfy
from evals.m2_3b_check_turns import MemoryTimedChat, mock_data
from leo import cli
from leo.llm.gateway import LLMUnavailable
from leo.memory.checkpoints import open_checkpointer
from leo.memory.guarded import guarded
from leo.memory.store import open_db
from leo.reminders.notify import mock_notifier
from leo.reminders.push import ntfy_client
from leo.reminders.push_sync import push_syncer
from leo.reminders.scheduler import fire_due
from leo.tools.real.reminders import real_reminder_tools
from leo.tools.registry import by_name
from leo.tools.reminder_args import MoveReminderArgs


# Insert the dialog's seeded reminders into its database; returns their ids.
def seed(db: Path, reminders: list[dict], now: str) -> list[int]:
    conn, ids = guarded(open_db(db)), []
    with conn.write() as c:
        for r in reminders:
            ids.append(c.execute("INSERT INTO reminders (text, due_at, created_at) "
                                 "VALUES (?, ?, ?)", (r["text"], r["due"], now)).lastrowid)
    return ids


# Run a restart in a new process: the start's catch-up and push sync at `at`.
def restart(db: Path, at: datetime, late_after: int, url: str, topic: str,
            privacy: str) -> dict:
    out = db.with_suffix(".child.json")
    job = {"db": str(db), "at": at.isoformat(), "late_after": late_after, "url": url,
           "topic": topic, "privacy": privacy, "out": str(out)}
    job_file = db.with_suffix(".job.json")
    job_file.write_text(json.dumps(job), encoding="utf-8")
    subprocess.run([sys.executable, "-m", "evals.m2_8_child", str(job_file)], check=True)
    return json.loads(out.read_text(encoding="utf-8"))


# The fake server's records made on this turn, and what is pending after it.
def server_state(fake: FakeNtfy, before: tuple[int, int]) -> dict:
    return {"publishes": fake.publishes[before[0]:], "cancels": fake.cancels[before[1]:],
            "pending": [{"deliver": m["deliver"], "sequence": m["sequence"]}
                        for m in fake.pending()]}


# Run one dialog; one record per turn (the fake server is stopped at the end).
def run_dialog(dialog: dict, db: Path, bank, config, data: dict) -> list[dict]:
    chat, log, runs = MemoryTimedChat(), [], []
    late_after = config.reminders.late_after_seconds
    cfg = config.push.model_copy(update={"privacy": dialog.get("privacy", config.push.privacy)})
    clock = [datetime.fromisoformat(data["now"])]
    topic = "leo-check-" + secrets.token_hex(16)
    fake = FakeNtfy(topic, lambda: clock[0])
    fake.start()
    try:
        return run_turns(dialog, db, bank, config, data, chat, log, runs, late_after, cfg,
                         clock, fake)
    finally:
        fake.stop()


# The turns of one dialog against the started fake server.
def run_turns(dialog, db, bank, config, data, chat, log, runs, late_after, cfg, clock,
              fake) -> list[dict]:
    ntfy = ntfy_client(fake.url, fake.topic, "", cfg.timeout_seconds)
    sync = push_syncer(guarded(open_db(db)), ntfy, cfg)
    seeded = seed(db, dialog.get("seed_reminders", []), data["now"])
    if seeded:
        sync(clock[0])  # "seeded ... with its push"
    reminders = by_name(real_reminder_tools(
        open_db(db), now=lambda: clock[0], log=log,
        on_set=lambda reminder: sync(clock[0]), on_delete=lambda rid: sync(clock[0])))
    graph = mock_graph(chat, config, lambda: clock[0], {**mock_data(), "mock_tasks": None},
                       log, runs, memory=bank, checkpointer=open_checkpointer(open_db(db)),
                       audit_conn=open_db(db), reminders=reminders)
    records = []
    for number, turn in enumerate(dialog["turns"], 1):
        at = datetime.fromisoformat(turn["at"])
        clock[0] = at
        if turn.get("ntfy") == "down":
            fake.stop()
        elif turn.get("ntfy") == "up":
            fake.start()
        before = (len(log), len(runs), len(chat.calls), len(fake.publishes), len(fake.cancels))
        if turn.get("restart"):
            child = restart(db, at, late_after, fake.url, fake.topic, cfg.privacy)
            fired, step = child["fired"], child["sync"]
        else:
            fired = []
            fire_due(guarded(open_db(db)), mock_notifier(fired), at, late_after)
            step = sync(at)
        reply = ""
        if turn.get("move"):
            reminders["move_reminder"].fn(MoveReminderArgs(
                reminder_id=seeded[0], due=datetime.fromisoformat(turn["move"])))
        if turn.get("text"):
            try:
                with check_tracing.line(f"{dialog['id']} turn {number}"):
                    reply = str(cli.run_turn(graph, [], turn["text"], False,
                                             thread_id=dialog["id"])[0].content)
            except LLMUnavailable as error:
                reply = f"FAILED: {error!r}"
            except Exception as error:  # noqa: BLE001 - a crash is recorded, not hidden
                reply = f"CRASHED: {error!r}"
        records.append({"at": at.isoformat(), "text": turn.get("text"), "reply": reply,
                        "restart": bool(turn.get("restart")), "move": turn.get("move"),
                        "ntfy": turn.get("ntfy"), "fired": fired, "push_step": step,
                        **server_state(fake, before[3:]),
                        "tool_log": [c.model_dump(mode="json") for c in log[before[0]:]],
                        "agents": [name for name, _ in runs[before[1]:]],
                        "llm_calls": len(chat.calls) - before[2]})
        print(f"{dialog['id']} {at:%a %d %b %H:%M}: {turn.get('text') or turn.get('move')!r} -> "
              f"{[c.tool for c in log[before[0]:]]}; published "
              f"{len(records[-1]['publishes'])}, cancelled {len(records[-1]['cancels'])}, "
              f"pending {[p['deliver'] for p in records[-1]['pending']]}", flush=True)
    return records
