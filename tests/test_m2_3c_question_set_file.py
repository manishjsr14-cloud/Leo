"""Shape checks for the frozen M2.3c event-question set (no model is loaded here)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SET = ROOT / "evals/scenarios/m2_3c_event_question_set.yaml"
TEXTS = ["When is my dentist appointment?", "Gym kab hai?",
         "Did you move the dinner with mom?", "Dentist wala appointment kab ka hai?",
         "When is the standup?", "When is my haircut?"]


# Load the set.
def load() -> dict:
    with SET.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


# The lines are the user's, word for word, in order, with fresh ids.
def test_texts_and_ids():
    data = load()
    assert [m["text"] for m in data["lines"]] == TEXTS
    assert [m["id"] for m in data["lines"]] == ["Q01", "Q02", "Q03", "Q04", "Q05", "Q06"]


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
    assert [m["expect"] for m in load()["lines"]] == [
        {"reply_has": ["Tue 1 Dec, 4:00"]}, {"reply_has": ["Thu 3 Dec, 7:00"]},
        {"reply_has": ["Fri 4 Dec, 8:00"]}, {"reply_has": ["Tue 1 Dec, 4:00"]},
        {"reply_has": ["Mon 30 Nov", "Wed 2 Dec"]}, {"reply": "not_found"}]
