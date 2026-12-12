"""Birthdays through Leo's graph (M2.9): mock tools (birthdays included), a scripted
model that is never asked, and the M2.5 approval node. Code decides everything."""

from leo.graph.assemble import leo_graph
from leo.memory.audit import audit_writer
from leo.memory.checkpoints import open_checkpointer
from leo.memory.store import open_db
from leo.tools.mock.birthdays import mock_birthday_tools
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.mock.productivity import mock_productivity_tools
from leo.tools.mock.reminders import mock_reminder_tools
from leo.tools.mock.research import mock_research_tools
from leo.tools.registry import by_name
from tests.approval_fakes import CONFIG, NOW, ScriptChat, pending, say

WRITES = {"save_birthday", "change_birthday", "delete_birthday", "create_event", "set_reminder"}
NEHA = {"id": 1, "name": "Neha", "day": 12, "month": 3}
ROHAN = {"id": 2, "name": "Rohan", "day": 2, "month": 12}


# Leo's graph with the mock birthday tools on `saved`; returns (graph, log, chat).
def birthday_graph(tmp_path, saved: list[dict] | None = None):
    log, chat = [], ScriptChat({})
    tools = {"calendar": by_name(mock_calendar_tools(log, [])),
             "productivity": by_name(mock_productivity_tools(log)),
             "research": by_name(mock_research_tools(log)),
             "reminders": by_name(mock_reminder_tools(log)),
             "birthdays": by_name(mock_birthday_tools(log, saved, now=lambda: NOW))}
    graph = leo_graph(chat, tools, CONFIG, now=lambda: NOW,
                      checkpointer=open_checkpointer(open_db(tmp_path / "leo.db")),
                      audit=audit_writer(open_db(tmp_path / "leo.db"), now=lambda: NOW))
    return graph, log, chat


# The names of the tools called this turn.
def names(calls: list[tuple]) -> list[str]:
    return [tool for tool, _ in calls]


# A statement gets the offer after one read; only the yes saves.
def test_statement_offer_then_yes(tmp_path):
    graph, log, chat = birthday_graph(tmp_path)
    reply, calls, llm = say(graph, log, chat, "Neha ka birthday 12 March hai.")
    assert names(calls) == ["list_birthdays"] and llm == 0
    assert all(word in reply for word in ("Neha", "12 March", "every year"))
    assert pending(graph)["kind"] == "offer_birthday"
    reply, calls, llm = say(graph, log, chat, "haan")
    assert names(calls) == ["save_birthday"] and llm == 0
    assert calls[0][1] == {"name": "Neha", "day": 12, "month": 3}
    assert "every year" in reply and "Thu 11 Mar, 8:00 pm" in reply


# A no to the offer saves nothing.
def test_offer_no(tmp_path):
    graph, log, chat = birthday_graph(tmp_path)
    say(graph, log, chat, "Neha ka birthday 12 March hai.")
    _, calls, _ = say(graph, log, chat, "nahi")
    assert not set(names(calls)) & WRITES


# A request saves at once; the reply names both reminders.
def test_request_saves(tmp_path):
    graph, log, chat = birthday_graph(tmp_path)
    reply, calls, llm = say(graph, log, chat, "Add Rohan's birthday on 2 December to my calendar.")
    assert names(calls) == ["list_birthdays", "save_birthday"] and llm == 0
    assert "Tue 1 Dec, 8:00 pm" in reply and "Wed 2 Dec, 8:00 am" in reply


# The same birthday again: "already saved", no write.
def test_known(tmp_path):
    graph, log, chat = birthday_graph(tmp_path, [NEHA])
    reply, calls, _ = say(graph, log, chat, "Neha ka birthday 12 March hai.")
    assert names(calls) == ["list_birthdays"] and "pehle se saved" in reply
    assert pending(graph) is None


# Another date for a known name: the change waits for a yes.
def test_change_needs_yes(tmp_path):
    graph, log, chat = birthday_graph(tmp_path, [NEHA])
    reply, calls, _ = say(graph, log, chat, "Neha ka birthday 15 March hai.")
    assert names(calls) == ["list_birthdays"] and "12 March se 15 March" in reply
    assert pending(graph)["calls"][0]["tool"] == "change_birthday"
    _, calls, _ = say(graph, log, chat, "haan")
    assert names(calls) == ["change_birthday"]


# Questions by name and by range are answered from the saved birthdays, no write.
def test_questions(tmp_path):
    graph, log, chat = birthday_graph(tmp_path, [NEHA, ROHAN])
    reply, calls, llm = say(graph, log, chat, "Neha ka birthday kab hai?")
    assert "12 March" in reply and not set(names(calls)) & WRITES and llm == 0
    reply, calls, _ = say(graph, log, chat, "Is hafte kiska birthday hai?")
    assert "Rohan" in reply and "Wed 2 Dec" in reply and "Neha" not in reply
    assert not set(names(calls)) & WRITES


# A delete asks first; the yes deletes.
def test_delete_needs_yes(tmp_path):
    graph, log, chat = birthday_graph(tmp_path, [NEHA])
    reply, calls, _ = say(graph, log, chat, "Neha ka birthday hata do.")
    assert not set(names(calls)) & WRITES and "Neha's birthday" in reply
    _, calls, _ = say(graph, log, chat, "haan")
    assert names(calls) == ["delete_birthday"]


# The mood line is no birthday message: no birthday call, no offer.
def test_mood_line(tmp_path):
    graph, log, chat = birthday_graph(tmp_path)
    _, calls, _ = say(graph, log, chat, "Aaj mera mood birthday jaisa hai.")
    assert calls == [] and pending(graph) is None
