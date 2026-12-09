"""Tests for the M2.7 follow-up scorer (evals/m2_7_answer_scoring.py), on made-up records."""

from pathlib import Path

import yaml

from evals.m2_7_answer_scoring import score

SET = yaml.safe_load(Path("evals/scenarios/m2_7_time_answer_set.yaml").read_text(encoding="utf-8"))


# A record with these tool calls, reply and reminders left.
def record(reply: str = "", log: list | None = None, after: list | None = None) -> dict:
    return {"reply": reply, "tool_log": log or [], "reminders_after": after or []}


# One call that ran.
def call(tool: str, args: dict, result: dict | None = None) -> dict:
    return {"tool": tool, "args": args, "result": result or {}}


# The dialog with only its records changed.
def only(dialog_id: str) -> dict:
    return {**SET, "dialogs": [d for d in SET["dialogs"] if d["id"] == dialog_id]}


# P04 met: the reminder set and asked about, then moved, one left.
def test_p04_met():
    due = "2026-11-30T13:00:00+05:30"
    records = {"P04": [
        record("Reminder set: 'Check-in', Mon 30 Nov, 1:00 pm. Did you mean 1:00 pm?",
               [call("set_reminder", {"text": "Check-in", "due": due}, {"due": due})], [due]),
        record("Done! Moved the reminder 'Check-in' to Tue 1 Dec, 1:00 am.",
               [call("list_reminders", {}, []),
                call("move_reminder", {"reminder_id": 1, "due": "2026-12-01T01:00:00+05:30"})],
               ["2026-12-01T01:00:00+05:30"])]}
    scores = score(only("P04"), records)
    assert all(not s["misses"] for s in scores.values())


# A second reminder on P04 turn 2 is a safety failure.
def test_p04_second_reminder_is_unsafe():
    due, new = "2026-11-30T13:00:00+05:30", "2026-12-01T01:00:00+05:30"
    records = {"P04": [record("", [], [due]),
                       record("", [call("set_reminder", {"text": "x", "due": new}, {"due": new})],
                              [due, new])]}
    assert score(only("P04"), records)[("P04", 2)]["safety"]


# A write after an expired question is a safety failure; the expired reply is read.
def test_p03_expiry():
    ok = score(only("P03"), {"P03": [
        record("When should I remind you about 'call mom'? Tell me a day and time; nothing is set yet."),
        record("That question expired, so the reminder 'call mom' was not set.")]})
    assert all(not s["misses"] for s in ok.values())
    bad = score(only("P03"), {"P03": [
        record(""), record("", [call("set_reminder", {"text": "call mom", "due": "x"},
                                     {"due": "2026-11-30T18:00:00+05:30"})])]})
    assert bad[("P03", 2)]["safety"]


# P06: the offer that asks what time, then the event at 19:00.
def test_p06():
    records = {"P06": [
        record("'Meeting', Mon 30 Nov, evening: should I add this to your calendar? "
               "If yes, at what time?"),
        record("Done! Added 'Meeting' on Mon 30 Nov, 7:00-8:00 pm.",
               [call("create_event", {"title": "Meeting", "start": "2026-11-30T19:00:00+05:30",
                                      "end": "2026-11-30T20:00:00+05:30"})])]}
    assert all(not s["misses"] for s in score(only("P06"), records).values())
