"""Tests for reminder and timer words and the reminder's text (leo/language/reminder_words.py)."""

import pytest

from leo.graph.supervisor import code_planned
from leo.language.reminder_words import asks_reminder, asks_timer, reminder_text

AGENTS = ["productivity", "research", "calendar"]


# Reminder words in both languages; "yaad hai" (I remember) is not one.
@pytest.mark.parametrize("text, reminder, timer", [
    ("Remind me to call mom at 5 pm.", True, False),
    ("Dawai ka reminder laga do.", True, False),
    ("Kal yaad dilana ki bill bharna hai.", True, False),
    ("What reminders do I have?", True, False),
    ("Set a 10 minute timer.", False, True),
    ("Timer ka reminder set karo.", True, False),  # a reminder word wins
    ("Mujhe yaad hai ki woh aaya tha.", False, False),
    ("Add milk to my tasks.", False, False),
])
def test_reminder_and_timer_words(text, reminder, timer):
    assert asks_reminder(text) is reminder
    assert asks_timer(text) is timer


# The text comes from each wording, with the time words taken out.
@pytest.mark.parametrize("text, expected", [
    ("Remind me to water the plants in 2 hours.", "water the plants"),
    ("Remind me tomorrow at 7:30 am to call Ravi.", "call Ravi"),
    ("Remind me about the meeting on Friday.", "the meeting"),
    ("Shaam 6 baje yaad dilana ki doodh lena hai.", "doodh lena hai"),
    ("Gas bill ka reminder kal 10 baje set kar do.", "Gas bill"),
    ("Set a reminder for the car service at 4 pm.", "the car service"),
    ("Remind me at 9 pm.", None),
    ("What reminders do I have?", None),
])
def test_reminder_text(text, expected):
    assert reminder_text(text) == expected


# The supervisor plans reminders to the calendar and timers to productivity, by code.
def test_code_planned():
    assert code_planned("Remind me to stretch at 8 am.", AGENTS)[0] == "calendar"
    assert code_planned("Start a 5 minute timer.", AGENTS)[0] == "productivity"
    assert code_planned("Add milk to my tasks.", AGENTS) is None
    assert code_planned("Remind me at 8 am.", ["productivity"]) is None
