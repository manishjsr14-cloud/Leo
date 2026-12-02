"""M2.5 code paths: a cancel that names its event, and clearing the task list.

Mock tools only; the LLM must not be called. Nothing is deleted: every
delete is refused until the user's yes (tests/test_approval.py)."""

from langchain_core.messages import HumanMessage

from leo.agents.calendar import run_agent as calendar_run
from leo.agents.productivity import run_agent as productivity_run
from leo.graph.supervisor import supervisor_node
from leo.language.task_words import asks_to_clear_tasks
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.mock.productivity import mock_productivity_tools
from leo.tools.registry import by_name
from tests.approval_fakes import CALENDAR, CONFIG, NOW, TASKS


# A chat that fails the test if the model is asked.
def no_chat(*args, **kwargs):
    raise AssertionError("the LLM was called")


# The state for one request.
def request(text: str) -> dict:
    return {"messages": [HumanMessage(text)], "plan": [text], "agent_results": {},
            "turn_kind": "request"}


# Run the calendar agent on one request with fresh mock tools; returns (outcome, tools run).
def cancel(text: str):
    log = []
    out = calendar_run(request(text), no_chat, by_name(mock_calendar_tools(log, CALENDAR)),
                       6, NOW, CONFIG.calendar)
    return out, [c.tool for c in log]


def test_one_match_proposes_its_cancel_and_deletes_nothing():
    for text, event_id in (("Cancel my dentist appointment.", "dentist"),
                           ("Gym wala event cancel kar do.", "gym")):
        out, ran = cancel(text)
        refused = out["steps"][-1]
        assert refused["tool"] == "cancel_event" and refused["args"] == {"event_id": event_id}
        assert refused["result"]["needs_approval"] is True and ran == ["get_events"], text


def test_several_matches_and_none():
    out, _ = cancel("Cancel the standup.")
    assert out["lookup"]["ids"] == ["standup-mon", "standup-wed"] and len(out["steps"]) == 1
    out, _ = cancel("Cancel the haircut.")
    assert out["lookup"]["ids"] == [] and len(out["steps"]) == 1


def test_clear_tasks_proposes_every_delete():
    log = []
    out = productivity_run(request("Clear my tasks."), no_chat,
                           by_name(mock_productivity_tools(log, TASKS)), 6)
    assert [s["args"].get("task_id") for s in out["steps"][1:]] == [1, 2, 3]
    assert all(s["result"]["needs_approval"] is True for s in out["steps"][1:])
    assert [c.tool for c in log] == ["list_tasks"]


def test_task_clear_words_and_route():
    for text in ("Clear my tasks.", "Saare tasks hata do.", "Delete all my tasks"):
        assert asks_to_clear_tasks(text), text
    for text in ("Buy milk is on my tasks", "Clear my Saturday morning", "Cancel the gym"):
        assert not asks_to_clear_tasks(text), text
    plan = supervisor_node({"messages": [HumanMessage("Clear my tasks.")], "plan": []},
                           no_chat, ["calendar", "productivity"])
    assert plan["agent_queue"] == ["productivity"]


# delete_task is never offered to the model.
def test_model_is_never_offered_delete_task():
    seen = []

    # Record the schema the model is offered, then stop the run.
    def chat(messages, output_model=None, force_cloud=False):
        seen.append(str(output_model.model_json_schema()))
        raise RuntimeError("stop")

    try:
        productivity_run(request("Delete the milk task"), chat,
                         by_name(mock_productivity_tools([], TASKS)), 6)
    except RuntimeError:
        pass
    assert seen and "delete_task" not in seen[0] and "add_task" in seen[0]
