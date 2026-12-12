"""The real birthday tools (M2.9) on a throwaway Radicale and a temporary database.

Saving writes the contact, one Leo-marked yearly series and the next
occurrence's two reminders; a second save of the name creates nothing; a
delete removes all three; a series without the Leo mark is never touched.
"""

from datetime import datetime

import caldav
import pytest
from pydantic import ValidationError

from evals.radicale_seed import stored
from evals.radicale_server import TEST_PASSWORD, TEST_USER
from leo.config import load_config
from leo.memory.store import open_db
from leo.tools.real.birthdays import real_birthday_tools
from leo.tools.real.calendar_server import calendar_server
from leo.tools.registry import ApprovalRequiredError, by_name, call_tool

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")
CFG = load_config().birthdays


# The birthday tools on the server and tmp_path, with hooks recorded in `seen`.
def tools_on(server, tmp_path, now=NOW):
    seen = {"set": [], "deleted": []}
    dav = calendar_server(server.settings(), TEST_USER, TEST_PASSWORD, caldav.DAVClient)
    tools = by_name(real_birthday_tools(dav, open_db(tmp_path / "leo.db"), CFG, lambda: now,
                                        on_set=seen["set"].append,
                                        on_delete=seen["deleted"].append))
    return tools, seen


# The unfired reminders on the database, as (text, due).
def reminders(tmp_path) -> list[tuple]:
    rows = open_db(tmp_path / "leo.db").execute(
        "SELECT text, due_at FROM reminders WHERE claimed_at IS NULL ORDER BY due_at").fetchall()
    return [tuple(r) for r in rows]


# A save writes one marked series, the contact and two reminders (hooks told).
def test_save(fresh_calendar, tmp_path):
    server = fresh_calendar()
    tools, seen = tools_on(server, tmp_path)
    result = call_tool(tools, "save_birthday", {"name": "Neha", "day": 12, "month": 3})
    objects = stored(server)
    assert list(objects) == ["leo-birthday-neha@leo"]
    text = objects["leo-birthday-neha@leo"]
    assert "RRULE:FREQ=YEARLY;BYMONTHDAY=12;BYMONTH=3" in text and "X-LEO-KIND:birthday" in text
    assert reminders(tmp_path) == [("Neha's birthday is tomorrow", "2027-03-11T20:00:00+05:30"),
                                   ("Neha's birthday is today", "2027-03-12T08:00:00+05:30")]
    assert len(seen["set"]) == 2 and result["today"] is False


# The same name again (any case) creates nothing.
def test_second_save_refused(fresh_calendar, tmp_path):
    server = fresh_calendar()
    tools, _ = tools_on(server, tmp_path)
    call_tool(tools, "save_birthday", {"name": "Neha", "day": 12, "month": 3})
    with pytest.raises(Exception, match="already saved"):
        call_tool(tools, "save_birthday", {"name": "neha", "day": 15, "month": 3})
    assert len(stored(server)) == 1 and len(reminders(tmp_path)) == 2


# Saved on the day after its morning reminder: next year's pair, and "today".
def test_today_after_both_reminders(fresh_calendar, tmp_path):
    server = fresh_calendar()
    tools, _ = tools_on(server, tmp_path, now=NOW.replace(hour=10))
    result = call_tool(tools, "save_birthday", {"name": "Ravi", "day": 30, "month": 11})
    assert result["today"] is True
    assert [due for _, due in reminders(tmp_path)] == ["2027-11-29T20:00:00+05:30",
                                                       "2027-11-30T08:00:00+05:30"]


# Delete is 🔴; with approval it removes series, contact and reminders together.
def test_delete(fresh_calendar, tmp_path):
    server = fresh_calendar()
    tools, seen = tools_on(server, tmp_path)
    saved = call_tool(tools, "save_birthday", {"name": "Neha", "day": 12, "month": 3})
    with pytest.raises(ApprovalRequiredError):
        call_tool(tools, "delete_birthday", {"contact_id": saved["contact_id"]})
    call_tool(tools, "delete_birthday", {"contact_id": saved["contact_id"]}, approved=True)
    assert stored(server) == {} and reminders(tmp_path) == [] and len(seen["deleted"]) == 2
    assert call_tool(tools, "list_birthdays", {}) == []


# A change rewrites the same series and replaces the reminders (after approval).
def test_change(fresh_calendar, tmp_path):
    server = fresh_calendar()
    tools, _ = tools_on(server, tmp_path)
    saved = call_tool(tools, "save_birthday", {"name": "Neha", "day": 12, "month": 3})
    call_tool(tools, "change_birthday", {"contact_id": saved["contact_id"], "day": 15,
                                         "month": 3}, approved=True)
    objects = stored(server)
    assert list(objects) == ["leo-birthday-neha@leo"] and "BYMONTHDAY=15" in objects[
        "leo-birthday-neha@leo"]
    assert [due for _, due in reminders(tmp_path)] == ["2027-03-14T20:00:00+05:30",
                                                       "2027-03-15T08:00:00+05:30"]


# An object with the uid but no Leo mark is refused, not deleted.
def test_unmarked_series_not_touched(fresh_calendar, tmp_path):
    server = fresh_calendar([{"uid": "leo-birthday-mom@leo", "title": "Mom's birthday",
                              "all_day": "2026-12-04", "rrule": "FREQ=YEARLY"}])
    tools, _ = tools_on(server, tmp_path)
    with pytest.raises(Exception, match="not supported"):
        call_tool(tools, "save_birthday", {"name": "Mom", "day": 4, "month": 12})
    assert list(stored(server)) == ["leo-birthday-mom@leo"]
    assert call_tool(tools, "list_birthdays", {}) == []


# An impossible day never reaches the tool.
def test_bad_day(fresh_calendar, tmp_path):
    tools, _ = tools_on(fresh_calendar(), tmp_path)
    with pytest.raises(ValidationError):
        call_tool(tools, "save_birthday", {"name": "Neha", "day": 31, "month": 4})
