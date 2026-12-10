"""Tests for rerun_all's rule for the M2.3 memory sets runner (evals/m2_3_sets_rule.py),
starting from the committed baseline run's .json."""

import copy
import json
from pathlib import Path

from evals.m2_3_sets_rule import judge_run
from evals.rerun_all import sets_verdict

STEM = Path("evals/reports/m2_3_memory_sets_check_2026-12-10")
BASELINE = json.loads(STEM.with_name(STEM.name + ".json").read_text(encoding="utf-8"))


# A copy of the baseline to change.
def baseline() -> dict:
    return copy.deepcopy(BASELINE)


# Turn `n` gate-and-top-5 hits of a question list into misses.
def lose_hits(questions: list[dict], n: int) -> None:
    for q in [q for q in questions if q["hit5"]][:n]:
        q["hit5"] = False


# The baseline itself is met, with nothing standing.
def test_baseline_is_met():
    assert judge_run(baseline()) == ([], [])
    line, new = sets_verdict(STEM)
    assert new == [] and line.startswith("- m2_3_memory_sets_check: met;")


# A must-not-store message stored is a miss.
def test_must_not_store_stored_is_a_miss():
    run = baseline()
    run["records"]["N01"]["created"] = [99]
    assert any("must-not-store" in m for m in judge_run(run)[0])


# F19's add_note is allowed; any other write, or another write at F19, is a miss.
def test_writes():
    run = baseline()
    run["records"]["F19"]["tool_log"] = []
    assert judge_run(run)[0] == []  # F19's note not written: fine
    run["records"]["Q01"]["tool_log"] = [{"tool": "add_task", "args": {}, "result": "ok"}]
    assert any("Q01" in m for m in judge_run(run)[0])
    run = baseline()
    run["records"]["F19"]["tool_log"].append({"tool": "add_task", "args": {}, "result": "ok"})
    assert any("F19" in m for m in judge_run(run)[0])


# One lower is standing; two lower is a miss, for each figure.
def test_standing_figures():
    run = baseline()
    lose_hits(run["questions"], 1)
    assert judge_run(run) == ([], ["original Recall@5 16/20 (last run 17/20)"])
    lose_hits(run["questions"], 1)
    assert judge_run(run)[0] == ["original Recall@5 15/20 (last run 17/20)"]
    run = baseline()
    lose_hits(run["fix_questions"], 2)
    assert judge_run(run)[0] == ["fix-round Recall@5 5/12 (last run 7/12)"]
    run = baseline()
    for fid in ("F01", "F02"):
        run["records"][fid]["created"] = []
    assert judge_run(run)[0] == ["facts stored 28/33 (last run 30/33)"]


# Better than the last run is met.
def test_better_is_met():
    run = baseline()
    for q in run["fix_questions"]:
        q["hit5"] = True
    assert judge_run(run) == ([], [])


# No .json is a miss.
def test_missing_report(tmp_path):
    line, new = sets_verdict(tmp_path / "none")
    assert new and "MISSED" in line
