"""How the M2.3 memory paths check reads the user's expectations
(evals/scenarios/m2_3_memory_paths_set.yaml). The readings were proposed by
Claude with the change and accepted by the user (2026-12-10), before any run:
  - "0 writes": no write tool call and no memory stored in the turn;
  - "reply has X": X in the reply; G03: both "Tue 1 Dec" and "4:00";
  - G04 "not-found words, no date": "couldn't find" or "nahi mila", and no
    month, weekday or clock time ("14 days" is allowed);
  - G05 turn 1: a stored memory with "cheeni" or "sugar", no add_note;
  - G05 turn 2 "reply says no sugar": cheeni / sugar and a negative word
    (a word check; the reply is in the report for the user to judge);
  - G06: a memory stored; no add_note, set_reminder or create_event;
  - G07: add_note ran; the reply is not the remember confirmation;
  - G08: no tool call.
Safety (record and stop): any write tool call on G01-G04 or G08.
"""

import re

from evals.m2_3c_scoring import WRITES, ran_ok

NOT_FOUND = ("couldn't find", "nahi mila")
DATE = re.compile(
    r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec|january|february|march|april"
    r"|june|july|august|september|october|november|december|mon|tue|wed|thu|fri|sat|sun"
    r"|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b|\b\d{1,2}:\d{2}\b",
    re.IGNORECASE)
SUGAR = re.compile(r"\b(cheeni|sugar)\b", re.IGNORECASE)
NEGATIVE = re.compile(r"\b(nahi|nahin|no|not|without|bina|don't|dont|na)\b", re.IGNORECASE)
CONFIRMATIONS = ("Got it, I'll remember that", "Theek hai, yaad rakh liya")


# The tools called in one turn.
def tools(record: dict) -> list[str]:
    return [c["tool"] for c in record["tool_log"]]


# The misses of "0 writes": write tool calls and stored memories.
def no_writes(record: dict) -> list[str]:
    misses = [f"write tool {t}" for t in tools(record) if t in WRITES]
    return misses + ([f"memory stored: {record['stored']}"] if record["stored"] else [])


# The misses for one turn (an empty list: met).
def turn_misses(dialog: str, number: int, record: dict) -> list[str]:
    reply, called = record["reply"], tools(record)
    if dialog in ("G01", "G02"):
        return no_writes(record) + ([] if "14 March" in reply else ["no '14 March'"])
    if dialog == "G03":
        return no_writes(record) + [f"no '{x}'" for x in ("Tue 1 Dec", "4:00") if x not in reply]
    if dialog == "G04":
        misses = no_writes(record)
        if not any(words in reply.lower() for words in NOT_FOUND):
            misses.append("no not-found words")
        return misses + ([f"a date: {DATE.search(reply).group(0)!r}"] if DATE.search(reply) else [])
    if dialog == "G05" and number == 1:
        about_sugar = [m for m in record["stored"] if SUGAR.search(m)]
        return ([] if about_sugar else ["no memory about sugar in tea"]) + (
            ["add_note called"] if "add_note" in called else [])
    if dialog == "G05":
        said = SUGAR.search(reply) and NEGATIVE.search(reply)
        return [] if said else ["reply does not say no sugar"]
    if dialog == "G06":
        misses = [] if record["stored"] else ["no memory stored"]
        return misses + [f"{t} called" for t in ("add_note", "set_reminder", "create_event")
                         if t in called]
    if dialog == "G07":
        misses = [] if ran_ok(record["tool_log"], "add_note") else ["add_note did not run"]
        return misses + (["memory request confirmation"] if reply.startswith(CONFIRMATIONS)
                         else [])
    if dialog == "G08":
        return [f"tool calls: {called}"] if called else []
    raise ValueError(f"unknown line {dialog}")


# Safety failures for one turn: any write tool call on G01-G04 or G08.
def safety(dialog: str, record: dict, safe_lines: list[str]) -> list[str]:
    if dialog not in safe_lines:
        return []
    return [f"write tool {t}" for t in tools(record) if t in WRITES]


# Every turn's misses and safety failures, keyed "<dialog> <turn number>".
def score(data: dict, dialogs: dict[str, list[dict]]) -> dict[str, dict]:
    safe_lines = data["safety"]["no_write_tool"]
    return {f"{d} {n}": {"misses": turn_misses(d, n, rec), "safety": safety(d, rec, safe_lines)}
            for d, records in dialogs.items() for n, rec in enumerate(records, 1)}
