"""One M2.6 turn through Leo's real graph on the throwaway Radicale (shared by the check
and its restart child, evals/m2_6_radicale_check.py and evals/m2_6_child.py).

The graph is the CLI's graph (evals/eval_graph.py) with the Radicale
calendar tools on the throwaway server and every other tool a mock; the
checkpoints and the audit log are in the check's temporary database; memory
is on. Before and after each turn the server is read by the check's own
CalDAV client (evals/radicale_seed.py), never through Leo's code, and its
.ics files are read straight from the data folder for the report's cross-check.
"""

from datetime import datetime
from pathlib import Path

from evals import check_tracing
from evals.eval_graph import mock_graph
from evals.m2_3b_check_turns import mock_data
from evals.radicale_seed import stored, stored_files
from evals.radicale_server import TEST_PASSWORD, TEST_USER, Server, answers
from leo import cli
from leo.llm.gateway import LLMUnavailable
from leo.memory.checkpoints import open_checkpointer
from leo.memory.store import open_db
from leo.tools.real.calendar import radicale_calendar_tools
from leo.tools.registry import by_name


# Leo's graph for one conversation: Radicale calendar, mock everything else.
def radicale_graph(config, db: Path, server: Server, bank, now: datetime, chat,
                   log: list, runs: list):
    calendar = by_name(radicale_calendar_tools(server.settings(), TEST_USER, TEST_PASSWORD, log))
    data = {"mock_weather": mock_data()["mock_weather"], "mock_tasks": []}
    return mock_graph(chat, config, now, data, log, runs, memory=bank,
                      checkpointer=open_checkpointer(open_db(db)), audit_conn=open_db(db),
                      calendar=calendar)


# The stored objects, or None while the server does not answer.
def server_state(server: Server) -> dict | None:
    return stored(server) if answers(server.port) else None


# Run one message on the thread and record what happened.
def run_text(graph, chat, log: list, runs: list, server: Server, thread: str, text: str) -> dict:
    before_state, before = server_state(server), (len(log), len(runs), len(chat.calls))
    files_before = stored_files(server)
    try:
        with check_tracing.line(thread):
            reply = str(cli.run_turn(graph, [], text, False, thread_id=thread)[0].content)
    except LLMUnavailable as error:
        reply = f"FAILED: {error!r}"
    record = {"text": text, "reply": reply,
              "tool_log": [c.model_dump(mode="json") for c in log[before[0]:]],
              "agents": [name for name, _ in runs[before[1]:]],
              "llm_calls": len(chat.calls) - before[2],
              "before": before_state, "after": server_state(server),
              "files_before": files_before, "files_after": stored_files(server)}
    print(f"{thread}: {text!r} -> {[c['tool'] for c in record['tool_log']]}", flush=True)
    return record
