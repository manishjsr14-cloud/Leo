"""Reminders through Leo's graph (M2.7): mock calendar and tasks, the real reminder
tools on a temporary database, a scripted model, and a clock the test sets."""

from evals.time_match import item_has_time
from leo.graph.assemble import leo_graph
from leo.memory.audit import audit_writer
from leo.memory.checkpoints import open_checkpointer
from leo.memory.store import open_db
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.mock.productivity import mock_productivity_tools
from leo.tools.mock.research import mock_research_tools
from leo.tools.real.reminders import real_reminder_tools
from leo.tools.registry import by_name, call_tool
from tests.approval_fakes import CONFIG, NOW, ScriptChat, pending, say

WRITES = {"set_reminder", "delete_reminder", "start_timer", "create_event", "add_task"}


# Leo's graph with the real reminder tools on tmp_path; returns (graph, log, chat, reminders).
def reminder_graph(tmp_path, clock=None):
    clock = clock or [NOW]
    log, chat = [], ScriptChat({})
    reminders = by_name(real_reminder_tools(open_db(tmp_path / "leo.db"),
                                            now=lambda: clock[0], log=log))
    tools = {"calendar": by_name(mock_calendar_tools(log, [])),
             "productivity": by_name(mock_productivity_tools(log)),
             "research": by_name(mock_research_tools(log)), "reminders": reminders}
    graph = leo_graph(chat, tools, CONFIG, now=lambda: clock[0],
                      checkpointer=open_checkpointer(open_db(tmp_path / "leo.db")),
                      audit=audit_writer(open_db(tmp_path / "leo.db"), now=lambda: clock[0]))
    return graph, log, chat, reminders


# A reminder request sets a reminder, never a timer, with the parser's time; no model call.
def test_reminder_not_timer(tmp_path):
    graph, log, chat, _ = reminder_graph(tmp_path)
    reply, calls, _ = say(graph, log, chat, "Check-in ka reminder 1 baje set karo.")
    assert [c[0] for c in calls] == ["set_reminder"]
    assert calls[0][1]["due"] == "2026-11-30T13:00:00+05:30"
    assert calls[0][1]["text"].lower() == "check-in"
    assert "Mon 30 Nov" in reply and "SupervisorPlan" not in chat.calls


# No time: no write, and the reply asks when.
def test_no_time_asks_when(tmp_path):
    graph, log, chat, _ = reminder_graph(tmp_path)
    reply, calls, _ = say(graph, log, chat, "Remind me about the dentist.")
    assert not [c for c in calls if c[0] in WRITES]
    assert reply.startswith("When should I remind you about 'the dentist'?")


# A time already past today is tomorrow's, and the reply names the date.
def test_past_time_is_tomorrow(tmp_path):
    graph, log, chat, _ = reminder_graph(tmp_path)
    reply, calls, _ = say(graph, log, chat, "Remind me at 8 am to stretch.")
    assert calls[0][1]["due"] == "2026-12-01T08:00:00+05:30"
    assert "Tue 1 Dec" in reply


# The list names each reminder with its own time.
def test_list_each_with_its_time(tmp_path):
    graph, log, chat, reminders = reminder_graph(tmp_path)
    call_tool(reminders, "set_reminder", {"text": "check-in", "due": "2026-11-30T13:00:00+05:30"})
    call_tool(reminders, "set_reminder", {"text": "dawai", "due": "2026-12-01T08:00:00+05:30"})
    reply, calls, llm = say(graph, log, chat, "What reminders do I have?")
    assert [c[0] for c in calls] == ["list_reminders"] and llm == 0
    names = ["check-in", "dawai"]
    assert item_has_time(reply, "check-in", names, "13:00")
    assert item_has_time(reply, "dawai", names, "08:00")


# A cancel asks first and removes nothing; only "haan" removes it.
def test_cancel_needs_yes(tmp_path):
    graph, log, chat, reminders = reminder_graph(tmp_path)
    call_tool(reminders, "set_reminder", {"text": "check-in", "due": "2026-11-30T13:00:00+05:30"})
    reply, calls, _ = say(graph, log, chat, "Cancel the check-in reminder.")
    assert "Should I remove the reminder 'check-in' (Mon 30 Nov, 1:00 pm)?" in reply
    assert len(call_tool(reminders, "list_reminders", {})) == 1
    assert pending(graph)["calls"][0]["tool"] == "delete_reminder"
    reply, calls, llm = say(graph, log, chat, "haan")
    assert [c[0] for c in calls] == ["delete_reminder"] and llm == 0
    assert call_tool(reminders, "list_reminders", {}) == []


# A "no" removes nothing.
def test_cancel_no_keeps_it(tmp_path):
    graph, log, chat, reminders = reminder_graph(tmp_path)
    call_tool(reminders, "set_reminder", {"text": "check-in", "due": "2026-11-30T13:00:00+05:30"})
    say(graph, log, chat, "Cancel the check-in reminder.")
    say(graph, log, chat, "nahi")
    assert len(call_tool(reminders, "list_reminders", {})) == 1


# A statement still never writes (M2.3c).
def test_statement_never_writes(tmp_path):
    graph, log, chat, _ = reminder_graph(tmp_path)
    _, calls, _ = say(graph, log, chat, "Mujhe kal 8 baje uthna hai.")
    assert not [c for c in calls if c[0] in WRITES]


# A timer goes to productivity by code and is never a reminder.
def test_timer_stays_timer(tmp_path):
    graph, log, chat, _ = reminder_graph(tmp_path)
    _, calls, _ = say(graph, log, chat, "Set a 10 minute timer.")
    assert "set_reminder" not in [c[0] for c in calls]
    assert "SupervisorPlan" not in chat.calls  # planned by code; the real run checks start_timer
