"""Groq fix round: the corrected smoke test (set: evals/scenarios/m2_4_groq_smoke2_set.yaml,
committed before this code).

  python -m evals.m2_4_groq_smoke2 <report stem>

S1 and S4-S9 are made as in the first smoke test (evals/m2_4_groq_smoke.py).
S2 and S3 come from a real run of the calendar agent on the set's MOCK
calendar, every call force_cloud: S2 is the run's first LLM call, S3 the
first call with the later-step schema (AgentStep). So the request is exactly
what the agent sends (code-filled times; the model gives a title or an event
id). A call the run never makes is recorded with the error "not_reached".
"""

import sys
from datetime import datetime
from pathlib import Path

import yaml
from langchain_core.messages import HumanMessage

from evals.git_state import git_state
from evals.m2_4_groq_smoke import blank, filled, refuse_existing, run_call, write_report
from evals.machine import machine_line
from leo.agents import calendar
from leo.config import load_config
from leo.language.turn_kind import turn_kind
from leo.llm import gateway
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.registry import by_name

SET_FILE = Path("evals/scenarios/m2_4_groq_smoke2_set.yaml")


# Read the corrected smoke set.
def load_set() -> dict:
    return yaml.safe_load(SET_FILE.read_text(encoding="utf-8"))


# Run the calendar agent on `text` with every call on Groq. Returns the
# records of its LLM calls, in order (a failed call carries its reason).
def calendar_calls(call: dict, run: dict, chat=None) -> list[dict]:
    config, chat = load_config(), chat or gateway.chat
    records: list[dict] = []

    # Make one agent call through the gateway and keep its record.
    def recording_chat(messages, output_model=None, force_cloud=False):
        out = blank(call, output_model)
        try:
            result = chat(messages, output_model, force_cloud)
        except gateway.LLMUnavailable as error:
            records.append({**out, "error": error.reason})
            raise
        records.append(filled(out, result))
        return result

    text, now = call["text"], datetime.fromisoformat(run["now"])
    state = {"messages": [HumanMessage(text)], "plan": [text], "agent_results": {},
             "turn_kind": turn_kind(text)}
    tools = by_name(mock_calendar_tools([], run["events"]))
    try:
        calendar.run_agent(state, recording_chat, tools, config.agent.max_steps, now,
                           config.calendar, force_cloud=True)
    except gateway.LLMUnavailable:
        pass  # recorded above
    return records


# The record for S2 or S3 from the calendar run's calls.
def calendar_result(call: dict, run: dict, chat=None) -> dict:
    records = calendar_calls(call, run, chat)
    wanted = "AgentFirstStep" if call["schema"] == "calendar_first_step" else "AgentStep"
    found = [r for r in records if r["schema_name"] == wanted]
    if found:
        return found[0]
    return {**blank(call, None), "schema_name": wanted, "error": "not_reached"}


# Run the corrected smoke calls and write the report.
def main() -> None:
    stem = Path(sys.argv[1])
    refuse_existing(stem)
    machine, commit, data = machine_line(), git_state(), load_set()
    results = [calendar_result(call, data["calendar_run"])
               if call.get("source") == "calendar_agent_run" else run_call(call)
               for call in data["calls"]]
    write_report(stem, "M2.4 Groq fallback corrected smoke test (fix round)",
                 SET_FILE.as_posix(), results, machine, commit)


if __name__ == "__main__":
    main()
