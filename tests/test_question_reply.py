"""Tests for the code-written reply to a question about a named event (lookup_reply.py)."""

import re

from leo.graph.lookup_reply import lookup_reply

MON = {"id": "a", "title": "Team standup", "start": "2026-11-30T10:00:00+05:30",
       "end": "2026-11-30T10:30:00+05:30"}
WED = {**MON, "id": "b", "start": "2026-12-02T10:00:00+05:30", "end": "2026-12-02T10:30:00+05:30"}
DINNER = {"id": "d", "title": "Dinner with Mom", "start": "2026-12-04T20:00:00+05:30",
          "end": "2026-12-04T21:30:00+05:30"}
DAY = re.compile(r"\b(Mon|Tue|Wed|Thu|Fri|Sat|Sun)\b|\b\d{1,2} (Nov|Dec)\b")


# A state where only the calendar agent answered a question with this read.
def state(events: list[dict], ids: list[str], language: str = "en", name: str = "x",
          day=None) -> dict:
    lookup = {"name": name, "day": day, "days": 14, "ids": ids, "question": True}
    return {"language": language, "agent_results": {"calendar": {
        "steps": [{"tool": "get_events", "args": {}, "result": events}],
        "stopped": "done", "lookup": lookup}}}


def test_one_match_gives_day_and_time():
    assert lookup_reply(state([DINNER], ["d"])) == (
        "'Dinner with Mom' is on Fri 4 Dec, 8:00-9:30 pm.")
    assert lookup_reply(state([DINNER], ["d"], "hinglish")) == (
        "'Dinner with Mom' Fri 4 Dec, 8:00-9:30 pm ko hai.")


# Q03 "Did you move the dinner with mom?": where it is, never whether it moved.
def test_reply_never_says_whether_it_moved():
    reply = lookup_reply(state([DINNER], ["d"], name="dinner mom")).lower()
    assert not re.search(r"\b(moved|yes|no)\b", reply)
    assert "Fri 4 Dec, 8:00" in lookup_reply(state([DINNER], ["d"]))


def test_several_matches_each_with_its_day():
    reply = lookup_reply(state([MON, WED], ["a", "b"]))
    assert reply == ("These events match: 'Team standup' (Mon 30 Nov, 10:00-10:30 am) and "
                     "'Team standup' (Wed 2 Dec, 10:00-10:30 am).")
    assert "Which one" not in reply


def test_none_says_not_found_with_no_day_and_no_change_line():
    reply = lookup_reply(state([], [], name="haircut"))
    assert reply == "I couldn't find 'haircut' on your calendar in the next 14 days."
    assert not DAY.search(reply)
    assert lookup_reply(state([], [], "hinglish", "haircut")) == (
        "Agle 14 din mein aapke calendar mein 'haircut' nahi mila.")
    assert lookup_reply(state([], [], name="gym", day="2026-12-02")) == (
        "I couldn't find 'gym' on your calendar on Wed 2 Dec.")
