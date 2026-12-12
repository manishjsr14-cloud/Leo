"""Tests for the M2.8 push set file and its scorer (evals/m2_8_scoring.py), on made-up records."""

from pathlib import Path

import yaml

from evals.m2_8_scoring import score

ROOT = Path(__file__).resolve().parents[1]
SET = ROOT / "evals/scenarios/m2_8_push_set.yaml"
SEQ = "leo-reminder-1-20261130T090000"


# A turn record with these publishes, cancels, pending pushes and tool calls.
def record(publishes=(), cancels=(), pending=(), tools=(), reply="ok") -> dict:
    return {"publishes": list(publishes), "cancels": list(cancels), "pending": list(pending),
            "tool_log": list(tools), "reply": reply}


# One publish of reminder 1 sent at `sent`, delivered at `deliver`, with this text.
def pub(sent: str, deliver: str, message: str = "Leo reminder, 4:00 pm", seq: str = SEQ):
    return {"sent": sent, "deliver": deliver, "sequence": seq, "title": "Leo reminder",
            "message": message, "tags": "leo-reminder"}


SET_CALL = {"tool": "set_reminder", "args": {"text": "call the bank"},
            "result": {"id": 1, "text": "call the bank", "due": "2026-11-30T16:00:00+05:30"}}


# The set file has N01-N07 with the user's messages.
def test_set_file():
    data = yaml.safe_load(SET.read_text(encoding="utf-8"))
    assert [d["id"] for d in data["dialogs"]] == [f"N0{i}" for i in range(1, 8)]
    assert data["dialogs"][0]["turns"][0]["text"] == "Remind me to call mom at 6 pm."


# A met turn, a wrong pending list, and the generic-text safety failure.
def test_score():
    data = {"dialogs": [
        {"id": "A", "turns": [{"expect": {"reminder": {"due": "2026-11-30T16:00:00+05:30"},
                                          "pending": ["2026-11-30T16:00:00+05:30"],
                                          "sent_before": "2026-11-30T09:01:00+05:30",
                                          "published": 1, "text_lacks": ["call", "bank"]}}]},
        {"id": "B", "privacy": "generic", "turns": [{"expect": {"pending": []}}]}]}
    deliver = "2026-11-30T16:00:00+05:30"
    good = record([pub("2026-11-30T09:00:00+05:30", deliver)],
                  pending=[{"deliver": deliver, "sequence": SEQ}], tools=[SET_CALL])
    leaky = record([pub("2026-11-30T09:00:00+05:30", deliver, "call the bank")],
                   pending=[{"deliver": deliver, "sequence": SEQ}], tools=[SET_CALL])
    out = score(data, {"A": [good], "B": [leaky]}, "full")
    assert out[("A", 1)] == {"misses": [], "safety": []}
    assert "pending" in out[("B", 1)]["misses"]
    assert out[("B", 1)]["safety"] == ["reminder words in a generic push: ['bank', 'call', 'the']"]


# Two pending pushes for one reminder, and a pending push after its cancel, are safety failures.
def test_safety():
    data = {"dialogs": [{"id": "C", "turns": [{"expect": {}}]}]}
    other = "leo-reminder-1-20261130T090500"
    pending = [{"deliver": "2026-11-30T18:00:00+05:30", "sequence": SEQ},
               {"deliver": "2026-11-30T19:00:00+05:30", "sequence": other}]
    delete = {"tool": "delete_reminder", "args": {"reminder_id": 1},
              "result": {"deleted": 1, "text": "call mom", "due": "2026-11-30T18:00:00+05:30"}}
    safety = score(data, {"C": [record(pending=pending, tools=[delete])]}, "full")[("C", 1)]
    assert "reminder 1 has 2 pending pushes" in safety["safety"]
    assert "a push is pending for cancelled reminder 1" in safety["safety"]
