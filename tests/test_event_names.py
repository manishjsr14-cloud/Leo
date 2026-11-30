"""Tests for leo/language/event_names.py: an event's name words and day roles."""

from leo.language.event_names import (
    best_matches,
    day_roles,
    event_words,
    keep_one_day,
    plain_words,
    title_words,
)

DINNERS = [{"id": "mom", "title": "Dinner with Mom"}, {"id": "neha", "title": "Dinner with Neha"}]


# The content words of the check set's lines: filler, day, clock and do words left out.
def test_content_words_of_the_check_lines():
    assert event_words("Move my dentist appointment to 5 pm.") == ["dentist", "appointment"]
    assert event_words("Gym ko 9 am pe shift kar do.") == ["gym"]
    assert event_words("Move the dinner with mom to Saturday.") == ["dinner", "mom"]
    assert event_words("Move tomorrow's dentist to 6 pm.") == ["dentist"]
    assert event_words("Move the standup to 11.") == ["standup"]
    assert event_words("Update the haircut wala slot to 6 pm.") == ["haircut", "slot"]
    assert event_words("Move it to 5 pm") == []  # no name: the old move question


# A trailing 's is dropped on both message and title words; case does not matter.
def test_trailing_s_and_case():
    assert plain_words("Mom's DINNER") == ["mom", "dinner"]
    assert title_words("Rahul's Birthday Party") == {"rahul", "birthday", "party"}
    assert best_matches([{"id": "b", "title": "Rahul's birthday"}],
                        event_words("Move rahul birthday to 8 pm")) == [
        {"id": "b", "title": "Rahul's birthday"}]


# Only the top score is kept: "dinner with mom" picks Mom's; "dinner" is a tie.
def test_ranking_keeps_the_top_score_only():
    assert [e["id"] for e in best_matches(DINNERS, event_words(
        "Move the dinner with mom to 9 pm"))] == ["mom"]
    assert [e["id"] for e in best_matches(DINNERS, event_words(
        "Move the dinner to 9 pm"))] == ["mom", "neha"]
    assert best_matches(DINNERS, event_words("Move the haircut to 6 pm")) == []


# No plural or stem handling (the remaining known limit).
def test_no_plural_handling():
    assert best_matches([{"id": "s", "title": "Team standup"}], ["standups"]) == []


# One day word: before the name it is the event's day, after it the new day.
def test_one_day_word_by_its_place():
    words = plain_words("Move tomorrow's dentist to 6 pm.")
    assert day_roles("Move tomorrow's dentist to 6 pm.") == (words.index("tomorrow"), None)
    words = plain_words("Move the dinner with mom to Saturday.")
    assert day_roles("Move the dinner with mom to Saturday.") == (None, words.index("saturday"))
    assert day_roles("Kal wala gym 9 baje kar do")[0] == 0
    assert day_roles("Move my dentist appointment to 5 pm.") == (None, None)


# Two day words: the first is the event's day, the second the new day (English, Hinglish).
def test_two_day_words():
    for text in ("Move the dentist on Tuesday to Wednesday",
                 "Dentist ko Tuesday se Wednesday kar do"):
        words = plain_words(text)
        assert day_roles(text) == (words.index("tuesday"), words.index("wednesday")), text
        assert "wednesday" not in keep_one_day(text, words.index("tuesday"))
        assert "tuesday" not in keep_one_day(text, words.index("wednesday"))
