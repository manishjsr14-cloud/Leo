"""Numbers and codes in a new summary must come from the folded text (M2.4 follow-up).

Every token with a digit in the new summary lines (12956, HX4471, 25000, 1:30)
must appear exactly in the folded messages and their "Tools run" lines; the
M2.4 claim run wrote HX4471 as HX4476. Fix round (the user's three changes):
dash variants (-, –, —) count as the same; numbers said as words are read by
leo/language/numbers.py ("teen din" allows 3, "paanch hazaar" allows 5000);
and a code split by a space ("6E 2134") also allows it written without one
("6E2134"). The number words make the check a little looser: "do" and "sat"
also read as 2 and 7 (docs/known_limits.md).
"""

from itertools import pairwise

from leo.graph.summary_check import sentences
from leo.language.numbers import MULTIPLIERS, amount_at, tokens

DASHES = str.maketrans({"–": "-", "—": "-"})


# One token with every dash written as "-".
def plain(token: str) -> str:
    return token.translate(DASHES)


# The tokens of a text that contain a digit, without surrounding punctuation.
def digit_tokens(text: str) -> list[str]:
    return [plain(token.strip(".,;:!?()[]\"'")) for token in text.split()
            if any(c.isdigit() for c in token)]


# Whole numbers said as words in the text ("teen" -> "3", "paanch hazaar" -> "5000").
def word_numbers(text: str) -> set[str]:
    words, out = tokens(text), set()
    for i in range(len(words)):
        read = amount_at(words, i)
        if read is None:
            continue
        value, after = read
        if after < len(words) and words[after] in MULTIPLIERS:
            value *= MULTIPLIERS[words[after]]
        if value.denominator == 1:
            out.add(str(int(value)))
    return out


# Every form a digit token may take in a summary of `source`: its digit tokens,
# two neighbouring tokens joined when one has a digit ("6E 2134" -> "6E2134"),
# and its number words.
def known_tokens(source: str) -> set[str]:
    parts = [plain(t.strip(".,;:!?()[]\"'")) for t in source.split()]
    joined = {a + b for a, b in pairwise(parts)
              if any(c.isdigit() for c in a + b)}
    return set(digit_tokens(source)) | joined | word_numbers(source)


# [(sentence, token)] for digit tokens in the summary that the source text (the
# folded messages and their tool lines) does not have.
def altered_tokens(summary: str, source: str) -> list[tuple[str, str]]:
    known = known_tokens(source)
    return [(s, token) for s in sentences(summary) for token in digit_tokens(s)
            if token not in known]
