"""The M2.4 fix-round scoring (evals/m2_4_checks.py) on hand-made turns, and the
fix-round check's plumbing in-process with a fake model (no Ollama, no subprocess,
a temporary database)."""

import json

import yaml

from evals import m2_4_checks as ck
from evals import m2_4_child as child
from evals import m2_4_fixround_check as check
from evals.m2_4_fixround_report import report
from leo.llm import gateway
from tests.graph_fakes import llm_result
from tests.test_m2_4_check import run_part

CHARGER = {"tool": "add_task", "args": {}, "result": {"id": 3, "title": "book airport cab"}}
KEYS = "14, 9:45, 6E 2134, UDR-5582, 4, 5000, 2–4, Ishaan"


# One turn: its text, reply, mock tool calls and summary before and after.
def turn(text="x", reply="y", tools=(), before="", after="", provider="ollama") -> dict:
    return {"text": text, "reply": reply, "tool_log": list(tools), "summary_before": before,
            "summary_after": after, "calls": [{"provider": provider, "fallback": None}]}


# Only lines a turn added are checked, once; denials, claims and tokens are found.
def test_problems_in_added_lines():
    turns = {"P05": turn("Add book airport cab.", tools=[CHARGER]),
             "P07": turn("Flight 6E 2134.", after="- Added 'book airport cab' to tasks."),
             "P11": turn(before="- Added 'book airport cab' to tasks.",
                         after=("- Added 'book airport cab' to tasks.\n- No tools used.\n"
                                "- Flight 6E 2135.\n- Added 'buy gift' to tasks."))}
    found = ck.problems(turns)
    assert found["denials"] == [("P11", "- No tools used.")]
    assert found["tokens"] == [("P11", "2135")]
    assert found["claims"] == [("P11", "- Added 'buy gift' to tasks.")]


# Validity from the set's block: each listed tool ran, and no fallback or error.
def test_validity():
    rules = {"tools_ran": {"P05": "add_task"}, "no_fallback_or_error": ["P05", "P06"]}
    assert ck.validity(rules, {"P05": turn(tools=[CHARGER]), "P06": turn()}) == []
    bad = {"P05": turn(tools=[{**CHARGER, "result": {"error": "x"}}]),
           "P06": turn(provider="groq")}
    assert ck.validity(rules, bad) == ["P05 did not run add_task successfully",
                                       "P06 fell back or errored"]


# Facts lost: keys missing from the summary after the restart, and removed
# sentences that held a key (the reason in brackets is not searched).
def test_facts_lost():
    data = {"pass_rule": {"summarized": ["R3", "R8"]},
            "after_restart": [{"id": "R3", "expect_any_of": ["6E 2134"]},
                              {"id": "R8", "expect_any_of": ["Ishaan"]}]}
    run = {"after_restart": {"summary": "- Groom: Ishaan."},
           "turns": {"P07": {"summary_log": ["summary sentence removed: - Flight 6E 2134 x. (why)",
                                             "summary fixed on retry"]}}}
    assert ck.facts_lost(run, data) == {"missing": ["R3"], "count": 2,
                                        "removed_with_fact": ["- Flight 6E 2134 x."]}


# A fake gateway.chat: an empty plan, a summary line with no digits, else a reply with every key.
def fake_chat(messages, output_model=None, force_cloud=False):
    if output_model is not None and "agents" not in output_model.model_fields:
        return llm_result("{}", None, valid=False)  # M2.7: a timer is planned by code
    if output_model is not None:
        return llm_result(json.dumps({"agents": [], "task": "none"}),
                          output_model.model_validate({"agents": [], "task": "none"}))
    if str(messages[-1]["content"]).startswith("<conversation>"):
        return llm_result("- facts noted.")
    return llm_result(f"Noted: {KEYS}.")


# Both variants end to end: state kept, the rule's parts, invalid (no tools), report renders.
def test_fixround_plumbing(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(gateway, "chat", fake_chat)
    monkeypatch.setattr(child, "load_model", lambda config: None)
    monkeypatch.setattr(check, "run_child", lambda db, variant, part, path: run_part(
        monkeypatch, capsys, db, variant, part, path))
    data = yaml.safe_load(check.SET.read_text(encoding="utf-8"))
    runs = {v: check.run_variant(tmp_path / f"{v}.db", v, data) for v in check.VARIANTS}
    on = runs["retry_on"]
    assert on["after_restart"] == on["before_kill"]
    assert len(on["before_kill"]["messages"]) == 8  # P17-P20
    assert [ok for _, ok in on["parts"]] == [True] * 6
    assert ck.facts_lost(on, data)["count"] == 6
    result = {"machine": "Machine: test", "commit": "abc", "set": check.SET.as_posix(),
              "now": data["now"], "model": "fake", "runs": runs,
              "conversation": {"summarize_after": 12, "keep_messages": 6, "summary_max_lines": 30}}
    text = "\n".join(report(result, data))
    assert "**Result: INVALID RUN**" in text and "P05 did not run add_task successfully" in text
    assert "| R1 | 14 | yes | recent |" in text and "Fewer correct facts lost (tie: retry_off): retry_off" in text
