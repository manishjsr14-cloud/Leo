"""What kind of message the user sent: a request, a question or a statement (M2.3c).

The user's rule (M2.3c), applied by the supervisor and the agents in code:
- statement (no request word and not a question): no agent runs and no tool
  is called; the reply may offer to add something, never add it;
- question: agents may run, but only read tools are offered;
- request: unchanged.

Request: the message holds a word of the existing memory REQUEST list
(leo/language/memory_words.py), or one of the few extra words below. The
extra words are kept out of that list on purpose, so what memory stores does
not change ("I start work at 9" stays a memory). A request wins over a
question: "Can you add milk?" is a request.
Question: the existing memory_words.is_question ("?" at the end, an English
question word first, or a Hinglish one anywhere).
Everything else is a statement ("Kal Rahul ke saath meeting" included).
M2.3c fix round b (the user's): a request word directly after a first-person
subject does not count ("I set my alarm early", "main delete kar deta hoon"),
so "Can I add milk?" is a question (known limit); "Can you add milk?" is not.
M2.3c follow-up (the user's, P18): request words inside nouns do not count.
Hyphenated words are joined before reading ("check-in" -> "checkin",
"set-top", "add-on"), and "update" counts only as a verb: first word, after
please / pls / plz / leo / you / to, or before kar / karo / karna / kardo /
dena ("Booking update aaya hai" is a statement; the rule is shared with the
calendar's move words, leo/language/update_verb.py). Known limits: "check in"
without a hyphen and request words used as nouns other than before mein / pe /
par still count as requests ("Update: ..." as a heading: language cleanup).
M2.3c kind follow-up (the user's, 2026-12-02):
- polite requests phrased as questions: after can / could / may, "I" does not
  block a request word ("Can I add bread to my tasks?" is a request), unless
  the next word is a plural kind of thing ("Can I add tasks without a date?"
  asks what Leo can do, so it stays a question);
- a question about what already happened is a question even with a request
  word ("Did you update ...?", "Kya tumne ... move kiya?"): it starts with
  did / have / has, has an ergative subject (maine, tumne, aapne, humne, hamne,
  "<name> ne"), or holds a past word (kiya, diya, lagaya, ...). This is checked
  only for questions, so "Jo maine add kiya tha use delete kar do" is a request.
  Known limit: with a "?" such a request is a question and nothing is written.
M2.5 (the user's rules): a message made only of yes or no words ("haan",
"kar do", "mat karo", leo/language/answer_words.py) is a statement, so with
nothing pending no agent runs; a clear command ("Clear my tasks.", the
calendar's clear phrases) is a request.
M2.3 memory paths fix round (the user's rule): "chahiye" (need / want) is not
a request word on its own; a request needs its own verb ("add kar do", "set
karo"). "Chai mein cheeni chahiye kya mujhe?" is a question (read tools only),
"Mujhe ek naya charger chahiye." a statement. Memory's REQUEST list keeps
"chahiye", so what memory stores does not change.
Language cleanup (the user's rules, 2026-12-12; memory's lists unchanged):
- a request word directly followed by ":" is a heading, not a request
  ("Update: flight 2 ghante late hai." is a statement);
- a request word directly followed by "mein", "pe" or "par" is used as a
  noun ("Shopping list mein milk hai." is a statement; "Milk ko shopping list
  mein add karo." is still a request, through "add"). Only these three words
  after it, so "Kal ka alarm set" and "Tasks ki list do" stay requests;
- "can / could / may you" + request word + a plural kind of thing asks what
  Leo can do, so it is a question ("Can you set reminders?"), as "Can I add
  tasks without a date?" already was; "Can I add a reminder for 6 pm?" stays
  a request.
"""

import re

from leo.language.answer_words import answer_of
from leo.language.calendar_words import asks_to_clear
from leo.language.memory_words import REQUEST, is_question, words_of
from leo.language.update_verb import update_is_verb

# Approved for M2.3c: "start a timer", "alarm laga", "rakh do", "move it",
# "note likh lo" (M1.8 L19).
EXTRA_REQUEST = re.compile(r"\b(start|laga|rakh|rakho|move|likh|likho)\b")

SUBJECTS = {"i", "main", "maine", "hum", "we"}  # fix round b

