"""Leo's Radicale calendar tools on a throwaway Radicale server (M2.6, the user's rule 6).

The server runs on a temporary folder and a free 127.0.0.1 port (tests/conftest.py);
it is never the real calendar. Server state is read back with the check's own
CalDAV client (evals/radicale_seed.py), not with Leo's code.
"""

import logging
import time

import pytest
from pydantic import ValidationError

from evals.radicale_seed import event_fields, stored
from evals.radicale_server import TEST_PASSWORD, TEST_USER, Server, free_port
from leo.tools.base import NotSupported, ToolError, Unreachable
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.real.calendar import radicale_calendar_tools
from leo.tools.registry import by_name, call_tool

SEED = [
    {"uid": "dentist", "title": "Dentist", "start": "2026-12-01T16:00:00+05:30",
     "end": "2026-12-01T17:00:00+05:30"},
    {"uid": "gym", "title": "Gym", "start": "2026-12-03T07:00:00+05:30",
     "end": "2026-12-03T08:00:00+05:30"},
    {"uid": "standup", "title": "Team standup", "start": "2026-11-30T10:00:00+05:30",
     "end": "2026-11-30T10:30:00+05:30", "rrule": "FREQ=WEEKLY;BYDAY=MO"},
    {"uid": "birthday", "title": "Mom's birthday", "all_day": "2026-12-04"},
]
TWO_WEEKS = {"start": "2026-11-30T09:00:00+05:30", "end": "2026-12-14T09:00:00+05:30"}
NEW_TIME = {"start": "2026-12-01T18:00:00+05:30", "end": "2026-12-01T19:00:00+05:30"}


# Leo's tools on the server (or on other settings), with their call log.
def tools_on(server: Server, password: str = TEST_PASSWORD, settings=None):
    log: list = []
    tools = radicale_calendar_tools(settings or server.settings(), TEST_USER, password, log)
    return by_name(tools), log


# Same names, tiers, read-only marks and argument models as the mock calendar.
def test_tools_match_the_mock_interface(radicale):
    real, _ = tools_on(radicale)
    mock = by_name(mock_calendar_tools([]))
    assert list(real) == list(mock)
    for name in mock:
        assert (real[name].tier, real[name].read_only, real[name].args_model) == (
            mock[name].tier, mock[name].read_only, mock[name].args_model)


# A created event is stored in Asia/Kolkata and read back in IST.
def test_create_then_read_back_in_ist(fresh_calendar):
    server = fresh_calendar()
    tools, log = tools_on(server)
    made = call_tool(tools, "create_event", {"title": "Meeting", **NEW_TIME})
    text = stored(server)[made["id"]]
    assert "DTSTART;TZID=Asia/Kolkata:20261201T180000" in text and "BEGIN:VTIMEZONE" in text
    [event] = call_tool(tools, "get_events", NEW_TIME)
    assert (event["title"], event["start"], event["end"]) == (
        "Meeting", NEW_TIME["start"], NEW_TIME["end"])
    assert [c.tool for c in log] == ["create_event", "get_events"]


# A weekly series is expanded: one entry per occurrence, own ids, marked recurring.
def test_weekly_series_expands_to_its_occurrences(fresh_calendar):
    tools, _ = tools_on(fresh_calendar(SEED))
    standups = [e for e in call_tool(tools, "get_events", TWO_WEEKS)
                if e["title"] == "Team standup"]
    assert [e["start"] for e in standups] == ["2026-11-30T10:00:00+05:30",
                                              "2026-12-07T10:00:00+05:30"]
    assert len({e["id"] for e in standups}) == 2 and all(e["recurring"] for e in standups)


# An all-day event stays all-day: whole day, no 00:00 event, and it blocks no free time.
def test_all_day_stays_all_day_and_blocks_no_free_time(fresh_calendar):
    tools, _ = tools_on(fresh_calendar(SEED))
    friday = {"start": "2026-12-04T00:00:00+05:30", "end": "2026-12-05T00:00:00+05:30"}
    [birthday] = call_tool(tools, "get_events", friday)
    assert birthday["all_day"] is True and birthday["start"] == friday["start"]
    waking = {"start": "2026-12-04T06:00:00+05:30", "end": "2026-12-04T23:00:00+05:30"}
    gap, all_day = call_tool(tools, "find_free_slots", waking)
    assert gap == waking and all_day["title"] == "Mom's birthday" and all_day["all_day"]


