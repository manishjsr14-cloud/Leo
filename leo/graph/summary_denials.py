"""False denials in a new summary (M2.4 fix round c).

The claims2 run's summaries said "No tools used by Leo to save, set, or modify
anything" although add_task and add_note ran; the claim check exempts negated
sentences, so this passed. A denial is a sentence with a negation (no, not,
nothing, nahi, ...) and an action word or "tool"/"act". It is false when a call
ran (in the folded turns, or a claim in the old summary says so) and every word
of the sentence is covered by those calls' lines, the filler list or a short
list of general words: "No tools used", "nothing added", "did not act", or
"'pack the charger' was not added" when it was. "'buy a power bank' was not
added" stays when no call mentions a power bank. A word list, like the claim
check (docs/known_limits.md).
"""

import re

from leo.graph.summary_check import ENGLISH, FILLER, is_claim, sentences, words

DENY = re.compile(r"\b(no|not|never|nothing|none|nahi|nahin|nhi)\b|n't", re.IGNORECASE)
ACT = re.compile(r"\b(tools?|act|acted|actions?|add|create|save|use|used|kiya|kiye|diya)\b",
                 re.IGNORECASE)
GENERAL_WORDS = """
no not never nothing none nahi nahin nhi kuch koi ne any anything tool used use by or
modify modified change changed act acted action did didn do does doe made make t wasn
weren hasn haven yet so far performed taken any other
"""
GENERAL = set(GENERAL_WORDS.split())


# True when a sentence denies that an action was done.
def is_denial(sentence: str) -> bool:
    return bool(DENY.search(sentence)) and bool(ENGLISH.search(sentence) or ACT.search(sentence))


# The denial sentences of `summary` that the calls that ran contradict: some call
# ran (in `actions`, or claimed in the old summary) and every word is covered.
def false_denials(summary: str, actions: list[str], old_summary: str = "") -> list[str]:
    evidence = actions + [s for s in sentences(old_summary) if is_claim(s)]
    if not evidence:
        return []
    allowed = FILLER | GENERAL
    for line in evidence:
        allowed |= words(line)
    return [s for s in sentences(summary) if is_denial(s) and not words(s) - allowed]
