"""Tests for the reminder tools (M2.7): real SQLite on a temp database, and the mock."""

from datetime import datetime

import pytest
from pydantic import ValidationError

from leo.memory.store import open_db
from leo.tools.base import Tier, ToolCall, ToolError
from leo.tools.mock.reminders import mock_reminder_tools
from leo.tools.real.reminders import real_reminder_tools
from leo.tools.registry import ApprovalRequiredError, by_name, call_tool

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")


# The real tools on a fresh temporary database, with a fixed clock.
def real(tmp_path, added=None, log=None):
    return by_name(real_reminder_tools(open_db(tmp_path / "leo.db"), now=lambda: NOW,
                                       on_set=added, log=log))


# Tiers: set 🟡, list 🟢 read-only, delete 🔴; mock and real agree.
def test_tiers(tmp_path):
    for tools in (real(tmp_path), by_name(mock_reminder_tools([]))):
        assert tools["set_reminder"].tier is Tier.NOTIFY
        assert tools["list_reminders"].tier is Tier.SAFE and tools["list_reminders"].read_only
        assert tools["delete_reminder"].tier is Tier.CONFIRM
        assert not tools["set_reminder"].read_only


# set saves the row in IST, hands it to the scheduler, and list returns it.
def test_set_and_list(tmp_path):
    added, log = [], []
    tools = real(tmp_path, added.append, log)
    first = call_tool(tools, "set_reminder", {"text": "dawai", "due": "2026-12-01T08:00:00"})
    second = call_tool(tools, "set_reminder",
                       {"text": "check-in", "due": "2026-11-30T07:30:00+00:00"})
    assert first["due"] == "2026-12-01T08:00:00+05:30"
    assert second["due"] == "2026-11-30T13:00:00+05:30"
    assert added == [first, second]
    listed = call_tool(tools, "list_reminders", {})
    assert [r["text"] for r in listed] == ["check-in", "dawai"]  # soonest first
    assert [c.tool for c in log] == ["set_reminder", "set_reminder", "list_reminders"]


# A due time already passed is refused and nothing is saved.
def test_past_due_refused(tmp_path):
    tools = real(tmp_path)
    with pytest.raises(ToolError):
        call_tool(tools, "set_reminder", {"text": "x", "due": "2026-11-30T08:59:00+05:30"})
    assert call_tool(tools, "list_reminders", {}) == []


# delete is refused without approval and removes the row with it.
def test_delete_needs_approval(tmp_path):
    tools = real(tmp_path)
    made = call_tool(tools, "set_reminder", {"text": "check-in",
                                             "due": "2026-11-30T13:00:00+05:30"})
    with pytest.raises(ApprovalRequiredError):
        call_tool(tools, "delete_reminder", {"reminder_id": made["id"]})
    assert len(call_tool(tools, "list_reminders", {})) == 1
    gone = call_tool(tools, "delete_reminder", {"reminder_id": made["id"]}, approved=True)
    assert gone["text"] == "check-in"
    assert call_tool(tools, "list_reminders", {}) == []
    with pytest.raises(ToolError):
        call_tool(tools, "delete_reminder", {"reminder_id": made["id"]}, approved=True)


# The model may not slip "approved" into the arguments.
def test_unknown_keys_refused(tmp_path):
    with pytest.raises(ValidationError):
        call_tool(real(tmp_path), "delete_reminder", {"reminder_id": 1, "approved": True})


# The mock keeps its reminders for its own life and logs every call.
def test_mock(tmp_path):
    log: list[ToolCall] = []
    tools = by_name(mock_reminder_tools(log, [{"id": 4, "text": "dawai",
                                               "due": "2026-12-01T08:00:00+05:30"}]))
    made = call_tool(tools, "set_reminder", {"text": "a", "due": "2026-11-30T13:00:00+05:30"})
    assert made["id"] == 5
    assert [r["text"] for r in call_tool(tools, "list_reminders", {})] == ["a", "dawai"]
    call_tool(tools, "delete_reminder", {"reminder_id": 4}, approved=True)
    assert [r["text"] for r in call_tool(tools, "list_reminders", {})] == ["a"]
    assert [c.tool for c in log][-1] == "list_reminders"
