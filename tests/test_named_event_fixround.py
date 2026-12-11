"""Named-event fix round (the user's rules): code runs the calendar lookup and
the memory match first for every named-event question, with or without "my";
in the fall-through the model never sees the calendar agent; event names join
hyphenated words. Leo's graph on mock tools, a fake LLM and a fake embedding
model. The examples are the test author's own, apart from the fix-round set's
lines (evals/scenarios/m2_3_named_event_fixround_set.yaml), marked with their id.
"""

from datetime import datetime

from langchain_core.messages import HumanMessage

from evals.eval_graph import mock_graph
from leo import cli
from leo.agents.calendar_lookup import calendar_answers
from leo.config import load_config
from leo.graph.supervisor import event_question_route, supervisor_node
from leo.language.event_names import best_matches, event_words, plain_words
from leo.memory.memories import save_memory
from leo.tools.mock.calendar import mock_calendar_tools
from tests.graph_fakes import FakeChat
from tests.memory_fakes import make_bank

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")
DENTIST = {"id": "mock-evt-dentist", "title": "Dentist", "start": "2026-12-01T16:00:00+05:30",
           "end": "2026-12-01T17:00:00+05:30"}
LUNCH = {"id": "mock-evt-team-lunch", "title": "Team lunch",
         "start": "2026-12-04T13:00:00+05:30", "end": "2026-12-04T14:00:00+05:30"}
CHECKIN = {"id": "mock-evt-checkin", "title": "Hotel Check-in",
           "start": "2026-12-02T13:30:00+05:30", "end": "2026-12-02T14:30:00+05:30"}
COUSIN = "Meri cousin ki shaadi 20 December ko hai."
READS_ONLY = {"get_events"}


# One turn through the graph on fresh mocks. Returns (reply, tool names, chat).
def run(text: str, bank, chat: FakeChat, events: list[dict]):
    log: list = []
    data = {"mock_calendar": events, "mock_weather": {}}
    graph = mock_graph(chat, load_config(), NOW, data, log, [], memory=bank)
    reply = str(cli.run_turn(graph, [], text, False)[0].content)
    return reply, [c.tool for c in log], chat


# The calendar mock tools by name, on `events`.
def calendar(events: list[dict]) -> dict:
    return {t.name: t for t in mock_calendar_tools([], events)}


# Hyphenated words are joined in messages and titles alike (the user's addition).
def test_hyphenated_names_are_joined():
    assert plain_words("Check-in kitne baje hai?") == ["checkin", "kitne", "baje", "hai"]
    assert event_words("Hotel check-in kab hai?") == ["hotel", "checkin", "kab", "hai"]
    assert best_matches([CHECKIN, DENTIST], ["checkin"]) == [CHECKIN]
    assert best_matches([CHECKIN], ["check", "in"]) == []    # no hyphen: known limit
    assert calendar_answers(calendar([CHECKIN]), "Check-in kitne baje hai?", NOW,
                            load_config().calendar)


# calendar_answers: True for a match, False for a clean "not found".
def test_calendar_answers():
    config = load_config().calendar
    tools = calendar([DENTIST, LUNCH])
    assert calendar_answers(tools, "Team lunch kitne baje hai?", NOW, config)   # L01
    assert calendar_answers(tools, "When is the dentist?", NOW, config)          # L02
    assert not calendar_answers(tools, "Haircut kitne baje hai?", NOW, config)   # L05


# The route: memory or calendar found it; else personal keeps the calendar, others the model.
def test_event_question_route():
    state = {"memories": [COUSIN]}
    found, nothing = (lambda text: True), (lambda text: False)
    assert event_question_route("Cousin ki shaadi kab hai?", state, nothing) == "found"
    assert event_question_route("When is the dentist?", {}, found) == "found"
    assert event_question_route("When is Diwali?", {}, nothing) == "model"
    assert event_question_route("When is my haircut?", {}, nothing) == "personal"
    assert event_question_route("When is Diwali?", {}, None) == "model"
    assert event_question_route("Add milk to my tasks.", {}, found) is None


# In the fall-through the model is not offered the calendar agent.
def test_fall_through_hides_the_calendar():
    chat = FakeChat({"agents": ["research"], "task": "find Diwali's date"})
    state = {"messages": [HumanMessage("When is Diwali?")], "hops": 0, "plan": []}
    update = supervisor_node(state, chat, ["calendar", "research"], find_event=lambda t: False)
    assert update["agent_queue"] == ["research"]
    prompt = chat.calls[0]["messages"][0]["content"]
    assert "- research:" in prompt and "- calendar:" not in prompt
    assert set(chat.calls[0]["output_model"].model_fields["agents"].annotation.__args__[0]
               .__args__) == {"research"}


# L01, L02: found on the calendar without "my": code answers, no LLM call, reads only.
def test_calendar_match_without_my(tmp_path):
    bank = make_bank(tmp_path)
    reply, tools, chat = run("Team lunch kitne baje hai?", bank, FakeChat("unused"),
                             [DENTIST, LUNCH])
    assert "Fri 4 Dec, 1:00" in reply and set(tools) == READS_ONLY and chat.calls == []
    reply, tools, chat = run("When is the dentist?", bank, FakeChat("unused"), [DENTIST, LUNCH])
    assert reply == "'Dentist' is on Tue 1 Dec, 4:00-5:00 pm."
    assert tools == ["get_events", "get_events"] and chat.calls == []  # supervisor, agent


# L03: not on the calendar, but a memory names it: the memory is quoted.
def test_memory_match_without_my(tmp_path):
    bank = make_bank(tmp_path)
    save_memory(bank, "cousin_wedding", COUSIN, "hinglish", NOW)
    reply, tools, chat = run("Cousin ki shaadi kab hai?", bank, FakeChat("unused"), [DENTIST])
    assert reply == f'Calendar mein nahi hai, par aapne bataya tha: "{COUSIN}"'
    assert tools == ["get_events"] and chat.calls == []


# L05: nothing found and no "my": the model is asked, without the calendar agent.
def test_nothing_found_goes_to_the_model(tmp_path):
    bank = make_bank(tmp_path)
    chat = FakeChat({"agents": [], "task": ""})
    _, tools, chat = run("Haircut kitne baje hai?", bank, chat, [DENTIST])
    assert tools == ["get_events"]  # the supervisor's lookup only
    assert "- calendar:" not in chat.calls[0]["messages"][0]["content"]


# A "my" question with nothing found keeps today's not-found reply (the user's decision 1).
def test_personal_not_found_is_unchanged(tmp_path):
    bank = make_bank(tmp_path)
    reply, _, chat = run("When is my haircut?", bank, FakeChat("unused"), [DENTIST])
    assert reply == "I couldn't find 'haircut' on your calendar in the next 14 days."
    assert chat.calls == []
