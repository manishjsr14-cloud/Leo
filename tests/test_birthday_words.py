"""Tests for leo/language/birthday_words.py (M2.9): names, dates, ranges, intents."""

from datetime import date

from leo.language.birthday_words import (
    birthday_date,
    birthday_intent,
    birthday_name,
    question_range,
    range_kind,
)
from leo.language.turn_kind import turn_kind


# The intent of a message, read with its own turn kind.
def intent(text: str):
    return birthday_intent(text, turn_kind(text))


# The name is the word before "ka birthday" or "'s birthday"; my/mere/dost are skipped.
def test_names():
    assert birthday_name("Neha ka birthday 12 March hai.") == "Neha"
    assert birthday_name("Add Rohan's birthday on 2 December to my calendar.") == "Rohan"
    assert birthday_name("Mere dost Amit ka birthday 29 February ko hai.") == "Amit"
    assert birthday_name("Is hafte kiska birthday hai?") is None
    assert birthday_name("Aaj mera mood birthday jaisa hai.") is None


# Day and month in either order, with an optional year; impossible days are refused.
def test_dates():
    assert tuple(birthday_date("Neha ka birthday 12 March hai.")) == (12, 3, None)
    assert tuple(birthday_date("on 2 December")) == (2, 12, None)
    assert tuple(birthday_date("29 February ko")) == (29, 2, None)
    assert tuple(birthday_date("born March 12, 1995")) == (12, 3, 1995)
    assert birthday_date("31 April") is None and birthday_date("30 February") is None
    assert birthday_date("Aaj mera mood birthday jaisa hai.") is None


# The BD set's lines get the intents of the user's rules; the mood line gets none.
def test_intents():
    assert intent("Neha ka birthday 12 March hai.").kind == "offer"
    assert intent("Add Rohan's birthday on 2 December to my calendar.").kind == "save"
    assert intent("Neha ka birthday kab hai?").kind == "ask_name"
    assert intent("Is hafte kiska birthday hai?").kind == "ask_range"
    assert intent("Neha ka birthday hata do.").kind == "delete"
    assert intent("Add Neha's birthday.").kind == "ask_date"
    assert intent("Aaj mera mood birthday jaisa hai.") is None


# "birthday" followed by an event word is the event, not a birthday (dry run).
def test_birthday_dinner_is_an_event():
    assert intent("25 November ko shaam 6 baje Priya ka birthday dinner hai, "
                  "calendar mein daal do.") is None


# This week is today through Sunday; no range named is the next 30 days.
def test_ranges():
    monday = date(2026, 11, 30)
    assert question_range("Is hafte kiska birthday hai?", monday) == (monday, date(2026, 12, 6))
    assert range_kind("Kiska birthday hai?") == "next"
    assert question_range("Kal kiska birthday hai?", monday) == (date(2026, 12, 1),) * 2
