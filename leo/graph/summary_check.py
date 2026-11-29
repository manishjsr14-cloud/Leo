"""Code check that the rolling summary claims no action that did not run (M2.4 follow-up).

Each reply carries the tool calls that really ran in its turn, as code-written
lines in response_metadata["actions"] (actions_run, from leo/graph/responder.py),
e.g. "Added task 'pack the charger'". A summary sentence is an action claim when
it has an action word (added, created, set, cancelled, daal diya, ...) and no
negation. Every word of a claim must come from the lines of calls that ran, from
claim sentences already in the old summary (checked when they were written), or
from a short list of filler words; otherwise the sentence is unsupported.
This is a word-list check: an action described in other words is flagged, and a
claim without a listed action word is not seen (docs/known_limits.md).
Also checked: every token with a digit (12956, HX4471, 25000, 1:30) must appear
exactly in the folded messages, their "Tools run" lines or the old summary
(the M2.4 claim run wrote HX4471 as HX4476), and "Tools run:" lines the model
copied into the summary are dropped.
"""

import json
import re

from leo.graph.result_words import result_in_words

ENGLISH = re.compile(r"\b(added|created|scheduled|set|cancell?ed|canceled|moved|rescheduled|"
                     r"saved|marked|deleted|removed)\b", re.IGNORECASE)
HINGLISH = re.compile(r"\b(daal|dal|add|set|bana|cancel|hata|save|laga|create)\s+(kar\s+)?"
                      r"(diya|di|diye|dia|kiya)\b", re.IGNORECASE)
NEGATION = re.compile(r"\b(not|never|no|nahi|nahin|nhi)\b|n't", re.IGNORECASE)
FILLER_WORDS = """
the a an to and also both for of in on at as with from into is was were has have had been
it its their them user leo task list todo calendar event reminder note timer new
done complete completed wala wali wale ka ki ke ko mein me kar diya di diye dia kiya
add create scheduled cancel canceled cancelled moved rescheduled saved marked deleted removed
added created set bana hata laga daal dal save am pm till until
monday tuesday wednesday thursday friday saturday sunday mon tue wed thu fri sat sun
january february march april may june july august september october november december
jan feb mar apr jun jul aug sep oct nov dec
"""
FILLER = set(FILLER_WORDS.split())


# Lines for the tool calls that ran in this turn's agent results: errors and
# 🔴 calls refused for lack of approval are left out.
def actions_run(agent_results: dict) -> list[str]:
    lines = []
    for outcome in agent_results.values():
        for step in outcome.get("steps", []) if isinstance(outcome, dict) else []:
            result = step.get("result")
            if isinstance(result, dict) and ("error" in result or result.get("needs_approval")):
                continue
            words = result_in_words(step["tool"], result)
            lines.append(words or f"{step['tool']} -> {json.dumps(result, ensure_ascii=False)}")
    return lines


# The summary without lines that start with "Tools run:" (copied from the request).
def drop_tool_lines(summary: str) -> str:
    return "\n".join(line for line in summary.splitlines()
                     if not line.strip().lstrip("- ").lower().startswith("tools run:"))


# The tokens of a text that contain a digit, without surrounding punctuation.
def digit_tokens(text: str) -> list[str]:
    return [token.strip(".,;:!?()[]\"'") for token in text.split()
            if any(c.isdigit() for c in token)]


# [(sentence, token)] for digit tokens in the summary that do not appear exactly
# in the source text (the folded messages, their tool lines and the old summary).
def altered_tokens(summary: str, source: str) -> list[tuple[str, str]]:
    known = set(digit_tokens(source))
    return [(s, token) for s in sentences(summary) for token in digit_tokens(s)
            if token not in known]


# The summary's sentences, line by line ("- " bullets kept with the first sentence).
def sentences(text: str) -> list[str]:
    return [s for line in text.splitlines() for s in re.split(r"(?<=[.;!?])\s+", line.strip())
            if s.strip(" -")]


# The words of a text, lower case, with "'s" and a plural "s" taken off.
def words(text: str) -> set[str]:
    out = set()
    for word in re.findall(r"[a-z0-9]+(?:'s)?", text.lower()):
        word = word.removesuffix("'s")
        if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        out.add(word)
    return out


# True when a sentence claims that an action was done.
def is_claim(sentence: str) -> bool:
    return bool(ENGLISH.search(sentence) or HINGLISH.search(sentence)) \
        and not NEGATION.search(sentence)


# The claim sentences of `summary` with a word that no call that ran (and no
# earlier claim in the old summary) supports.
def unsupported(summary: str, actions: list[str], old_summary: str = "") -> list[str]:
    allowed = set(FILLER)
    for line in actions + [s for s in sentences(old_summary) if is_claim(s)]:
        allowed |= words(line)
    return [s for s in sentences(summary) if is_claim(s) and words(s) - allowed]


# The summary without the given sentences; lines left empty are dropped.
def remove_sentences(summary: str, bad: list[str]) -> str:
    kept = []
    for line in summary.splitlines():
        parts = re.split(r"(?<=[.;!?])\s+", line.strip())
        left = [p for p in parts if p not in bad]
        text = " ".join(left)
        if text.strip(" -"):
            kept.append(text if text.startswith("-") or not line.strip().startswith("-")
                        else "- " + text)
    return "\n".join(kept)
