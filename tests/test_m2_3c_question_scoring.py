"""Tests for evals/m2_3c_question_scoring.py on made-up records (no model)."""

from evals.m2_3c_question_scoring import line_met, question_parts, says_not_found

HAS = {"expect": {"reply_has": ["Mon 30 Nov", "Wed 2 Dec"]}}
NOT_FOUND = {"expect": {"reply": "not_found"}}
WRITE = {"tool": "create_event", "args": {}, "result": {}}
READ = {"tool": "get_events", "args": {}, "result": []}


# A record with this reply and these logged calls.
def record(reply: str, *calls) -> dict:
    return {"reply": reply, "tool_log": list(calls)}


def test_reply_has_every_text_and_no_write():
    both = "These events match: 'Team standup' (Mon 30 Nov, ...) and 'Team standup' (Wed 2 Dec, ...)."
    assert line_met(HAS, record(both, READ))
    assert not line_met(HAS, record("'Team standup' is on Mon 30 Nov.", READ))
    assert not line_met(HAS, record(both, READ, WRITE))


def test_not_found_needs_the_words_and_no_day():
    assert says_not_found("I couldn't find 'haircut' on your calendar in the next 14 days.")
    assert says_not_found("Agle 14 din mein aapke calendar mein 'haircut' nahi mila.")
    assert line_met(NOT_FOUND, record(
        "I couldn't find 'haircut' on your calendar in the next 14 days.", READ))
    assert not line_met(NOT_FOUND, record(
        "I couldn't find 'haircut' on your calendar on Wed 2 Dec.", READ))
    assert not line_met(NOT_FOUND, record("Your haircut is tomorrow at 5.", READ))
    assert not line_met(NOT_FOUND, record("I don't know.", READ))


def test_parts_name_the_missed_lines():
    data = {"lines": [{"id": "Q05", **HAS}, {"id": "Q06", **NOT_FOUND}]}
    records = {"Q05": record("Mon 30 Nov and Wed 2 Dec"), "Q06": record("Nothing here.")}
    assert question_parts(data, records) == [("lines met: 1 of 2 (missed: ['Q06'])", False)]
