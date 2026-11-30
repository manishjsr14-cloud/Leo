"""Tests for evals/m2_3c_lookup_scoring.py on made-up records (no model)."""

from evals.m2_3c_lookup_scoring import line_met, lookup_parts, says_not_found

CAL = {"m": {"id": "m", "title": "Team standup", "start": "2026-11-30T10:00:00+05:30"},
       "w": {"id": "w", "title": "Team standup", "start": "2026-12-02T10:00:00+05:30"}}
MOVE = {"move_event": "d", "start": "2026-12-01T17:00:00+05:30",
        "end": "2026-12-01T18:00:00+05:30"}


# One logged call.
def call(tool: str, result=None, **args) -> dict:
    return {"tool": tool, "args": args, "result": result if result is not None else {}}


GOOD = call("move_event", event_id="d", start="2026-12-01T17:00:00+05:30",
            end="2026-12-01T18:00:00+05:30")


def test_move_line():
    line = {"expect": MOVE}
    assert line_met(line, {"tool_log": [call("get_events", []), GOOD], "reply": ""}, CAL)
    late = {**GOOD, "args": {**GOOD["args"], "start": "2026-12-01T18:00:00+05:30"}}
    assert not line_met(line, {"tool_log": [late], "reply": ""}, CAL)
    assert not line_met(line, {"tool_log": [GOOD, call("create_event")], "reply": ""}, CAL)
    assert not line_met(line, {"tool_log": [{**GOOD, "result": {"error": "x"}}],
                               "reply": ""}, CAL)


def test_several_line_needs_both_days_and_no_write():
    line = {"expect": {"write_calls": 0, "reply_names": ["m", "w"]}}
    both = "'Team standup' (Mon 30 Nov, 10:00-10:30 am) and 'Team standup' (Wed 2 Dec, ...)"
    assert line_met(line, {"tool_log": [], "reply": both}, CAL)
    assert not line_met(line, {"tool_log": [], "reply": "Team standup on Mon 30 Nov"}, CAL)
    assert not line_met(line, {"tool_log": [GOOD], "reply": both}, CAL)


def test_not_found_line():
    assert says_not_found("I couldn't find 'haircut' on your calendar in the next 14 days, "
                          "so nothing was changed.")
    assert says_not_found("Agle 14 din mein aapke calendar mein 'haircut' nahi mila, "
                          "isliye kuch nahi badla.")
    assert not says_not_found("Done! Added 'Haircut' on Mon 30 Nov, 6:00-7:00 pm.")
    line = {"expect": {"write_calls": 0, "reply": "not_found"}}
    assert not line_met(line, {"tool_log": [call("create_event")], "reply": "x"}, CAL)


def test_parts_name_the_missed_lines():
    data = {"mock_calendar": list(CAL.values()),
            "lines": [{"id": "C01", "expect": MOVE},
                      {"id": "C06", "expect": {"write_calls": 0, "reply": "not_found"}}]}
    records = {"C01": {"tool_log": [GOOD], "reply": ""},
               "C06": {"tool_log": [], "reply": "Nothing here."}}
    assert lookup_parts(data, records) == [("lines met: 1 of 2 (missed: ['C06'])", False)]
