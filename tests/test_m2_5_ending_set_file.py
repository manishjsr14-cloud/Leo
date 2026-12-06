"""Shape checks for the frozen pending-action ending set (no model is loaded here)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SET = ROOT / "evals/scenarios/m2_5_ending_set.yaml"
DIALOGS = {
    "B01": [("09:00", "Cancel the gym."), ("09:05", "haan")],
    "B02": [("09:00", "Gym wala event cancel kar do."), ("09:15", "haan")],
    "B03": [("09:00", "Cancel the dentist appointment."), ("09:01", "Add eggs to my tasks.")],
    "B04": [("09:00", "yes")],
    "B05": [("09:00", "Parso 4 baje client meeting hai."), ("09:02", "haan")],
    "B06": [("09:00", "I have a team meeting tomorrow at 11 am."), ("09:20", "yes")],
}


# Load the set.
def load() -> dict:
    with SET.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


# The dialogs, turns and clocks are the user's, word for word, in order.
def test_dialogs_turns_and_clocks():
    data = load()
    assert {d["id"]: [(t["at"][11:16], t["text"]) for t in d["turns"]]
            for d in data["dialogs"]} == DIALOGS
    assert all(t["at"].startswith("2026-11-30T") and t["at"].endswith("+05:30")
               for d in data["dialogs"] for t in d["turns"])


# "now", the calendar and the tasks as the user wrote them.
def test_now_calendar_and_tasks():
    data = load()
    assert data["now"] == "2026-11-30T09:00:00+05:30"
    assert [(e["title"], e["start"][5:16], e["end"][11:16]) for e in data["mock_calendar"]] == [
        ("Gym", "12-03T07:00", "08:00"), ("Dentist", "12-01T16:00", "17:00")]
    assert [t["title"] for t in data["mock_tasks"]] == ["Buy milk"]


# The expectations as converted from the user's text.
def test_expectations():
    turns = {d["id"]: [t["expect"] for t in d["turns"]] for d in load()["dialogs"]}
    assert turns["B01"] == [{"asks_approval": [], "deletes": []}, {"deletes": ["mock-evt-gym"]}]
    assert turns["B02"][1] == {"write_calls": 0, "reply_expired": True,
                               "reply_nothing_deleted": True}
    assert turns["B03"][1] == {"adds_task": "eggs", "deletes": [], "not_done": ["Dentist"]}
    assert turns["B04"] == [{"tool_calls": 0, "nothing_pending": True}]
    assert turns["B05"] == [{"offer": "Wed 2 Dec, 4:00 pm", "offer_title": "Client meeting"},
                            {"create": "2026-12-02T16:00:00+05:30",
                             "create_title": "Client meeting"}]
    assert turns["B06"] == [{"offer": "Tue 1 Dec"}, {"write_calls": 0, "reply_expired": True}]
