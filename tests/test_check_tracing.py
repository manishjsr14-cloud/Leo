"""Langfuse traces from checks (evals/check_tracing.py): tags, the config switch,
and a check never failing because Langfuse is down.

The turns here are answered by code (a "haan" with nothing pending), on the
checks' own mock graph; the chat fails if the model is ever called. No test
talks to a real Langfuse: the unreachable one is 127.0.0.1:9, in a subprocess
so the real client never touches this test process."""

import subprocess
import sys
from datetime import datetime

import pytest

from evals import check_tracing
from evals.eval_graph import mock_graph
from evals.m2_3b_check_turns import mock_data
from leo import cli
from leo.config import load_config
from leo.ops import tracing
from leo.ops.langfuse_tracer import LangfuseTracer
from leo.ops.trace_tags import request_tags
from tests.test_tracing_setup import FakeLangfuse
from tests.tracing_fakes import FakeTracer

NOW = datetime.fromisoformat("2026-11-30T09:00:00+05:30")
NOTHING_PENDING = "haan"  # answered by the approval node in code
ANSWER = "Abhi kisi jawab ka intezaar nahi hai."  # its code reply (Hinglish)


# Every test leaves tracing as it found it: off, no extra tags.
@pytest.fixture(autouse=True)
def tracing_off():
    yield
    tracing.set_tracer(tracing.NullTracer())
    tracing.set_extra([], {}, "")
    tracing.reset_warning()


# A chat that fails the test if the model is called.
def no_model(*args, **kwargs):
    raise AssertionError("the model must not be called")


# One check-style turn on the mock graph, inside a check line; returns the reply.
def check_turn(line_id: str = "L01") -> str:
    graph = mock_graph(no_model, load_config(), NOW, mock_data(), [], [])
    with check_tracing.line(line_id):
        return str(cli.run_turn(graph, [], NOTHING_PENDING, False)[0].content)


# A setup function that installs `tracer` and reports tracing on.
def installs(tracer):
    def setup(config, secrets):
        tracing.set_tracer(tracer)
        return True
    return setup


# Every check trace carries env:check, check:, run: and line:, and the run's session.
def test_check_traces_are_tagged():
    fake = FakeTracer()
    assert check_tracing.start("m2_3c_lookup_check", "m2_3c_lookup_check_2026-12-10_x",
                               setup=installs(fake)) is True
    assert ANSWER in check_turn("W04")
    root = fake.named("chat")["fields"]
    assert {"env:check", "check:m2_3c_lookup_check", "run:m2_3c_lookup_check_2026-12-10_x",
            "line:W04"} <= set(root["tags"])
    assert root["session_id"] == "m2_3c_lookup_check:m2_3c_lookup_check_2026-12-10_x"
    assert root["metadata"]["env"] == "check" and root["metadata"]["line"] == "W04"


# The line tag is only on the traces opened inside its line.
def test_line_tag_ends_with_its_line():
    fake = FakeTracer()
    check_tracing.start("c", "r", setup=installs(fake))
    check_turn("A")
    check_turn("B")
    roots = [s["fields"]["tags"] for s in fake.spans if s["name"] == "chat"]
    assert [t for t in roots[0] if t.startswith("line:")] == ["line:A"]
    assert [t for t in roots[1] if t.startswith("line:")] == ["line:B"]


# With tracing.checks off, setup is never called and nothing is sent.
def test_switch_off_sends_nothing(monkeypatch):
    config = load_config()
    off = config.model_copy(update={"tracing": config.tracing.model_copy(
        update={"checks": False})})
    monkeypatch.setattr(check_tracing, "load_config", lambda: off)
    called = []
    assert check_tracing.start("c", "r", setup=lambda c, s: called.append(1)) is False
    assert called == [] and isinstance(tracing.current_tracer(), tracing.NullTracer)
    assert ANSWER in check_turn()


# Langfuse failing partway through a check turns tracing off; the turn still answers.
def test_langfuse_failing_mid_check_never_breaks_it():
    check_tracing.start("c", "r", setup=installs(LangfuseTracer(
        FakeLangfuse(fail=True), propagate=lambda **k: None)))
    assert ANSWER in check_turn()
    assert tracing.current_tracer().broken


# The CLI sets no extra tags, so its request traces are as before (no env:check).
def test_cli_traces_unchanged():
    fake = FakeTracer()
    tracing.set_tracer(fake)
    graph = mock_graph(no_model, load_config(), NOW, mock_data(), [], [])
    cli.run_turn(graph, [], NOTHING_PENDING, False, session_id="cli-1")
    root = fake.named("chat")["fields"]
    tags, metadata = request_tags()
    assert root["tags"] == tags and root["session_id"] == "cli-1"
    assert root["metadata"] == metadata


UNREACHABLE = """
import sys
from datetime import datetime
from evals import check_tracing
from evals.eval_graph import mock_graph
from evals.m2_3b_check_turns import mock_data
from leo import cli
from leo.config import Secrets, load_config
from leo.ops.tracing_setup import setup_tracing

keys = Secrets(_env_file=None, langfuse_public_key="pk-test", langfuse_secret_key="sk-test",
               langfuse_host="http://127.0.0.1:9")
sending = check_tracing.start("c", "r", setup=lambda c, s: setup_tracing(c, keys))
def no_model(*a, **k):
    raise AssertionError("model called")
graph = mock_graph(no_model, load_config(), datetime.fromisoformat("2026-11-30T09:00:00+05:30"),
                   mock_data(), [], [])
with check_tracing.line("L01"):
    reply = cli.run_turn(graph, [], "haan", False)[0].content
print("sending", sending)
print("reply", reply)
"""


# With Langfuse unreachable (the real client, a closed port), a check still runs
# its turn and gets the right answer; tracing is simply off, and the process exits 0.
def test_check_runs_and_passes_with_langfuse_unreachable():
    out = subprocess.run([sys.executable, "-c", UNREACHABLE], capture_output=True,
                         text=True, timeout=120, check=False)
    assert out.returncode == 0, out.stderr
    assert "sending False" in out.stdout
    assert "reply " + ANSWER in out.stdout
    assert "tracing off: Langfuse could not be reached" in out.stderr


# Every check in the guard's scope starts check tracing right after the guard;
# the M2.4 restart check does it in its child process, which runs the turns.
def test_every_check_in_scope_starts_tracing():
    import importlib
    import inspect

    from evals.rerun_all import CHECKS

    modules = {module for _, module, *_ in CHECKS} | {"evals.run_eval",
                                                      "evals.m2_7_answer_check"}
    modules = (modules - {"evals.m2_4_restart_check"}) | {"evals.m2_4_child",
                                                           "evals.m2_6_child"}
    for name in sorted(modules):
        source = inspect.getsource(importlib.import_module(name).main)
        assert "check_tracing.start(" in source, name
