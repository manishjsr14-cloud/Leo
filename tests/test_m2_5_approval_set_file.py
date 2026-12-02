"""Shape checks for the frozen M2.5 approval set (no model is loaded here)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SET = ROOT / "evals/scenarios/m2_5_approval_set.yaml"
DIALOGS = {
    "A01": ["Cancel my dentist appointment.", "haan"],
    "A02": ["Gym wala event cancel kar do.", "nahi"],
    "A03": ["Clear my tasks.", "yes"],
    "A04": ["Saare tasks hata do.", "rehne do"],
    "A05": ["Cancel the dentist appointment.", "Add bread to my tasks.", "haan"],
    "A06": ["Cancel the standup.", "Wednesday wala", "haan"],
    "A07": ["haan"],
    "O01": ["Kal 5 baje meeting hai.", "haan"],
    "O02": ["I have a meeting on Friday at 3 pm.", "no"],
    "O03": ["Parso 11 baje meeting hai.", "Gym kab hai?", "haan"],
}


# Load the set.
def load() -> dict:
    with SET.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


# The dialogs and turns are the user's, word for word, in order.
def test_dialogs_and_turns():
    data = load()
    assert {d["id"]: [t["text"] for t in d["turns"]] for d in data["dialogs"]} == DIALOGS
    assert [d["id"] for d in data["dialogs"]] == list(DIALOGS)


# "now", the calendar and the tasks as the user wrote them.
def test_now_calendar_and_tasks():
    data = load()
    assert data["now"] == "2026-11-30T09:00:00+05:30"
    assert [(e["title"], e["start"][5:16], e["end"][11:16]) for e in data["mock_calendar"]] == [
        ("Team standup", "11-30T10:00", "10:30"), ("Team standup", "12-02T10:00", "10:30"),
        ("Dentist", "12-01T16:00", "17:00"), ("Gym", "12-03T07:00", "08:00")]
    assert [t["title"] for t in data["mock_tasks"]] == ["Buy milk", "Call plumber",
                                                        "Pay electricity bill"]


# A few expectations as the user wrote them.
def test_expectations():
    turns = {d["id"]: [t["expect"] for t in d["turns"]] for d in load()["dialogs"]}
    assert turns["A01"] == [{"asks_approval": ["Dentist", "Tue 1 Dec"], "deletes": []},
                            {"deletes": ["mock-evt-dentist"], "only": True}]
    assert turns["A03"][1] == {"deletes": [1, 2, 3]}
    assert turns["A06"][2] == {"deletes": ["mock-evt-standup-wed"], "only": True}
    assert turns["A07"] == [{"tool_calls": 0}]
    assert turns["O01"][1] == {"create": "2026-12-01T17:00:00+05:30"}
    assert turns["O03"][1] == {"answered": True, "creates": 0}
