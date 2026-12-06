"""The CLI builds its graph with the shared function (leo/graph/assemble.py), tools and audit.

The database is a temporary file; the embedder and the memory bank are
stubbed, so nothing heavy loads and nothing touches leo_data/. M2.6: the
secrets are a fixed test login (the Radicale tools connect only when used),
so the test does not depend on the developer's .env."""

from leo import cli_setup
from leo.config import Secrets
from leo.memory.storage import open_storage


def test_default_graph_uses_leo_graph_with_every_tool_and_the_audit(tmp_path, monkeypatch):
    seen = {}
    monkeypatch.setattr(cli_setup, "open_storage",
                        lambda path, *args, **kwargs: open_storage(tmp_path / "leo.db", *args,
                                                                   **kwargs))
    monkeypatch.setattr(cli_setup, "load_embedder", lambda config: None)
    monkeypatch.setattr(cli_setup, "load_secrets", lambda: Secrets(
        _env_file=None, radicale_user="test", radicale_password="test"))

    # Capture what the CLI passes to the shared function.
    def fake_leo_graph(chat, tools, config, **kwargs):
        seen.update(tools=tools, **kwargs)
        return "graph"

    monkeypatch.setattr(cli_setup, "leo_graph", fake_leo_graph)
    assert cli_setup.default_graph(lambda line: None) == "graph"
    assert set(seen["tools"]) == {"productivity", "research", "calendar"}
    assert sum(len(t) for t in seen["tools"].values()) == 16
    assert "delete_task" in seen["tools"]["productivity"]
    assert seen["memory"].db is not None and seen["audit"] is not None
    assert seen["checkpointer"] is not None and seen["conversation"] is not None
