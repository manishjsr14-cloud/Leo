"""When "update" is a verb (M2.3c follow-up, the user's rule).

One rule, used by the message kind (leo/language/turn_kind.py) and by the
calendar's move words (leo/language/calendar_words.py): "update" is a verb
when it is the first word, comes after please / pls / plz / leo / you / to,
or comes right before kar / karo / karna / kardo / dena ("update karo").
Anywhere else it is a noun ("a new update", "Booking update aaya hai").
"""

# "update" is a verb after one of these words (or as the first word) ...
VERB_BEFORE = {"please", "pls", "plz", "leo", "you", "to"}
# ... or right before one of these Hinglish "do" words ("update karo").
DO_AFTER = {"kar", "karo", "karna", "kardo", "dena"}


# True when "update", with these words before and after it, is a verb.
def update_is_verb(before: list[str], after: list[str]) -> bool:
    return not before or before[-1] in VERB_BEFORE or bool(after and after[0] in DO_AFTER)


# True when the word list holds "update" used as a verb.
def has_update_verb(words: list[str]) -> bool:
    return any(word == "update" and update_is_verb(words[:i], words[i + 1:])
               for i, word in enumerate(words))
