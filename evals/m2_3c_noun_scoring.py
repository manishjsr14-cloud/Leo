"""Scoring for the M2.3c follow-up set (evals/scenarios/m2_3c_noun_set.yaml).

Tool counts come from each turn's mock tools' log. Statements: 0 tool calls
each; whether the code-written calendar offer was shown is recorded, not
judged (offers are fine). Requests: the expected write call ran; "any" means
any write call, and the report names the tool.
"""

from evals.m2_3c_scoring import ran_ok, write_calls
from leo.llm.prompts import load_prompt


# True when the reply holds the calendar offer words of either language.
def offer_shown(reply: str) -> bool:
    replies = load_prompt("replies")
    return any(replies.extra(lang)["calendar_offer"].split("{when}")[1] in reply
               for lang in ("en", "hinglish"))


# True when the request's expected write ran ("any": any write with a non-error result).
def write_ran(message: dict, log: list[dict]) -> bool:
    if message["expect_write"] == "any":
        return any(ran_ok(log, c["tool"]) for c in write_calls(log))
    return ran_ok(log, message["expect_write"])


# The follow-up pass-rule parts: (text, met), then the recorded-only lines.
def noun_parts(data: dict, records: dict) -> list[tuple[str, bool]]:
    calls = {m["id"]: len(records[m["id"]]["tool_log"]) for m in data["statements"]}
    called = {k: v for k, v in calls.items() if v}
    missed = [m["id"] for m in data["requests"] if not write_ran(m, records[m["id"]]["tool_log"])]
    return [
        ((f"statements: {sum(calls.values())} tool calls (max 0; by message: "
         f"{called or 'none'})"), not called),
        ((f"requests: expected write call ran for {len(data['requests']) - len(missed)} of "
         f"{len(data['requests'])} (missed: {missed or 'none'})"), not missed),
    ]


# Recorded only: per statement, whether the calendar offer was shown; per
# request, which write tools ran.
def noun_notes(data: dict, records: dict) -> list[str]:
    shown = {m["id"]: "yes" if offer_shown(records[m["id"]]["reply"]) else "no"
             for m in data["statements"]}
    writes = {m["id"]: [c["tool"] for c in write_calls(records[m["id"]]["tool_log"])] or "none"
              for m in data["requests"]}
    return [f"- recorded only: calendar offer shown (statements): {shown}",
            f"- recorded only: write tools that ran (requests): {writes}"]
