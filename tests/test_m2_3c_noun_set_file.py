"""Shape checks for the frozen M2.3c follow-up set (no model is loaded here)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SET = ROOT / "evals/scenarios/m2_3c_noun_set.yaml"
EARLIER = [ROOT / "evals/scenarios/m2_3c_statement_set.yaml",
           ROOT / "evals/scenarios/m2_3c_fixround_set.yaml"]
STATEMENTS = ["Hotel ka check-in 2 baje hai.", "The check-in counter opens at 6.",
              "Set-top box kharab ho gaya hai.", "Mera add-on card aa gaya.",
              "Booking update aaya hai.", "My phone has a new update."]
REQUESTS = ["Add milk to my tasks.", "Set a 5 minute timer.",
            "Check-in ka reminder 1 baje set karo.", "Update the dentist appointment to 5 pm."]


# Load a YAML file.
def load(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


# Every message of a set file, from its list groups.
def messages(data: dict) -> list[dict]:
    return [m for key, group in data.items() if isinstance(group, list)
            and key != "mock_calendar_extra" for m in group]


# The texts are the user's, word for word, in order.
def test_texts_are_the_users():
    data = load(SET)
    assert [m["text"] for m in data["statements"]] == STATEMENTS
    assert [m["text"] for m in data["requests"]] == REQUESTS


# Ids are unique and new against the earlier M2.3c sets.
def test_ids_are_fresh():
    ids = [m["id"] for m in messages(load(SET))]
    earlier = {m["id"] for path in EARLIER for m in messages(load(path))}
    assert len(set(ids)) == len(ids) and not set(ids) & earlier


# The expected writes, "now" and the extra Dentist event (the user's decisions).
def test_expectations():
    data = load(SET)
    assert [m["expect_write"] for m in data["requests"]] == [
        "add_task", "start_timer", "any", "move_event"]
    assert data["now"] == "2026-11-30T09:00:00+05:30"
    [dentist] = data["mock_calendar_extra"]
    assert dentist["title"] == "Dentist" and dentist["start"] == "2026-12-01T16:00:00+05:30"
