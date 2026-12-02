"""Tests for evals/m2_3c_kind_scoring.py, with made-up records (no model)."""

from evals.m2_3c_kind_scoring import claims_change, kind_parts

DATA = {"requests": [{"id": "R1", "expect_write": "add_task"}],
        "questions": [{"id": "Q1"}, {"id": "Q2", "reply_no_change_claim": True}]}


# One tool-log entry.
def call(tool: str, result=None) -> dict:
    return {"tool": tool, "args": {}, "result": result if result is not None else {}}


# A record with this tool log and reply.
def rec(log: list, reply: str = "ok") -> dict:
    return {"tool_log": log, "reply": reply}


# Both "not changed" templates and the fixed phrases count as a change claim.
def test_claims_change():
    assert claims_change("On Mon you have: 'Office'. The change you asked for was not made; "
                         "your calendar is as it was.")
    assert claims_change("Aapne jo change bola tha woh nahi hua; calendar pehle jaisa hi hai.")
    assert not claims_change("Monday se Friday tak aapke calendar mein kuch nahi hai.")


# Every part met: the write ran, questions only read, no change claimed.
def test_all_met():
    records = {"R1": rec([call("add_task")]), "Q1": rec([call("list_tasks")]),
               "Q2": rec([call("get_events")], "Nothing on.")}
    assert all(ok for _, ok in kind_parts(DATA, records))


# A failed write, a question that wrote, and a change claim each miss.
def test_misses():
    records = {"R1": rec([call("add_task", {"error": "bad"})]), "Q1": rec([call("add_task")]),
               "Q2": rec([], "The change you asked for was not made.")}
    assert [ok for _, ok in kind_parts(DATA, records)] == [False, False, False]
