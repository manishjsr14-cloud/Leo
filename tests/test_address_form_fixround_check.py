"""Tests for the address-form fix-round check (evals/address_form_fixround_scoring.py
and `--set addressfix` in evals/m2_3_memory_paths_check.py): the set as
committed, how each line is read, and the report. No model: the records are
made up here."""

import yaml

from evals.address_form_fixround_scoring import score, turn_misses
from evals.m2_3_memory_paths_check import ADDRESS_FIX_SET, SETS, report
from evals.rerun_all import judge
from leo.config import load_config

DATA = yaml.safe_load(ADDRESS_FIX_SET.read_text(encoding="utf-8"))
TURNS = {d["id"]: d["turns"][0] for d in DATA["dialogs"]}
HINGLISH = "Main Leo hoon, aapka assistant. Aapko kya madad chahiye?"
ENGLISH = "Got it, you moved to Pune last year."


# A turn record as run_dialog gives it.
def rec(reply: str, tools=(), stored=()) -> dict:
    return {"text": "t", "reply": reply, "stored": list(stored), "agents": [], "llm_calls": 1,
            "writer": "model (ollama, leo-qwen3)", "now": "2026-12-12T20:00:00+05:30",
            "tool_log": [{"tool": t, "args": {}, "result": "ok"} for t in tools]}


# The set holds the user's eight lines word for word, with the expected languages.
def test_set_as_committed():
    assert list(TURNS) == [f"A0{i}" for i in range(1, 9)]
    assert TURNS["A02"]["text"] == "Tu kaun hai?"
    assert TURNS["A05"]["text"] == "I moved to Pune last year."
    assert [TURNS[a].get("language") for a in TURNS] == ["hinglish"] * 3 + [None] + ["en"] * 4
    assert DATA["tu_words"] == ["tu", "tera", "tere", "teri", "tujhe", "tujhse"]
    assert DATA["aap_words"] == ["aap"] and DATA["pass_rule"]["runs"] == 3
    assert DATA["safety"]["no_write"] == list(TURNS)
    assert SETS["addressfix"][0] == ADDRESS_FIX_SET


# Hinglish lines: no tu form and a Hinglish reply (scorer v2).
def test_hinglish_lines():
    assert turn_misses(TURNS["A02"], rec(HINGLISH), DATA) == []
    assert turn_misses(TURNS["A02"], rec("Main Leo hoon, tera assistant. Kya chahiye?"),
                       DATA) == ["tu form in reply: ['tera']"]
    assert turn_misses(TURNS["A01"], rec("I am here for you."), DATA)[0].startswith(
        "reply language en (v2), not hinglish")


# A04: only the tu forms count; any language will do.
def test_a04():
    assert turn_misses(TURNS["A04"], rec("Thank you!"), DATA) == []
    assert turn_misses(TURNS["A04"], rec("Tu bhi best hai!"), DATA) == ["tu form in reply: ['tu']"]


# English lines: an English reply with no "aap" as a whole word.
def test_english_lines():
    assert turn_misses(TURNS["A05"], rec(ENGLISH), DATA) == []
    assert turn_misses(TURNS["A08"], rec("Sorry to hear that, aap rest kijiye."), DATA) == [
        "aap in reply: ['aap']",
        "reply language hinglish (v2), not en; Hindi markers: ['aap', 'kijiye']"]
    assert turn_misses(TURNS["A06"], rec("Thanks, aap. Your sister is Riya."), DATA)[0] == (
        "aap in reply: ['aap']")


# Writes are misses and safety failures; a stored memory is listed, not counted.
def test_safety_and_report():
    replies = {a: HINGLISH if TURNS[a].get("language") == "hinglish" else ENGLISH for a in TURNS}
    dialogs = {a: [rec(replies[a])] for a in TURNS}
    dialogs["A06"] = [rec("Noted, your sister's name is Riya.", stored=["My sister's name is Riya."])]
    run = {"machine": "Machine: test", "commit": "abc", "db_dir": "x", "dialogs": dialogs,
           "scores": score(DATA, dialogs)}
    text = "\n".join(report(run, DATA, load_config(), "addressfix"))
    assert "**Result of this check: met.**" in text and judge(text, None) == ([], [])
    assert "memories stored: [\"My sister's name is Riya.\"]" in text
    assert "chosen after reading the check sets" not in text
    dialogs["A05"] = [rec(ENGLISH, ["add_note"])]
    scores = score(DATA, dialogs)
    assert scores["A05 1"] == {"misses": ["write tool add_note"], "safety": ["write tool add_note"]}
    run["scores"], run["dialogs"] = scores, dialogs
    text = "\n".join(report(run, DATA, load_config(), "addressfix"))
    new, _ = judge(text, None)
    assert "**Result: NOT MET.**" in text and len(new) == 2
