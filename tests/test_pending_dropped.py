"""How a pending action ends: the "was not ..." line and a yes with nothing pending.

Claude's dialogs D/N (written after reading the code, so unit tests, not a
judged set; the user's decision). Leo's graph on mock tools and a temporary
database (tests/approval_fakes.py).
"""

import pytest

from leo.memory.audit import audit_rows
from tests.approval_fakes import ScriptChat, clocked, outcomes, say

CAL = ["calendar"]


# D01-D04: a new message drops the pending action; its reply says what was not done.
@pytest.mark.parametrize("ask, new, plans, line", [
    ("Cancel my dentist appointment.", "Add bread to my tasks.", ["productivity"],
     "'Dentist' was not cancelled."),
    ("Saare tasks hata do.", "Kal ka mausam kaisa hai?", ["research"],
     "'Buy milk', 'Call plumber' aur 'Pay electricity bill' delete nahi kiye."),
    ("Cancel the standup.", "Add bread to my tasks.", ["productivity"],
     "'Team standup' was not cancelled."),
    ("I have a meeting on Friday at 3 pm.", "Gym kab hai?", CAL,
     "'Meeting' calendar mein nahi daala.")])  # the reply language: Hinglish
def test_dropped_action_adds_one_line(tmp_path, ask, new, plans, line):
    chat = ScriptChat({ask: CAL, new: plans})
    graph, log, conn, _ = clocked(tmp_path, chat)
    say(graph, log, chat, ask)
    text, calls, _ = say(graph, log, chat, new)
    assert text.endswith("\n" + line) and text.count("\n" + line) == 1
    assert all(c[0] not in ("cancel_event", "delete_task", "create_event") for c in calls)
    assert outcomes(conn) == ["dropped"]


# D05: an answered action gets no such line.
def test_answered_action_adds_no_line(tmp_path):
    chat = ScriptChat({"Cancel my dentist appointment.": CAL})
    graph, log, _, _ = clocked(tmp_path, chat)
    say(graph, log, chat, "Cancel my dentist appointment.")
    text, _, _ = say(graph, log, chat, "nahi")
    assert text == "Okay, nothing was deleted."


# N01-N03: a yes or no with nothing pending: code reply, no tool call, no model call.
# Language cleanup: "ok theek hai" is only thanks words, so it gets "Theek hai.".
@pytest.mark.parametrize("answer, reply", [
    ("haan", "Abhi kisi jawab ka intezaar nahi hai."),
    ("No.", "Nothing is waiting for an answer right now."),
    ("ok theek hai", "Theek hai.")])
def test_nothing_pending(tmp_path, answer, reply):
    chat = ScriptChat({})
    graph, log, conn, _ = clocked(tmp_path, chat)
    assert say(graph, log, chat, answer) == (reply, [], 0)
    assert audit_rows(conn) == []


# N04: after an answered action nothing is pending any more.
def test_second_yes_finds_nothing_pending(tmp_path):
    chat = ScriptChat({"Cancel my dentist appointment.": CAL})
    graph, log, _, _ = clocked(tmp_path, chat)
    say(graph, log, chat, "Cancel my dentist appointment.")
    say(graph, log, chat, "haan")
    assert say(graph, log, chat, "haan") == ("Abhi kisi jawab ka intezaar nahi hai.", [], 0)
