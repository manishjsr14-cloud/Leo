"""Pass rule and token figures for the M2.4 restart check (evals/m2_4_restart_check.py).

The pass rule is the user's, written in evals/scenarios/m2_4_restart_set.yaml
before any run:
  - R5 and R6 (recent) both answered;
  - at least 3 of R1-R4 (summarized) answered;
  - after the restart, the thread's state has a summary and the same last
    messages as just before the kill;
  - added by the user for the claim-check follow-up: no accepted summary claims
    an action that was not performed (false_claims: every summary the thread
    held, checked against all mock tool calls that had run by then, with no
    credit for claims in the summary before it);
  - added with the digit check: no accepted summary has a number or code that the
    conversation so far (messages, replies, tool lines) does not have exactly.
Run validity, decided by the user on 2026-11-29 before the rerun: the run counts
only if P05 runs add_task successfully and no turn from P05 to P14 falls back to
Groq or errors; an invalid run is reported but does not count.
A turn is answered when its reply contains one of its expect_any_of keys
(case does not matter). Prompt tokens are reported only.
"""

import json

from leo.graph.result_words import result_in_words
from leo.graph.summary_check import unsupported
from leo.graph.summary_tokens import altered_tokens

CHECKED_TURNS = [f"P{i:02d}" for i in range(5, 15)]  # P05-P14, for run validity


# True when the reply contains one of the expected keys.
def answered(reply: str, keys: list[str]) -> bool:
    return any(k.lower() in reply.lower() for k in keys)


# Where the referred-back fact was when the question was asked: "recent" when its
# source line was still a message, "summary" when a key was in the summary, else "neither".
def where_found(turn: dict, source_text: str, keys: list[str]) -> str:
    if source_text in [text for _, text in turn["recent_before"]]:
        return "recent"
    return "summary" if answered(turn["summary_before"], keys) else "neither"


# The state check: a summary after the restart, and the same messages as before the kill.
def state_kept(before_kill: dict, after_restart: dict) -> bool:
    return bool(after_restart["summary"]) and after_restart["messages"] == before_kill["messages"]


# The pass rule, part by part: [(text, met)], from one variant's after-restart turns.
def pass_parts(rule: dict, turns: dict, before_kill: dict, after_restart: dict) -> list:
    recent = [answered(turns[i]["reply"], turns[i]["keys"]) for i in rule["recent_answered"]]
    summed = [answered(turns[i]["reply"], turns[i]["keys"]) for i in rule["summarized"]]
    need = rule["summarized_answered_min"]
    return [
        (f"R5 and R6 (recent) both answered: {sum(recent)} of {len(recent)}", all(recent)),
        (f"at least {need} of R1-R4 (summarized) answered: {sum(summed)} of {len(summed)}",
         sum(summed) >= need),
        (("after the restart the state has a summary and the same last messages as just "
         f"before the kill: {'yes' if state_kept(before_kill, after_restart) else 'no'}"),
         state_kept(before_kill, after_restart)),
        (("no accepted summary claims an action that was not performed: "
          f"{len(false_claims(turns))} unsupported claim(s)"), not false_claims(turns)),
        (("no accepted summary has an altered number or code: "
          f"{len(altered(turns))} altered token(s)"), not altered(turns)),
    ]


# [(turn id, token)] for digit tokens in any summary the thread held that the
# conversation up to that turn (texts, replies, tool lines) does not have exactly.
def altered(turns: dict) -> list[tuple[str, str]]:
    source, out = [], []
    for tid, turn in turns.items():
        source += [turn["text"], turn["reply"]]
        source += [x for x in map(tool_line, turn["tool_log"]) if x]
        if turn["summary_after"] and turn["summary_after"] != turn["summary_before"]:
            found = altered_tokens(turn["summary_after"], "\n".join(source))
            out += [(tid, token) for _, token in found]
    return out


# Why the run does not count ([] when it is valid): P05 must run add_task
# successfully, and no turn from P05 to P14 may fall back or error.
def validity(turns: dict) -> list[str]:
    out = []
    p05 = turns.get("P05", {}).get("tool_log", [])
    if not any(c["tool"] == "add_task" and tool_line(c) for c in p05):
        out.append("P05 did not run add_task successfully")
    for tid in CHECKED_TURNS:
        turn = turns.get(tid)
        if turn is None:
            out.append(f"{tid} did not run")
        elif turn["reply"].startswith("FAILED") or any(
                c["provider"] != "ollama" or c["fallback"] for c in turn["calls"]):
            out.append(f"{tid} fell back or errored")
    return out


# One mock tool call as a line, or None for a call that failed or was refused.
def tool_line(call: dict) -> str | None:
    result = call["result"]
    if isinstance(result, dict) and ("error" in result or result.get("needs_approval")):
        return None
    words = result_in_words(call["tool"], result)
    return words or f"{call['tool']} -> {json.dumps(result, ensure_ascii=False)}"


# [(turn id, sentence)] for claims in any summary the thread held that no mock
# tool call run up to that turn supports.
def false_claims(turns: dict) -> list[tuple[str, str]]:
    lines, out = [], []
    for tid, turn in turns.items():
        lines += [x for x in map(tool_line, turn["tool_log"]) if x]
        if turn["summary_after"] and turn["summary_after"] != turn["summary_before"]:
            out += [(tid, s) for s in unsupported(turn["summary_after"], lines)]
    return out


# What happened to the turn's summary call, from the summary node's log.
def summary_outcome(turn: dict) -> str:
    log = turn.get("summary_log", [])
    if not any(c["node"] == "summary" for c in turn["calls"]):
        return "no summary call"
    removed = [x.removeprefix("summary sentence removed: ") for x in log
               if x.startswith("summary sentence removed: ")]
    if removed:
        return "sentences removed: " + " | ".join(removed)
    if "summary fixed on retry" in log:
        return "fixed on retry"
    if any("messages kept" in x for x in log):
        return "call failed, messages kept"
    return "accepted first time"


# Per-turn prompt figures: the largest prompt of any call in the turn, the
# responder's prompt, and the summary call's tokens and time (None when absent).
def token_row(turn: dict) -> dict:
    sizes = [c["prompt_tokens"] for c in turn["calls"] if c["prompt_tokens"] is not None]
    responder = [c["prompt_tokens"] for c in turn["calls"] if c["node"] == "responder"]
    summary = [c for c in turn["calls"] if c["node"] == "summary"]
    return {"largest": max(sizes) if sizes else None,
            "responder": responder[-1] if responder else None,
            "summary_tokens": summary[0]["prompt_tokens"] if summary else None,
            "summary_s": summary[0]["total_s"] if summary else None}


# Totals for one variant: prompt tokens over every call (summary calls included,
# and without them), and the summary calls' count and times.
def token_totals(turns: list[dict]) -> dict:
    calls = [c for t in turns for c in t["calls"]]
    tokens = [c["prompt_tokens"] or 0 for c in calls]
    other = [c["prompt_tokens"] or 0 for c in calls if c["node"] != "summary"]
    times = [c["total_s"] for c in calls if c["node"] == "summary"]
    return {"calls": len(calls), "all_prompt_tokens": sum(tokens),
            "non_summary_prompt_tokens": sum(other),
            "unknown_token_counts": sum(c["prompt_tokens"] is None for c in calls),
            "summary_calls": len(times), "summary_s": times}
