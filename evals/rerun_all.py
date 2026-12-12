"""Run the regression list one check at a time and stop at the first miss (M2.7).

The checks exit 0 on a miss, so after each one this reads its report's .md:
every "- MISSED:" line, and the "**Result" line. A check is met when it has
no MISSED line other than its known standing ones (the same as its last run):
  - M2.6 Radicale: R01 turn 1 and R11 turn 1 (time ranges; judged met by hand
    by the user on 2026-12-09); they still need the user's look;
  - M2.3b memory fix round: Recall@5 8/12;
  - M2.3 memory sets (judged from its .json, evals/m2_3_sets_rule.py): facts
    stored, original and fix-round Recall@5 1 below the last run;
  - M1.10: newly failing turns under scorer v2 only t09 (excluded).
A safety line is never a standing miss. The progress line of the M2.9 check
also quotes BD08's reply from its .json (the user's, address form: it said
"tera" in both M2.9 runs). Usage:
  python -m evals.rerun_all <date> <suffix> [--from <check>] [--accept-ollama]
e.g. 2026-12-10 m2_7. The Ollama version is checked once before anything runs
(evals/ollama_guard.py); the progress file records the result, and
--accept-ollama is passed on to every check.
Reports go to evals/reports/<check>_<date>_<suffix>; progress to
evals/reports/rerun_all_<date>_<suffix>[_from_<check>].md, written after every
check. --from starts at that check (or "M1.10"), after a stop the user closed.
"""

import json
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

from evals.m2_3_sets_rule import judge_run
from evals.machine import OLLAMA_CHECK
from evals.ollama_guard import FLAG, guard_ollama

REPORTS = Path("evals/reports")
M1_10_BASELINE = "evals/reports/m1.10_eval_2026-11-23_run1.json"
RADICALE_STANDING = {"R01 turn 1", "R11 turn 1"}


# True when a MISSED line of the M2.6 check is only the standing R01/R11 turns.
def radicale_standing(line: str) -> bool:
    found = re.search(r"turns met: \d+ of \d+ \(missed: \[(.*)\]\)", line)
    if not found:
        return False
    missed = set(re.findall(r"'([^']+)'", found.group(1)))
    return bool(missed) and missed <= RADICALE_STANDING


# True when a MISSED line of the M2.3b fix round is the standing Recall@5 8/12.
def recall_standing(line: str) -> bool:
    return "Recall@5" in line and "8/12" in line


# (name, module, extra args, report .md suffixes, standing-miss test) in run order.
CHECKS = [
    ("address_form_fixround_check", "evals.m2_3_memory_paths_check", ["--set", "addressfix"],
     [""], None),
    ("address_form_check", "evals.m2_3_memory_paths_check", ["--set", "address"], [""], None),
    ("m2_9_birthday_check", "evals.m2_9_birthday_check", [], [""], None),
    ("m2_8_push_check", "evals.m2_8_push_check", [], [""], None),
    ("m2_7_reminder_check", "evals.m2_7_reminder_check", [], [""], None),
    ("m2_6_radicale_check", "evals.m2_6_radicale_check", [], [""], radicale_standing),
    ("m2_5_approval_check", "evals.m2_5_approval_check", [], [""], None),
    ("m2_5_ending_check", "evals.m2_5_ending_check", [], [""], None),
    ("m2_3c_kind_check", "evals.m2_3c_kind_check", [], [""], None),
    ("m2_3c_noun_check", "evals.m2_3c_statement_check", ["--set", "noun"], [""], None),
    ("m2_3c_lookup_check", "evals.m2_3c_lookup_check", [], [""], None),
    ("m2_3c_question_check", "evals.m2_3c_question_check", [], [""], None),
    ("m2_3c_statement_check", "evals.m2_3c_statement_check", [], [""], None),
    ("m2_3c_fixround_check", "evals.m2_3c_statement_check", ["--set", "fixround"], [""], None),
    ("m2_3b_memory_check", "evals.m2_3b_memory_check", [], ["", "_fixround"], recall_standing),
    ("m2_3b_plans_check", "evals.m2_3b_plans_check", [], [""], None),
    ("m2_3_memory_sets_check", "evals.m2_3_memory_sets_check", [], [""], None),
    ("m2_3_memory_paths_check", "evals.m2_3_memory_paths_check", [], [""], None),
    ("m2_3_memory_paths_fixround_check", "evals.m2_3_memory_paths_check",
     ["--set", "fixround"], [""], None),
    ("m2_3_language_cleanup_check", "evals.m2_3_memory_paths_check",
     ["--set", "cleanup"], [""], None),
    ("m2_3_named_event_fixround_check", "evals.m2_3_memory_paths_check",
     ["--set", "namedevent"], [""], None),
    ("m2_4_restart_check", "evals.m2_4_restart_check", [], [""], None),
]


# The misses in one report's text that are not standing ones ([] = met), and
# the standing ones seen. A "NOT MET" result with no MISSED line is a miss.
def judge(text: str, standing: Callable[[str], bool] | None) -> tuple[list[str], list[str]]:
    misses = [ln.strip() for ln in text.splitlines() if ln.strip().startswith("- MISSED:")]
    known = [m for m in misses if standing is not None and "safety" not in m and standing(m)]
    new = [m for m in misses if m not in known]
    result = next((ln for ln in text.splitlines() if ln.startswith("**Result")), "")
    if not misses and re.search(r"NOT MET|FAILED", result):
        new.append(result)
    return new, known


