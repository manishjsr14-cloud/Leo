"""Groq fallback check scoring and runners, with hand-made turns and a fake
gateway (no network, no model, mock tools only)."""

import json

import pytest

from evals import m2_4_groq_check, m2_4_groq_smoke
from evals.m2_4_groq_scoring import (
    ErrorRecordingChat,
    errors,
    load_rule,
    rejected_lines,
    smoke_verdict,
    suite_verdict,
    turn_outcome,
)
from leo.config import load_config
from leo.graph.supervisor import SupervisorPlan
from leo.llm import gateway
from tests.graph_fakes import llm_result


# A hand-made scored turn: its reply and its calls (provider, error).
def turn(key="t", reply="ok", calls=(("groq", None),)) -> dict:
    return {"key": key, "reply": reply,
            "calls": [{"provider": p, "error": e} for p, e in calls]}


# Each turn outcome: ok, failed (error, FAILED or empty reply), rate_limited.
@pytest.mark.parametrize(("record", "outcome"), [
    (turn(), "ok"),
    (turn(calls=[("groq", None), ("groq", "api_error")]), "failed"),
    (turn(reply="FAILED: LLMUnavailable('Groq failed: api_error')"), "failed"),
    (turn(reply="  "), "failed"),
    (turn(reply="FAILED: x", calls=[("groq", "rate_limited")]), "rate_limited"),
    (turn(calls=[("groq", "rate_limited"), ("groq", "bad_output")]), "failed"),
])
def test_turn_outcome(record, outcome):
    assert turn_outcome(record) == outcome


# 42 turns: 4 rate limited (9.5 %) still passes, 5 (11.9 %) is inconclusive.
def test_rate_limit_share_line():
    def limited(n):
        return [turn(f"r{i}", calls=[("groq", "rate_limited")]) for i in range(n)]
    four = [turn(f"t{i}") for i in range(38)] + limited(4)
    five = [turn(f"t{i}") for i in range(37)] + limited(5)
    assert suite_verdict(four, 0.10)["verdict"] == "passed"
    assert suite_verdict(five, 0.10)["verdict"] == "inconclusive"


# An Ollama call makes the run invalid; a failed turn fails it.
def test_invalid_and_failed():
    assert suite_verdict([turn(calls=[("ollama", None)])], 0.10)["verdict"] == "invalid"
    failed = suite_verdict([turn(), turn("bad", calls=[("groq", "api_error")])], 0.10)
    assert failed["verdict"] == "failed" and failed["failed"] == ["bad"]


# A call that raised is recorded with its reason, then raised again.
def test_error_recording_chat(monkeypatch):
    def fail(messages, output_model=None, force_cloud=False):
        raise gateway.LLMUnavailable("Groq failed: api_error", "api_error")
    monkeypatch.setattr(gateway, "chat", fail)
    chat = ErrorRecordingChat()
    with pytest.raises(gateway.LLMUnavailable):
        chat([], None, True)
    assert chat.calls[0]["error"] == "api_error" and chat.calls[0]["node"] == "responder"


# Smoke verdict: all ok passes; a rate limit is inconclusive; any other problem fails.
def test_smoke_verdict():
    ok = {"schema": "supervisor", "error": None, "provider": "groq", "valid": True, "text": "{}"}
    assert smoke_verdict([ok]) == "passed"
    assert smoke_verdict([ok, {**ok, "error": "rate_limited"}]) == "inconclusive"
    assert smoke_verdict([{**ok, "error": "rate_limited"}, {**ok, "valid": False}]) == "failed"
    assert smoke_verdict([{**ok, "schema": "summary", "text": " "}]) == "failed"


# Every smoke call builds a request; schema names are Groq-safe and as expected.
def test_smoke_requests_build():
    names = [m2_4_groq_smoke.request_for(c)[1] for c in load_rule()["smoke"]["calls"]]
    assert [n.__name__ if n else None for n in names] == [
        "SupervisorPlan", "AgentFirstStep", "AgentStep", "AgentFirstStep", "AgentStep",
        "AgentFirstStep", "AgentStep", "MemoryDecision", None]


# A fake Groq: plans no agent, gives agents (planned by code) a reply that fails
# the schema so they stop, answers in text, and marks every reply as Groq's.
def fake_groq(messages, output_model=None, force_cloud=False):
    assert force_cloud
    if isinstance(output_model, type) and issubclass(output_model, SupervisorPlan):
        plan = {"agents": [], "task": "chat"}
        return llm_result(json.dumps(plan), output_model.model_validate(plan), provider="groq")
    if output_model is not None:
        return llm_result("not json", valid=False, provider="groq")
    return llm_result("Theek hai.", provider="groq")


# The whole suite runs in-process with force_cloud and every call on the fake
# Groq. Its agent replies fail the schema, so those turns fail as bad_output
# and their texts are listed; the other turns are ok.
def test_run_suite_with_fake_groq(monkeypatch):
    monkeypatch.setattr(gateway, "chat", fake_groq)
    records = m2_4_groq_check.run_suite(load_config())
    assert len(records) == 42
    check = suite_verdict(records, 0.10)
    assert check["verdict"] == "failed" and check["not_groq"] == []
    agent_turns = [r["key"] for r in records if any(c["node"] == "agent" for c in r["calls"])]
    assert agent_turns and check["failed"] == agent_turns
    assert {e for r in records for e in errors(r)} == {"bad_output"}
    lines = rejected_lines([(r["key"], c) for r in records for c in r["calls"]])
    assert all("final, failed the schema): `not json`" in line for line in lines)


# A final invalid reply is bad_output; a rejected first try that the second
# try replaced is listed but is not a failure.
def test_rejected_texts_and_bad_output():
    replaced = {"node": "agent", "provider": "groq", "valid": True, "rejected": ["oops"],
                "text": "{}"}
    final = {"node": "agent", "provider": "groq", "valid": False, "rejected": [],
             "text": "bad\n`x`"}
    assert turn_outcome({"key": "a", "reply": "ok", "calls": [replaced]}) == "ok"
    assert turn_outcome({"key": "b", "reply": "ok", "calls": [final]}) == "failed"
    assert rejected_lines([("a", replaced), ("b", final)]) == [
        "- a (agent, replaced by the second try): `oops`",
        "- b (agent, final, failed the schema): `bad 'x'`"]


# A fake Groq whose every reply is valid (the smoke runner only reads `valid`).
def valid_groq(messages, output_model=None, force_cloud=False):
    assert force_cloud
    return llm_result("{}" if output_model else "- summary", provider="groq")


# The smoke runner writes its report with one row per call.
def test_smoke_main_with_fake_groq(monkeypatch, tmp_path):
    monkeypatch.setattr(gateway, "chat", valid_groq)
    monkeypatch.setattr("sys.argv", ["x", str(tmp_path / "smoke")])
    m2_4_groq_smoke.main()
    data = json.loads((tmp_path / "smoke.json").read_text(encoding="utf-8"))
    assert [c["id"] for c in data["calls"]] == [f"S{n}" for n in range(1, 10)]
    assert data["verdict"] == "passed"
    assert "Machine:" in (tmp_path / "smoke.md").read_text(encoding="utf-8")
