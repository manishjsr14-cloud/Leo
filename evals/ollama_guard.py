"""The Ollama version guard for the check scripts and rerun_all.

Ollama updates itself, and a new version has changed how runs behave before
(m2_4_claims_run_diagnosis_2026-11-29.md). So every check script and rerun_all
compare the running Ollama version (GET /api/version) with the expected one in
config.yaml (llm.primary.ollama_version) and refuse to start on a mismatch.
`--accept-ollama` lets this one run go ahead on another version (or with
Ollama not reachable); it is taken out of sys.argv so the scripts' own argument
reading is unchanged. What happened is kept in evals/machine.py, so the
"Machine:" header line of the report records it. A new version is accepted
for good only by changing llm.primary.ollama_version in its own commit (AGENTS.md).
"""

import sys
from collections.abc import Callable

from evals import machine
from leo.config import load_config

FLAG = "--accept-ollama"


# (may the run start, the note for the report) for the expected and running versions.
def decide(expected: str, running: str | None, accepted: bool) -> tuple[bool, str]:
    if running == expected:
        return True, f"expected {expected}: match"
    if accepted:
        return True, f"expected {expected}: mismatch, accepted with {FLAG} for this run"
    shown = running or "not reachable"
    return False, (f"Ollama {shown} is not the expected {expected} "
                   f"(config.yaml llm.primary.ollama_version). Refusing to start; "
                   f"pass {FLAG} to run this once on it.")


# Compare the versions, take the flag out of argv, record the note for the
# report header, and exit (before anything runs) on a mismatch without the flag.
# Returns True when the flag was given, so rerun_all can pass it on.
def guard_ollama(argv: list[str] | None = None,
                 reader: Callable[[], str | None] | None = None,
                 expected: str | None = None) -> bool:
    argv = sys.argv if argv is None else argv
    accepted = FLAG in argv
    while FLAG in argv:
        argv.remove(FLAG)
    expected = expected or load_config().llm.primary.ollama_version
    ok, note = decide(expected, (reader or machine.read_ollama_version)(), accepted)
    if not ok:
        sys.exit(note)
    machine.OLLAMA_CHECK["note"] = note
    return accepted
