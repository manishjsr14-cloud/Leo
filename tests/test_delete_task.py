"""Tests for delete_task (M2.5, a red tool): real on a temporary SQLite file, and the mock."""

import pytest

from leo.memory.store import open_db
from leo.tools.base import ToolError
from leo.tools.mock.productivity import mock_productivity_tools
from leo.tools.real.productivity import real_productivity_tools
from leo.tools.registry import ApprovalRequiredError, by_name, call_tool

PLUMBER = {"id": 7, "title": "Call plumber", "done": False}


def test_real_delete_needs_approval_then_deletes_one_row(tmp_path):
    conn = open_db(tmp_path / "leo.db")
    tools = by_name(real_productivity_tools(conn))
    for title in ("milk", "bread"):
        call_tool(tools, "add_task", {"title": title})
    with pytest.raises(ApprovalRequiredError):
        call_tool(tools, "delete_task", {"task_id": 1})
    assert len(call_tool(tools, "list_tasks", {})) == 2
    assert call_tool(tools, "delete_task", {"task_id": 1}, approved=True) == {
        "deleted": 1, "title": "milk"}
    assert [t["title"] for t in call_tool(tools, "list_tasks", {})] == ["bread"]
    with pytest.raises(ToolError):
        call_tool(tools, "delete_task", {"task_id": 1}, approved=True)
    conn.close()


def test_mock_uses_the_given_tasks_and_logs_only_approved_deletes():
    log = []
    tools = by_name(mock_productivity_tools(log, [PLUMBER]))
    assert call_tool(tools, "list_tasks", {}) == [PLUMBER]
    with pytest.raises(ApprovalRequiredError):
        call_tool(tools, "delete_task", {"task_id": 7})
    assert [c.tool for c in log] == ["list_tasks"]
    call_tool(tools, "delete_task", {"task_id": 7}, approved=True)
    assert log[-1].tool == "delete_task"
    assert log[-1].result == {"deleted": 7, "title": "Call plumber"}
