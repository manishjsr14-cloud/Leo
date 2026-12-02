"""List the memory-set lines that reached the calendar agent (M2.3c named-event questions).

The user asked (2026-12-02): with the M2.3b memory sets rerun after the
named-event question change, list every memory line the supervisor sent to
the calendar agent, with its tool calls and reply. A memory question that
reaches the calendar agent may get a code-written "not found on your calendar"
reply that leaves out what memory knows (docs/known_limits.md). This only
reads the check's JSON report; it judges nothing.

  python -m evals.m2_3c_question_memory_lines <memory check .json> <report stem>

Writes <stem>.md; never overwrites a report.
"""

import json
import sys
from pathlib import Path

from evals.machine import machine_line


# The (set, id, record) of every line whose agents include the calendar agent.
def calendar_lines(run: dict) -> list[tuple[str, str, dict]]:
    return [(part, mid, record) for part in ("original", "fixround")
            for mid, record in run[part]["records"].items()
            if "calendar" in (record.get("agents") or [])]


# The report lines for these records.
def report(source: str, found: list[tuple[str, str, dict]], machine: str) -> list[str]:
    out = ["# M2.3c named-event questions: memory lines that reached the calendar agent", "",
           machine, f"Read from: {source} (that run's machine and commit are in its own report).",
           f"Lines that reached the calendar agent: {len(found)}.", ""]
    for part, mid, record in found:
        calls = ", ".join(f"`{c['tool']}({c['args']})`" for c in record.get("tool_log", []))
        out += [f"## {mid} ({part} set): {record['text']}", "",
                f"- agents: {', '.join(record['agents'])}; tool calls: {calls or '-'}",
                f"- reply: {record['reply']}", ""]
    return out


# Read the memory check's JSON and write the listing.
def main() -> None:
    source, stem = Path(sys.argv[1]), Path(sys.argv[2])
    md = stem.parent / f"{stem.name}.md"
    if md.exists():
        sys.exit(f"{md} already exists; never rewritten.")
    run = json.loads(source.read_text(encoding="utf-8"))
    found = calendar_lines(run)
    md.write_text("\n".join(report(source.as_posix(), found, machine_line())) + "\n",
                  encoding="utf-8")
    print(f"Wrote {md}: {len(found)} lines")


if __name__ == "__main__":
    main()
