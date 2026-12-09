"""Reading the user's answer to Leo's "when?" questions (M2.7 follow-up, the user's rules).

Leo asks for a time in three cases (leo/graph/time_answer.py): a reminder
with no time, an offer with no clock time, and a reminder whose am/pm was
assumed. The next message answers it only when it is a time answer: made only
of time words (clock times, number words, am/pm, baje, parts of the day, day
words, durations) and the fixed FILLERS below, yes/no words included
("nahi, raat ko 1 baje"), with at least one time word. Anything else is not an
answer, and the pending question is dropped (fails safe).

answer_moment reads the answer with the question's context, all in code:
  - day: the answer's own day words first; "kal" is tomorrow, since every
    one of these questions is about a coming time. With no day word, the
    question's day (the offer's date, the reminder's date) or today;
  - am/pm: the answer's own am/pm or part of the day first, then the offer's
    part of the day ("shaam" + "7 baje" = 19:00), then the parser's default
    (1-7 pm, 8-11 am), marked assumed;
  - a night hour early in the morning ("raat 1 baje") is the next day's;
  - with no day word, a time on today's date that has already passed is the
    same time tomorrow (the M2.7 reminder rule 3).
A weekday or midnight question from the parser comes back as status "ask".
"""

from datetime import date, datetime, time, timedelta

from leo.language import time_words as w
from leo.language.answer_words import NO, YES
from leo.language.clock import find_clock, find_duration, to_24h
from leo.language.numbers import MODIFIERS, NUMBER_WORDS, WHOLE_FRACTIONS
from leo.language.time_parser import (
    ParsedTime,
    ask,
    day_offset,
    parse_time,
    split_words,
    weekday_offset,
)

# Small words a time answer may hold besides time words ("raat ko 1 baje", "at 6").
FILLERS = {"at", "on", "ko", "by", "ke", "in", "after", "around", "baad", "mein", "me"}
# Every single word of the yes and no phrases ("theek hai" -> "theek", "hai").
ANSWER_WORDS = {word for phrase in YES | NO for word in phrase.split()}
# Words that name a day, a part of the day, a clock time or a duration.
TIME_WORDS = (w.DAY_WORDS | set(w.PERIODS) | w.HOUR_MARKERS | w.NEXT_WORDS | set(w.UNITS)
              | {"am", "pm", "day", "after", "tomorrow"})
NUMBERS = set(NUMBER_WORDS) | set(WHOLE_FRACTIONS) | set(MODIFIERS)


# True for a digit word: "5", "4:30", "1.5".
def is_digits(word: str) -> bool:
    return word.replace(":", "").replace(".", "").isdigit()


# True when the message is a time answer: only time words, numbers, fillers and
# yes/no words, with a day word, a part of the day, a clock time or a duration.
def is_time_answer(text: str) -> bool:
    words = split_words(text)
    allowed = TIME_WORDS | NUMBERS | FILLERS | ANSWER_WORDS
    if not words or not all(is_digits(x) or x in allowed for x in words):
        return False
    return bool(set(words) & (w.DAY_WORDS | set(w.PERIODS)) or find_clock(words)
                or find_duration(words))


# The answer's date and time, read with the question's `day` and `period`
# (either may be None). time is None when the answer has no clock time.
def answer_moment(text: str, now: datetime, day: date | None = None,
                  period: str | None = None) -> ParsedTime:
    words = split_words(text)
    duration = find_duration(words)
    if duration and duration[0] == "after":       # "in 20 minutes"
        return parse_time(text, now)
    offset = day_offset(words, now)
    offset = 1 if offset == "ask:kal" else offset  # a coming time: "kal" is tomorrow
    weekday = weekday_offset(words, now) if offset is None else None
    if isinstance(offset, str):
        return ask(offset.removeprefix("ask:"))
    if weekday and isinstance(weekday[0], str):
        return ask("weekday", weekday[1])
    days = offset if offset is not None else (weekday[0] if weekday else None)
    the_day = now.date() + timedelta(days=days) if days is not None else (day or now.date())
    clock = find_clock(words)
    if clock is None:
        return ParsedTime(status="ok", date=the_day)
    own = next((w.PERIODS[x] for x in words if x in w.PERIODS), None)
    hours, assumed, early = to_24h(clock[0], clock[2], own or period)
    at = time(hours, clock[1])
    if early:
        the_day += timedelta(days=1)                     # "raat 1 baje"
    moment = datetime.combine(the_day, at, now.tzinfo)
    if days is None and the_day == now.date() and moment <= now:
        the_day += timedelta(days=1)                     # passed today: tomorrow
    return ParsedTime(status="ok", date=the_day, time=at, assumed_ampm=assumed)
