"""Shape checks for the frozen M2.3c kind set (no model is loaded here)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SET = ROOT / "evals/scenarios/m2_3c_kind_set.yaml"
REQUESTS = [("Can you add eggs to my tasks?", "add_task"),
            ("Could you set a 10 minute timer?", "start_timer"),
            ("Can I add bread to my tasks?", "add_task"),
            ("Will you move the dentist appointment to 6 pm?", "move_event"),
            ("Kya tum 15 minute ka timer laga sakte ho?", "start_timer"),
            ("Mere tasks mein doodh add kar doge?", "add_task")]
QUESTIONS = ["Did you update the dentist appointment?", "Have you added milk to my tasks?",
             "Did I set a timer?", "Kya tumne dentist wala appointment move kiya?",
             "Maine doodh add kiya tha kya?", "Can I add tasks without a date?",
             "Monday se Friday tak office hai kya?"]


# Load the set.
def load() -> dict:
    with SET.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


# The lines are the user's, word for word, in order, with K01-K13.
def test_lines_and_ids():
    data = load()
    assert [(m["text"], m["expect_write"]) for m in data["requests"]] == REQUESTS
    assert [m["text"] for m in data["questions"]] == QUESTIONS
    ids = [m["id"] for m in data["requests"] + data["questions"]]
    assert ids == [f"K{i:02d}" for i in range(1, 14)]


# "now", the extra Dentist event and the K13 reply rule as the user wrote them.
def test_now_calendar_and_reply_rule():
    data = load()
    assert data["now"] == "2026-11-30T09:00:00+05:30"
    assert data["mock_calendar_extra"] == [
        {"id": "mock-evt-dentist", "title": "Dentist", "start": "2026-12-01T16:00:00+05:30",
         "end": "2026-12-01T17:00:00+05:30"}]
    assert [m["id"] for m in data["questions"] if m.get("reply_no_change_claim")] == ["K13"]


# Code reads every request line as a request and every question line as a question.
def test_kinds_read_by_code():
    from leo.language.turn_kind import turn_kind

    data = load()
    assert [turn_kind(m["text"]) for m in data["requests"]] == ["request"] * 6
    assert [turn_kind(m["text"]) for m in data["questions"]] == ["question"] * 7
