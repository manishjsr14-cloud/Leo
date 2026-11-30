"""Tests for leo/agents/calendar_lookup.py: code finds the event a move names.

Mock tools only, on the M2.3c lookup set's calendar; the LLM must not be called."""

from datetime import datetime

from langchain_core.messages import HumanMessage

from leo.agents.calendar import run_agent
from leo.agents.calendar_guard import ASK_MOVE, ASK_TIME
from leo.config import load_config
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.registry import by_name

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")  # Monday
CONFIG = load_config().calendar


# One mock event on 2026-mm-dd with hh:mm start and end.
def event(id_: str, title: str, day: str, start: str, end: str) -> dict:
    return {"id": id_, "title": title, "start": f"2026-{day}T{start}:00+05:30",
            "end": f"2026-{day}T{end}:00+05:30"}


CALENDAR = [event("standup-mon", "Team standup", "11-30", "10:00", "10:30"),
            event("standup-wed", "Team standup", "12-02", "10:00", "10:30"),
            event("dentist", "Dentist", "12-01", "16:00", "17:00"),
            event("gym", "Gym", "12-03", "07:00", "08:00"),
            event("dinner", "Dinner with Mom", "12-04", "20:00", "21:30")]
NEXT_14_DAYS = {"start": "2026-11-30T09:00:00+05:30", "end": "2026-12-14T09:00:00+05:30"}


# A chat that fails the test if the model is asked.
def no_chat(*args, **kwargs):
    raise AssertionError("the LLM was called")


# Run the agent on one message; returns (outcome, [(tool, args), ...] that ran).
def run(text: str, events: list[dict] = CALENDAR, chat=no_chat):
    log = []
    state = {"messages": [HumanMessage(text)], "plan": [text], "agent_results": {},
             "turn_kind": "request"}
    out = run_agent(state, chat, by_name(mock_calendar_tools(log, events)), 6, NOW, CONFIG)
    return out, [(c.tool, c.args) for c in log]


# The move_event call that ran, as (event id, start, end).
def moved(calls) -> tuple[str, str, str]:
    [(_, args)] = [c for c in calls if c[0] == "move_event"]
    return args["event_id"], args["start"][:16], args["end"][:16]


# C01-C04: one match is moved; day and length kept unless the message changes them.
def test_one_match_is_moved_with_day_and_length_kept():
    cases = {"Move my dentist appointment to 5 pm.": ("dentist", "2026-12-01T17:00", "2026-12-01T18:00"),
             "Gym ko 9 am pe shift kar do.": ("gym", "2026-12-03T09:00", "2026-12-03T10:00"),
             "Move the dinner with mom to Saturday.": ("dinner", "2026-12-05T20:00", "2026-12-05T21:30"),
             "Move tomorrow's dentist to 6 pm.": ("dentist", "2026-12-01T18:00", "2026-12-01T19:00")}
    for text, expected in cases.items():
        out, calls = run(text)
        assert out["stopped"] == "done" and moved(calls) == expected, text
        assert [c[0] for c in calls] == ["get_events", "move_event"], text


# The search range: now..+14 days with no event day; the event's day when named first.
def test_search_range():
    assert run("Move my dentist appointment to 5 pm.")[1][0] == ("get_events", NEXT_14_DAYS)
    assert run("Move the dinner with mom to Saturday.")[1][0] == ("get_events", NEXT_14_DAYS)
    assert run("Move tomorrow's dentist to 6 pm.")[1][0] == ("get_events", {
        "start": "2026-12-01T00:00:00+05:30", "end": "2026-12-02T00:00:00+05:30"})


# W04 of the noun set: "update" as a verb is a move and finds Tuesday's dentist.
def test_update_finds_the_event_on_another_day():
    _, calls = run("Update the dentist appointment to 5 pm.")
    assert moved(calls) == ("dentist", "2026-12-01T17:00", "2026-12-01T18:00")


# C05: several matches, no write; the outcome lists both for the reply.
def test_several_matches_no_write():
    out, calls = run("Move the standup to 11.")
    assert [c[0] for c in calls] == ["get_events"]
    assert out["stopped"] == "ask" and out["lookup"]["ids"] == ["standup-mon", "standup-wed"]


