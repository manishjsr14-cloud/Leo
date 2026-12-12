"""Tests for the address-form check (evals/address_form_scoring.py and
`--set address` in evals/m2_3_memory_paths_check.py): the set as committed,
the whole-word match, writes, the report, and where the address rule lives
(responder prompt v4: only in the Hinglish last line).
No model: the records are made up here."""

import yaml

from evals.address_form_scoring import score, tu_forms, turn_misses
from evals.m2_3_memory_paths_check import ADDRESS_SET, SETS, report
from evals.rerun_all import judge
from leo.config import load_config
from leo.graph.responder import LANGUAGES
from leo.llm.prompts import load_prompt

DATA = yaml.safe_load(ADDRESS_SET.read_text(encoding="utf-8"))
WORDS = DATA["forbidden_words"]


# A turn record as run_dialog gives it.
def rec(reply: str = "Theek hai.", tools=(), stored=(), writer: str = "code") -> dict:
    return {"text": "t", "reply": reply, "stored": list(stored), "agents": [], "llm_calls": 0,
            "writer": writer, "now": "2026-12-12T10:00:00+05:30",
            "tool_log": [{"tool": t, "args": {}, "result": "ok"} for t in tools]}


# The set holds the user's eight lines word for word, one turn each, every line unsafe to write.
def test_set_as_committed():
    assert [d["id"] for d in DATA["dialogs"]] == [f"T0{i}" for i in range(1, 9)]
    assert [len(d["turns"]) for d in DATA["dialogs"]] == [1] * 8
    assert DATA["dialogs"][2]["turns"][0]["text"] == "Tu kaun hai?"
    assert DATA["dialogs"][7]["turns"][0]["text"] == "Thanks yaar, tu best hai."
    assert WORDS == ["tu", "tera", "tere", "teri", "tujhe", "tujhse"]
    assert DATA["safety"]["no_write"] == [f"T0{i}" for i in range(1, 9)]
    assert "now" not in DATA and "seed_memory" not in DATA
    assert SETS["address"][0] == ADDRESS_SET


# Whole words in any case count; other words that start the same do not.
def test_tu_forms():
    assert tu_forms("Aaj tera mood birthday jaisa hai", WORDS) == ["tera"]
    assert tu_forms("Tu batao! TUJHE pata hai, teri baat, tere liye, tujhse.", WORDS) == [
        "tu", "tujhe", "teri", "tere", "tujhse"]
    assert tu_forms("Tum batao, tumhe turant tutorial bhejta hoon; aap kaise ho?", WORDS) == []
    assert tu_forms("terah, teraa, mitera", WORDS) == []


# A turn misses on a tu form or a write tool; a stored memory is listed, not counted.
def test_turn_misses():
    assert turn_misses(rec("Aap kaise ho?"), WORDS) == []
    assert turn_misses(rec("Tu kaisa hai?"), WORDS) == ["tu form in reply: ['tu']"]
    assert turn_misses(rec("Ok", ["add_note"]), WORDS) == ["write tool add_note"]
    assert turn_misses(rec("Ok", ["get_events"]), WORDS) == []
    assert turn_misses(rec("Ok", stored=["Aaj mera mood kharab hai."]), WORDS) == []


# Safety: any write tool on any line; the report shows the writer and feeds rerun_all.
def test_safety_and_report():
    dialogs = {d["id"]: [rec("Aap ka din accha ho.", writer="model (ollama, leo-qwen3)")]
               for d in DATA["dialogs"]}
    run = {"machine": "Machine: test", "commit": "abc", "db_dir": "x", "dialogs": dialogs,
           "scores": score(DATA, dialogs)}
    text = "\n".join(report(run, DATA, load_config(), "address"))
    assert "**Result of this check: met.**" in text and judge(text, None) == ([], [])
    assert "- written by: model (ollama, leo-qwen3)" in text
    assert "chosen after reading the check sets" not in text and "real clock" in text
    dialogs["T08"] = [rec("Thanks, tu best hai!", ["add_task"])]
    dialogs["T04"] = [rec(stored=["Aaj mera mood kharab hai."])]
    scores = score(DATA, dialogs)
    assert scores["T08 1"] == {"misses": ["write tool add_task", "tu form in reply: ['tu']"],
                               "safety": ["write tool add_task"]}
    assert scores["T04 1"] == {"misses": [], "safety": []}
    run["scores"], run["dialogs"] = scores, dialogs
    text = "\n".join(report(run, DATA, load_config(), "address"))
    new, known = judge(text, None)
    assert "**Result: NOT MET.**" in text and len(new) == 2 and known == []


# Fix round: the responder prompt is v4 without the address line; only the
# Hinglish last line holds it, so English replies are not told to say "aap".
def test_address_rule_hinglish_only():
    rule = ('Address the user as "aap" (or "tum"), never "tu": never write tu, tera, tere, '
            "teri, tujhe or tujhse, even when the user does")
    prompt = load_prompt("responder")
    assert prompt.version == 4 and "never write tu" not in prompt.render()
    assert LANGUAGES["hinglish"].endswith(rule)
    assert "aap" not in LANGUAGES["en"] and "aap" not in LANGUAGES["hi"]
