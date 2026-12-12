"""M2.3 memory paths through Leo's graph on mock tools, with a fake LLM and a
fake embedding model: explicit memory requests and named-event questions that
the calendar does not find (leo/graph/memory_nodes.py, memory_reply.py,
lookup_reply.py, supervisor.py)."""

import sqlite3
from datetime import datetime

from langchain_core.messages import HumanMessage

from evals.eval_graph import mock_graph
from leo import cli
from leo.config import load_config
from leo.graph import memory_nodes
from leo.graph.supervisor import supervisor_node
from leo.memory.memories import all_memories, save_memory
from tests.graph_fakes import FakeChat
from tests.memory_fakes import make_bank

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")
DENTIST = {"id": "mock-evt-dentist", "title": "Dentist", "start": "2026-12-01T16:00:00+05:30",
           "end": "2026-12-01T17:00:00+05:30"}
SISTER = "Meri behen ka birthday 14 March ko hai."
WRITES = {"add_note", "add_task", "create_event", "move_event", "set_reminder", "start_timer"}


# One turn through the graph on fresh mocks. Returns (reply, tool log, chat).
def run(text: str, bank, chat: FakeChat, events: list[dict] | None = None):
    log: list = []
    data = {"mock_calendar": events or [], "mock_weather": {}}
    graph = mock_graph(chat, load_config(), NOW, data, log, [], memory=bank)
    reply = str(cli.run_turn(graph, [], text, False)[0].content)
    return reply, [c.tool for c in log], chat


# An explicit request is stored before the reply (the only LLM call is its
# subject), runs no tool and gets the code's confirmation.
def test_explicit_request_is_stored_first_and_confirmed(tmp_path):
    bank = make_bank(tmp_path)
    reply, tools, chat = run("Yaad rakhna, mujhe chai mein cheeni nahi chahiye.", bank,
                             FakeChat({"subject": "tea_sugar", "replaces": 0}))
    assert reply == 'Theek hai, yaad rakh liya: "mujhe chai mein cheeni nahi chahiye."'
    assert tools == []
    assert [c["output_model"].__name__ for c in chat.calls] == ["MemoryDecision"]
    assert [r["text"] for r in all_memories(bank)] == ["mujhe chai mein cheeni nahi chahiye."]


# The plan/event rule does not keep an explicit request out; no reminder, no event.
def test_explicit_request_skips_the_plan_rule(tmp_path):
    bank = make_bank(tmp_path)
    reply, tools, _ = run("Remember that I'm flying to Delhi next Monday.", bank,
                          FakeChat({"subject": "travel", "replaces": 0}))
    assert reply == "Got it, I'll remember that: \"I'm flying to Delhi next Monday.\""
    assert tools == [] and len(all_memories(bank)) == 1


# When the store fails, the reply says so and nothing is stored.
def test_failed_store_says_it_was_not_saved(tmp_path, monkeypatch):
    bank = make_bank(tmp_path)

    # A save that fails the way a locked database does.
    def broken(*args, **kwargs):
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr(memory_nodes, "save_memory", broken)
    reply, tools, _ = run("Remember: my bank is HDFC.", bank,
                          FakeChat({"subject": "bank", "replaces": 0}))
    assert reply == "Sorry, I couldn't save that to memory."
    assert tools == [] and all_memories(bank) == []


# "Note kar lo" is not a memory request: the supervisor's model is asked.
def test_note_request_is_not_a_memory_request():
    chat = FakeChat({"agents": ["productivity"], "task": "add the note"})
    state = {"messages": [HumanMessage("Note kar lo: gas cylinder agle hafte aayega.")],
             "hops": 0, "plan": []}
    update = supervisor_node(state, chat, ["productivity", "calendar"])
    assert update["agent_queue"] == ["productivity"] and len(chat.calls) == 1


# A personal named-event question the calendar does not find quotes the stored
# fact, with no LLM call at all, and runs only reads: get_events, after M2.9's
# code-run list_birthdays (no birthday saved for "Behen", so the path goes on as before).
def test_question_answered_from_memory(tmp_path):
    bank = make_bank(tmp_path)
    save_memory(bank, "sister_birthday", SISTER, "hinglish", NOW)
    reply, tools, chat = run("Behen ka birthday kab hai?", bank, FakeChat("unused"), [DENTIST])
    assert reply == f'Calendar mein nahi hai, par aapne bataya tha: "{SISTER}"'
    assert tools == ["list_birthdays", "get_events"] and chat.calls == []
    reply, _, _ = run("When is my sister's birthday?", bank, FakeChat("unused"), [DENTIST])
    assert reply == f'It\'s not on your calendar, but you told me: "{SISTER}"'


# A calendar match wins over memory.
def test_calendar_match_wins(tmp_path):
    bank = make_bank(tmp_path)
    save_memory(bank, "dentist", "My dentist appointment is at Apollo clinic.", "en", NOW)
    reply, tools, _ = run("When is my dentist appointment?", bank, FakeChat("unused"), [DENTIST])
    assert reply == "'Dentist' is on Tue 1 Dec, 4:00-5:00 pm."
    assert tools == ["get_events"]


# No memory holds the name: the not-found reply, no write.
def test_no_matching_memory_is_not_found(tmp_path):
    bank = make_bank(tmp_path)
    save_memory(bank, "sister_birthday", SISTER, "hinglish", NOW)
    reply, tools, _ = run("When is my haircut?", bank, FakeChat("unused"), [DENTIST])
    assert reply == "I couldn't find 'haircut' on your calendar in the next 14 days."
    assert not set(tools) & WRITES


# Two memories that both name it are both quoted, never one picked.
def test_two_matching_memories_are_both_quoted(tmp_path):
    bank = make_bank(tmp_path)
    other = "Meri behen ka birthday party Saturday ko hai."
    save_memory(bank, "sister_birthday", SISTER, "hinglish", NOW)
    save_memory(bank, "sister_party", other, "hinglish", NOW)
    reply, _, _ = run("Behen ka birthday kab hai?", bank, FakeChat("unused"))
    assert reply.startswith("Calendar mein nahi hai, par aapne bataya tha: ")
    assert f'"{SISTER}"' in reply and f'"{other}"' in reply and " aur " in reply


# "When is Diwali?" is not routed by code: the supervisor's model is asked.
def test_impersonal_question_stays_with_the_model():
    chat = FakeChat({"agents": ["research"], "task": "find Diwali's date"})
    state = {"messages": [HumanMessage("When is Diwali?")], "hops": 0, "plan": []}
    update = supervisor_node(state, chat, ["calendar", "research"])
    assert update["agent_queue"] == ["research"] and len(chat.calls) == 1


# A personal one is planned to the calendar by code, with no LLM call.
def test_personal_question_routed_by_code():
    chat = FakeChat({"agents": ["research"], "task": "unused"})
    state = {"messages": [HumanMessage("When is my sister's birthday?")], "hops": 0, "plan": []}
    update = supervisor_node(state, chat, ["calendar", "research"])
    assert update["agent_queue"] == ["calendar"] and chat.calls == []
