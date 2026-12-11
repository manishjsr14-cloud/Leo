"""Finding an event by the words the user names it with (M2.3c follow-up, W04).

"Move my dentist appointment to 5 pm" names the event "dentist appointment"
and no day. Code, not the model, picks the event:
  - the message's content words: every word except filler (my, the, wala,
    ko, ...), day and part-of-day words, numbers and clock words, and the
    move / cancel / "do" words; a trailing 's is dropped ("tomorrow's");
  - a title's words: every word except the same filler, 's dropped too;
  - each listed event scores the number of content words its title shares
    with the message; only the top score is kept, so "dinner with mom" picks
    "Dinner with Mom" over "Dinner with Neha", and "dinner" gives a tie.
Day words decide where to search (the user's rule): with two day words the
first is the event's day and the second the new day; with one, it is the
event's day when it comes before the event's name words ("tomorrow's
dentist") and the new day when it comes after ("dinner with mom to Saturday").
Known limit: no plural or stem handling ("standups" does not match "standup").
Named-event fix round (the user's addition): hyphenated words are joined the
way the message kind joins them (leo/language/turn_kind.py), in the message
and in titles alike, so "Check-in kitne baje hai?" names "checkin" and finds
a "Check-in" event. "check in" without a hyphen stays two words.
"""

import re

from leo.language import time_words as w
from leo.language.calendar_words import CANCEL_WORDS, MOVE_WORDS
from leo.language.time_parser import split_words
from leo.language.turn_kind import join_hyphens

FILLER = {"my", "the", "a", "an", "to", "at", "on", "in", "for", "of", "with", "from",
          "this", "that", "mera", "meri", "mere", "wala", "wali", "wale", "ko", "ka", "ki",
          "ke", "pe", "par", "se", "tak", "me", "mein", "it", "wo", "woh", "ye", "yeh", "use",
          "usse", "ise", "isse"}
# Words that say what to do, not which event.
DO_WORDS = MOVE_WORDS | CANCEL_WORDS | {"update", "reschedule", "postpone", "kar", "karo",
                                        "kardo", "karna", "do", "dena", "please", "pls",
                                        "plz", "leo"}
DAY_WORDS = w.DAY_WORDS
TIME_WORDS = (DAY_WORDS | w.NEXT_WORDS | set(w.PERIODS) | w.HOUR_MARKERS
              | {"am", "pm", "day", "after", "noon"})


# The words of a message or title, lowercase, with a trailing 's dropped and
# hyphenated words joined ("Check-in" -> "checkin").
def plain_words(text: str) -> list[str]:
    return split_words(join_hyphens(re.sub(r"['’]s\b", "", text.lower())))


# True when a word of the message can be part of the event's name.
def is_name_word(word: str) -> bool:
    return not (word in FILLER or word in DO_WORDS or word in TIME_WORDS
                or word[0].isdigit())


# The message's content words, in order ("Gym ko 9 am pe shift kar do" -> ["gym"]).
def event_words(text: str) -> list[str]:
    return [word for word in plain_words(text) if is_name_word(word)]


# A title's words without filler ("Dinner with Mom" -> {"dinner", "mom"}).
def title_words(title: str) -> set[str]:
    return {word for word in plain_words(title) if word not in FILLER}


# The listed events whose titles share the most content words with the
# message (at least one); several only on a tie.
def best_matches(events: list[dict], words: list[str]) -> list[dict]:
    scores = [(len(set(words) & title_words(e["title"])), e) for e in events]
    top = max((score for score, _ in scores), default=0)
    return [e for score, e in scores if score == top] if top else []


# The day words' places in the message: (event's day, new day), each an index
# into plain_words(text) or None (the user's rule, see the module note).
def day_roles(text: str) -> tuple[int | None, int | None]:
    words = plain_words(text)
    days = [i for i, word in enumerate(words) if word in DAY_WORDS]
    names = [i for i, word in enumerate(words) if is_name_word(word)]
    if len(days) >= 2:
        return days[0], days[1]
    if not days:
        return None, None
    if names and days[0] < names[0]:
        return days[0], None
    return None, days[0]


# The message with every day word left out except the one at `keep`, so the
# time parser reads that day alone ("on Tuesday to Wednesday" -> "on Tuesday to").
def keep_one_day(text: str, keep: int) -> str:
    words = plain_words(text)
    return " ".join(word for i, word in enumerate(words)
                    if i == keep or word not in DAY_WORDS)
