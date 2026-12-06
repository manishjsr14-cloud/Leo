"""Every check builds the CLI's graph (evals/eval_graph.py), approval node included.

The graphs are only built (no turn runs, no model is called); databases are
temporary files and the memory bank is a stub."""

from datetime import datetime
from types import SimpleNamespace

from evals import m1_8_check
from evals.eval_graph import mock_graph
from evals.m2_3b_check_turns import memory_graph, mock_data
from evals.m2_4_child import restart_graph
from evals.m2_5_approval_check import dialog_graph
from leo.config import load_config
from leo.memory.guarded import guarded
from leo.memory.store import open_db

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")
CONFIG = load_config()


# The node names of a compiled graph.
def nodes(graph) -> set[str]:
    return set(graph.get_graph().nodes)


def test_mock_graph_has_the_approval_node():
    runs: list = []
    graph = mock_graph(lambda *a, **k: None, CONFIG, NOW, mock_data(), [], runs)
    assert {"approval", "productivity", "research", "calendar"} <= nodes(graph)


def test_each_check_builds_through_mock_graph(tmp_path, monkeypatch):
    conn = open_db(tmp_path / "check.db")
    bank = SimpleNamespace(db=guarded(conn))
    graph, _ = memory_graph(bank, CONFIG, NOW, lambda *a, **k: None, mock_data(), [])
    assert "approval" in nodes(graph)
    graph = restart_graph(tmp_path / "restart.db", "summary", CONFIG, NOW,
                          lambda *a, **k: None, [], [])
    assert "approval" in nodes(graph) and "summarize" in nodes(graph)
    data = {**mock_data(), "mock_tasks": [{"id": 1, "title": "Buy milk", "done": False}]}
    graph, _, _ = dialog_graph(tmp_path / "check.db", conn, bank, CONFIG, data, NOW, lambda *a, **k: None)
    assert "approval" in nodes(graph)
    conn.close()


# The M1.10 runner's turn graph (m1_8_check.run_one) is built by mock_graph too.
def test_m1_10_turn_graph_is_mock_graph(monkeypatch):
    built = []

    # Record the call and stop before any turn runs.
    def fake(*args, **kwargs):
        built.append(kwargs)
        raise RuntimeError("built")

    monkeypatch.setattr(m1_8_check, "mock_graph", fake)
    try:
        m1_8_check.run_one({"text": "hi", "lang": "en"}, mock_data(), CONFIG, NOW)
    except RuntimeError:
        pass
    assert built == [{"memory": None}]
