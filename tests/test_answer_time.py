"""Tests for reading an answer to Leo's "when?" questions (M2.7 follow-up).

The examples are the test author's own, apart from the check set's answers
("Kal 5 baje", "6 pm", "nahi, raat ko 1 baje", "7 baje", "haan", "nahi").
"""

from datetime import date, datetime, time

from leo.language.answer_time import answer_moment, is_time_answer

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")  # Monday


# Only time words, numbers, fillers and yes/no words, with a time in them.
def test_is_time_answer():
    for text in ("Kal 5 baje", "6 pm", "nahi, raat ko 1 baje", "7 baje", "at 4:30 pm",
                 "kal", "shaam ko", "saadhe saat baje", "in 20 minutes", "Friday 10 am"):
        assert is_time_answer(text), text
    for text in ("haan", "nahi", "Gym kab hai?", "5 baje gym hai kya", "", "ok theek hai",
                 "Remind me at 5"):
        assert not is_time_answer(text), text


# "kal" is tomorrow: these questions are about a coming time.
def test_kal_is_tomorrow():
    parsed = answer_moment("Kal 5 baje", NOW)
    assert (parsed.date, parsed.time, parsed.assumed_ampm) == (date(2026, 12, 1), time(17), True)


# No day word and the time passed today: tomorrow; not passed: today.
def test_today_or_tomorrow():
    assert answer_moment("8 am", NOW).date == date(2026, 12, 1)
    assert answer_moment("6 pm", NOW).date == date(2026, 11, 30)


# The offer's date and part of the day fill what the answer leaves out.
def test_offer_context():
    parsed = answer_moment("7 baje", NOW, date(2026, 12, 2), "evening")
    assert (parsed.date, parsed.time, parsed.assumed_ampm) == (date(2026, 12, 2), time(19), False)
    assert answer_moment("subah 7 baje", NOW, date(2026, 12, 2), "evening").time == time(7)
    assert answer_moment("parso 7 baje", NOW, date(2026, 12, 5), "evening").date == date(
        2026, 12, 2)


# The reminder's date, and an early night hour moving to the next day.
def test_reminder_context_and_night():
    parsed = answer_moment("nahi, raat ko 1 baje", NOW, date(2026, 11, 30))
    assert (parsed.date, parsed.time) == (date(2026, 12, 1), time(1))
    assert answer_moment("1 am", NOW, date(2026, 11, 30)).date == date(2026, 12, 1)
    assert answer_moment("raat 1 baje", NOW).date == date(2026, 12, 1)


# A day with no clock time comes back with no time; a weekday the parser asks about.
def test_no_clock_and_ask():
    assert answer_moment("kal", NOW).time is None
    assert answer_moment("Monday 5 pm", NOW).status == "ask"
    assert answer_moment("in 20 minutes", NOW).time == time(9, 20)
