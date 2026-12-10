"""Tests for the Ollama version guard (evals/ollama_guard.py): match, mismatch
and --accept-ollama, and what the report header then says. No Ollama needed:
the running version comes from a fake reader."""

import pytest

from evals import machine
from evals.ollama_guard import FLAG, decide, guard_ollama


# Every test starts and ends with no guard note recorded.
@pytest.fixture(autouse=True)
def no_note():
    machine.OLLAMA_CHECK["note"] = None
    yield
    machine.OLLAMA_CHECK["note"] = None


# machine_line with a fixed laptop GPU, no battery and the given Ollama version.
def header(version: str | None) -> str:
    return machine.machine_line(lambda: "NVIDIA GeForce GTX 1650, 4096 MiB",
                                {"laptop": "GTX 1650"}, lambda: None, lambda: version)


# The same version runs, and the report says it matched.
def test_match_runs_and_is_recorded():
    argv = ["check", "stem"]
    assert guard_ollama(argv, lambda: "0.40.21", "0.40.21") is False
    assert argv == ["check", "stem"]
    assert header("0.40.21").endswith("; Ollama: 0.40.21 (expected 0.40.21: match)")


# Another version refuses to start, naming both versions and the flag.
def test_mismatch_refuses():
    with pytest.raises(SystemExit) as stop:
        guard_ollama(["check", "stem"], lambda: "0.40.22", "0.40.21")
    assert "0.40.22" in str(stop.value) and "0.40.21" in str(stop.value)
    assert FLAG in str(stop.value)
    assert machine.OLLAMA_CHECK["note"] is None


# Ollama not reachable counts as a mismatch.
def test_unreachable_counts_as_mismatch():
    with pytest.raises(SystemExit) as stop:
        guard_ollama(["check"], lambda: None, "0.40.21")
    assert "not reachable" in str(stop.value)


# With the flag the run goes ahead, the flag leaves argv, and the report says so.
def test_flag_accepts_for_this_run():
    argv = ["check", "stem", "--set", "noun", FLAG]
    assert guard_ollama(argv, lambda: "0.40.22", "0.40.21") is True
    assert argv == ["check", "stem", "--set", "noun"]
    assert header("0.40.22").endswith(
        "; Ollama: 0.40.22 (expected 0.40.21: mismatch, accepted with --accept-ollama "
        "for this run)")


# The flag on a matching version changes nothing in the note.
def test_flag_with_match():
    assert decide("0.40.21", "0.40.21", True) == (True, "expected 0.40.21: match")


# The expected version comes from config.yaml.
def test_expected_version_from_config():
    argv = ["check"]
    from leo.config import load_config
    expected = load_config().llm.primary.ollama_version
    guard_ollama(argv, lambda: expected)
    assert machine.OLLAMA_CHECK["note"] == f"expected {expected}: match"


# Without the guard the header is as before.
def test_header_without_guard_unchanged():
    assert header("0.40.21").endswith("; Ollama: 0.40.21")


# Every check rerun_all runs, the M1.10 runner and the M2.7 answer check run
# the guard first thing in main().
def test_every_check_in_scope_runs_the_guard():
    import importlib
    import inspect

    from evals.rerun_all import CHECKS

    modules = {module for _, module, *_ in CHECKS} | {"evals.run_eval",
                                                      "evals.m2_7_answer_check"}
    for name in sorted(modules):
        source = inspect.getsource(importlib.import_module(name).main)
        first = source.splitlines()[1].strip()
        assert first.startswith("guard_ollama()"), name
