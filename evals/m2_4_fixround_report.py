"""The Markdown report of the M2.4 summary fix-round check (evals/m2_4_fixround_check.py)."""

from datetime import datetime

from evals import m2_4_checks as ck
from evals import m2_4_scoring as sc
from evals.m2_4_report import kill_lines, restart_rows, total_lines, turn_lines


# The result line from retry_on's parts and its run-validity problems.
def result_line(parts: list | None, invalid: list[str]) -> str:
    if invalid:
        return ("**Result: INVALID RUN** (does not count; the user decides what next): "
                + "; ".join(invalid) + ".")
    if parts is None:
        return "**Result: NOT MET** (a part of the run did not finish; see below)."
    if all(ok for _, ok in parts):
        return "**Result: PASSED** (every part of the pass rule met, retry_on)."
    return "**Result: NOT MET** (at least one part of the pass rule missed, retry_on)."


# Every summary call of one variant: its outcome and the lines it added; then
# the problems found in the added lines.
def summary_lines(run: dict) -> list[str]:
    out = []
    for tid, r in run["turns"].items():
        if sc.summary_outcome(r) == "no summary call":
            continue
        out += [f"- {tid}: {sc.summary_outcome(r)}",
                f"  - lines added: {ck.new_lines(r)!r}"]
    found = ck.problems(run["turns"])
    for kind, label in [("claims", "Unsupported claims"), ("tokens", "Altered numbers or codes"),
                        ("denials", "False denials")]:
        out.append(f"{label} in added lines: "
                   + ("; ".join(f"{t}: {s}" for t, s in found[kind]) or "none"))
    return out


# Correct facts lost by each variant, and which lost fewer (tie: retry_off).
def lost_lines(runs: dict, data: dict) -> list[str]:
    lost = {name: ck.facts_lost(run, data) for name, run in runs.items()}
    out = [f"- {name}: {x['count']} (missing from the summary after the restart: "
           f"{', '.join(x['missing']) or 'none'}; removed sentences with a fact: "
           f"{' | '.join(x['removed_with_fact']) or 'none'})" for name, x in lost.items()]
    fewer = "retry_on" if lost["retry_on"]["count"] < lost["retry_off"]["count"] else "retry_off"
    return out + [f"- Fewer correct facts lost (tie: retry_off): {fewer}"]


# The whole report.
def report(result: dict, data: dict) -> list[str]:
    runs, conv = result["runs"], result["conversation"]
    on = runs["retry_on"]
    out = [f"# M2.4 summary fix-round check ({datetime.now():%Y-%m-%d %H:%M})", "",
           result["machine"], f"Commit: {result['commit']}.", f"Check set: {result['set']}.",
           (f"Now for every turn: {result['now']}. Local model: {result['model']}. Memory off; "
            "all tools are mocks."),
           (f"Summary settings: summarize_after {conv['summarize_after']}, keep_messages "
            f"{conv['keep_messages']}, summary_max_lines {conv['summary_max_lines']}; "
            "variants retry_on and retry_off (conversation.summary_retry)."),
           "Databases left by the check: " + ", ".join(r["db"] for r in runs.values()) + ".",
           "", result_line(on["parts"], ck.validity(data["validity"], on["turns"])), "",
           "## Run validity (the user's rule)", ""]
    for name, run in runs.items():
        problems = ck.validity(data["validity"], run["turns"])
        out.append(f"- {name}: {'valid' if not problems else 'INVALID: ' + '; '.join(problems)}")
    for name, run in runs.items():
        label = "judged" if name == "retry_on" else "reported only"
        out += ["", f"## Pass rule: {name} ({label})", ""]
        out += [f"- {'met' if ok else 'MISSED'}: {text}" for text, ok in run["parts"] or []]
    out += ["", "## Correct facts lost", ""] + lost_lines(runs, data)
    out += ["", "## Kill and restart", ""]
    for name, run in runs.items():
        out += kill_lines(name, run)
    for name, run in runs.items():
        out += ["", f"## After the restart: {name}", ""] + restart_rows(run, data)
    for name, run in runs.items():
        out += ["", f"## Summary calls: {name}", ""] + summary_lines(run)
    out += ["", "## Prompt tokens and summary-call times (reported only)", ""] + total_lines(runs)
    for name, run in runs.items():
        out += ["", f"## Turns: {name}", ""] + turn_lines(run)
    return out
