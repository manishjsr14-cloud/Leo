"""M2.5 rule 7: a pending action survives a restart (it is in the thread's checkpoint).

Turn 1 runs on one graph and connection; the connection is closed, and a new
graph on a new connection to the same temporary file answers "haan"."""

from tests.approval_fakes import ScriptChat, approval_graph, pending, say


def test_pending_cancel_survives_a_restart(tmp_path):
    path = tmp_path / "leo.db"
    chat = ScriptChat({"Cancel my dentist appointment.": ["calendar"]})
    graph, log, conn = approval_graph(path, chat)
    say(graph, log, chat, "Cancel my dentist appointment.")
    assert pending(graph)["kind"] == "approve"
    conn.close()  # "restart": nothing is kept in memory

    chat = ScriptChat({})
    graph, log, conn = approval_graph(path, chat)
    reply, calls, llm = say(graph, log, chat, "haan")
    assert calls == [("cancel_event", {"event_id": "dentist"})] and llm == 0
    assert reply.startswith("Done! Cancelled 'Dentist'")
    conn.close()


def test_pending_offer_survives_a_restart(tmp_path):
    path = tmp_path / "leo.db"
    chat = ScriptChat({})
    graph, log, conn = approval_graph(path, chat)
    say(graph, log, chat, "Kal 5 baje meeting hai.")
    conn.close()
    chat = ScriptChat({})
    graph, log, conn = approval_graph(path, chat)
    _, calls, _ = say(graph, log, chat, "haan")
    assert [c[0] for c in calls] == ["create_event"]
    conn.close()
