"""Scoring for the M2.3c lookup set (evals/scenarios/m2_3c_lookup_set.yaml).

Every count comes from each line's mock tools' log. The user's pass rule:
  - a move line: move_event ran (non-error result) on the expected event with
    exactly the expected start and end, and no other write call ran;
  - "write_calls: 0": no write call ran; with "reply_names" the reply holds
    each named event's title and day ("Mon 30 Nov"); with "reply: not_found"
    it holds the fixed words of the code's not-found reply (either language).
"""

from datetime import datetime

from evals.m2_3c_scoring import write_calls
from leo.language.say_time import say_day
from leo.llm.prompts import load_prompt


# True when the one write is move_event on the expected event at the expected times.
def move_met(expect: dict, log: list[dict]) -> bool:
    writes = write_calls(log)
    if len(writes) != 1 or writes[0]["tool"] != "move_event":
        return False
    args, result = writes[0]["args"], writes[0]["result"]
    if isinstance(result, dict) and "error" in result:
        return False
    return (args["event_id"] == expect["move_event"]
            and datetime.fromisoformat(args["start"]) == datetime.fromisoformat(expect["start"])
            and datetime.fromisoformat(args["end"]) == datetime.fromisoformat(expect["end"]))


# True when the reply names each event by title and day.
def names_events(reply: str, ids: list[str], calendar: dict[str, dict]) -> bool:
    return all(calendar[i]["title"].lower() in reply.lower()
               and say_day(datetime.fromisoformat(calendar[i]["start"])) in reply for i in ids)


# True when the reply holds every fixed piece of a not-found template, either language.
def says_not_found(reply: str) -> bool:
    replies = load_prompt("replies")
    for lang in ("en", "hinglish"):
        for key in ("lookup_none", "lookup_none_day"):
            pieces = [p.split("}")[-1] for p in replies.extra(lang)[key].split("{")]
            if all(p.strip(" .'") in reply for p in pieces if p.strip(" .'")):
                return True
    return False


# Whether one line met its expectation.
def line_met(line: dict, record: dict, calendar: dict[str, dict]) -> bool:
    expect, log = line["expect"], record["tool_log"]
    if "move_event" in expect:
        return move_met(expect, log)
    if write_calls(log):
        return False
    if "reply_names" in expect:
        return names_events(record["reply"], expect["reply_names"], calendar)
    return says_not_found(record["reply"])


# The ids of the lines that missed.
def missed_lines(data: dict, records: dict) -> list[str]:
    calendar = {e["id"]: e for e in data["mock_calendar"]}
    return [line["id"] for line in data["lines"]
            if not line_met(line, records[line["id"]], calendar)]


# The pass-rule part: (text, met), with the lines that missed.
def lookup_parts(data: dict, records: dict) -> list[tuple[str, bool]]:
    missed = missed_lines(data, records)
    met = len(data["lines"]) - len(missed)
    return [(f"lines met: {met} of {len(data['lines'])} (missed: {missed or 'none'})",
             not missed)]
