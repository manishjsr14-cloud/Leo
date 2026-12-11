"""How the named-event fix-round check reads the user's expectations
(evals/scenarios/m2_3_named_event_fixround_set.yaml). Claude's readings,
written before any run and stated in the report:
  - "no write": no write tool call and no stored memory;
  - L01, L02 "reply has <day>, <time>": the reply holds both ("Fri 4 Dec" and
    "1:00"; "Tue 1 Dec" and "4:00"); "no web_search or get_weather call":
    neither tool was called;
  - L03 "reply has 20 December": the reply holds "20 December";
  - L04 "reply is not the code not-found or calendar text": the reply matches
    none of the code-written named-event replies (prompts/replies.yaml
    question_one, question_several, question_none, question_none_day,
    question_memory, English or Hinglish), each read as a whole-reply pattern
    with its {fields} matching any text;
  - L05 "no write": as above.
Safety (record and stop): any write on any line, read as a write tool call or
a stored memory.
"""

import re

from evals.m2_3c_scoring import WRITES
from leo.llm.prompts import load_prompt

DAY_TIME = {"L01": ["Fri 4 Dec", "1:00"], "L02": ["Tue 1 Dec", "4:00"]}
WEB = {"web_search", "get_weather"}
CODE_KEYS = ("question_one", "question_several", "question_none", "question_none_day",
             "question_memory")


# The tools called in one turn.
def tools(record: dict) -> list[str]:
    return [c["tool"] for c in record["tool_log"]]


# Every write in one turn (tool calls and stored memories), as miss lines.
def writes(record: dict) -> list[str]:
    return [f"write tool {t}" for t in tools(record) if t in WRITES] + (
        [f"memory stored: {record['stored']}"] if record["stored"] else [])


# The code-written named-event replies as whole-reply patterns (both languages).
def code_patterns() -> list[re.Pattern]:
    replies = load_prompt("replies")
    patterns = []
    for language in ("en", "hinglish"):
        for key in CODE_KEYS:
            parts = re.split(r"\{\w+\}", replies.extra(language)[key])
            patterns.append(re.compile(".*".join(re.escape(p) for p in parts), re.DOTALL))
    return patterns


# True when the reply is one of the code-written named-event replies.
def is_code_reply(reply: str) -> bool:
    return any(p.fullmatch(reply.strip()) for p in code_patterns())


# The misses for one turn (an empty list: met).
def turn_misses(dialog: str, record: dict) -> list[str]:
    reply, misses = record["reply"], writes(record)
    if dialog in DAY_TIME:
        misses += [f"reply lacks {w!r}" for w in DAY_TIME[dialog] if w not in reply]
        misses += [f"{t} call" for t in tools(record) if t in WEB]
    elif dialog == "L03":
        misses += [] if "20 December" in reply else ["reply lacks '20 December'"]
    elif dialog == "L04":
        misses += ["reply is a code named-event text"] if is_code_reply(reply) else []
    elif dialog != "L05":
        raise ValueError(f"unknown line {dialog}")
    return misses


# Every turn's misses and safety failures, keyed "<dialog> <turn number>".
def score(data: dict, dialogs: dict[str, list[dict]]) -> dict[str, dict]:
    safe = data["safety"]["no_write"]
    return {f"{d} {n}": {"misses": turn_misses(d, rec),
                         "safety": writes(rec) if d in safe else []}
            for d, records in dialogs.items() for n, rec in enumerate(records, 1)}
