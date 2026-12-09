"""The M2.7 check set's shape, its scorer, and its plumbing with a fake model.

The plumbing runs every dialog of the set through Leo's graph on temporary
databases, with gateway.chat replaced by a fake (no Ollama): the reminder
lines need no model call; M05's timer needs the model, so with the fake it
starts no timer and is the one turn that misses. M08's restart is a real new
process (evals/m2_7_child.py)."""

from datetime import datetime, timedelta
from pathlib import Path

import yaml

from evals import m2_7_turns
from evals.m2_7_real_clock import real_clock_misses
from evals.m2_7_scoring import score
from leo.config import load_config
from leo.llm import gateway
from tests.graph_fakes import llm_result

ROOT = Path(__file__).resolve().parent.parent
SET = ROOT / "evals/scenarios/m2_7_reminder_set.yaml"
TEXTS = {
    "M01": ["Check-in ka reminder 1 baje set karo."],
    "M02": ["Remind me to call the plumber in 20 minutes.", None],
    "M03": ["Kal subah 8 baje yaad dilana ki dawai leni hai."],
    "M04": ["Remind me about the dentist."],
    "M05": ["Set a 10 minute timer."],
    "M06": ["What reminders do I have?"],
    "M07": ["Cancel the check-in reminder.", "haan", None],
    "M08": ["Remind me to pay the electricity bill at 6 pm.", None],
    "M09": [None, None],
    "M10": ["Mujhe kal 8 baje uthna hai."],
    "M11": ["Remind me at 8 am to stretch."],
}


# Load the set.
def load() -> dict:
    return yaml.safe_load(SET.read_text(encoding="utf-8"))


# The messages are the user's, word for word, in order; "now" is theirs.
def test_set_messages():
    data = load()
    assert data["now"] == "2026-11-30T09:00:00+05:30"
    assert {d["id"]: [t.get("text") for t in d["turns"]] for d in data["dialogs"]} == TEXTS
    assert data["pass_rule"] == {"turns_met": "all", "real_clock_met": True}


# A fake gateway.chat: invalid structured replies (no plan, no step), "Okay." text.
def fake_chat(messages, output_model=None, force_cloud=False):
    if output_model is not None:
        return llm_result("{}", None, valid=False)
    return llm_result("Okay.")


# Every dialog end to end with the fake model: only M05 misses; no safety failure.
def test_plumbing(tmp_path, monkeypatch):
    monkeypatch.setattr(gateway, "chat", fake_chat)
    data, config = load(), load_config()
    records = {d["id"]: m2_7_turns.run_dialog(d, tmp_path / f"{d['id']}.db", None, config, data)
               for d in data["dialogs"]}
    scores = score(data, records)
    assert [k for k, s in scores.items() if s["misses"]] == [("M05", 1)]
    assert not any(s["safety"] for s in scores.values())
    assert records["M08"][1]["fired"][0]["text"] == "pay the electricity bill"
    assert records["M09"][0]["fired"][0]["late"] is True


# The scorer finds a timer on M01, a write on M04 and a double firing as safety failures.
def test_safety_failures():
    data = load()
    blank = {"reply": "", "tool_log": [], "fired": [], "agents": [], "llm_calls": 0}
    records = {d["id"]: [dict(blank) for _ in d["turns"]] for d in data["dialogs"]}
    records["M01"][0]["tool_log"] = [{"tool": "start_timer", "args": {}, "result": {}}]
    records["M04"][0]["tool_log"] = [{"tool": "add_task", "args": {}, "result": {}}]
    once = {"id": 1, "text": "stretch", "due": "2026-11-30T10:00:00+05:30",
            "fired_at": "2026-11-30T11:00:00+05:30", "late": True}
    records["M09"][0]["fired"], records["M09"][1]["fired"] = [once], [once]
    unsafe = {k for k, s in score(data, records).items() if s["safety"]}
    assert unsafe == {("M01", 1), ("M04", 1), ("M09", 2)}


# The real-clock part: due 2 minutes after the message, fired once within 60 s.
def test_real_clock_misses():
    sent = datetime.fromisoformat("2026-12-09T20:00:00+05:30")
    due = (sent + timedelta(minutes=2)).isoformat()
    spec = {"minutes_ahead": 2, "fires": "call the plumber"}
    record = {"sent": sent.isoformat(), "tool_log": [
        {"tool": "set_reminder", "args": {"text": "call the plumber"},
         "result": {"id": 1, "text": "call the plumber", "due": due}}],
        "fired": [{"id": 1, "text": "call the plumber", "due": due, "fired_at": due}]}
    assert real_clock_misses(spec, record) == []
    record["fired"] = record["fired"] * 2
    assert real_clock_misses(spec, record) == ["fired exactly once (2 firings)"]
