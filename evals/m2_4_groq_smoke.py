"""Groq fallback check, part 2: the smoke test (rule: evals/scenarios/m2_4_groq_rule.yaml).

  python -m evals.m2_4_groq_smoke <report stem>

One real force_cloud call per structured-output schema (supervisor, the 6
agent steps, memory extraction) and one summary call, each with the rule
file's short made-up input. Agent prompts are the real ones, filled with the
mock tools and a fixed "today". Writes <stem>.md and <stem>.json.
The corrected set (fix round) is run by evals/m2_4_groq_smoke2.py.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

from langchain_core.messages import AIMessage, HumanMessage

from evals.git_state import git_state
from evals.m2_4_groq_scoring import (
    load_rule,
    rejected_lines,
    smoke_call_ok,
    smoke_verdict,
)
from evals.machine import machine_line
from leo.agents import calendar, productivity, research
from leo.agents.loop import describe_tools
from leo.agents.step_schema import step_model
from leo.graph import supervisor
from leo.graph.memory_nodes import MemoryDecision, extraction_messages
from leo.graph.state import chat_messages
from leo.graph.summary import summary_request
from leo.llm import gateway
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.mock.productivity import mock_productivity_tools
from leo.tools.mock.research import mock_research_tools
from leo.tools.registry import by_name

TODAY = "Sunday 29 November 2026, 10:00"  # made up, like the inputs
AGENTS = {"calendar": (calendar.PROMPT, lambda: mock_calendar_tools([], [])),
          "research": (research.PROMPT, lambda: mock_research_tools([], [])),
          "productivity": (productivity.PROMPT, lambda: mock_productivity_tools([]))}


# The (messages, schema) of one smoke call from the rule file.
def request_for(call: dict) -> tuple[list[dict], type | None]:
    schema = call["schema"]
    if schema == "supervisor":
        prompt = supervisor.PROMPT.render(agents=supervisor.describe_agents(call["agents"]))
        return (chat_messages(prompt, {"messages": [HumanMessage(call["text"])]}),
                supervisor.plan_model(call["agents"]))
    if schema == "memory_extraction":
        return extraction_messages(call["text"], [], False), MemoryDecision
    if schema == "summary":
        kinds = {"user": HumanMessage, "assistant": AIMessage}
        return summary_request([kinds[m["role"]](m["text"]) for m in call["messages"]]), None
    prompt_file, make_tools = AGENTS[schema.split("_")[0]]  # e.g. calendar_first_step
    tools = by_name(make_tools())
    prompt = prompt_file.render(tools=describe_tools(tools), task=call["text"], today=TODAY,
                                times="(none)")
    model = step_model(tools, first_step=schema.endswith("_first_step"))
    return chat_messages(prompt, {"messages": [HumanMessage(call["text"])]}), model


# The record of one smoke call before it is made.
def blank(call: dict, model) -> dict:
    return {"id": call["id"], "schema": call["schema"],
            "schema_name": model.__name__ if model else None, "error": None,
            "provider": None, "valid": False, "text": "", "total_s": None, "rejected": []}


# The record of a call that came back.
def filled(out: dict, result) -> dict:
    return {**out, "provider": result.provider, "valid": result.valid,
            "text": result.text, "total_s": result.total_s, "rejected": result.rejected}


# Make one call with force_cloud and record what came back (or the error's reason).
def run_call(call: dict) -> dict:
    messages, model = request_for(call)
    out = blank(call, model)
    try:
        return filled(out, gateway.chat(messages, model, force_cloud=True))
    except gateway.LLMUnavailable as error:
        return {**out, "error": error.reason}


# The report's table and rejected-reply lines for the smoke results.
def result_lines(results: list[dict]) -> list[str]:
    lines = ["| id | schema | name sent | provider | ok | error | s | reply |",
             "|---|---|---|---|---|---|---|---|"]
    for r in results:
        seconds = f"{r['total_s']:.2f}" if r["total_s"] is not None else "-"
        reply = " ".join(r["text"].split()).replace("|", "/")[:120]
        lines.append(f"| {r['id']} | {r['schema']} | {r['schema_name'] or '-'} | "
                     f"{r['provider'] or '-'} | {'yes' if smoke_call_ok(r) else 'no'} | "
                     f"{r['error'] or '-'} | {seconds} | {reply} |")
    items = [(r["id"], {**r, "node": r["schema"]}) for r in results]
    return lines + ["", "## Rejected replies", "", *rejected_lines(items)]


# Stop if <stem>.md or <stem>.json already exists (reports are never rewritten).
def refuse_existing(stem: Path) -> None:
    if (stem.parent / f"{stem.name}.md").exists() or (stem.parent / f"{stem.name}.json").exists():
        sys.exit(f"{stem}.md/.json already exists; earlier reports are never rewritten.")


# Write <stem>.md and <stem>.json for the smoke results.
def write_report(stem: Path, title: str, source: str, results: list[dict],
                 machine: str, commit: str) -> None:
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    verdict = smoke_verdict(results)
    lines = [f"# {title} — {datetime.now().strftime('%Y-%m-%d %H:%M')}",
             machine, f"Commit: {commit}.",
             f"Every call force_cloud (Groq); inputs are made up ({source}).", "",
             ("Pass: every call on Groq, schema calls match their schema, the summary is not "
              "empty, no call fails. A rate-limited call makes the test inconclusive "
              "(Claude's reading; not stated by the user)."), "",
             f"**Verdict: {verdict.upper()}.**", "", *result_lines(results)]
    data = {"machine": machine, "commit": commit, "verdict": verdict, "calls": results}
    js.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}: {verdict}")


# Run the smoke calls and write the report.
def main() -> None:
    stem = Path(sys.argv[1])
    refuse_existing(stem)
    machine, commit = machine_line(), git_state()
    results = [run_call(call) for call in load_rule()["smoke"]["calls"]]
    write_report(stem, "M2.4 Groq fallback smoke test",
                 "evals/scenarios/m2_4_groq_rule.yaml, smoke", results, machine, commit)


if __name__ == "__main__":
    main()
