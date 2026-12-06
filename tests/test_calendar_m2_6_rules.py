"""M2.6 rules in the calendar agent, on mock events marked like Radicale's.

No write to a repeating event (move, cancel, clear, or a model's own call);
no move of an all-day event; an unreachable calendar ends the run at once.
Each case also checks the code-written reply (leo/graph/calendar_notice.py)."""

from datetime import datetime

from langchain_core.messages import HumanMessage
from pydantic import ValidationError

from leo.agents.calendar import run_agent
from leo.config import load_config
from leo.graph.code_reply import code_reply
from leo.llm.prompts import load_prompt
from leo.tools.base import Unreachable
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.registry import by_name
from tests.graph_fakes import llm_result

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")  # Monday
CONFIG = load_config().calendar
EN = load_prompt("replies").extra("en")
WRITES = {"create_event", "move_event", "cancel_event"}


# One mock event on 2026-mm-dd, hh:mm to hh:mm, with extra marks.
def event(id_: str, title: str, day: str, start: str, end: str, **marks) -> dict:
    return {"id": id_, "title": title, "start": f"2026-{day}T{start}:00+05:30",
            "end": f"2026-{day}T{end}:00+05:30", **marks}


CALENDAR = [
    event("standup#1", "Team standup", "11-30", "10:00", "10:30", recurring=True),
    event("standup#2", "Team standup", "12-07", "10:00", "10:30", recurring=True),
    event("dentist", "Dentist", "12-01", "16:00", "17:00"),
    event("gym", "Gym", "12-03", "07:00", "08:00"),
    {"id": "birthday", "title": "Mom's birthday", "start": "2026-12-04T00:00:00+05:30",
     "end": "2026-12-05T00:00:00+05:30", "all_day": True},
]


class TextChat:
    """A fake model that returns planned texts; a call past them fails the test."""

    def __init__(self, *texts):
        self.texts, self.calls = list(texts), 0

    # Return the next text, valid only when it matches the step schema.
    def __call__(self, messages, output_model=None, force_cloud=False):
        self.calls += 1
        assert self.texts, "the model was asked again"
        text = self.texts.pop(0)
        try:
            return llm_result(text, output_model.model_validate_json(text))
        except ValidationError:
            return llm_result(text, valid=False)


# Run the agent on one message; returns (outcome, calls that ran, code reply).
def run(text: str, chat=None, kind: str = "request", tools=None):
    log = []
    tools = tools or by_name(mock_calendar_tools(log, CALENDAR))
    state = {"messages": [HumanMessage(text)], "plan": [text], "agent_results": {},
             "turn_kind": kind, "language": "en"}
    out = run_agent(state, chat or TextChat(), tools, 6, NOW, CONFIG)
    reply = code_reply({**state, "agent_results": {"calendar": out}}, NOW)
    return out, [c.tool for c in log], reply


# R06's case: a cancel of a repeating event makes no call and says why.
def test_cancel_of_a_repeating_event_makes_no_write():
    out, calls, reply = run("Cancel the standup.")
    assert calls == ["get_events"] and out["not_supported"]["what"] == "repeating"
    assert reply == EN["not_supported_repeating"].format(titles="'Team standup'")


# A move of a repeating event by name makes no write.
def test_move_of_a_repeating_event_makes_no_write():
    _, calls, reply = run("Move the standup to 11 am.")
    assert calls == ["get_events"] and "repeating events" in reply


# A move of an all-day event makes no write (it would become a 00:00 event).
def test_move_of_an_all_day_event_makes_no_write():
    out, calls, reply = run("Move mom's birthday to 11 am.")
    assert calls == ["get_events"] and out["not_supported"]["what"] == "all_day"
    assert reply == EN["not_supported_all_day"].format(titles="'Mom's birthday'")


# A clear leaves the repeating event alone and says so.
def test_clear_skips_the_repeating_event():
    out, calls, reply = run("Aaj subah clear kar do.")
    assert calls == ["get_events"] and not set(calls) & WRITES
    assert out["not_supported"]["titles"] == ["Team standup"] and "approval" not in out
    assert "repeating events" in reply


# The model's own move of a repeating event is refused by the guard and ends the run.
def test_guard_refuses_a_model_move_of_a_repeating_event():
    chat = TextChat('{"get_events": {"range": "day"}}', '{"move_event": {"event_id": "standup#1"}}')
    out, calls, reply = run("10 baje wali standup 11 baje kar do.", chat)
    assert calls == ["get_events"] and chat.calls == 2 and out["stopped"] == "done"
    assert out["steps"][-1]["result"]["not_supported"] is True
    assert reply == EN["not_supported_repeating"].format(titles="'Team standup'")


# Tools whose every call fails as unreachable (refused).
def down_tools() -> dict:
    def refused(args):
        raise Unreachable("refused", "ConnectionError")
    return {name: tool.model_copy(update={"fn": refused})
            for name, tool in by_name(mock_calendar_tools([], CALENDAR)).items()}


# Unreachable on the model's first read: the run ends, one model call, the code reply.
def test_unreachable_ends_the_run_with_the_code_reply():
    chat = TextChat('{"get_events": {"range": "day"}}')
    out, _, reply = run("What's on tomorrow?", chat, kind="question", tools=down_tools())
    assert chat.calls == 1 and out["steps"][0]["result"]["reason"] == "refused"
    assert reply == EN["calendar_unreachable"]
    assert not any(e["title"] in reply for e in CALENDAR)


# Unreachable in a cancel looked up by code: the same reply, no model call.
def test_unreachable_in_a_code_lookup():
    *_, reply = run("Cancel the gym.", tools=down_tools())
    assert reply == EN["calendar_unreachable"]
