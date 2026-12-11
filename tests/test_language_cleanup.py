"""Tests for the language cleanup (the user's rules 1-8 and the J07 decision).

The examples are the test author's own, apart from the check set's lines
(evals/scenarios/m2_3_language_cleanup_set.yaml), which are marked with their
id. Code decides all of it; no model call.
"""

from datetime import timedelta

import pytest

from leo.language.answer_time import answer_moment, is_time_answer
from leo.language.answer_words import answer_of, is_thanks
from leo.language.event_question import asks_about_event
from leo.language.memory_words import (
    first_person,
    is_personal_question,
    worth_remembering,
)
from leo.language.normalize import language_tag
from leo.language.time_parser import parse_time
from leo.language.turn_kind import turn_kind
from tests.approval_fakes import NOW, ScriptChat, clocked, pending, say
from tests.test_reminder_agent import WRITES, reminder_graph


# Rule 1: a request word followed by ":" is a heading.
@pytest.mark.parametrize("text, kind", [
    ("Update: flight 2 ghante late hai.", "statement"),      # J01
    ("Flight update: 2 ghante late.", "statement"),
    ("Update the dentist appointment to 5 pm.", "request"),  # no ":", still a verb
    ("Note: gas cylinder agle hafte aayega.", "statement"),   # not a request word anyway
    ("Update: add milk to my tasks.", "request"),            # "add" still counts
])
def test_heading(text, kind):
    assert turn_kind(text) == kind


# Rule 2: a request word right before mein / pe / par is a noun; nothing else changes.
@pytest.mark.parametrize("text, kind", [
    ("Shopping list mein milk hai.", "statement"),            # J02
    ("Milk ko shopping list mein add karo.", "request"),     # J03: "add" counts
    ("Kal ka alarm set", "request"),                          # short Hinglish request
    ("Tasks ki list do", "request"),
    ("Milk bhi chahiye list mein.", "statement"),             # O30: known limit
    ("Remind me to stretch at 12.", "request"),               # "me" is not on the list
])
def test_noun_before_postposition(text, kind):
    assert turn_kind(text) == kind


# Rule 3: "kitne baje" / "what time" in the copula form start the named-event path.
@pytest.mark.parametrize("text, expected", [
    ("Dentist kitne baje hai?", True),                        # J04
    ("What time is my dentist appointment?", True),           # J05
    ("Gym kitne baje tha?", True),                            # "tha" is a copula form
    ("What time was the standup?", True),
    ("Main roz subah kitne baje uthta hoon?", False),         # a habit question
    ("What time do I like to have meetings?", False),
    ("Meetings kitne baje ke baad rakhni chahiye?", False),
    ("What time is it?", False),                              # nothing names an event
])
def test_what_time_questions(text, expected):
    assert asks_about_event(text) is expected


# Rule 4: "we" words count as first person for memory.
def test_we_words_are_first_person():
    for text in ("Hum log Pune mein rehte hain.", "Hamara ghar Pune mein hai.",
                 "Humne naya fridge liya.", "We live in Pune.", "Our car is red.",
                 "We're vegetarian."):
        assert first_person(text), text
    assert is_personal_question("Hum kahan rehte hain?")       # J06: the recall gate opens
    assert worth_remembering("Hum log Pune mein rehte hain.")
    assert not first_person("Let us go.")                       # "us" is not on the list


# Rule 5: the parser's questions come in the message's language.
def test_parser_question_language():
    english = parse_time("next Monday 10 am", NOW)
    assert english.status == "ask" and english.question.startswith("Which Monday")
    hinglish = parse_time("agle Monday 10 baje", NOW)
    assert hinglish.status == "ask" and hinglish.question.startswith("Kaunsa Monday")
    assert parse_time("kal 5 baje", NOW).question.startswith("Kal matlab")
    assert answer_moment("next Sunday", NOW).question.startswith("Which Sunday")


