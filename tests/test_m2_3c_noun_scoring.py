"""Tests for evals/m2_3c_noun_scoring.py, with made-up records (no model)."""

from evals.m2_3c_noun_scoring import noun_notes, noun_parts, offer_shown, write_ran

DATA = {"statements": [{"id": "S1"}],
        "requests": [{"id": "W1", "expect_write": "any"},
                     {"id": "W2", "expect_write": "move_event"}]}


# One tool-log entry.
def call(tool: str, result=None) -> dict:
    return {"tool": tool, "args": {}, "result": result if result is not None else {}}


# The offer words of either language count as an offer shown.
def test_offer_shown():
    assert offer_shown("Tue 1 Dec: should I add this to your calendar?")
    assert offer_shown("Kal — kya main ise calendar mein daal doon?")
    assert not offer_shown("Okay, noted.")


# "any" needs a write that did not fail; a named tool must be that tool.
def test_write_ran():
    any_write = {"expect_write": "any"}
    assert write_ran(any_write, [call("add_task")])
    assert not write_ran(any_write, [call("get_events")])
    assert not write_ran(any_write, [call("add_task", {"error": "bad"})])
    assert not write_ran({"expect_write": "move_event"}, [call("create_event")])


# Both parts met; a statement's tool call misses the first part.
def test_parts():
    records = {"S1": {"reply": "ok", "tool_log": []},
               "W1": {"reply": "done", "tool_log": [call("create_event")]},
               "W2": {"reply": "done", "tool_log": [call("get_events"), call("move_event")]}}
    assert all(ok for _, ok in noun_parts(DATA, records))
    records["S1"]["tool_log"] = [call("get_events")]
    assert [ok for _, ok in noun_parts(DATA, records)] == [False, True]
    notes = noun_notes(DATA, records)
    assert "'S1': 'no'" in notes[0] and "'W1': ['create_event']" in notes[1]
