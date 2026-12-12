"""What a birthday message says (M2.9, the user's rules; code decides, no model call).

A birthday message holds the word "birthday". From it code reads:
  - the person: one word, the word right before "ka / ki / ke birthday" or
    "<name>'s birthday" ("Neha ka birthday", "Add Rohan's birthday", "Mere
    dost Amit ka birthday"); words that never name a person (my, mere,
    kiska, ...) are skipped. Known limit (the user's): names are one word, so
    "Neha Sharma ka birthday" reads "Sharma";
  - the date: a day and a month, in either order, with an optional year
    ("12 March", "2 December", "29 February", "March 12, 1995"); the time
    parser does not read day-and-month dates and is left unchanged;
  - for a question with no name, the range: this week / is hafte (today
    through Sunday), this month / is mahine, today / aaj, tomorrow / kal;
    none named: the next 30 days.
birthday_intent sorts the message by its kind (leo/language/turn_kind.py):
  - "offer": a statement with a name and a date (it never writes, M2.3c);
  - "save": a request with a name and a date;
  - "ask_date": a request with a name and no date (nothing is saved);
  - "delete": a request with a cancel word and a name;
  - "ask_name": a question with a name ("Neha ka birthday kab hai?");
  - "ask_range": a question with no name ("Is hafte kiska birthday hai?").
Anything else is None, and the message is handled as before ("Aaj mera mood
birthday jaisa hai." names nobody and no date; "Priya ka birthday dinner" is a
dinner, an event, because an event word follows "birthday"). A message with a
reminder word is a reminder first (M2.7): the supervisor and the calendar
agent check reminders before birthdays. The month words and the
range words were chosen after reading the BD set, so they are not blind.
"""

import re
from calendar import monthrange
from datetime import date, timedelta
from typing import NamedTuple

from leo.language.calendar_words import asks_to_cancel
from leo.language.event_offer import EVENT_WORDS
from leo.language.memory_words import words_of

MONTHS = {"january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3, "mar": 3,
          "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7,
          "august": 8, "aug": 8, "september": 9, "sep": 9, "sept": 9, "october": 10,
          "oct": 10, "november": 11, "nov": 11, "december": 12, "dec": 12}
LINKS = {"ka", "ki", "ke"}
# Words before "ka birthday" / "'s birthday" that never name a person.
NOT_NAME = {"my", "mera", "meri", "mere", "your", "tumhara", "tumhari", "aapka", "aapki",
            "uska", "uski", "iska", "iski", "his", "her", "their", "our", "hamara", "kiska",
            "kiski", "kiske", "kis", "whose", "who", "dost", "friend", "the", "a", "next",
            "this", "is", "aaj", "kal", "today", "tomorrow", "mood"}
MONTH_PATTERN = "|".join(sorted(MONTHS, key=len, reverse=True))
DAY_MONTH = re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?({MONTH_PATTERN})\b"
                       r"(?:,?\s+(\d{4}))?")
MONTH_DAY = re.compile(rf"\b({MONTH_PATTERN})\s+(\d{{1,2}})(?:st|nd|rd|th)?\b"
                       r"(?:,?\s+(\d{4}))?")
RANGES = {"is hafte": "week", "this week": "week", "is mahine": "month",
          "this month": "month", "aaj": "today", "today": "today", "kal": "tomorrow",
          "tomorrow": "tomorrow"}
DEFAULT_DAYS = 30  # a question that names no range looks this far ahead


class BirthdayDate(NamedTuple):
    """A birthday's day and month, and the year of birth when given."""

    day: int
    month: int
    year: int | None = None


class BirthdayIntent(NamedTuple):
    """What a birthday message asks: its kind, the person and the date (when given)."""

    kind: str
    name: str | None = None
    when: BirthdayDate | None = None


# True when the message is about a birthday itself: "birthday" not followed by
# an event word ("Priya ka birthday dinner" is a dinner, an event; M2.3c offers).
def mentions_birthday(text: str) -> bool:
    words = words_of(text)
    return any(word == "birthday" and (i + 1 == len(words) or words[i + 1] not in EVENT_WORDS)
               for i, word in enumerate(words))


# The person the message names, capitalized ("Neha"), or None.
def birthday_name(text: str) -> str | None:
    words = words_of(text)
    for i, word in enumerate(words):
        if word != "birthday" or i == 0:
            continue
        before = words[i - 1]
        if before.endswith("'s"):
            name = before.removesuffix("'s")
        elif before in LINKS and i >= 2:
            name = words[i - 2]
        else:
            continue
        if name.isalpha() and name not in NOT_NAME:
            return name.capitalize()
    return None


# A day number and month that exist (29 February is allowed: some years have it).
def valid_day(day: int, month: int) -> bool:
    return 1 <= month <= 12 and 1 <= day <= (29 if month == 2 else monthrange(2025, month)[1])


# The day and month (and year) the message gives, or None.
def birthday_date(text: str) -> BirthdayDate | None:
    low = text.lower()
    found = DAY_MONTH.search(low)
    if found:
        day, month, year = int(found[1]), MONTHS[found[2]], found[3]
    else:
        found = MONTH_DAY.search(low)
        if not found:
            return None
        day, month, year = int(found[2]), MONTHS[found[1]], found[3]
    if not valid_day(day, month):
        return None
    return BirthdayDate(day, month, int(year) if year else None)


# The range a question names: "week", "month", "today", "tomorrow" or "next" (none named).
def range_kind(text: str) -> str:
    joined = f" {' '.join(words_of(text))} "
    return next((RANGES[p] for p in RANGES if f" {p} " in joined), "next")


# The range a question names: (first day, last day), both included.
def question_range(text: str, today: date) -> tuple[date, date]:
    kind = range_kind(text)
    if kind == "week":
        return today, today + timedelta(days=6 - today.weekday())
    if kind == "month":
        return today, today.replace(day=monthrange(today.year, today.month)[1])
    if kind == "today":
        return today, today
    if kind == "tomorrow":
        return today + timedelta(days=1), today + timedelta(days=1)
    return today, today + timedelta(days=DEFAULT_DAYS)


# What a birthday message asks (see the module note), or None. `kind` is the
# message's turn kind (request, question or statement).
def birthday_intent(text: str, kind: str | None) -> BirthdayIntent | None:
    if not mentions_birthday(text):
        return None
    name, when = birthday_name(text), birthday_date(text)
    if kind == "question":
        return BirthdayIntent("ask_name", name) if name else BirthdayIntent("ask_range")
    if name is None:
        return None
    if kind == "request":
        if asks_to_cancel(text):
            return BirthdayIntent("delete", name)
        return BirthdayIntent("save", name, when) if when else BirthdayIntent("ask_date", name)
    if kind == "statement" and when is not None:
        return BirthdayIntent("offer", name, when)
    return None
