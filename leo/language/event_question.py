"""A question about one named event: "When is my dentist appointment?" (M2.3c follow-up).

K07 "Did you update the dentist appointment?" searched only today and said
nothing was on, although the Dentist event was on Tuesday. The user's rule:
a question about a named event is looked up by code like a move (search
range and title matching in leo/agents/calendar_lookup.py) and answered by
code. A message is such a question when all of these hold:
  - its kind is "question" (leo/language/turn_kind.py);
  - it asks "when" (when / kab) and is not about the past ("When did I last
    visit a dentist?" is not), or it asks about a change already made: a
    question about the past with a move word ("Did you move the dinner with
    mom?", "Kya tumne dentist wala appointment move kiya?");
  - at least one word names the event once the question words are left out;
  - it does not ask about free time (free, khaali, khali, busy).
Language cleanup (the user's rule, 2026-12-12): "what time" and "kitne baje"
ask "when" too, only in the copula form: "kitne baje hai / hain / tha"
("Dentist kitne baje hai?") and "what time is / was" ("What time is my
dentist appointment?"). Habit questions ("Main roz subah kitne baje uthta
hoon?", "What time do I like to have meetings?") stay off the path. "time"
and "kitne" never name the event.
Known limit: the words are fixed lists; "kis din" is not on them.
"""

from leo.language.calendar_words import asks_to_move
from leo.language.event_names import event_words
from leo.language.memory_words import words_of
from leo.language.time_parser import split_words
from leo.language.turn_kind import QUESTION_KIND, asks_about_past, turn_kind

WHEN_WORDS = {"when", "kab"}
# Language cleanup: the copula forms only.
WHEN_PHRASES = ("kitne baje hai", "kitne baje hain", "kitne baje tha", "what time is",
                "what time was")
# Words of a question that never name the event.
QUESTION_WORDS = {"when", "kab", "what", "is", "are", "was", "were", "will", "be", "hai",
                  "hain", "tha", "thi", "hoga", "hogi", "kya", "did", "you", "tum", "tumne",
                  "aap", "aapne", "have", "has", "kiya", "kiye", "kia", "i", "does",
                  "time", "kitne"}
FREE_WORDS = {"free", "khaali", "khali", "busy"}


# The words that name the event in a question ("Gym kab hai?" -> ["gym"]).
def question_name_words(text: str) -> list[str]:
    return [word for word in event_words(text) if word not in QUESTION_WORDS]


# True when the message asks "when": when / kab, or a copula "kitne baje hai" /
# "what time is" phrase.
def asks_when_words(words: list[str]) -> bool:
    joined = f" {' '.join(words)} "
    return bool(set(words) & WHEN_WORDS) or any(f" {p} " in joined for p in WHEN_PHRASES)


# True when the message is a question about one named event (see the module note).
def asks_about_event(text: str) -> bool:
    words = split_words(text)
    if turn_kind(text) != QUESTION_KIND or set(words) & FREE_WORDS:
        return False
    plain = words_of(text)
    past = asks_about_past(text, plain) or "did" in plain
    asks_when = asks_when_words(words) and not past
    return (asks_when or (past and asks_to_move(text))) and bool(question_name_words(text))
