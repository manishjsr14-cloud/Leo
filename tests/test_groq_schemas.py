"""Every structured-output schema Leo sends meets Groq's rules, with no network call.

Groq's rules checked here: the schema name matches ^[a-zA-Z0-9_-]+$ (the 400
error text from the claim-run replay, m2_4_claims_run_diagnosis_2026-11-29.md)
and is at most 64 characters (OpenAI's limit, assumed for Groq: its page gives
none); every property is required, except the known optional tool arguments
(tests/test_structured_schemas.py). The summary and responder send no schema.
"""

import re

import pytest

from leo.agents.step_schema import step_model
from leo.graph.memory_nodes import MemoryDecision
from leo.graph.summary import summarize_node
from leo.graph.supervisor import plan_model
from leo.llm.clients import json_schema_format
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.mock.productivity import mock_productivity_tools
from leo.tools.mock.research import mock_research_tools
from leo.tools.registry import by_name
from tests.graph_fakes import FakeChat
from tests.test_structured_schemas import KNOWN_OPTIONAL, optional_fields
from tests.test_summary import pairs

NAME_RULE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")
AGENT_TOOLS = {
    "calendar": lambda: mock_calendar_tools([], []),
    "research": lambda: mock_research_tools([], []),
    "productivity": lambda: mock_productivity_tools([]),
}


# Every schema Leo sends, by the names used in evals/scenarios/m2_4_groq_rule.yaml.
def all_schemas() -> dict:
    schemas = {"supervisor": plan_model(["calendar", "research", "productivity"]),
               "memory_extraction": MemoryDecision}
    for agent, tools in AGENT_TOOLS.items():
        schemas[f"{agent}_first_step"] = step_model(by_name(tools()), first_step=True)
        schemas[f"{agent}_step"] = step_model(by_name(tools()))
    return schemas


SCHEMAS = all_schemas()


# The name sent in the request follows Groq's name rule.
@pytest.mark.parametrize("key", sorted(SCHEMAS))
def test_schema_name_follows_groq_rule(key):
    sent = json_schema_format(SCHEMAS[key])["json_schema"]
    assert NAME_RULE.match(sent["name"]), sent["name"]
    assert sent["schema"] == SCHEMAS[key].model_json_schema()


# Every property is required, apart from the known optional tool arguments.
@pytest.mark.parametrize("key", sorted(SCHEMAS))
def test_schema_fields_required(key):
    assert optional_fields(SCHEMAS[key].model_json_schema()) <= KNOWN_OPTIONAL


# Agent steps are named AgentFirstStep and AgentStep, not RootModel[Union[...]].
def test_agent_step_names():
    assert SCHEMAS["calendar_first_step"].__name__ == "AgentFirstStep"
    assert SCHEMAS["productivity_step"].__name__ == "AgentStep"


# The named step model still parses a step and a done reply.
def test_named_step_model_still_parses():
    model = SCHEMAS["productivity_step"]
    step = model.model_validate_json('{"add_task": {"title": "buy milk"}}')
    assert next(iter(type(step.root).model_fields)) == "add_task"
    done = model.model_validate_json('{"done": {"summary": "ok"}}')
    assert done.root.done.summary == "ok"


# The summary call sends no schema (plain text), so Groq's rules do not apply.
def test_summary_call_sends_no_schema():
    chat = FakeChat("- summary")
    summarize_node({"messages": pairs(4)}, chat, keep=2, limit=6, force_cloud=True)
    assert chat.calls and all(c["output_model"] is None for c in chat.calls)
