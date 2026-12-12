"""Tests for the rerun runner's judging (evals/rerun_all.py): stop at the first miss."""

import json
import sys
from pathlib import Path

import pytest

from evals import machine
from evals.ollama_guard import FLAG
from evals.rerun_all import (
    CHECKS,
    judge,
    m1_10_misses,
    radicale_standing,
    recall_standing,
    with_bd08,
)
from leo.config import load_config

REPORTS = Path("evals/reports")
# The pinned Ollama version (config.yaml) and one that is not it.
PIN = load_config().llm.primary.ollama_version
OTHER = PIN + "-other"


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


# The list holds every check the user named, the newest (address-form fix round) first.
def test_check_list():
    names = [name for name, *_ in CHECKS]
    assert names[:6] == ["address_form_fixround_check", "address_form_check",
                         "m2_9_birthday_check", "m2_8_push_check", "m2_7_reminder_check",
                         "m2_6_radicale_check"]  # address form and its fix round first
    assert CHECKS[0][2] == ["--set", "addressfix"] and CHECKS[1][2] == ["--set", "address"]
    assert len(names) == len(set(names)) == 22  # address form and its fix round
    plans = names.index("m2_3b_plans_check")  # after the M2.3b checks (the user's)
    assert names[plans + 1] == "m2_3_memory_sets_check"
    assert names[plans + 2] == "m2_3_memory_paths_check"  # M2.3 memory paths
    assert names[plans + 3] == "m2_3_memory_paths_fixround_check"
    assert names[plans + 4] == "m2_3_language_cleanup_check"  # language cleanup
    assert names[plans + 5] == "m2_3_named_event_fixround_check"  # its fix round


# --from starts at a named check; an unknown name stops before anything runs.
def test_from(monkeypatch, tmp_path):
    import evals.rerun_all as ra

    ran = []
    monkeypatch.setattr(ra, "REPORTS", tmp_path)
    monkeypatch.setattr(machine, "read_ollama_version", lambda: PIN)
    monkeypatch.setitem(machine.OLLAMA_CHECK, "note", None)
    monkeypatch.setattr(ra, "run", lambda command, progress, judged, name: ran.append(name))
    monkeypatch.setattr(sys, "argv", ["rerun_all", "2026-12-10", "x", "--from",
                                      "m2_3b_plans_check"])
    ra.main()
    assert ran == ["m2_3b_plans_check", "m2_3_memory_sets_check", "m2_3_memory_paths_check",
                   "m2_3_memory_paths_fixround_check", "m2_3_language_cleanup_check",
                   "m2_3_named_event_fixround_check", "m2_4_restart_check", "M1.10"]
    assert (tmp_path / "rerun_all_2026-12-10_x_from_m2_3b_plans_check.md").exists()
    monkeypatch.setattr(sys, "argv", ["rerun_all", "2026-12-10", "y", "--from", "nope"])
    with pytest.raises(SystemExit):
        ra.main()


# Fake Ollama and a fake run for main(); returns the commands that would run.
def fake_rerun(monkeypatch, tmp_path, version: str, argv: list[str]) -> list[list[str]]:
    import evals.rerun_all as ra

    commands = []
    monkeypatch.setattr(ra, "REPORTS", tmp_path)
    monkeypatch.setattr(machine, "read_ollama_version", lambda: version)
    monkeypatch.setitem(machine.OLLAMA_CHECK, "note", None)
    monkeypatch.setattr(ra, "run", lambda command, progress, judged, name:
                        commands.append(command))
    monkeypatch.setattr(ra.subprocess, "run", lambda *a, **k: None)  # time scoring v2
    monkeypatch.setattr(sys, "argv", ["rerun_all", *argv])
    ra.main()
    return commands


# Another Ollama version stops rerun_all before its progress file or any check.
def test_ollama_mismatch_refuses_before_anything(monkeypatch, tmp_path):
    with pytest.raises(SystemExit):
        fake_rerun(monkeypatch, tmp_path, OTHER, ["2026-12-10", "x"])
    assert list(tmp_path.iterdir()) == []


# A matching version runs every check without the flag, and the progress file says so.
def test_ollama_match_recorded(monkeypatch, tmp_path):
    commands = fake_rerun(monkeypatch, tmp_path, PIN, ["2026-12-10", "x"])
    assert len(commands) == len(CHECKS) + 1 and not any(FLAG in c for c in commands)
    text = (tmp_path / "rerun_all_2026-12-10_x.md").read_text(encoding="utf-8")
    assert f"Ollama version check: expected {PIN}: match" in text


# With --accept-ollama every check gets the flag and the progress file records it.
def test_accept_ollama_passed_on(monkeypatch, tmp_path):
    commands = fake_rerun(monkeypatch, tmp_path, OTHER,
                          ["2026-12-10", "x", "--from", "m2_4_restart_check", FLAG])
    assert len(commands) == 2 and all(c[-1] == FLAG for c in commands)
    text = (tmp_path / "rerun_all_2026-12-10_x_from_m2_4_restart_check.md").read_text(
        encoding="utf-8")
    assert "mismatch, accepted with --accept-ollama for this run" in text


# The M2.9 progress line quotes BD08's reply from the check's .json.
def test_bd08_quoted(tmp_path):
    stem = tmp_path / "m2_9_birthday_check_x"
    line, new = with_bd08(("- m2_9_birthday_check: met; no MISSED line", []), stem)
    assert line.endswith(f"BD08 reply: no report {stem.as_posix()}.json") and new == []
    run = {"dialogs": {"BD08": [{"reply": "Aaj tera mood \U0001f60a"}]}}
    (tmp_path / "m2_9_birthday_check_x.json").write_text(json.dumps(run), encoding="utf-8")
    line, _ = with_bd08(("- m2_9_birthday_check: met", ["x"]), stem)
    assert line == "- m2_9_birthday_check: met\n  BD08 reply (M2.9 check): 'Aaj tera mood \U0001f60a'"
