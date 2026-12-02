"""Tests for leo/language/calendar_words.py: cancel and move words."""

from leo.language.calendar_words import asks_to_cancel, asks_to_create, asks_to_move


def test_cancel_words_and_phrase():
    for text in ("Saturday ka gym cancel kar do", "gym hata do", "meeting hatao",
                 "Saturday subah clear kar do", "delete the call", "remove gym"):
        assert asks_to_cancel(text), text
    for text in ("Kal subah 10 baje Rahul ke saath meeting daal do", "hata hua plan"):
        assert not asks_to_cancel(text), text


def test_move_words():
    for text in ("Move my 3 pm meeting", "meeting shift kar do", "time badal do",
                 "change the call"):
        assert asks_to_move(text), text
    assert not asks_to_move("3 baje wali meeting 5 baje kar do")  # two times, no word


def test_create_words():
    for text in ("workshop add karo", "meeting daal do", "call rakh do", "reminder laga do",
                 "schedule a call", "trip plan kar do", "book a slot"):
        assert asks_to_create(text), text
    assert not asks_to_create("3 baje wali meeting 5 baje kar do")


# M2.3c follow-up: "update" as a verb and "<day> se <day>" ask to move.
def test_update_verb_and_day_to_day_ask_to_move():
    for text in ("Update the dentist appointment to 5 pm.", "Please update the gym to 7",
                 "Dentist ko Tuesday se Wednesday kar do", "Gym kal se parso kar do"):
        assert asks_to_move(text), text
    for text in ("Booking update aaya hai.", "My phone has a new update.",
                 "Dentist Tuesday ko hai"):
        assert not asks_to_move(text), text


# Kind follow-up: "<day> se <day>" is a move only with a "do" phrase (or a move word).
def test_day_to_day_needs_a_do_phrase():
    for text in ("Tuesday se Wednesday shift karo", "Gym Monday se Tuesday kar doge?",
                 "Dentist ko Tuesday se Wednesday kar dijiye"):
        assert asks_to_move(text), text
    for text in ("Monday se Friday tak office hai kya?", "Monday se Friday tak office hai.",
                 "Tuesday se Thursday tak kya hai?"):
        assert not asks_to_move(text), text


# The update-as-verb rule is one shared function, not a copy (the user's rule).
def test_update_rule_is_shared_with_turn_kind():
    from leo.language import calendar_words, turn_kind, update_verb

    assert turn_kind.update_is_verb is update_verb.update_is_verb
    assert calendar_words.has_update_verb is update_verb.has_update_verb
    assert not hasattr(turn_kind, "VERB_BEFORE") and not hasattr(turn_kind, "noun_update")
