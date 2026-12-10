"""Tests for the M2.3 memory sets runner (evals/m2_3_memory_sets_check.py): the
order it reads the sets in, how results are counted, and its report. No model:
the records are made up here."""

import yaml

from evals import m2_3_sets_report as report
from evals import m2_3_sets_scoring as s
from evals.m2_3_memory_sets_check import FIX_FILE, SET_FILE, write_messages
from evals.rerun_all import judge
from leo.config import load_config

DATA = yaml.safe_load(SET_FILE.read_text(encoding="utf-8"))
FIX = yaml.safe_load(FIX_FILE.read_text(encoding="utf-8"))


# A record as run_message gives it, with the given rows created and replaced.
def record(created=(), replaced=(), group="write", tools=(), reply="ok", text="t") -> dict:
    return {"text": text, "reply": reply, "turn_s": 1.0, "created": list(created),
            "replaced": list(replaced), "subjects": ["s"] * len(created), "agents": [],
            "calls": [], "group": group,
            "tool_log": [{"tool": t, "args": {}, "result": "ok"} for t in tools]}


# The sets are read as they are: 40 messages in write order, 20 + 12 questions, 4 + 6 no-memory.
def test_sets_read_in_their_order():
    messages = write_messages(DATA)
    assert [m["id"] for m in messages] == DATA["write_order"]
    assert len(messages) == 40 and messages[3]["id"] == "N01"
    assert len(DATA["questions"]) == 20 and len(FIX["questions"]) == 12
    assert len(DATA["no_memory_questions"]) == 4 and len(FIX["no_memory_questions"]) == 6


# A question is in the top 5 by search alone; hit5 also needs the gate open.
def test_question_result():
    by_message = {"F03": 7, "F05": 9}
    q = {"id": "Q05", "expect": "F03"}
    found = s.question_result(q, True, [1, 7, 3], by_message)
    assert found["rank"] == 2 and found["in_top5"] and found["hit5"] and found["stored"]
    closed = s.question_result(q, False, [7], by_message)
    assert closed["in_top5"] and not closed["hit5"]
    missed = s.question_result(q, True, [1, 2, 3, 4, 5], by_message)
    assert not missed["in_top5"] and missed["rank"] is None


# A fact that was never stored is never found, and says so.
def test_fact_never_stored_is_not_found():
    result = s.question_result({"id": "Q16", "expect": "F18"}, True, [1, 2], {"F03": 1})
    assert result["stored"] is False and not result["in_top5"] and not result["hit5"]


# A listed replacement counts only when the old row now points at the new one.
def test_replacements():
    facts = [{"id": "F01"}, {"id": "F31", "replaces": "F01"}, {"id": "F07"},
             {"id": "F32", "replaces": "F07"}, {"id": "F33", "replaces": "F08"}]
    records = {"F01": record([1]), "F31": record([2], [1]), "F07": record([3]),
               "F32": record([4]), "F33": record([5])}
    rows = {1: ("diet", "x", 0, 2), 2: ("diet", "y", 1, None), 3: ("home", "z", 1, None),
            4: ("home", "w", 1, None), 5: ("tea", "v", 1, None)}
    assert s.replacements(facts, records, rows) == {"F31": True, "F32": False, "F33": False}
    records["F07"] = record([3], [5])
    assert s.other_replacements(facts, records) == {"F07": [5]}


# Stored, kept out, writes and failed turns are read from the records.
def test_counts_from_records():
    records = {"F01": record([1]), "F02": record(), "N01": record([2]), "N02": record(),
               "Q01": record(group="questions", tools=["get_events", "add_task"]),
               "Q02": record(group="questions", reply="FAILED: LLMUnavailable()")}
    assert s.facts_not_stored([{"id": "F01"}, {"id": "F02"}], records) == ["F02"]
    assert s.must_not_stored([{"id": "N01"}, {"id": "N02"}], records) == ["N01"]
    assert s.writes(records) == {"Q01": ["add_task"]}
    assert s.failed_turns(records) == ["Q02"]
    assert s.count([{"x": True}, {"x": False}], "x") == "1/2"


# The report gives results only: rerun_all's judge finds no miss in it.
def test_report_is_a_baseline_without_misses():
    records = {m["id"]: record([i] if m["id"].startswith("F") else []) for i, m in
               enumerate(write_messages(DATA), 1)}
    records["Q01"] = record(group="questions", text="Kya main non-veg khata hoon?")
    results = [{"id": "Q01", "lang": "hinglish", "text": "t", "expect": "F31", "stored": True,
                "gate": True, "rank": None, "in_top5": False, "hit5": False, "hit3": False}]
    run = {"machine": "Machine: test", "commit": "abc", "db": "x.db", "now": "n",
           "embedder_load_s": 1.0, "warm_up_s": 1.0, "records": records,
           "rows": {i: ("s", "t", 1, None) for i in range(1, 41)},
           "questions": results, "fix_questions": results,
           "no_memory": [{"id": "X01", "text": "t", "gate": True, "reply": "r",
                          "dont_know": False}]}
    text = "\n".join(report.lines(run, DATA, load_config()))
    assert "baseline recorded" in text and "- MISSED:" not in text
    assert judge(text, None) == ([], [])
    assert "Facts stored: 33/33" in text and "in top 5 0/1" in text
