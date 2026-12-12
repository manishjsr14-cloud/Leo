"""Tests for the birthday series text in leo/tools/real/calendar_ics.py (M2.9)."""

from datetime import date, datetime

from icalendar import Calendar

from leo.tools.real.calendar_ics import birthday_ics, is_leo_birthday, new_event_ics


# The one VEVENT of an iCalendar text.
def vevent(text: str):
    return next(iter(Calendar.from_ical(text).walk("VEVENT")))


# A yearly all-day series on the day, marked as a Leo birthday with its contact.
def test_series():
    event = vevent(birthday_ics("leo-birthday-neha@leo", "Neha", 12, 3, date(2027, 3, 12), 1))
    assert str(event["summary"]) == "Neha's birthday"
    assert event.decoded("dtstart") == date(2027, 3, 12)
    rule = event["rrule"]
    assert rule["FREQ"] == ["YEARLY"] and rule["BYMONTH"] == [3] and rule["BYMONTHDAY"] == [12]
    assert str(event["x-leo-kind"]) == "birthday" and str(event["x-leo-contact"]) == "1"


# 29 February repeats on February's last day.
def test_leap_day_rule():
    event = vevent(birthday_ics("u", "Amit", 29, 2, date(2027, 2, 28), 3))
    assert event["rrule"]["BYMONTHDAY"] == [-1]


# Only a marked object is a Leo birthday.
def test_mark():
    assert is_leo_birthday(birthday_ics("u", "Neha", 12, 3, date(2027, 3, 12), 1))
    start = datetime.fromisoformat("2026-12-04T10:00:00+05:30")
    _, plain = new_event_ics("Mom's birthday", start, start.replace(hour=11))
    assert not is_leo_birthday(plain)
