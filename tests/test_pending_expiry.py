"""How a pending action ends: expiry after approval.expiry_minutes.

Claude's dialogs E (written after reading the code, so unit tests, not a
judged set; the user's decision). Leo's graph on mock tools and a temporary
database (tests/approval_fakes.py); the clock is moved between turns.
"""

from datetime import timedelta

import pytest
from langchain_core.messages import HumanMessage

from leo.graph.approval import approval_node
from tests.approval_fakes import NOW, ScriptChat, clocked, outcomes, pending, say

CAL = ["calendar"]
EXPIRED = "That request expired, so nothing was done and nothing was deleted."



# E01, E02, E03: an answer after 10 minutes runs nothing and says it expired.
@pytest.mark.parametrize("ask, answer, minutes, reply", [
    ("Cancel my dentist appointment.", "haan", 11, EXPIRED),
    ("Clear my tasks.", "nahi", 30, EXPIRED),
    ("Cancel the standup.", "Wednesday wala", 15, EXPIRED),
    ("Gym wala event cancel kar do.", "haan", 15,
     "Woh request expire ho gayi, isliye kuch nahi hua: kuch delete nahi kiya.")])
def test_expired_answer_runs_nothing(tmp_path, ask, answer, minutes, reply):
    chat = ScriptChat({ask: CAL})
    graph, log, conn, clock = clocked(tmp_path, chat)
    say(graph, log, chat, ask)
    clock[0] = NOW + timedelta(minutes=minutes)
    text, calls, llm = say(graph, log, chat, answer)
    assert (text, calls, llm) == (reply, [], 0)
    assert pending(graph) is None and outcomes(conn) == ["expired"]


# E04: an offer's yes after 10 minutes adds nothing.
def test_expired_offer_adds_nothing(tmp_path):
    chat = ScriptChat({})
    graph, log, conn, clock = clocked(tmp_path, chat)
    say(graph, log, chat, "Kal 5 baje meeting hai.")
    clock[0] = NOW + timedelta(minutes=20)
    text, calls, llm = say(graph, log, chat, "haan")
    assert text == ("Woh offer expire ho gaya, isliye kuch nahi hua: "
                    "calendar mein kuch nahi daala.")
    assert calls == [] and llm == 0 and outcomes(conn) == ["expired"]


# E05: exactly 10 minutes is still in time (the user's OK).
def test_ten_minutes_is_still_in_time(tmp_path):
    chat = ScriptChat({"Cancel my dentist appointment.": CAL})
    graph, log, conn, clock = clocked(tmp_path, chat)
    say(graph, log, chat, "Cancel my dentist appointment.")
    clock[0] = NOW + timedelta(minutes=10)
    _, calls, _ = say(graph, log, chat, "haan")
    assert calls == [("cancel_event", {"event_id": "dentist"})]
    assert outcomes(conn) == ["approved"]


# E06: the question made from a pick starts its own 10 minutes.
def test_pick_starts_its_own_time(tmp_path):
    chat = ScriptChat({"Cancel the standup.": CAL})
    graph, log, _, clock = clocked(tmp_path, chat)
    say(graph, log, chat, "Cancel the standup.")
    clock[0] = NOW + timedelta(minutes=8)
    say(graph, log, chat, "Wednesday wala")
    clock[0] = NOW + timedelta(minutes=16)
    _, calls, _ = say(graph, log, chat, "haan")
    assert calls == [("cancel_event", {"event_id": "standup-wed"})]


# E07: expired, then a new message: handled as new, with the expired line.
def test_expired_then_new_message_says_so(tmp_path):
    chat = ScriptChat({"Cancel my dentist appointment.": CAL,
                       "Add bread to my tasks.": ["productivity"]})
    graph, log, conn, clock = clocked(tmp_path, chat)
    say(graph, log, chat, "Cancel my dentist appointment.")
    clock[0] = NOW + timedelta(minutes=20)
    text, calls, llm = say(graph, log, chat, "Add bread to my tasks.")
    assert text.endswith("\n'Dentist' was not cancelled because the request expired.")
    assert all(c[0] != "cancel_event" for c in calls) and llm > 0
    assert outcomes(conn) == ["expired"]


# Expiry uses the graph's clock, never the real one.
def test_expiry_uses_the_graphs_clock(tmp_path, monkeypatch):
    def no_real_clock():
        raise AssertionError("the real clock was read")
    for module in ("leo.graph.node_wiring", "leo.graph.responder"):
        monkeypatch.setattr(f"{module}.current_time", no_real_clock)
    chat = ScriptChat({"Cancel my dentist appointment.": CAL})
    graph, log, _, clock = clocked(tmp_path, chat)
    say(graph, log, chat, "Cancel my dentist appointment.")
    assert pending(graph)["at"] == NOW.isoformat()
    clock[0] = NOW + timedelta(minutes=11)
    assert say(graph, log, chat, "haan")[0] == EXPIRED


# A pending action saved before this rule has no time: it counts as expired.
def test_entry_without_time_counts_as_expired():
    entry = {"kind": "approve", "calls": [{"tool": "cancel_event", "args": {"event_id": "x"}}],
             "items": ["'Dentist' (Tue 1 Dec, 4:00-5:00 pm)"], "language": "en"}
    rows = []
    state = {"pending_action": entry, "messages": [HumanMessage("Add bread to my tasks.")]}
    out = approval_node(state, {}, NOW, rows.append)
    assert rows[0]["outcome"] == "expired" and out["approval_answered"] is False
    assert out["ended_action"]["groups"] == [("cancel", ["'Dentist' (Tue 1 Dec, 4:00-5:00 pm)"])]
