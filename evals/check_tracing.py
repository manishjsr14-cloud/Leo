"""Langfuse traces from the check scripts, on the CLI's own tracer.

Checks chat through cli.run_turn, which opens one request trace per message,
just as the CLI does (leo/ops/tracing.py). start() installs the same Langfuse
tracer the CLI uses (leo/ops/tracing_setup.py: setup_tracing) when
config.yaml tracing.checks is on, and tags every trace of the run with
env:check (so real CLI traces can be filtered apart), check:<name> and
run:<label> (the report stem's name); the Langfuse session is "<name>:<label>",
so one run groups together. line() adds line:<id> around one message.
tracing.include_text applies as in the CLI: by default no text is sent.

A check never fails because Langfuse is down: setup_tracing only warns once
and leaves tracing off, and the tracer turns itself off on its first error.
The last spans are sent when the process exits (flush never raises).
"""

import atexit
from collections.abc import Callable
from contextlib import contextmanager

from leo.config import load_config, load_secrets
from leo.ops import tracing
from leo.ops.tracing_setup import setup_tracing


# Turn on tracing for this check run (if config allows) and tag its traces.
# Returns True when traces are being sent. setup is swapped in tests.
def start(check: str, run_label: str, setup: Callable = setup_tracing) -> bool:
    config = load_config()
    sending = bool(config.tracing.checks and setup(config, load_secrets()))
    tracing.set_extra(tags=["env:check", f"check:{check}", f"run:{run_label}"],
                      metadata={"env": "check", "check": check, "run": run_label},
                      session=f"{check}:{run_label}")
    atexit.register(tracing.flush)
    return sending


# Tag the request traces opened inside with this check line's id.
@contextmanager
def line(line_id: str):
    with tracing.extra(tags=[f"line:{line_id}"], metadata={"line": str(line_id)}):
        yield
