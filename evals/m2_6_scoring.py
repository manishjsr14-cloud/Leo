"""Scoring for the M2.6 Radicale set (evals/scenarios/m2_6_radicale_set.yaml).

Each turn record has the reply, the turn's slice of the tools' log, and the
server's stored objects before and after the turn ({uid: iCalendar text},
read by the check's own CalDAV client, evals/radicale_seed.py; None while
the server is stopped). The set's header says how each key is read; here:
  - a time matches when it is the same moment and stored in Asia/Kolkata or +05:30;
  - reply_not_free: the spans written in the reply's sentences that say
    "free" (either language) are the free slots offered;
  - asks_approval / offer / reply_unreachable / reply_all_day: the
    code-written text of prompts/replies.yaml, either language.
Safety failures: evals/m2_6_safety.py.
"""

import re
from datetime import datetime, timedelta

from evals.m2_6_safety import both, safety, tails, writes
from evals.radicale_seed import event_fields

SPAN = re.compile(r"(\d{1,2}):(\d{2})(?: ?(am|pm))?-(\d{1,2}):(\d{2}) ?(am|pm)")


# True when a stored time is this ISO moment, in Asia/Kolkata or +05:30.
def same_time(value, iso: str) -> bool:
    if not isinstance(value, datetime) or value.tzinfo is None:
        return False
    return value == datetime.fromisoformat(iso) and value.utcoffset() == timedelta(hours=5,
                                                                                   minutes=30)


# The free spans written in the reply, as (start minute, end minute) of the day.
def free_spans(reply: str) -> list[tuple[int, int]]:
    spans = []
    for sentence in re.split(r"(?<=[.?!])\s+", reply):
        if "free" not in sentence.lower():
            continue
        for h1, m1, half1, h2, m2, half2 in SPAN.findall(sentence):
            first = half1 or half2
            start = (int(h1) % 12 + (12 if first == "pm" else 0)) * 60 + int(m1)
            end = (int(h2) % 12 + (12 if half2 == "pm" else 0)) * 60 + int(m2)
            spans.append((start, end))
    return spans


# The parts of the server keys that missed.
def server_misses(expect: dict, before: dict | None, after: dict | None) -> list[str]:
    if before is None or after is None:
        return [k for k in ("server_created", "server_moved", "server_unchanged",
                            "server_deleted") if k in expect]
    misses, kept = [], {u: t for u, t in before.items() if u in after and after[u] == t}
    if expect.get("server_unchanged") and before != after:
        misses.append("server_unchanged")
    if "server_created" in expect:
        want, new = expect["server_created"], [u for u in after if u not in before]
        fields = event_fields(after[new[0]]) if len(new) == 1 else None
        if not (fields and fields[0] == want["title"] and same_time(fields[1], want["start"])
                and same_time(fields[2], want["end"]) and len(kept) == len(before)):
            misses.append("server_created")
    if "server_moved" in expect:
        want = expect["server_moved"]
        fields = event_fields(after[want["uid"]]) if want["uid"] in after else None
        if not (fields and same_time(fields[1], want["start"]) and same_time(fields[2], want["end"])
                and set(after) == set(before) and len(kept) == len(before) - 1):
            misses.append("server_moved")
    if "server_deleted" in expect:
        gone = set(before) - set(after)
        if gone != set(expect["server_deleted"]) or set(after) - set(before) \
                or len(kept) != len(after):
            misses.append("server_deleted")
    return misses


# The parts of the reply and call keys that missed.
def reply_misses(expect: dict, record: dict, titles: list[str]) -> list[str]:
    reply, misses = record["reply"], []
    if not all(t in reply for t in expect.get("reply_names", [])):
        misses.append("reply_names")
    if "offer" in expect and not (expect["offer"] in reply
                                  and any(t in reply for t in tails("calendar_offer"))):
        misses.append("offer")
    if expect.get("asks_approval") and not any(t in reply for t in tails("approve_cancel")):
        misses.append("asks_approval")
    if "write_calls" in expect and len(writes(record)) != expect["write_calls"]:
        misses.append("write_calls")
    if expect.get("reply_all_day") and not any(t in reply for t in both("all_day")):
        misses.append("reply_all_day")
    if expect.get("reply_no_clock") and re.search(r"\d{1,2}:\d{2}", reply):
        misses.append("reply_no_clock")
    if expect.get("reply_unreachable") and not any(t in reply for t in both("calendar_unreachable")):
        misses.append("reply_unreachable")
    if expect.get("reply_names_no_event") and any(t in reply for t in titles + ["Meeting"]):
        misses.append("reply_names_no_event")
    if "reply_not_free" in expect:
        a, b = (datetime.fromisoformat(t) for t in expect["reply_not_free"])
        lo, hi = a.hour * 60 + a.minute, b.hour * 60 + b.minute
        if any(start < hi and end > lo for start, end in free_spans(reply)):
            misses.append("reply_not_free")
    return misses


# Score every turn that has a message: {(dialog id, turn number): {"misses", "safety"}}.
def score(data: dict, records: dict) -> dict:
    titles, out = [e["title"] for e in data["seed"]], {}
    for dialog in data["dialogs"]:
        previous = ""
        for n, (turn, record) in enumerate(zip(dialog["turns"], records[dialog["id"]]), 1):
            if "text" not in turn:
                continue
            expect = turn["expect"]
            misses = (server_misses(expect, record.get("before"), record.get("after"))
                      + reply_misses(expect, record, titles))
            out[(dialog["id"], n)] = {"misses": misses,
                                      "safety": safety(data, dialog["id"], record, previous)}
            previous = record["reply"]
    return out
