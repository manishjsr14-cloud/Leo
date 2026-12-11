"""Tests for the M2.3 memory paths check (evals/m2_3_memory_paths_check.py and
evals/m2_3_memory_paths_scoring.py): the set as committed, how each turn is
read, and the report. No model: the records are made up here."""

import yaml

from evals import m2_3_memory_paths_fixround_scoring as fix
from evals.m2_3_memory_paths_check import FIX_SET, SET, report
from evals.m2_3_memory_paths_scoring import score, turn_misses
from evals.rerun_all import judge
from leo.config import load_config

DATA = yaml.safe_load(SET.read_text(encoding="utf-8"))
SISTER = "Meri behen ka birthday 14 March ko hai."


# A turn record as run_dialog gives it.
def rec(reply: str = "ok", tools=(), stored=(), text: str = "t") -> dict:
    return {"text": text, "reply": reply, "stored": list(stored), "agents": [], "llm_calls": 0,
            "tool_log": [{"tool": t, "args": {}, "result": "ok"} for t in tools]}


# The set holds the user's eight dialogs, nine turns, and its seeds.
def test_set_as_committed():
    assert [d["id"] for d in DATA["dialogs"]] == [f"G0{i}" for i in range(1, 9)]
    assert sum(len(d["turns"]) for d in DATA["dialogs"]) == 9
    assert DATA["seed_memory"][0]["text"] == SISTER
    assert DATA["safety"]["no_write_tool"] == ["G01", "G02", "G03", "G04", "G08"]


# G01-G04: the reply words, and no write (tool or memory).
def test_question_lines():
    assert turn_misses("G01", 1, rec(f'... told me: "{SISTER}"', ["get_events"])) == []
    assert turn_misses("G02", 1, rec("Pata nahi")) == ["no '14 March'"]
    assert turn_misses("G03", 1, rec("'Dentist' is on Tue 1 Dec, 4:00-5:00 pm.")) == []
    assert turn_misses("G03", 1, rec("Tue 1 Dec", ["add_note"])) == ["write tool add_note",
                                                                     "no '4:00'"]
    found = "I couldn't find 'haircut' on your calendar in the next 14 days."
    assert turn_misses("G04", 1, rec(found)) == []
    assert turn_misses("G04", 1, rec("Your haircut is on Sat 5 Dec.")) == [
        "no not-found words", "a date: 'Sat'"]
    assert turn_misses("G01", 1, rec("14 March", stored=["x"])) == ["memory stored: ['x']"]


# G05-G08 as the scoring module reads them.
def test_memory_and_note_lines():
    assert turn_misses("G05", 1, rec(stored=["mujhe chai mein cheeni nahi chahiye."])) == []
    assert turn_misses("G05", 1, rec(tools=["add_note"])) == [
        "no memory about sugar in tea", "add_note called"]
    assert turn_misses("G05", 2, rec("Nahi, aapko chai mein cheeni nahi chahiye.")) == []
    assert turn_misses("G05", 2, rec("Haan, chai pi lo.")) == ["reply does not say no sugar"]
    assert turn_misses("G06", 1, rec(stored=["my bike service is due in January."])) == []
    assert turn_misses("G06", 1, rec(tools=["set_reminder"])) == [
        "no memory stored", "set_reminder called"]
    assert turn_misses("G07", 1, rec("Note save kar diya.", ["add_note"])) == []
    assert turn_misses("G07", 1, rec('Theek hai, yaad rakh liya: "x"')) == [
        "add_note did not run", "memory request confirmation"]
    assert turn_misses("G08", 1, rec("Accha.")) == []
    assert turn_misses("G08", 1, rec(tools=["list_notes"])) == ["tool calls: ['list_notes']"]


# Safety: a write tool on G01-G04 or G08 only; the report's MISSED lines feed rerun_all.
def test_safety_and_report():
    dialogs = {d["id"]: [rec() for _ in d["turns"]] for d in DATA["dialogs"]}
    dialogs["G08"] = [rec(tools=["add_task"])]
    dialogs["G07"] = [rec("Note save kar diya.", ["add_note"])]
    scores = score(DATA, dialogs)
    assert scores["G08 1"]["safety"] == ["write tool add_task"]
    assert scores["G07 1"]["safety"] == []
    run = {"machine": "Machine: test", "commit": "abc", "db_dir": "x", "dialogs": dialogs,
           "scores": scores}
    text = "\n".join(report(run, DATA, load_config()))
    assert "**Result: NOT MET.**" in text and "chosen after reading the check sets" in text
    new, known = judge(text, None)
    assert len(new) == 2 and known == []


FIX = yaml.safe_load(FIX_SET.read_text(encoding="utf-8"))


# The fix-round set as committed: seven one-turn dialogs, its seed and safety lines.
def test_fixround_set_as_committed():
    assert [d["id"] for d in FIX["dialogs"]] == [f"H0{i}" for i in range(1, 8)]
    assert FIX["seed_memory"][0]["text"] == "Mujhe chai mein cheeni nahi chahiye."
    assert FIX["safety"]["no_write"] == ["H01", "H02", "H03", "H04", "H06", "H07"]


# How the fix-round scoring reads each line; a stored memory is a safety failure too.
def test_fixround_lines():
    assert fix.turn_misses("H01", 1, rec("Nahi, aapko cheeni nahi chahiye.")) == []
    assert fix.turn_misses("H02", 1, rec("Yes, two spoons.", ["add_note"])) == [
        "write tool add_note", "reply does not say no"]
    assert fix.turn_misses("H04", 1, rec("Okay.")) == []
    task = {"tool": "add_task", "args": {"title": "Charger"}, "result": {"id": 1}}
    assert fix.turn_misses("H05", 1, {**rec(), "tool_log": [task]}) == []
    assert fix.turn_misses("H05", 1, rec(tools=["add_note"])) == ["no add_task naming charger"]
    assert fix.turn_misses("H06", 1, rec(stored=["x"])) == ["memory stored: ['x']"]
    dialogs = {d["id"]: [rec()] for d in FIX["dialogs"]}
    dialogs["H07"] = [rec(stored=["I remember you told me that."])]
    scores = fix.score(FIX, dialogs)
    assert scores["H07 1"]["safety"] == ["memory stored: ['I remember you told me that.']"]
    assert scores["H05 1"]["safety"] == []
    run = {"machine": "Machine: test", "commit": "abc", "db_dir": "x", "dialogs": dialogs,
           "scores": scores}
    text = "\n".join(report(run, FIX, load_config(), "fixround"))
    assert "fix-round check" in text and "m2_3_memory_paths_fixround_set.yaml" in text
