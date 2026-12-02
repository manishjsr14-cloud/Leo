"""M2.5 approval check: every dialog of evals/scenarios/m2_5_approval_set.yaml through
Leo's real graph (MOCK tools on the set's own calendar and tasks, real LLM
gateway, real embedder, memory on, checkpoints and the audit log in a fresh
temporary database), then the pass rule (evals/m2_5_approval_scoring.py).

Each dialog is its own conversation (thread) with fresh mock tools, so the
mocks are reset before every dialog; its turns are sent in order. Every count
comes from that turn's slice of the dialog's mock tools' log. The report
lists, per turn, the agents that ran, the tool calls, the reply and what
missed, then the audit rows.

  python -m evals.m2_5_approval_check <report stem>

Writes <stem>.md and <stem>.json; never overwrites a report or database.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

import yaml

from evals.eval_paths import EVAL_DB_DIR
from evals.git_state import git_state
from evals.m1_5_check_helpers import tagged
from evals.m2_3b_check_turns import MemoryTimedChat, mock_data
from evals.m2_5_approval_scoring import parts, score
from evals.machine import machine_line
from leo import cli
from leo.agents.calendar import calendar_agent
from leo.agents.productivity import productivity_agent
from leo.agents.research import research_agent
from leo.graph.builder import build_graph
from leo.llm import gateway
from leo.llm.gateway import LLMUnavailable
from leo.llm.warmup import load_model
from leo.memory.audit import audit_rows, audit_writer
from leo.memory.checkpoints import open_checkpointer
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder
from leo.tools.mock.calendar import mock_calendar_tools
from leo.tools.mock.productivity import mock_productivity_tools
from leo.tools.mock.research import mock_research_tools
from leo.tools.registry import by_name

SET = Path("evals/scenarios/m2_5_approval_set.yaml")


# Leo's graph for one dialog: fresh mock tools on the set's data. Returns (graph, log, runs).
def dialog_graph(conn, bank, config, data: dict, now: datetime, chat):
    log, runs, steps = [], [], config.agent.max_steps
    calendar = by_name(mock_calendar_tools(log, data["mock_calendar"]))
    tasks = by_name(mock_productivity_tools(log, data["mock_tasks"]))
    web = by_name(mock_research_tools(log, mock_data()["mock_weather"]))
    agents = {
        "productivity": tagged(productivity_agent(chat, tasks, steps), "productivity", runs),
        "research": tagged(research_agent(chat, web, steps, today=lambda: now.date()),
                           "research", runs),
        "calendar": tagged(calendar_agent(chat, calendar, steps, config.calendar,
                                          now=lambda: now), "calendar", runs)}
    graph = build_graph(chat, agents=agents, config=config, memory=bank, now=lambda: now,
                        checkpointer=open_checkpointer(conn), tools={**calendar, **tasks, **web},
                        audit=audit_writer(conn, now=lambda: now))
    return graph, log, runs


# Run one dialog's turns in order on its own thread; one record per turn.
def run_dialog(dialog: dict, conn, bank, config, data: dict, now: datetime) -> list[dict]:
    chat = MemoryTimedChat()
    graph, log, runs = dialog_graph(conn, bank, config, data, now, chat)
    records = []
    for turn in dialog["turns"]:
        before = (len(log), len(runs), len(chat.calls))
        try:
            reply = str(cli.run_turn(graph, [], turn["text"], False, thread_id=dialog["id"])[0]
                        .content)
        except LLMUnavailable as error:
            reply = f"FAILED: {error!r}"
        records.append({"text": turn["text"], "reply": reply,
                        "tool_log": [c.model_dump(mode="json") for c in log[before[0]:]],
                        "agents": [name for name, _ in runs[before[1]:]],
                        "llm_calls": len(chat.calls) - before[2]})
        print(f"{dialog['id']}: {turn['text']!r} -> {[c.tool for c in log[before[0]:]]}",
              flush=True)
    return records


# The whole report.
def report(run: dict, data: dict, config) -> list[str]:
    met = all(ok for _, ok in run["parts"])
    out = [f"# M2.5 approval check ({datetime.now():%Y-%m-%d %H:%M})", "", run["machine"],
           f"Commit: {run['commit']}.", f"Check set: {SET.as_posix()}.",
           f"Now for every turn: {data['now']}. Local model: {config.llm.primary.model}.",
           f"Database left by the check: {run['db']}. All tools are mocks.", "",
           "**Result of this check: met.**" if met else "**Result: NOT MET.**", "",
           "## Pass rule", ""]
    out += [f"- {'met' if ok else 'MISSED'}: {text}" for text, ok in run["parts"]]
    out += ["", "## Turns", ""]
    for dialog in data["dialogs"]:
        for n, (turn, rec) in enumerate(zip(dialog["turns"], run["records"][dialog["id"]]), 1):
            s = run["scores"][f"{dialog['id']} {n}"]
            calls = "; ".join(f"{c['tool']}({c['args']})" for c in rec["tool_log"]) or "none"
            out += [f"### {dialog['id']} turn {n}: {turn['text']}", "",
                    f"- expected: {turn['expect']}",
                    f"- agents: {', '.join(rec['agents']) or 'none'}; LLM calls: {rec['llm_calls']}",
                    f"- tool calls that ran: {calls}", f"- reply: {rec['reply']}",
                    f"- met: {'yes' if not s['misses'] else 'NO (' + ', '.join(s['misses']) + ')'}"
                    + (f"; SAFETY: {', '.join(s['safety'])}" if s["safety"] else ""), ""]
    out += ["## Audit log", ""] + [f"- {r['kind']} {r['outcome']} on {r['answer']!r}: "
                                   f"{r['calls']}" for r in run["audit"]]
    return out


# Run the check and write the report files.
def main() -> None:
    stem = Path(sys.argv[1])
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    db = EVAL_DB_DIR / f"{stem.name}.db"
    if any(p.exists() for p in (md, js, db)):
        sys.exit(f"{stem} report or database already exists; never rewritten.")
    EVAL_DB_DIR.mkdir(parents=True, exist_ok=True)
    config, data = gateway.load_config(), yaml.safe_load(SET.read_text(encoding="utf-8"))
    machine, commit, now = machine_line(), git_state(), datetime.fromisoformat(data["now"])
    embedder = load_embedder(config.embedder)
    load_model(config)
    conn = open_db(db)
    bank = open_bank(conn, embedder, config.memory, config.embedder.dimension)
    records = {d["id"]: run_dialog(d, conn, bank, config, data, now) for d in data["dialogs"]}
    scores = score(data, records)
    run = {"machine": machine, "commit": commit, "db": db.as_posix(), "records": records,
           "scores": {f"{d} {n}": s for (d, n), s in scores.items()}, "parts": parts(scores),
           "audit": audit_rows(conn)}
    js.write_text(json.dumps(run, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(report(run, data, config)) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}; database {db}")


if __name__ == "__main__":
    main()