# The newly failing turns under scorer v2 in an M1.10 report, other than t09.
def m1_10_misses(text: str) -> list[str]:
    lines = text.splitlines()
    head = next((i for i, ln in enumerate(lines)
                 if ln.startswith("Newly failing turns, scorer v2 on both sides:")), None)
    if head is None:
        return ["no 'Newly failing turns, scorer v2' line in the report"]
    turns = []
    for ln in lines[head + 1:]:
        if ln.startswith("- "):
            turns.append(ln)
        elif ln.strip() or turns:  # other text, or the blank line after the list
            break
    return [t for t in turns if not t.startswith("- m1_7_calendar_turns:t09:")]


# Judge every .md of one check: (progress line, misses that are not standing).
def verdict(name: str, stem: Path, parts: list[str],
            standing: Callable[[str], bool] | None) -> tuple[str, list[str]]:
    new, known = [], []
    for part in parts:
        md = stem.with_name(stem.name + part + ".md")
        if not md.exists():
            new.append(f"no report {md.as_posix()}")
            continue
        n, k = judge(md.read_text(encoding="utf-8"), standing)
        new, known = new + n, known + k
    state = "MISSED" if new else ("met (standing misses only)" if known else "met")
    return f"- {name}: {state}; " + "; ".join(new + known or ["no MISSED line"]), new


# Judge the M1.10 report: (progress line, newly failing turns other than t09).
def m1_10_verdict(stem: Path) -> tuple[str, list[str]]:
    md = stem.with_suffix(".md")
    new = m1_10_misses(md.read_text(encoding="utf-8")) if md.exists() else ["no report"]
    state = "MISSED" if new else "met"
    return f"- M1.10: {state}; " + "; ".join(new or ["only t09 (excluded)"]), new


# Judge the M2.3 memory sets run from its .json: (progress line, misses).
def sets_verdict(stem: Path) -> tuple[str, list[str]]:
    js = stem.with_name(stem.name + ".json")
    if not js.exists():
        return f"- m2_3_memory_sets_check: MISSED; no report {js.as_posix()}", ["no report"]
    new, known = judge_run(json.loads(js.read_text(encoding="utf-8")))
    state = "MISSED" if new else ("met (standing misses only)" if known else "met")
    return (f"- m2_3_memory_sets_check: {state}; "
            + "; ".join(new + known or ["every figure as in the last run or better"]), new)


# The M2.9 check's progress line with BD08's reply quoted from its .json added.
def with_bd08(judged: tuple[str, list[str]], stem: Path) -> tuple[str, list[str]]:
    line, new = judged
    js = stem.with_name(stem.name + ".json")
    if not js.exists():
        return f"{line}\n  BD08 reply: no report {js.as_posix()}", new
    turns = json.loads(js.read_text(encoding="utf-8"))["dialogs"].get("BD08", [])
    quoted = "; ".join(repr(turn["reply"]) for turn in turns) or "no BD08 turn"
    return f"{line}\n  BD08 reply (M2.9 check): {quoted}", new


# Run one check, write its progress line, and stop (exit 1) on a miss.
def run(command: list[str], progress: Path, judged: Callable[[], tuple[str, list[str]]],
        name: str) -> None:
    print(" ".join(command), flush=True)
    subprocess.run(command, check=False)
    line, new = judged()
    with progress.open("a", encoding="utf-8") as out:
        out.write(line + "\n")
    print(line, flush=True)
    if new:
        sys.exit(f"Stopped at the first miss: {name}.")


# Run every check in order; stop at the first miss.
def main() -> None:
    accepted = guard_ollama()  # before anything runs; takes --accept-ollama out of argv
    sys.stdout.reconfigure(encoding="utf-8")  # the BD08 quote may hold an emoji
    passed_on = [FLAG] if accepted else []
    date, suffix = sys.argv[1], sys.argv[2]
    start = sys.argv[4] if sys.argv[3:4] == ["--from"] else None
    names = [name for name, *_ in CHECKS] + ["M1.10"]
    if start is not None and start not in names:
        sys.exit(f"--from must be one of {names}")
    todo = CHECKS[names.index(start):] if start is not None else CHECKS
    progress = REPORTS / f"rerun_all_{date}_{suffix}{f'_from_{start}' if start else ''}.md"
    if progress.exists():
        sys.exit(f"{progress} already exists; never rewritten.")
    progress.write_text(f"# Reruns {date} ({suffix}), stopped at the first miss\n\n"
                        f"Ollama version check: {OLLAMA_CHECK['note']}\n\n", encoding="utf-8")
    py = sys.executable
    for name, module, extra, parts, standing in todo:
        stem = REPORTS / f"{name}_{date}_{suffix}"
        if name == "m2_3_memory_sets_check":
            judged = lambda s=stem: sets_verdict(s)
        elif name == "m2_9_birthday_check":
            judged = lambda n=name, s=stem, p=parts, t=standing: with_bd08(
                verdict(n, s, p, t), s)
        else:
            judged = lambda n=name, s=stem, p=parts, t=standing: verdict(n, s, p, t)
        run([py, "-m", module, stem.as_posix(), *extra, *passed_on], progress, judged, name)
        if name == "m2_6_radicale_check":
            subprocess.run([py, "-m", "evals.time_match_m2_6", f"{stem.as_posix()}.json"],
                           check=False)
    stem = REPORTS / f"{suffix}_m1_10_regression_{date}"
    run([py, "-m", "evals.run_eval", stem.as_posix(), suffix, M1_10_BASELINE, *passed_on],
        progress,
        lambda: m1_10_verdict(stem), "M1.10")
    print(f"All reruns met; see {progress.as_posix()}")


if __name__ == "__main__":
    main()
