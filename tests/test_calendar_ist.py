"""A calendar time without a time zone is read as IST, from either model
(Groq fix round). The real gateway with fake clients; no network."""

from functools import partial

from leo.agents.step_schema import read_action, step_model
from leo.config import load_config
from leo.llm import gateway
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.registry import by_name
from tests.llm_fakes import FakeClient

NAIVE = ('{"create_event": {"title": "Meeting with Ravi", '
         '"start": "2026-11-30T16:00:00", "end": "2026-11-30T17:00:00"}}')
MESSAGES = [{"role": "user", "content": "Add a meeting with Ravi tomorrow at 4 pm."}]


# The step schema built from the raw mock calendar tools (start and end asked).
def calendar_step():
    return step_model(by_name(mock_calendar_tools([], [])), first_step=True)


# The parsed create_event arguments from one gateway call.
def parsed_args(**clients):
    ask = partial(gateway.chat, config=load_config(), **clients)
    result = ask(MESSAGES, calendar_step(), clients.get("local_client") is None)
    assert result.valid
    return result, read_action(result.parsed.root)[1]


# The local model's naive times are read as IST (+05:30).
def test_local_naive_time_is_ist():
    result, args = parsed_args(local_client=FakeClient(NAIVE), cloud_client=FakeClient())
    assert result.provider == "ollama" and args.start.isoformat() == "2026-11-30T16:00:00+05:30"


# Groq's naive times are read as IST too.
def test_groq_naive_time_is_ist():
    result, args = parsed_args(cloud_client=FakeClient(NAIVE))
    assert result.provider == "groq" and args.end.isoformat() == "2026-11-30T17:00:00+05:30"
