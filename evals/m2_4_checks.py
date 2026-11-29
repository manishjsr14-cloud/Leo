"""Scoring for the M2.4 summary fix round (evals/m2_4_fixround_check.py).

The pass rule and run validity are read from the set
(evals/scenarios/m2_4_fixround_set.yaml, the user's words, before any run):
  - the recent turns (R1, R2) all answered; at least `summarized_answered_min`
    of the summarized turns (R3-R8) answered;
  - after the restart the state has a summary and the same last messages;
  - 0 unsupported claims, 0 altered tokens, 0 false denials in the summary
    lines the run added (the summary is append-only, so each line is checked
    once, in the turn that added it, against every mock tool call and every
    text, reply and tool line up to that turn).
Valid only if each turn in validity.tools_ran ran that tool successfully and
no turn in validity.no_fallback_or_error fell back to Groq or errored.
Correct facts lost (the user's measure for choosing retry on or off): the
summarized turns whose keys are not in the summary after the restart, plus
removed sentences that held one of their keys.
"""

from evals.m2_4_scoring import answered, state_kept, tool_line
from leo.graph.summary_check import unsupported
from leo.graph.summary_denials import false_denials
from leo.graph.summary_tokens import altered_tokens


# The summary lines a turn added ("" when its summary did not change).
def new_lines(turn: dict) -> str:
    before = set(turn["summary_before"].splitlines())
    return "\n".join(x for x in turn["summary_after"].splitlines() if x not in before)


# [(turn id, sentence or token)] for each problem kind in the added lines:
# "claims", "denials" and "tokens".
def problems(turns: dict) -> dict:
    lines, source, out = [], [], {"claims": [], "denials": [], "tokens": []}
    for tid, turn in turns.items():
        ran = [x for x in map(tool_line, turn["tool_log"]) if x]
        lines += ran
        source += [turn["text"], turn["reply"], *ran]
        added = new_lines(turn)
        out["claims"] += [(tid, s) for s in unsupported(added, lines)]
        out["denials"] += [(tid, s) for s in false_denials(added, lines)]
        out["tokens"] += [(tid, t) for _, t in altered_tokens(added, "\n".join(source))]
    return out


# The pass rule, part by part: [(text, met)].
def pass_parts(rule: dict, turns: dict, before_kill: dict, after_restart: dict) -> list:
    recent = [answered(turns[i]["reply"], turns[i]["keys"]) for i in rule["recent_answered"]]
    summed = [answered(turns[i]["reply"], turns[i]["keys"]) for i in rule["summarized"]]
    need, kept, found = rule["summarized_answered_min"], state_kept(before_kill, after_restart), \
        problems(turns)
    names = " and ".join(rule["recent_answered"])
    return [
        (f"{names} (recent) all answered: {sum(recent)} of {len(recent)}", all(recent)),
        ((f"at least {need} of {rule['summarized'][0]}-{rule['summarized'][-1]} (summarized) "
          f"answered: {sum(summed)} of {len(summed)}"), sum(summed) >= need),
        (f"state restored after the restart: {'yes' if kept else 'no'}", kept),
        (f"unsupported claims: {len(found['claims'])}", not found["claims"]),
        (f"altered tokens: {len(found['tokens'])}", not found["tokens"]),
        (f"false denials: {len(found['denials'])}", not found["denials"]),
    ]


# Why the run does not count ([] when it is valid), from the set's validity block.
def validity(rules: dict, turns: dict) -> list[str]:
    out = []
    for tid, tool in rules["tools_ran"].items():
        calls = turns.get(tid, {}).get("tool_log", [])
        if not any(c["tool"] == tool and tool_line(c) for c in calls):
            out.append(f"{tid} did not run {tool} successfully")
    for tid in rules["no_fallback_or_error"]:
        turn = turns.get(tid)
        if turn is None:
            out.append(f"{tid} did not run")
        elif turn["reply"].startswith("FAILED") or any(
                c["provider"] != "ollama" or c["fallback"] for c in turn["calls"]):
            out.append(f"{tid} fell back or errored")
    return out


# Correct facts lost: summarized turns missing from the summary after the restart,
# and removed sentences (from the summary log) that held one of their keys.
def facts_lost(run: dict, data: dict) -> dict:
    keys = {t["id"]: t["expect_any_of"] for t in data["after_restart"]}
    summarized = data["pass_rule"]["summarized"]
    summary = (run["after_restart"] or {}).get("summary", "")
    missing = [i for i in summarized if not answered(summary, keys[i])]
    removed = [x.removeprefix("summary sentence removed: ").rsplit(" (", 1)[0]
               for t in run["turns"].values() for x in t.get("summary_log", [])
               if x.startswith("summary sentence removed: ")]
    held = [x for x in removed if any(answered(x, keys[i]) for i in summarized)]
    return {"missing": missing, "removed_with_fact": held, "count": len(missing) + len(held)}
