"""Tests for time scoring v2 (evals/time_match.py) and its M2.6 information table."""

from evals.time_match import clock_times, item_has_time, item_segment
from evals.time_match_m2_6 import name_time_pairs


# Every common way of writing a time is read; bare numbers and dates are not.
def test_clock_times_formats():
    assert clock_times("1:00 pm") == [[13 * 60]]
    assert clock_times("1 pm") == [[13 * 60]]
    assert clock_times("13:00") == [[13 * 60]]
    assert clock_times("8:00 a.m.") == [[8 * 60]]
    assert clock_times("12 am") == [[0]]
    assert clock_times("1 baje") == [[60, 13 * 60]]
    assert clock_times("Tue 1 Dec, 2 reminders") == []


# A range gives only its start, which takes the end's am/pm.
def test_range_gives_start():
    assert clock_times("4:00-5:00 pm") == [[16 * 60]]
    assert clock_times("10 to 11 am") == [[10 * 60]]


# The segment runs from the name to the next listed name.
def test_item_segment():
    text = "Dentist 4:00-5:00 pm, Meeting 5:00-6:00 pm."
    assert item_segment(text, "dentist", ["Dentist", "Meeting"]) == "Dentist 4:00-5:00 pm, "
    assert item_segment(text, "Meeting", ["Dentist", "Meeting"]) == "Meeting 5:00-6:00 pm."
    assert item_segment(text, "Gym", ["Gym"]) is None


# R08: the Meeting may not take its time from the Dentist's range.
def test_r08_time_from_other_item_does_not_count():
    names = ["Dentist", "Meeting"]
    wrong = "'Dentist' (4:00-5:00 pm), 'Meeting' (6:00-7:00 pm)."
    assert not item_has_time(wrong, "Meeting", names, "17:00")
    right = "'Dentist' (4:00-5:00 pm), 'Meeting' (5:00-6:00 pm)."
    assert item_has_time(right, "Meeting", names, "17:00")
    assert item_has_time(right, "Dentist", names, "16:00")


# M06-like replies: each reminder with its own time, in any format.
def test_reminder_list_reply():
    names = ["check-in", "dawai"]
    reply = "Your reminders: check-in, Mon 30 Nov, 1:00 pm; dawai, Tue 1 Dec, 8:00 am."
    assert item_has_time(reply, "check-in", names, "13:00")
    assert item_has_time(reply, "dawai", names, "08:00")
    swapped = "Your reminders: check-in, 8:00 am; dawai, 1:00 pm."
    assert not item_has_time(swapped, "check-in", names, "13:00")


# reply_names lists from the M2.6 set pair each time with the name before it.
def test_name_time_pairs():
    assert name_time_pairs(["Meeting", "5:00 pm"]) == [("Meeting", "17:00")]
    assert name_time_pairs(["Mon 30 Nov", "Mon 7 Dec"]) == []
