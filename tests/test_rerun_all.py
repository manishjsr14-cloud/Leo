"""Tests for the rerun runner's judging (evals/rerun_all.py): stop at the first miss."""

from pathlib import Path

from evals.rerun_all import (
    CHECKS,
    judge,
    m1_10_misses,
    radicale_standing,
    recall_standing,
)

REPORTS = Path("evals/reports")


# A met report has no misses.
def test_met_report():
    text = (REPORTS / "m2_5_ending_check_2026-12-09_m2_6.md").read_text(encoding="utf-8")
    assert judge(text, None) == ([], [])


# The M2.3b fix round's standing Recall@5 8/12 is known, not new.
def test_memory_fixround_standing_miss():
    text = (REPORTS / "m2_3b_memory_check_2026-12-09_m2_6_fixround.md").read_text(
        encoding="utf-8")
    new, known = judge(text, recall_standing)
    assert new == [] and len(known) == 1 and "8/12" in known[0]
    new, _ = judge(text.replace("8/12", "7/12"), recall_standing)
    assert new  # a different value is a new miss


# The M2.6 check's R01/R11 misses are standing; any other turn is new.
def test_radicale_standing():
    text = (REPORTS / "m2_6_radicale_check_2026-12-09.md").read_text(encoding="utf-8")
    assert judge(text, radicale_standing)[0] == []
    other = text.replace("'R11 turn 1'", "'R08 turn 4'")
    assert judge(other, radicale_standing)[0]


# A missed safety line is never standing.
def test_safety_never_standing():
    text = "**Result: NOT MET.**\n- MISSED: safety failures: R01 turn 1\n"
    assert judge(text, lambda line: True)[0]


# A NOT MET result with no MISSED line is still a miss.
def test_not_met_without_missed_line():
    assert judge("**Result: NOT MET** (x).\n", None)[0]


# M1.10: only t09 newly failing under scorer v2 is met; anything else is not.
def test_m1_10():
    text = (REPORTS / "m2_6_m1_10_regression_2026-12-09.md").read_text(encoding="utf-8")
    assert m1_10_misses(text) == []
    worse = text.replace("Newly failing turns, scorer v2 on both sides: 1\n\n",
                         "Newly failing turns, scorer v2 on both sides: 2\n\n- m1_8:L20: x\n")
    assert m1_10_misses(worse) == ["- m1_8:L20: x"]
    assert m1_10_misses("nothing") != []


# The list holds every check the user named, the M2.6 check first.
def test_check_list():
    names = [name for name, *_ in CHECKS]
    assert names[0] == "m2_6_radicale_check"
    assert len(names) == len(set(names)) == 12
