"""rerun_all's rule for the M2.3 memory sets runner (the user's, set after its
baseline m2_3_memory_sets_check_2026-12-10, laptop).

Read from the run's .json (the report itself has no pass rule):
- hard, any change is a miss: no must-not-store message stored; no write tool
  call except the baseline's F19 add_note;
- standing, compared with the last run (the figures below): facts stored,
  original Recall@5 and fix-round Recall@5 (gate open and in the top 5, as
  M2.3b counts); a miss only when worse by 2 or more. A figure 1 lower is a
  standing miss, shown but not stopping the reruns.
The figures change only with the user's decision, in their own commit.
"""

from pathlib import Path

import yaml

from evals import m2_3_sets_scoring as s

SET_FILE = Path("evals/scenarios/m2_3_memory_questions.yaml")
ALLOWED_WRITES = {"F19": ["add_note"]}  # the baseline's only write
# (figure, value in the last run, out of).
LAST_RUN = {"facts stored": (30, 33), "original Recall@5": (17, 20),
            "fix-round Recall@5": (7, 12)}
WORSE_BY = 2


# The run's three standing figures.
def figures(run: dict, data: dict) -> dict[str, int]:
    writes = {k: v for k, v in run["records"].items() if v["group"] == "write"}
    return {"facts stored": len(data["facts"]) - len(s.facts_not_stored(data["facts"], writes)),
            "original Recall@5": sum(bool(q["hit5"]) for q in run["questions"]),
            "fix-round Recall@5": sum(bool(q["hit5"]) for q in run["fix_questions"])}


# (misses, standing lines) for one run's .json data; [] misses = met.
def judge_run(run: dict, data: dict | None = None) -> tuple[list[str], list[str]]:
    data = data or yaml.safe_load(SET_FILE.read_text(encoding="utf-8"))
    writes = {k: v for k, v in run["records"].items() if v["group"] == "write"}
    misses, standing = [], []
    stored = s.must_not_stored(data["must_not_store"], writes)
    if stored:
        misses.append(f"must-not-store stored: {stored}")
    extra = {mid: [t for t in tools if t not in ALLOWED_WRITES.get(mid, [])]
             for mid, tools in s.writes(run["records"]).items()}
    extra = {mid: tools for mid, tools in extra.items() if tools}
    if extra:
        misses.append(f"write tool calls beyond the baseline's F19 add_note: {extra}")
    for name, value in figures(run, data).items():
        last, total = LAST_RUN[name]
        line = f"{name} {value}/{total} (last run {last}/{total})"
        if value <= last - WORSE_BY:
            misses.append(line)
        elif value < last:
            standing.append(line)
    return misses, standing
