"""M2.5: nothing is deleted without the user's yes, and offers can be accepted.

Leo's graph on mock tools (the M2.5 check set's calendar and tasks) and a
temporary database; the chat is scripted (tests/approval_fakes.py)."""

from leo.memory.audit import audit_rows
from tests.approval_fakes import ScriptChat, approval_graph, pending, say

CAL = ["calendar"]
WED = ("cancel_event", {"event_id": "standup-wed"})


def test_cancel_asks_then_yes_cancels_exactly_that_event(tmp_path):
    chat = ScriptChat({"Cancel my dentist appointment.": CAL})
    graph, log, conn = approval_graph(tmp_path / "leo.db", chat)
    reply, calls, _ = say(graph, log, chat, "Cancel my dentist appointment.")
    assert "'Dentist' (Tue 1 Dec, 4:00-5:00 pm)" in reply and "Say yes or no" in reply
    assert [c[0] for c in calls] == ["get_events"]  # the cancel was refused: nothing deleted
    assert pending(graph)["calls"] == [{"tool": "cancel_event", "args": {"event_id": "dentist"}}]
    reply, calls, llm = say(graph, log, chat, "haan")
    assert calls == [("cancel_event", {"event_id": "dentist"})] and llm == 0
    assert reply.startswith("Done! Cancelled 'Dentist'") and pending(graph) is None
    assert [(r["kind"], r["outcome"], r["answer"]) for r in audit_rows(conn)] == [
        ("approve", "approved", "haan")]


def test_no_deletes_nothing_and_says_so(tmp_path):
    chat = ScriptChat({"Gym wala event cancel kar do.": CAL})
    graph, log, conn = approval_graph(tmp_path / "leo.db", chat)
    say(graph, log, chat, "Gym wala event cancel kar do.")
    reply, calls, llm = say(graph, log, chat, "nahi")
    assert calls == [] and llm == 0 and reply == "Theek hai, kuch delete nahi kiya."
    assert pending(graph) is None and audit_rows(conn)[0]["outcome"] == "rejected"


def test_clear_tasks_lists_all_and_yes_deletes_all(tmp_path):
    chat = ScriptChat({})  # the supervisor plans a task clear by code
    graph, log, _ = approval_graph(tmp_path / "leo.db", chat)
    reply, calls, _ = say(graph, log, chat, "Clear my tasks.")
    assert "'Buy milk', 'Call plumber' and 'Pay electricity bill'" in reply
    assert [c[0] for c in calls] == ["list_tasks"]
    _, calls, llm = say(graph, log, chat, "yes")
    assert calls == [("delete_task", {"task_id": i}) for i in (1, 2, 3)] and llm == 0


def test_rehne_do_rejects_the_whole_clear(tmp_path):
    chat = ScriptChat({})
    graph, log, _ = approval_graph(tmp_path / "leo.db", chat)
    reply, _, _ = say(graph, log, chat, "Saare tasks hata do.")
    assert "Haan ya nahi" in reply
    _, calls, _ = say(graph, log, chat, "rehne do")
    assert calls == []


# Anything else drops the pending action and is handled as a new message.
def test_another_message_drops_it(tmp_path):
    chat = ScriptChat({"Cancel the dentist appointment.": CAL,
                       "Add bread to my tasks.": ["productivity"]})
    graph, log, conn = approval_graph(tmp_path / "leo.db", chat)
    say(graph, log, chat, "Cancel the dentist appointment.")
    _, calls, llm = say(graph, log, chat, "Add bread to my tasks.")
    assert all(c[0] != "cancel_event" for c in calls) and llm > 0
    assert pending(graph) is None and audit_rows(conn)[0]["outcome"] == "dropped"
    _, calls, _ = say(graph, log, chat, "haan")
    assert calls == []


def test_several_matches_ask_which_then_the_answer_picks_one(tmp_path):
    chat = ScriptChat({"Cancel the standup.": CAL})
    graph, log, _ = approval_graph(tmp_path / "leo.db", chat)
    reply, calls, _ = say(graph, log, chat, "Cancel the standup.")
    assert "Mon 30 Nov" in reply and "Wed 2 Dec" in reply and "Which one" in reply
    assert [c[0] for c in calls] == ["get_events"] and pending(graph)["kind"] == "choose"
    reply, calls, llm = say(graph, log, chat, "Wednesday wala")
    assert calls == [] and llm == 0 and "'Team standup' (Wed 2 Dec" in reply
    assert "Mon 30 Nov" not in reply
    _, calls, _ = say(graph, log, chat, "haan")
    assert calls == [WED]


# The user's addition: "haan" while "which one?" is pending picks nothing.
def test_yes_while_choose_is_pending_picks_nothing(tmp_path):
    chat = ScriptChat({"Cancel the standup.": CAL})
    graph, log, _ = approval_graph(tmp_path / "leo.db", chat)
    say(graph, log, chat, "Cancel the standup.")
    reply, calls, llm = say(graph, log, chat, "haan")
    assert calls == [] and llm == 0 and "Nothing was deleted" in reply
    assert pending(graph) is None


def test_yes_with_nothing_pending_makes_no_tool_call(tmp_path):
    chat = ScriptChat({})
    graph, log, _ = approval_graph(tmp_path / "leo.db", chat)
    for answer in ("haan", "kar do", "ok"):
        _, calls, _ = say(graph, log, chat, answer)
        assert calls == [], answer


def test_offer_yes_creates_exactly_the_offered_event(tmp_path):
    chat = ScriptChat({})
    graph, log, conn = approval_graph(tmp_path / "leo.db", chat)
    reply, calls, _ = say(graph, log, chat, "Kal 5 baje meeting hai.")
    assert "'Meeting', Tue 1 Dec, 5:00 pm" in reply and calls == []
    _, calls, llm = say(graph, log, chat, "haan")
    assert calls == [("create_event", {"title": "Meeting", "start": "2026-12-01T17:00:00+05:30",
                                       "end": "2026-12-01T18:00:00+05:30"})] and llm == 0
    assert audit_rows(conn)[0]["calls"][0]["tool"] == "create_event"


def test_offer_no_and_offer_then_question(tmp_path):
    chat = ScriptChat({"Gym kab hai?": CAL})
    graph, log, _ = approval_graph(tmp_path / "leo.db", chat)
    say(graph, log, chat, "I have a meeting on Friday at 3 pm.")
    reply, calls, _ = say(graph, log, chat, "no")
    assert calls == [] and "won't add" in reply
    say(graph, log, chat, "Parso 11 baje meeting hai.")
    reply, calls, _ = say(graph, log, chat, "Gym kab hai?")
    assert "Thu 3 Dec, 7:00" in reply and all(c[0] != "create_event" for c in calls)
    _, calls, _ = say(graph, log, chat, "haan")
    assert calls == []


# The CLI prints the approval node's reply as soon as it has it (cli.REPLY_NODES).
def test_cli_shows_the_approval_reply(tmp_path):
    from leo import cli

    chat = ScriptChat({"Cancel my dentist appointment.": CAL})
    graph, log, _ = approval_graph(tmp_path / "leo.db", chat)
    say(graph, log, chat, "Cancel my dentist appointment.")
    shown = []
    cli.run_turn(graph, [], "haan", False, thread_id="t", on_reply=shown.append)
    assert len(shown) == 1 and shown[0].content.startswith("Done! Cancelled 'Dentist'")