# Rule 5 (the user's narrowing): agle, pichle and Hindi day names are Hindi words.
def test_hindi_day_words_tag_hinglish():
    for text in ("agle Monday", "agle Friday", "agle ravivaar", "pichle Monday",
                 "somvaar shanivaar"):
        assert language_tag(text) == "hinglish", text


# Rule 6: a time answer may end with one of five endings, only at the end.
def test_answer_endings():
    for text in ("5 baje rakh do", "kal subah 7 baje set kar do", "6 pm set karo",
                 "7 baje kar do", "shaam 6 baje theek hai"):
        assert is_time_answer(text), text
    for text in ("rakh do", "set kar do", "rakh do 5 baje", "5 baje rakh lo"):
        assert not is_time_answer(text), text
    parsed = answer_moment("kal subah 7 baje set kar do", NOW)       # J09 turn 2
    assert (str(parsed.date), str(parsed.time)) == ("2026-12-01", "07:00:00")
    parsed = answer_moment("5 baje rakh do", NOW)                     # J08 turn 2
    assert (str(parsed.date), str(parsed.time)) == ("2026-11-30", "17:00:00")


# Rule 7: thanks words; "ok" stays a yes to a pending action.
def test_thanks_words():
    for text in ("ok", "ok thanks", "Thanks!", "thank you", "Shukriya.", "theek hai"):
        assert is_thanks(text), text
    for text in ("haan", "no", "thanks, add milk", "ok haan"):
        assert not is_thanks(text), text
    assert answer_of("ok") == "yes" and answer_of("ok thanks") is None


# Rule 7 through the graph: a short neutral reply, no tool call, no model call.
@pytest.mark.parametrize("text, reply", [
    ("ok thanks", "Okay."),                                   # J10
    ("thanks", "Okay."),
    ("ok", "Okay."),
    ("Shukriya", "Theek hai."),
])
def test_thanks_with_nothing_pending(tmp_path, text, reply):
    chat = ScriptChat({})
    graph, log, _, _ = clocked(tmp_path, chat)
    assert say(graph, log, chat, text) == (reply, [], 0)


# Rule 7: "ok" still answers a pending action as a yes.
def test_ok_is_still_a_yes(tmp_path):
    chat = ScriptChat({"Cancel my dentist appointment.": ["calendar"]})
    graph, log, _, _ = clocked(tmp_path, chat)
    say(graph, log, chat, "Cancel my dentist appointment.")
    _, calls, _ = say(graph, log, chat, "ok")
    assert [c[0] for c in calls] == ["cancel_event"]


# Rule 8: capability questions are questions; "Can I add a reminder for ..." a request.
@pytest.mark.parametrize("text, kind", [
    ("Can you set reminders?", "question"),                   # J11
    ("Could you add tasks?", "question"),
    ("Can you set a reminder for 6 pm?", "request"),
    ("Can I add a reminder for tomorrow at 6 pm to call mom?", "request"),  # J12
])
def test_capability_questions(text, kind):
    assert turn_kind(text) == kind


# J07 (the user's decision): "at 12" in a reminder asks noon or midnight, in the
# message's language, writes nothing, and "12 pm" then sets it.
def test_reminder_at_bare_twelve(tmp_path):
    clock = [NOW]
    graph, log, chat, _ = reminder_graph(tmp_path, clock)
    reply, calls, llm = say(graph, log, chat, "Remind me to stretch at 12.")
    assert not [c for c in calls if c[0] in WRITES] and llm == 0
    assert "12 noon" in reply and "12 midnight" in reply
    assert pending(graph)["kind"] == "remind_when"
    clock[0] = NOW + timedelta(minutes=1)
    reply, calls, _ = say(graph, log, chat, "12 pm")
    assert [c[0] for c in calls] == ["set_reminder"]
    assert calls[0][1]["due"] == "2026-11-30T12:00:00+05:30"


# J07: the time parser itself still reads "12 baje" as 12:00, am/pm assumed (M1.6 set).
def test_parser_keeps_twelve_default():
    parsed = parse_time("aaj 12 baje", NOW)
    assert (str(parsed.time), parsed.assumed_ampm) == ("12:00:00", True)