# A move keeps the UID and adds nothing; a cancel deletes; nothing else changes.
def test_move_keeps_the_uid_and_cancel_deletes(fresh_calendar):
    server = fresh_calendar(SEED)
    tools, _ = tools_on(server)
    before = stored(server)
    moved = call_tool(tools, "move_event", {"event_id": "dentist", **NEW_TIME})
    after = stored(server)
    assert moved["id"] == "dentist" and set(after) == set(before)
    assert event_fields(after["dentist"])[1].isoformat() == NEW_TIME["start"]
    assert all(after[u] == before[u] for u in before if u != "dentist")
    assert call_tool(tools, "cancel_event", {"event_id": "gym"}, approved=True) == {
        "cancelled": "gym"}
    assert set(stored(server)) == set(before) - {"gym"}


# Any move or cancel of the series or one occurrence is refused; the server is unchanged.
def test_repeating_event_is_never_written(fresh_calendar):
    server = fresh_calendar(SEED)
    tools, log = tools_on(server)
    occurrence = next(e["id"] for e in call_tool(tools, "get_events", TWO_WEEKS)
                      if e.get("recurring"))
    before = stored(server)
    for event_id in ("standup", occurrence):
        with pytest.raises(NotSupported):
            call_tool(tools, "move_event", {"event_id": event_id, **NEW_TIME})
        with pytest.raises(NotSupported):
            call_tool(tools, "cancel_event", {"event_id": event_id}, approved=True)
    assert stored(server) == before and [c.tool for c in log] == ["get_events"]


# A move of an all-day event is refused (it would become a 00:00 event).
def test_all_day_move_is_refused(fresh_calendar):
    server = fresh_calendar(SEED)
    tools, _ = tools_on(server)
    before = stored(server)
    with pytest.raises(NotSupported) as refused:
        call_tool(tools, "move_event", {"event_id": "birthday", **NEW_TIME})
    assert refused.value.what == "all_day" and stored(server) == before


# An unknown id is an ordinary tool error, not "unreachable".
def test_unknown_id_is_a_tool_error(fresh_calendar):
    tools, _ = tools_on(fresh_calendar(SEED))
    with pytest.raises(ToolError) as refused:
        call_tool(tools, "cancel_event", {"event_id": "no-such"}, approved=True)
    assert not isinstance(refused.value, Unreachable)


# Nothing listening: Unreachable within the timeout, the reason logged.
def test_closed_port_is_unreachable_and_logged(radicale, caplog):
    closed = Server(folder=radicale.folder, port=free_port()).settings(timeout_s=2)
    tools, log = tools_on(radicale, settings=closed)
    started = time.monotonic()
    with caplog.at_level(logging.WARNING, logger="leo.calendar"), pytest.raises(Unreachable) as e:
        call_tool(tools, "get_events", TWO_WEEKS)
    assert time.monotonic() - started < 15 and log == []
    assert e.value.reason in ("refused", "timeout")
    assert f"calendar unreachable ({e.value.reason})" in caplog.text


# A wrong password counts as unreachable too, with the reason "auth".
def test_wrong_password_is_unreachable_with_reason_auth(fresh_calendar, caplog):
    tools, _ = tools_on(fresh_calendar(), password="wrong")
    with caplog.at_level(logging.WARNING, logger="leo.calendar"), pytest.raises(Unreachable) as e:
        call_tool(tools, "get_events", TWO_WEEKS)
    assert e.value.reason == "auth" and "calendar unreachable (auth)" in caplog.text
    assert TEST_PASSWORD not in caplog.text and "wrong" not in caplog.text


# The argument models are the mock's: an end before its start is refused before any call.
def test_bad_arguments_never_reach_the_server(fresh_calendar):
    tools, log = tools_on(fresh_calendar())
    with pytest.raises(ValidationError):
        call_tool(tools, "create_event", {"title": "x", "start": NEW_TIME["end"],
                                          "end": NEW_TIME["start"]})
    assert log == []
