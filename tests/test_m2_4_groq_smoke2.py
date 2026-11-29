"""The corrected Groq smoke test (evals/m2_4_groq_smoke2.py) with a fake chat:
no network, mock calendar only."""

import json

from evals import m2_4_groq_smoke2 as smoke2
from leo.llm import gateway
from tests.graph_fakes import llm_result


class PlannedChat:
    """A fake Groq that returns planned texts, checked against the schema, and
    keeps each request's schema."""

    def __init__(self, *texts):
        self.texts, self.schemas = list(texts), []

    # Return the next text, valid only when it matches the schema.
    def __call__(self, messages, output_model=None, force_cloud=False):
        assert force_cloud
        self.schemas.append(output_model.model_json_schema())
        text = self.texts.pop(0)
        try:
            return llm_result(text, output_model.model_validate_json(text), provider="groq")
        except ValueError:
            return llm_result(text, valid=False, provider="groq")


# The set's calls by id, and its calendar run.
def setup():
    data = smoke2.load_set()
    return {c["id"]: c for c in data["calls"]}, data["calendar_run"]


# S2: the agent's first request asks only for a title (times filled by code).
def test_s2_asks_only_for_title():
    calls, run = setup()
    chat = PlannedChat('{"create_event": {"title": "Meeting with Ravi"}}')
    result = smoke2.calendar_result(calls["S2"], run, chat)
    create = chat.schemas[0]["$defs"]["Call_create_event"]["properties"]["create_event"]
    title_only = chat.schemas[0]["$defs"][create["$ref"].split("/")[-1]]
    assert set(title_only["properties"]) == {"title"}
    assert result["schema_name"] == "AgentFirstStep" and result["valid"]


# S3: the first call with the later-step schema, where the model gives an event id.
def test_s3_is_the_first_later_step():
    calls, run = setup()
    chat = PlannedChat('{"get_events": {"range": "day"}}',
                       '{"cancel_event": {"event_id": "smoke-evt-doctor"}}',
                       '{"done": {"summary": "needs approval"}}')  # cancel is a red tool
    result = smoke2.calendar_result(calls["S3"], run, chat)
    assert result["schema_name"] == "AgentStep" and "smoke-evt-doctor" in result["text"]


# A run that never makes a later step gives S3 the error "not_reached".
def test_s3_not_reached():
    calls, run = setup()
    result = smoke2.calendar_result(calls["S3"], run, PlannedChat("not json"))
    assert result["error"] == "not_reached" and result["schema_name"] == "AgentStep"


# A call that raises is recorded with its reason.
def test_agent_call_error_recorded():
    def fail(messages, output_model=None, force_cloud=False):
        raise gateway.LLMUnavailable("Groq failed: api_error", "api_error")
    calls, run = setup()
    assert smoke2.calendar_result(calls["S2"], run, fail)["error"] == "api_error"


# The runner writes one row per call and lists rejected replies.
def test_main_with_fakes(monkeypatch, tmp_path):
    def fake(messages, output_model=None, force_cloud=False):
        if output_model is not None and output_model.__name__.startswith("Agent"):
            return PlannedChat('{"get_events": {"range": "day"}}')(
                messages, output_model, force_cloud)
        result = llm_result("{}" if output_model else "- summary", provider="groq")
        result.rejected = ["first try"]
        return result
    monkeypatch.setattr(gateway, "chat", fake)
    monkeypatch.setattr("sys.argv", ["x", str(tmp_path / "s2")])
    smoke2.main()
    data = json.loads((tmp_path / "s2.json").read_text(encoding="utf-8"))
    assert [c["id"] for c in data["calls"]] == [f"S{n}" for n in range(1, 10)]
    md = (tmp_path / "s2.md").read_text(encoding="utf-8")
    assert "Machine:" in md and "replaced by the second try): `first try`" in md
