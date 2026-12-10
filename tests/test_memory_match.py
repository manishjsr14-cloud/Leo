"""Tests for leo/language/memory_match.py and the explicit memory request rule
(leo/language/memory_words.asks_to_remember), M2.3 memory paths."""

import pytest

from leo.language.memory_match import answering_memories, personal_event_question
from leo.language.memory_words import asks_to_remember, fact_text

SISTER = "Meri behen ka birthday 14 March ko hai."
BROTHER = "My brother's birthday is on 5 June."
JOB = "I work as a software engineer at an insurance company."


# Personal named-event questions are planned to the calendar by code; others are not.
@pytest.mark.parametrize("text", ["When is my sister's birthday?", "Behen ka birthday kab hai?",
                                  "When is my dentist appointment?", "When is my haircut?",
                                  "Mere bhai ka birthday kab hai?", "Papa ka birthday kab hai?"])
def test_personal_event_questions(text):
    assert personal_event_question(text)


@pytest.mark.parametrize("text", ["When is Diwali?", "Gym kab hai?", "When is the standup?",
                                  "My sister's birthday is on 14 March.", "Am I free tomorrow?"])
def test_not_routed_by_code(text):
    assert not personal_event_question(text)


# A memory answers when it holds every name word, through the word map.
def test_every_name_word_through_the_word_map():
    assert answering_memories("When is my sister's birthday?", [SISTER]) == [SISTER]
    assert answering_memories("Behen ka birthday kab hai?", [SISTER]) == [SISTER]
    # Q07: the sister's birthday is nearer, but only the brother's holds "bhai".
    assert answering_memories("Mere bhai ka birthday kab hai?", [SISTER, BROTHER]) == [BROTHER]


# No memory holds every name word: nothing answers.
@pytest.mark.parametrize("text", ["When is my haircut?", "Meri mummy ka birthday kab hai?",
                                  "Meri gaadi ka insurance kab khatam hota hai?"])
def test_no_answering_memory(text):
    assert answering_memories(text, [SISTER, BROTHER, JOB]) == []


# Two memories that both hold every word are both returned, nearest first.
def test_all_matches_are_kept():
    other = "Meri behen ka birthday party Saturday ko hai."
    assert answering_memories("Behen ka birthday kab hai?", [other, SISTER]) == [other, SISTER]


# Explicit memory requests: the user's phrases, at the start (or the end), never a question.
@pytest.mark.parametrize("text", ["Yaad rakhna, mujhe chai mein cheeni nahi chahiye.",
                                  "yaad rakho mera blood group B positive hai",
                                  "Yaad rakh lo: meri car white hai.",
                                  "Remember that my bike service is due in January.",
                                  "Remember: my bank is HDFC.",
                                  "Mera bank HDFC hai, yaad rakhna."])
def test_explicit_requests(text):
    assert asks_to_remember(text)


@pytest.mark.parametrize("text", ["Mujhe yaad hai ki tumne bataya tha.", "Remember to call mom.",
                                  "Note kar lo: gas cylinder agle hafte aayega.",
                                  "Note this down: buy milk.", "Do you remember my bank?",
                                  "Yaad rakhna, mera bank kaunsa hai?"])
def test_not_explicit_requests(text):
    assert not asks_to_remember(text)


# The stored fact is the message without its remember words.
def test_fact_without_the_remember_words():
    assert fact_text("Remember: my bank is HDFC.") == "my bank is HDFC."
    assert fact_text("Yaad rakh lo: meri car white hai.") == "meri car white hai."
