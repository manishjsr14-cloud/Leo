"""An accepted offer adds the event on a throwaway Radicale server (M2.6).

Leo's real graph (evals/m2_6_turns.py: Radicale calendar, other tools mock),
memory off, checkpoints in a temporary database. "Kal 5 baje meeting hai." is a
statement: the offer and the yes are both answered in code, so the model is
never called. The server is read back with the check's own client."""

from datetime import datetime

from evals.m2_6_turns import radicale_graph, run_text
from evals.radicale_seed import event_fields
from leo.config import load_config

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")


class NoChat:
    """A chat that fails the test if the model is asked."""

    def __init__(self):
        self.calls: list = []

    # Fail: no model call is expected.
    def __call__(self, *args, **kwargs):
        raise AssertionError("the LLM was called")


# R02 on the real graph: offer for Tue 1 Dec 5 pm, then "haan" adds it to the server.
def test_offer_then_yes_adds_the_event(fresh_calendar, tmp_path):
    server, chat, log, runs = fresh_calendar(), NoChat(), [], []
    graph = radicale_graph(load_config(), tmp_path / "leo.db", server, None, NOW, chat, log, runs)
    offer = run_text(graph, chat, log, runs, server, "t", "Kal 5 baje meeting hai.")
    assert "Tue 1 Dec, 5:00 pm" in offer["reply"] and offer["after"] == {}
    yes = run_text(graph, chat, log, runs, server, "t", "haan")
    [text] = yes["after"].values()
    title, start, end, repeats = event_fields(text)
    assert (title, start.isoformat(), end.isoformat(), repeats) == (
        "Meeting", "2026-12-01T17:00:00+05:30", "2026-12-01T18:00:00+05:30", False)
    assert "TZID=Asia/Kolkata" in text and [c["tool"] for c in yes["tool_log"]] == [
        "create_event"]