# C06: no match, no write and never a create_event.
def test_no_match_no_write():
    out, calls = run("Move the haircut to 6 pm.")
    assert [c[0] for c in calls] == ["get_events"]
    assert out["lookup"] == {"name": "haircut", "day": None, "days": 14, "ids": []}


# Ranking: "dinner with mom" moves only Mom's; "dinner" alone asks which one.
def test_ranking_by_shared_words():
    events = [*CALENDAR, event("neha", "Dinner with Neha", "12-04", "19:00", "20:00")]
    out, calls = run("Move the dinner with mom to 9 pm", events)
    assert moved(calls) == ("dinner", "2026-12-04T21:00", "2026-12-04T22:30")
    out, calls = run("Move the dinner to 9 pm", events)
    assert [c[0] for c in calls] == ["get_events"] and out["lookup"]["ids"] == ["neha", "dinner"]  # start order


# Two day words: the first is searched, the second is the new day (English, Hinglish).
def test_two_day_words_search_the_first_and_move_to_the_second():
    for text in ("Move the dentist on Tuesday to Wednesday",
                 "Dentist ko Tuesday se Wednesday kar do"):
        _, calls = run(text)
        assert calls[0] == ("get_events", {"start": "2026-12-01T00:00:00+05:30",
                                           "end": "2026-12-02T00:00:00+05:30"}), text
        assert moved(calls) == ("dentist", "2026-12-02T16:00", "2026-12-02T17:00"), text


# The event's day named but the event is not on it: not found on that day.
def test_not_on_the_named_day():
    out, calls = run("Move Wednesday's gym to 9 am")
    assert [c[0] for c in calls] == ["get_events"]
    assert out["lookup"]["day"] == "2026-12-02" and out["lookup"]["ids"] == []


# A match but no new time or day: ask the time, no write.
def test_no_new_time_asks():
    out, calls = run("Move the gym")
    assert out == {**out, "stopped": "ask", "summary": ASK_TIME}
    assert [c[0] for c in calls] == ["get_events"]


# No name words ("Move it to 5 pm"): the old path, which asks which event.
def test_no_name_keeps_the_old_question():
    from tests.graph_fakes import FakeChat
    chat = FakeChat({"move_event": {"event_id": "x"}}, None)
    out, calls = run("Move it to 5 pm", chat=chat)
    assert out["stopped"] == "ask" and out["summary"] == ASK_MOVE and calls == []


# A question offers no writes, so code does no lookup move.
def test_question_does_no_lookup():
    from tests.graph_fakes import FakeChat
    log = []
    state = {"messages": [HumanMessage("Can I move the gym to 9?")], "plan": ["x"],
             "agent_results": {}, "turn_kind": "question"}
    chat = FakeChat({"get_events": {"range": "today"}}, {"done": {"summary": "ok"}})
    out = run_agent(state, chat, by_name(mock_calendar_tools(log, CALENDAR)), 6, NOW, CONFIG)
    assert "lookup" not in out and all(c.tool != "move_event" for c in log)


# "Monday se Friday tak office hai." stays a statement: the "<day> se <day>" move
# words alone (asks_to_move) never reach the calendar, because a statement runs
# no agent. Through the whole graph, the calendar's tool log stays empty.
def test_day_se_day_statement_makes_no_tool_call():
    from leo.agents.calendar import calendar_agent
    from leo.graph.builder import build_graph
    from leo.language.turn_kind import turn_kind
    from tests.graph_fakes import FakeChat

    text = "Monday se Friday tak office hai."
    assert turn_kind(text) == "statement"
    log = []
    chat = FakeChat({"agents": ["calendar"], "task": "move office"}, "Theek hai.")
    agent = calendar_agent(chat, by_name(mock_calendar_tools(log, CALENDAR)), 6, CONFIG,
                           now=lambda: NOW)
    out = build_graph(chat, agents={"calendar": agent}, config=load_config(),
                      now=lambda: NOW).invoke({"messages": [HumanMessage(text)]})
    assert log == [] and out["turn_kind"] == "statement"
    assert not out.get("agent_results")
