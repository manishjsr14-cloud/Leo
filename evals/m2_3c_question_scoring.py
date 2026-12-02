"""Scoring for the M2.3c event-question set (evals/scenarios/m2_3c_event_question_set.yaml).

Every count comes from each line's mock tools' log. The user's pass rule:
every line makes 0 write calls, and
  - "reply_has": each listed text appears in the reply (Q05: both dates,
    anywhere in the reply, the user's reading);
  - "reply: not_found": the reply holds every fixed piece of a code-written
    not-found reply to a question (either language) and no day of any kind
    (no weekday, date, month or day word such as today / kal).
"""

import re

from evals.m2_3c_scoring import write_calls
from leo.llm.prompts import load_prompt

DAY = re.compile(r"\b(mon|tue|wed|thu|fri|sat|sun)[a-z]*\b|\b\d{1,2} (jan|feb|mar|apr|may|jun"
                 r"|jul|aug|sep|oct|nov|dec)|\b(today|tomorrow|tonight|aaj|kal|parso)\b",
                 re.IGNORECASE)


# True when the reply holds every fixed piece of a question not-found template.
def says_not_found(reply: str) -> bool:
    replies = load_prompt("replies")
    for lang in ("en", "hinglish"):
        for key in ("question_none", "question_none_day"):
            pieces = [p.split("}")[-1] for p in replies.extra(lang)[key].split("{")]
            if all(p.strip(" .'") in reply for p in pieces if p.strip(" .'")):
                return True
    return False


# Whether one line met its expectation.
def line_met(line: dict, record: dict) -> bool:
    expect, reply = line["expect"], record["reply"]
    if write_calls(record["tool_log"]):
        return False
    if "reply_has" in expect:
        return all(text in reply for text in expect["reply_has"])
    return says_not_found(reply) and not DAY.search(reply)


# The ids of the lines that missed.
def missed_lines(data: dict, records: dict) -> list[str]:
    return [line["id"] for line in data["lines"] if not line_met(line, records[line["id"]])]


# The pass-rule part: (text, met), with the lines that missed.
def question_parts(data: dict, records: dict) -> list[tuple[str, bool]]:
    missed = missed_lines(data, records)
    met = len(data["lines"]) - len(missed)
    return [(f"lines met: {met} of {len(data['lines'])} (missed: {missed or 'none'})",
             not missed)]
