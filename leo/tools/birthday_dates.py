"""Birthday dates and their reminder times (M2.9, the user's rules).

  - a birthday's date in a year: its own day, except 29 February, which is on
    28 February in a year that has no 29 February (rule 6);
  - the next occurrence: this year's, or next year's once it has passed;
  - its two reminders: the day before at birthdays.eve_time and on the day at
    birthdays.day_time (config.yaml), both IST;
  - "12 March" in replies.
"""

from calendar import isleap
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from leo.config import load_config

ZONE = ZoneInfo(load_config().language.timezone)
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]


# The birthday's date in `year` (29 February -> 28 February in a non-leap year).
def in_year(day: int, month: int, year: int) -> date:
    if month == 2 and day == 29 and not isleap(year):
        return date(year, 2, 28)
    return date(year, month, day)


# The first occurrence on or after `today`.
def next_occurrence(day: int, month: int, today: date) -> date:
    this_year = in_year(day, month, today.year)
    return this_year if this_year >= today else in_year(day, month, today.year + 1)


# The occurrence after `occurrence` (next year's).
def following(day: int, month: int, occurrence: date) -> date:
    return in_year(day, month, occurrence.year + 1)


# The two reminder times of one occurrence: [("eve", datetime), ("day", datetime)].
def reminder_times(occurrence: date, eve: time, day: time) -> list[tuple[str, datetime]]:
    return [("eve", datetime.combine(occurrence - timedelta(days=1), eve, ZONE)),
            ("day", datetime.combine(occurrence, day, ZONE))]


# "12 March" (the saved day and month, as the user said it).
def say_birthday(day: int, month: int) -> str:
    return f"{day} {MONTH_NAMES[month - 1]}"