# Kind follow-up: "Can I ..." asks Leo to act, unless it asks about a kind of thing.
POLITE_ASK = {"can", "could", "may"}
KINDS_OF_THING = {"tasks", "events", "reminders", "timers", "alarms", "notes",
                  "appointments", "meetings"}
# Kind follow-up: signs that a question is about something already done.
PAST_START = {"did", "have", "has"}
ERGATIVE = {"maine", "tumne", "aapne", "humne", "hamne", "ne"}  # "ne": "<name> ne"
PAST_WORDS = {"kiya", "kiye", "kia", "kiyaa", "diya", "diye", "liya", "liye", "lagaya",
              "lagayi"}

NOT_ALONE = {"chahiye"}  # a request word for memory only, never for the kind (fix round)

# Language cleanup: a request word right before one of these is a noun.
NOUN_AFTER = {"mein", "pe", "par"}
HEADING = re.compile(r"\b([A-Za-z]+)\s*:")

REQUEST_KIND, QUESTION_KIND, STATEMENT_KIND = "request", "question", "statement"


# The message with hyphenated words joined ("check-in" -> "checkin"), so a
# request word inside a hyphenated noun is not read as a word of its own.
def join_hyphens(text: str) -> str:
    return re.sub(r"(?<=[A-Za-z])-(?=[A-Za-z])", "", text)


# True when the word is a request word on its own ("update", "set", "add").
def is_request_word(word: str) -> bool:
    return bool(REQUEST.fullmatch(word) or EXTRA_REQUEST.fullmatch(word))


# The message with every request word that heads a ":" taken out ("Update: ..."
# -> " ..."); other words before ":" ("Note:", "4:30") stay.
def without_headings(text: str) -> str:
    return HEADING.sub(lambda m: "" if is_request_word(m.group(1).lower()) else m.group(0),
                       text)


# True when "can / could / may you" + request word asks about a kind of thing
# ("Can you set reminders?"): a question about what Leo can do.
def asks_capability(before: list[str], after: list[str]) -> bool:
    return (len(before) >= 2 and before[-1] == "you" and before[-2] in POLITE_ASK
            and bool(after) and after[0] in KINDS_OF_THING)


# True when a request word after a first-person subject still counts: only
# after "can / could / may I", and not before a kind of thing ("Can I add tasks").
def counts_after_subject(before: list[str], after: list[str]) -> bool:
    polite = before[-1] == "i" and len(before) >= 2 and before[-2] in POLITE_ASK
    return polite and not (after and after[0] in KINDS_OF_THING)


# True when a request word in the message is not directly after a first-person
# subject ("I set ..." does not count; "Set ...", "you add" and "Can I add" do)
# and is not "update" used as a noun, nor "chahiye" (NOT_ALONE), nor a word
# before mein / pe / par, nor "Can you <word> <kind of thing>" (cleanup).
def has_request_word(joined: str) -> bool:
    for pattern in (REQUEST, EXTRA_REQUEST):
        for match in pattern.finditer(joined):
            if match.group(0) in NOT_ALONE:
                continue
            before, after = joined[:match.start()].split(), joined[match.end():].split()
            if before and before[-1] in SUBJECTS and not counts_after_subject(before, after):
                continue
            if match.group(0) == "update" and not update_is_verb(before, after):
                continue
            if (after and after[0] in NOUN_AFTER) or asks_capability(before, after):
                continue
            return True
    return False


# True when the message is a question about something already done: did / have
# / has first, an ergative subject (maine, tumne, "<name> ne") or a past word.
def asks_about_past(text: str, words: list[str]) -> bool:
    if not words or not is_question(text):
        return False
    return words[0] in PAST_START or any(w in ERGATIVE or w in PAST_WORDS for w in words)


# The kind of the message: "request", "question" or "statement".
def turn_kind(text: str) -> str:
    if answer_of(text) is not None:  # M2.5: "haan", "kar do" alone
        return STATEMENT_KIND
    words = words_of(join_hyphens(without_headings(text)))
    if asks_about_past(text, words):
        return QUESTION_KIND
    if has_request_word(" ".join(words)) or asks_to_clear(text):
        return REQUEST_KIND
    return QUESTION_KIND if is_question(text) else STATEMENT_KIND
