"""Tests for evals/m2_3c_question_memory_lines.py on a made-up run (no model)."""

from evals.m2_3c_question_memory_lines import calendar_lines, report

RUN = {"original": {"records": {
           "P06": {"text": "Remind me", "agents": ["calendar"], "reply": "Done!",
                   "tool_log": [{"tool": "create_event", "args": {}}]},
           "F01": {"text": "I like tea", "agents": [], "reply": "Ok"}}},
       "fixround": {"records": {
           "X08": {"text": "When did I?", "agents": ["calendar"], "reply": "Nothing",
                   "tool_log": []}}}}


def test_lists_only_calendar_lines_in_set_order():
    found = calendar_lines(RUN)
    assert [(part, mid) for part, mid, _ in found] == [("original", "P06"), ("fixround", "X08")]
    text = "\n".join(report("x.json", found, "Machine: test"))
    assert "Lines that reached the calendar agent: 2." in text
    assert "- reply: Nothing" in text and "`create_event({})`" in text
