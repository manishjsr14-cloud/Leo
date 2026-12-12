"""One M2.9 dialog through Leo's real graph (evals/scenarios/m2_9_birthday_set.yaml).

As the M2.6 and M2.8 checks: the Radicale calendar tools on the run's
throwaway Radicale (emptied and seeded before each dialog by the check's own
client, evals/birthday_server_read.py), Leo's real birthday tools and the
real SQLite reminder tools on a fresh temporary database per dialog,
checkpoints and audit log there, mock tasks and research, the mock
notifier, and Leo's real push sync with the real ntfy client against a fresh
fake ntfy server (evals/fake_ntfy.py) with a random throwaway topic.
The check's clock drives the scheduler's steps: at every turn's "at" (or
"now"), before the message, the fire step (fire_due), the yearly roll of
each fired reminder (leo/reminders/scheduler.roll) and the push step run at
that time. The reminder and birthday tools call the push sync right away
through their hooks. Each turn records the server's stored objects and the
tables before (ahead of the scheduler's steps) and after it, the fake
server's records, the tool log, the memories stored and the pending action;
a turn that expects an occurrence also records the server's own expansion
of that day.
"""

import secrets
from datetime import date, datetime
from pathlib import Path

import caldav

from evals import check_tracing
from evals.birthday_server_read import objects, occurrences_on, seed_birthdays, tables
from evals.eval_graph import mock_graph
from evals.fake_ntfy import FakeNtfy
from evals.m2_3b_check_turns import MemoryTimedChat, mock_data
from evals.radicale_server import TEST_PASSWORD, TEST_USER, Server, answers
from leo import cli
from leo.llm.gateway import LLMUnavailable
from leo.memory.checkpoints import open_checkpointer
from leo.memory.guarded import guarded
from leo.memory.store import open_db
from leo.reminders.notify import mock_notifier
from leo.reminders.push import ntfy_client
from leo.reminders.push_sync import push_syncer
from leo.reminders.scheduler import fire_due, roll
from leo.tools.real.birthdays import real_birthday_tools
from leo.tools.real.calendar import radicale_calendar_tools
from leo.tools.real.calendar_server import calendar_server
from leo.tools.real.reminders import real_reminder_tools
from leo.tools.registry import by_name


# The number of memories in the bank (stored memories are reported, not counted).
def memory_count(bank) -> int:
    with bank.db.read() as c:
        return c.execute("SELECT count(*) FROM memories").fetchone()[0]


# Run one dialog: seed, then each turn; one record per turn.
def run_dialog(dialog: dict, data: dict, server: Server, db: Path, bank, config) -> list[dict]:
    if not answers(server.port):
        server.start()
    clock = [datetime.fromisoformat(data["now"])]
    open_db(db).close()  # the tables exist before the seed
    seed_birthdays(server, db, dialog.get("seed_birthdays", []), data["now"])
    fake = FakeNtfy("leo-check-" + secrets.token_hex(16), lambda: clock[0])
    fake.start()
    try:
        return run_turns(dialog, data, server, db, bank, config, clock, fake)
    finally:
        fake.stop()


# The graph and the scheduler's pieces for one dialog: (graph, sync, chat, log, runs).
def dialog_graph(server: Server, db: Path, bank, config, clock: list, fake: FakeNtfy):
    chat, log, runs = MemoryTimedChat(), [], []
    sync = push_syncer(guarded(open_db(db)), ntfy_client(fake.url, fake.topic, "",
                                                          config.push.timeout_seconds),
                       config.push)
    hooks = {"on_set": lambda reminder: sync(clock[0]), "on_delete": lambda rid: sync(clock[0])}
    reminders = by_name(real_reminder_tools(open_db(db), now=lambda: clock[0], log=log, **hooks))
    dav = calendar_server(server.settings(), TEST_USER, TEST_PASSWORD, caldav.DAVClient)
    birthdays = by_name(real_birthday_tools(dav, open_db(db), config.birthdays,
                                            lambda: clock[0], log=log, **hooks))
    calendar = by_name(radicale_calendar_tools(server.settings(), TEST_USER, TEST_PASSWORD,
                                               log))
    graph = mock_graph(chat, config, lambda: clock[0], {**mock_data(), "mock_tasks": None},
                       log, runs, memory=bank, checkpointer=open_checkpointer(open_db(db)),
                       audit_conn=open_db(db), calendar=calendar, reminders=reminders,
                       birthdays=birthdays)
    return graph, sync, chat, log, runs


# The scheduler's steps at `at`: fire, roll each fired reminder, push. Returns (fired, rolled).
def scheduler_steps(db: Path, config, sync, at: datetime) -> tuple[list, list]:
    fired, rolled, conn = [], [], guarded(open_db(db))
    for one in fire_due(conn, mock_notifier(fired), at, config.reminders.late_after_seconds):
        rolled += roll(conn, one, at, config.birthdays)
    sync(at)
    return fired, rolled


# Run the turns of one dialog against the started fake server.
def run_turns(dialog, data, server, db, bank, config, clock, fake) -> list[dict]:
    graph, sync, chat, log, runs = dialog_graph(server, db, bank, config, clock, fake)
    if dialog.get("seed_birthdays"):
        sync(clock[0])  # the seeded reminders' pushes, at "now"
    records = []
    for number, turn in enumerate(dialog["turns"], 1):
        at = datetime.fromisoformat(turn.get("at", data["now"]))
        clock[0] = at
        before = {"objects": objects(server), "tables": tables(db),
                  "publishes": len(fake.publishes), "cancels": len(fake.cancels),
                  "log": len(log), "runs": len(runs), "chat": len(chat.calls),
                  "memories": memory_count(bank)}
        fired, rolled = scheduler_steps(db, config, sync, at)
        reply = ""
        if turn.get("text"):
            try:
                with check_tracing.line(f"{dialog['id']} turn {number}"):
                    reply = str(cli.run_turn(graph, [], turn["text"], False,
                                             thread_id=dialog["id"])[0].content)
            except LLMUnavailable as error:
                reply = f"FAILED: {error!r}"
            except Exception as error:  # noqa: BLE001 - a crash is recorded, not hidden
                reply = f"CRASHED: {error!r}"
        state = graph.get_state({"configurable": {"thread_id": dialog["id"]}}).values
        records.append({
            "at": at.isoformat(), "text": turn.get("text"), "reply": reply,
            "fired": fired, "rolled": rolled,
            "objects_before": before["objects"], "objects_after": objects(server),
            "tables_before": before["tables"], "tables_after": tables(db),
            "publishes": fake.publishes[before["publishes"]:],
            "cancels": fake.cancels[before["cancels"]:],
            "pending_pushes": [{"deliver": m["deliver"], "sequence": m["sequence"]}
                               for m in fake.pending()],
            "tool_log": [c.model_dump(mode="json") for c in log[before["log"]:]],
            "agents": [name for name, _ in runs[before["runs"]:]],
            "llm_calls": len(chat.calls) - before["chat"],
            "memories_stored": memory_count(bank) - before["memories"],
            "pending_action": (state.get("pending_action") or {}).get("kind")})
        want = turn.get("expect", {}).get("occurrence")
        if want:  # the server's own expansion of that day
            records[-1]["occurrences"] = occurrences_on(server, date.fromisoformat(want["day"]))
        print(f"{dialog['id']} turn {number} {at:%a %d %b %H:%M}: {turn.get('text')!r} -> "
              f"{[c.tool for c in log[before['log']:]]}; fired {len(fired)}; "
              f"reply {reply[:80]!r}", flush=True)
    return records
