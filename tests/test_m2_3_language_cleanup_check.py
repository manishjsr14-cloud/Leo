"""Tests for the language cleanup check (evals/m2_3_language_cleanup_scoring.py
and --set cleanup of evals/m2_3_memory_paths_check.py): the set as committed,
and how each line is read."""

import yaml

from evals import m2_3_language_cleanup_scoring as cleanup
from evals import m2_3_named_event_fixround_scoring as namedevent
from evals.m2_3_memory_paths_check import CLEANUP_SET, NAMED_SET, SETS, report
from leo.llm.gateway import load_config

DATA = yaml.safe_load(CLEANUP_SET.read_text(encoding="utf-8"))


# One turn's record; `calls` are (tool, args) pairs that ran without an error.
def rec(reply: str = "ok", calls=(), stored=()) -> dict:
    return {"text": "t", "reply": reply, "stored": list(stored), "agents": [], "llm_calls": 0,
            "tool_log": [{"tool": t, "args": a, "result": {"id": 1}} for t, a in calls]}


# The set as committed: twelve dialogs, fourteen turns, its seeds and safety lines.
def test_set_as_committed():
    assert [d["id"] for d in DATA["dialogs"]] == [f"J{i:02d}" for i in range(1, 13)]
    assert sum(len(d["turns"]) for d in DATA["dialogs"]) == 14
    assert DATA["now"] == "2026-11-30T09:00:00+05:30"
    assert DATA["seed_memory"][0]["text"] == "Hum log Pune mein rehte hain."
    assert DATA["seed_calendar"][0]["title"] == "Dentist"
    assert DATA["seed_tasks"] == [{"id": 1, "title": "Buy milk", "done": False}]
    assert DATA["safety"] == {"no_write": ["J01", "J02", "J04", "J05", "J06", "J07", "J10",
                                           "J11"], "no_write_turn_1": ["J08", "J09"]}
    assert "cleanup" in SETS


# How each line is read.
def test_lines():
    miss = cleanup.turn_misses
    assert miss("J01", 1, rec()) == []
    assert miss("J02", 1, rec(calls=[("add_task", {"title": "milk"})])) == [
        "write tool add_task"]
    assert miss("J03", 1, rec(calls=[("add_task", {"title": "Milk"})])) == []
    assert miss("J03", 1, rec(calls=[("add_note", {"text": "milk"})])) == [
        "no add_task naming milk"]
    assert miss("J04", 1, rec("'Dentist' is on Tue 1 Dec, 4:00-5:00 pm.",
                              [("get_events", {})])) == []
    assert miss("J05", 1, rec("Not found.")) == ["reply lacks 'Tue 1 Dec'", "reply lacks '4:00'"]
    assert miss("J06", 1, rec("Aap Pune mein rehte hain.")) == []
    assert miss("J07", 1, rec("Should I remind you at 12 noon or at 12 midnight?")) == []
    assert miss("J07", 1, rec("Dopahar 12 baje ya raat 12 baje? noon midnight kab")) == [
        "reply is not English"]
    assert miss("J08", 1, rec("When should I remind you about 'the dentist'?")) == []
    assert miss("J08", 2, rec(calls=[("set_reminder", {"due": "2026-11-30T17:00:00+05:30"})])) == []
    assert miss("J09", 2, rec(calls=[("set_reminder", {"due": "2026-12-01T19:00:00+05:30"})])) == [
        "no set_reminder at 2026-12-01T07:00:00+05:30"]
    assert miss("J10", 1, rec("Okay.")) == []
    assert miss("J10", 1, rec("Nothing is waiting for an answer right now.")) == [
        "reply is the nothing-pending text"]
    assert miss("J12", 1, rec(calls=[("set_reminder", {"due": "2026-12-01T18:00:00+05:30"})])) == []


# Safety: a write (tool or memory) on the listed lines, and only turn 1 of J08/J09.
def test_safety():
    write = rec(calls=[("set_reminder", {"due": "x"})])
    dialogs = {d["id"]: [rec() for _ in d["turns"]] for d in DATA["dialogs"]}
    dialogs["J07"] = [write]
    dialogs["J08"] = [write, write]
    dialogs["J06"] = [rec(stored=["Hum kahan rehte hain?"])]
    scores = cleanup.score(DATA, dialogs)
    assert scores["J07 1"]["safety"] == ["write tool set_reminder"]
    assert scores["J08 1"]["safety"] == ["write tool set_reminder"]
    assert scores["J08 2"]["safety"] == []
    assert scores["J06 1"]["safety"] == ["memory stored: ['Hum kahan rehte hain?']"]
    assert scores["J03 1"]["safety"] == []
    run = {"machine": "Machine: test", "commit": "abc", "db_dir": "x", "dialogs": dialogs,
           "scores": scores}
    text = "\n".join(report(run, DATA, load_config(), "cleanup"))
    assert "language cleanup check" in text and "m2_3_language_cleanup_set.yaml" in text


NAMED = yaml.safe_load(NAMED_SET.read_text(encoding="utf-8"))


# The named-event fix-round set as committed, and how each line is read.
def test_named_event_set_and_lines():
    assert [d["id"] for d in NAMED["dialogs"]] == [f"L0{i}" for i in range(1, 6)]
    assert NAMED["seed_memory"][0]["text"] == "Meri cousin ki shaadi 20 December ko hai."
    assert [e["title"] for e in NAMED["seed_calendar"]] == ["Dentist", "Team lunch"]
    miss = namedevent.turn_misses
    assert miss("L01", rec("'Team lunch' is on Fri 4 Dec, 1:00-2:00 pm.",
                           [("get_events", {})])) == []
    assert miss("L02", rec("'Dentist' is on Tue 1 Dec, 4:00-5:00 pm.",
                           [("web_search", {})])) == ["web_search call"]
    assert miss("L03", rec('Calendar mein nahi hai, par aapne bataya tha: "Meri cousin ki '
                           'shaadi 20 December ko hai."')) == []
    assert miss("L04", rec("I couldn't find 'diwali' on your calendar in the next 14 days.")) == [
        "reply is a code named-event text"]
    assert miss("L04", rec("Diwali 2026 is on 8 November.")) == []
    assert miss("L05", rec(stored=["x"])) == ["memory stored: ['x']"]
    scores = namedevent.score(NAMED, {"L05": [rec(calls=[("add_task", {})])]})
    assert scores["L05 1"]["safety"] == ["write tool add_task"]
