"""Tests for leo/language/event_question.py and the calendar agent's question lookup.

Mock tools only, on the M2.3c event-question set's calendar; the LLM must not
be called."""

from datetime import datetime

from langchain_core.messages import HumanMessage

from leo.agents.calendar import run_agent
from leo.config import load_config
from leo.language.event_question import asks_about_event, question_name_words
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.registry import by_name

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")  # Monday
CONFIG = load_config().calendar
NEXT_14_DAYS = {"start": "2026-11-30T09:00:00+05:30", "end": "2026-12-14T09:00:00+05:30"}
QUESTIONS = ["When is my dentist appointment?", "Gym kab hai?",
             "Did you move the dinner with mom?", "Dentist wala appointment kab ka hai?",
             "When is the standup?", "When is my haircut?",
             "Did you update the dentist appointment?",
             "Kya tumne dentist wala appointment move kiya?"]


# One mock event on 2026-mm-dd with hh:mm start and end.
def event(id_: str, title: str, day: str, start: str, end: str) -> dict:
    return {"id": id_, "title": title, "start": f"2026-{day}T{start}:00+05:30",
            "end": f"2026-{day}T{end}:00+05:30"}


CALENDAR = [event("standup-mon", "Team standup", "11-30", "10:00", "10:30"),
            event("standup-wed", "Team standup", "12-02", "10:00", "10:30"),
            event("dentist", "Dentist", "12-01", "16:00", "17:00"),
            event("gym", "Gym", "12-03", "07:00", "08:00"),
            event("dinner", "Dinner with Mom", "12-04", "20:00", "21:30")]


# A chat that fails the test if the model is asked.
def no_chat(*args, **kwargs):
    raise AssertionError("the LLM was called")


# Run the agent on one question; returns (outcome, [(tool, args), ...] that ran).
def run(text: str):
    log = []
    state = {"messages": [HumanMessage(text)], "plan": [text], "agent_results": {},
             "turn_kind": "question"}
    out = run_agent(state, no_chat, by_name(mock_calendar_tools(log, CALENDAR)), 6, NOW, CONFIG)
    return out, [(c.tool, c.args) for c in log]


def test_questions_about_a_named_event():
    for text in QUESTIONS:
        assert asks_about_event(text), text
    assert question_name_words("Gym kab hai?") == ["gym"]
    assert question_name_words("Did you move the dinner with mom?") == ["dinner", "mom"]


def test_other_messages_are_not():
    for text in ["When am I free tomorrow?", "Kal kab free hoon?", "What's on Saturday?",
                 "When did I last visit a dentist?", "Move the dentist to 5 pm.",
                 "Dentist kal 4 baje hai.", "When is it?", "Kab hai?"]:
        assert not asks_about_event(text), text


# Only get_events runs, over now..+14 days; one match gives its id.
def test_one_match_reads_only():
    for text, found in [("When is my dentist appointment?", ["dentist"]),
                        ("Gym kab hai?", ["gym"]),
                        ("Did you move the dinner with mom?", ["dinner"]),
                        ("Kya tumne dentist wala appointment move kiya?", ["dentist"])]:
        out, calls = run(text)
        assert calls == [("get_events", NEXT_14_DAYS)], text
        assert out["lookup"]["ids"] == found and out["lookup"]["question"], text
        assert out["stopped"] == "done", text


def test_several_and_none():
    out, _ = run("When is the standup?")
    assert out["lookup"]["ids"] == ["standup-mon", "standup-wed"]
    out, calls = run("When is my haircut?")
    assert out["lookup"]["ids"] == [] and out["lookup"]["name"] == "haircut"
    assert [c[0] for c in calls] == ["get_events"]


# A day word in a question names the event's day, wherever it stands.
def test_day_word_narrows_the_search():
    out, calls = run("Gym Thursday ko kab hai?")
    assert calls == [("get_events", {"start": "2026-12-03T00:00:00+05:30",
                                     "end": "2026-12-04T00:00:00+05:30"})]
    assert out["lookup"]["ids"] == ["gym"] and out["lookup"]["day"] == "2026-12-03"
