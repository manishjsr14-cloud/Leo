"""Yes and no answers to Leo's last question (M2.5, the user's word lists).

A pending action (an approval question, a "which one?" question or an offer,
leo/graph/approval.py) is answered only by the very next message. That
message is a "yes" or a "no" only when it is made of these words alone,
punctuation aside: "haan", "haan ji", "ok theek hai" and "Haan, kar do." are
yes; "haan, aur dentist bhi" is not an answer, and neither is a message that
mixes yes and no words. A yes or no with nothing pending is a statement
(leo/language/turn_kind.py), so no agent runs.
Thanks (language cleanup, the user's rule): a message made only of "ok",
"okay", "thanks", "thank you", "shukriya" or "theek hai" ("ok thanks") is an
acknowledgement: with nothing pending it gets a short neutral reply, not
"nothing is waiting for an answer" (leo/graph/pending_end.py). With an action
pending, "ok" and "theek hai" stay a yes; "ok thanks" is not an answer.
"""

from leo.language.time_parser import split_words

YES = {"haan", "ha", "yes", "ok", "okay", "theek hai", "kar do", "daal do", "ji", "haan ji"}
NO = {"nahi", "no", "rehne do", "mat karo"}
THANKS = {"ok", "okay", "thanks", "thank you", "shukriya", "theek hai"}  # language cleanup


# The phrases the words are made of, longest first, or None if a word is left over.
def phrases_of(words: list[str], known: set[str]) -> list[str] | None:
    found, i = [], 0
    while i < len(words):
        two = " ".join(words[i:i + 2])
        if len(words) - i >= 2 and two in known:
            found.append(two)
            i += 2
        elif words[i] in known:
            found.append(words[i])
            i += 1
        else:
            return None
    return found


# "yes", "no", or None when the message is not a plain yes or no.
def answer_of(text: str) -> str | None:
    words = split_words(text)
    if not words:
        return None
    phrases = phrases_of(words, YES | NO)
    if not phrases:
        return None
    if all(p in YES for p in phrases):
        return "yes"
    if all(p in NO for p in phrases):
        return "no"
    return None


# True when the message is only an acknowledgement ("ok", "ok thanks", "thanks").
def is_thanks(text: str) -> bool:
    words = split_words(text)
    return bool(words) and phrases_of(words, THANKS) is not None
