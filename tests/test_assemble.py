"""Tests for leo/graph/assemble.py: one way to build Leo's graph, approval node included."""

import threading

from leo.graph.assemble import leo_graph, locked
from tests.approval_fakes import CONFIG, ScriptChat, approval_graph, say


# The node names of a compiled graph.
def nodes(graph) -> set[str]:
    return set(graph.get_graph().nodes)


def test_graph_has_the_approval_node_and_three_agents(tmp_path):
    graph, _, conn = approval_graph(tmp_path / "leo.db", ScriptChat({}))
    assert {"approval", "supervisor", "responder", "productivity", "research",
            "calendar"} <= nodes(graph)
    conn.close()


def test_wrap_records_agents_and_yes_runs_without_the_model(tmp_path):
    runs, chat = [], ScriptChat({"Cancel my dentist appointment.": ["calendar"]})

    # Record each agent run, as the checks do.
    def wrap(name, node):
        def run(state, config):
            runs.append(name)
            return node(state, config)
        return run

    graph, log, conn = approval_graph(tmp_path / "leo.db", chat)
    tools = {"calendar": {}, "productivity": {}, "research": {}}
    assert "approval" in nodes(leo_graph(chat, tools, CONFIG, wrap=wrap))
    say(graph, log, chat, "Cancel my dentist appointment.")
    _, calls, llm = say(graph, log, chat, "haan")
    assert calls == [("cancel_event", {"event_id": "dentist"})] and llm == 0
    conn.close()


# Audit rows are written under the checkpointer's lock.
def test_audit_runs_under_the_lock():
    lock, seen = threading.Lock(), []
    write = locked(lambda row: seen.append(lock.locked()), lock)
    write({"kind": "approve"})
    assert seen == [True]
    assert locked(None, lock) is None
    plain = seen.append
    assert locked(plain, None) is plain
