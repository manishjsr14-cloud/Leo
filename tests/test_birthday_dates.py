"""Tests for leo/tools/birthday_dates.py (M2.9): occurrences, 29 February, reminder times."""

from datetime import date, time

from leo.tools.birthday_dates import (
    in_year,
    next_occurrence,
    reminder_times,
    say_birthday,
)


# 29 February is on 28 February in a non-leap year and on 29 February in a leap year.
def test_leap_day():
    assert in_year(29, 2, 2027) == date(2027, 2, 28)
    assert in_year(29, 2, 2028) == date(2028, 2, 29)


# The next occurrence is this year's until it has passed; today counts.
def test_next_occurrence():
    today = date(2026, 11, 30)
    assert next_occurrence(2, 12, today) == date(2026, 12, 2)
    assert next_occurrence(12, 3, today) == date(2027, 3, 12)
    assert next_occurrence(30, 11, today) == today


# The day before at the eve time, the day at the morning time, IST.
def test_reminder_times():
    times = reminder_times(date(2027, 3, 12), time(20), time(8))
    assert [(k, t.isoformat()) for k, t in times] == [
        ("eve", "2027-03-11T20:00:00+05:30"), ("day", "2027-03-12T08:00:00+05:30")]
    assert say_birthday(12, 3) == "12 March"
