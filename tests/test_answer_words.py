"""Tests for leo/language/answer_words.py and the M2.5 message kinds (the user's word lists)."""

from datetime import datetime

from leo.graph.approval import pick
from leo.language.answer_words import answer_of
from leo.language.turn_kind import turn_kind

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")
MON = {"id": "m", "start": "2026-11-30T10:00:00+05:30"}
WED = {"id": "w", "start": "2026-12-02T10:00:00+05:30"}


def test_yes_and_no_words():
    for text in ("haan", "ha", "yes", "ok", "okay", "theek hai", "kar do", "daal do", "ji",
                 "haan ji", "Haan, kar do.", "OK!", "ok theek hai"):
        assert answer_of(text) == "yes", text
    for text in ("nahi", "no", "rehne do", "mat karo", "Nahi.", "no, rehne do"):
        assert answer_of(text) == "no", text


def test_not_an_answer():
    for text in ("haan, aur dentist bhi", "yes no", "haan nahi", "Wednesday wala", "",
                 "Add bread to my tasks.", "ok cancel it"):
        assert answer_of(text) is None, text


# A yes or no alone is a statement (no agent runs); a clear command is a request.
def test_kinds():
    for text in ("haan", "kar do", "mat karo", "daal do", "rehne do"):
        assert turn_kind(text) == "statement", text
    assert turn_kind("Clear my tasks.") == "request"
    assert turn_kind("Saare tasks hata do.") == "request"
    assert turn_kind("Is my Saturday morning clear?") == "question"


# "Which one?": a weekday or a day word that leaves exactly one candidate.
def test_pick_by_day():
    assert pick([MON, WED], "Wednesday wala", NOW) is WED
    assert pick([MON, WED], "the Wednesday one", NOW) is WED
    assert pick([MON, WED], "aaj wala", NOW) is MON
    assert pick([MON, WED], "Friday wala", NOW) is None
    assert pick([MON, WED], "pehla wala", NOW) is None
    assert pick([MON, {**MON, "id": "m2"}], "Monday wala", NOW) is None
