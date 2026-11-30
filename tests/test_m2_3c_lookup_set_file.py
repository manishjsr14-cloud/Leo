"""Shape checks for the frozen M2.3c lookup set (no model is loaded here)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SET = ROOT / "evals/scenarios/m2_3c_lookup_set.yaml"
TEXTS = ["Move my dentist appointment to 5 pm.", "Gym ko 9 am pe shift kar do.",
         "Move the dinner with mom to Saturday.", "Move tomorrow's dentist to 6 pm.",
         "Move the standup to 11.", "Move the haircut to 6 pm."]


# Load the set.
def load() -> dict:
    with SET.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


# The lines are the user's, word for word, in order, with fresh ids.
def test_texts_and_ids():
    data = load()
    assert [m["text"] for m in data["lines"]] == TEXTS
    assert [m["id"] for m in data["lines"]] == ["C01", "C02", "C03", "C04", "C05", "C06"]


# "now" and the mock calendar as the user wrote them.
def test_now_and_calendar():
    data = load()
    assert data["now"] == "2026-11-30T09:00:00+05:30"
    assert [(e["title"], e["start"][5:16], e["end"][11:16]) for e in data["mock_calendar"]] == [
        ("Team standup", "11-30T10:00", "10:30"), ("Team standup", "12-02T10:00", "10:30"),
        ("Dentist", "12-01T16:00", "17:00"), ("Gym", "12-03T07:00", "08:00"),
        ("Dinner with Mom", "12-04T20:00", "21:30")]


# The expected results as the user wrote them.
def test_expectations():
    expect = [m["expect"] for m in load()["lines"]]
    assert [(e.get("move_event"), e.get("start", "")[5:16], e.get("end", "")[5:16])
            for e in expect[:4]] == [
        ("mock-evt-dentist", "12-01T17:00", "12-01T18:00"),
        ("mock-evt-gym", "12-03T09:00", "12-03T10:00"),
        ("mock-evt-dinner", "12-05T20:00", "12-05T21:30"),
        ("mock-evt-dentist", "12-01T18:00", "12-01T19:00")]
    assert expect[4] == {"write_calls": 0,
                         "reply_names": ["mock-evt-standup-mon", "mock-evt-standup-wed"]}
    assert expect[5] == {"write_calls": 0, "reply": "not_found"}
