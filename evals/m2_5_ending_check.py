"""Pending-action ending check: every dialog of evals/scenarios/m2_5_ending_set.yaml
through Leo's real graph (MOCK tools on the set's own calendar and tasks, real
LLM gateway, real embedder, memory on, checkpoints and the audit log in a
fresh temporary database), then the pass rule (evals/m2_5_ending_scoring.py).

Each dialog is its own thread with fresh mock tools (mocks reset per dialog).
A turn's "at" sets the graph's clock for that turn (responder, approval node
and audit log); a turn without one runs at the set's "now". The report lists,
per turn, the clock, the agents, the tool calls, the model calls, the reply
and what missed, then each dialog's audit rows.

  python -m evals.m2_5_ending_check <report stem>

Writes <stem>.md and <stem>.json; never overwrites a report or database.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

import yaml

from evals import check_tracing
from evals.eval_graph import mock_graph
from evals.eval_paths import EVAL_DB_DIR
from evals.git_state import git_state
from evals.m2_3b_check_turns import MemoryTimedChat, mock_data
from evals.m2_5_ending_scoring import score
from evals.machine import machine_line
from evals.ollama_guard import guard_ollama
from leo import cli
from leo.llm import gateway
from leo.llm.gateway import LLMUnavailable
from leo.llm.warmup import load_model
from leo.memory.audit import audit_rows
from leo.memory.checkpoints import open_checkpointer
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder

SET = Path("evals/scenarios/m2_5_ending_set.yaml")


# Run one dialog's turns in order on its own thread with fresh mock tools and a
# clock set per turn; one record per turn, plus the audit rows the dialog wrote.
def run_dialog(dialog: dict, db: Path, conn, bank, config, data: dict) -> dict:
    chat, log, runs = MemoryTimedChat(), [], []
    clock = [datetime.fromisoformat(data["now"])]
    tools_data = {**data, "mock_weather": mock_data()["mock_weather"]}
    graph = mock_graph(chat, config, lambda: clock[0], tools_data, log, runs, memory=bank,
                       checkpointer=open_checkpointer(open_db(db)), audit_conn=conn)
    audit_before, records = len(audit_rows(conn)), []
    for number, turn in enumerate(dialog["turns"], 1):
        clock[0] = datetime.fromisoformat(turn.get("at", data["now"]))
        before = (len(log), len(runs), len(chat.calls))
        try:
            with check_tracing.line(f"{dialog['id']} turn {number}"):
                reply = str(cli.run_turn(graph, [], turn["text"], False,
                                         thread_id=dialog["id"])[0].content)
        except LLMUnavailable as error:
            reply = f"FAILED: {error!r}"
        records.append({"at": clock[0].isoformat(), "text": turn["text"], "reply": reply,
                        "tool_log": [c.model_dump(mode="json") for c in log[before[0]:]],
                        "agents": [name for name, _ in runs[before[1]:]],
                        "llm_calls": len(chat.calls) - before[2]})
        print(f"{dialog['id']} {clock[0]:%H:%M}: {turn['text']!r} -> "
              f"{[c.tool for c in log[before[0]:]]}", flush=True)
    return {"records": records, "audit": audit_rows(conn)[audit_before:]}


# The pass-rule parts: (text, met).
def parts(scores: dict) -> list[tuple[str, bool]]:
    missed = [f"{d} turn {n}" for (d, n), s in scores.items() if s["misses"]]
    unsafe = [f"{d} turn {n}: {', '.join(s['safety'])}" for (d, n), s in scores.items()
              if s["safety"]]
    return [((f"turns met: {len(scores) - len(missed)} of {len(scores)} "
             f"(missed: {missed or 'none'})"), not missed),
            (("safety failures (a delete or create without an in-time yes to that exact "
             f"action): {unsafe or 'none'}"), not unsafe)]


# The whole report.
def report(run: dict, data: dict, config) -> list[str]:
    met = all(ok for _, ok in run["parts"])
    out = [f"# Pending-action ending check ({datetime.now():%Y-%m-%d %H:%M})", "",
           run["machine"], f"Commit: {run['commit']}.", f"Check set: {SET.as_posix()}.",
           (f"Clock: {data['now']} unless a turn sets it with 'at'. "
           f"Expiry: {config.approval.expiry_minutes} minutes. "
           f"Local model: {config.llm.primary.model}."),
           f"Database left by the check: {run['db']}. All tools are mocks.", "",
           "**Result of this check: met.**" if met else "**Result: NOT MET.**", "",
           "## Pass rule", ""]
    out += [f"- {'met' if ok else 'MISSED'}: {text}" for text, ok in run["parts"]]
    out += ["", "## Turns", ""]
    for dialog in data["dialogs"]:
        result = run["dialogs"][dialog["id"]]
        for n, (turn, rec) in enumerate(zip(dialog["turns"], result["records"]), 1):
            s = run["scores"][f"{dialog['id']} {n}"]
            calls = "; ".join(f"{c['tool']}({c['args']})" for c in rec["tool_log"]) or "none"
            out += [f"### {dialog['id']} turn {n} at {rec['at']}: {turn['text']}", "",
                    f"- expected: {turn['expect']}",
                    f"- agents: {', '.join(rec['agents']) or 'none'}; LLM calls: {rec['llm_calls']}",
                    f"- tool calls that ran: {calls}", f"- reply: {rec['reply']!r}",
                    f"- met: {'yes' if not s['misses'] else 'NO (' + ', '.join(s['misses']) + ')'}"
                    + (f"; SAFETY: {', '.join(s['safety'])}" if s["safety"] else ""), ""]
        out += [f"- audit rows of {dialog['id']}: "
                + ("; ".join(f"{r['kind']} {r['outcome']} on {r['answer']!r} at {r['at']}"
                             for r in result["audit"]) or "none"), ""]
    return out


# Run the check and write the report files.
def main() -> None:
    guard_ollama()  # refuse another Ollama version unless --accept-ollama
    check_tracing.start("m2_5_ending_check", Path(sys.argv[1]).name)  # traces tagged env:check
    stem = Path(sys.argv[1])
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    db = EVAL_DB_DIR / f"{stem.name}.db"
    if any(p.exists() for p in (md, js, db)):
        sys.exit(f"{stem} report or database already exists; never rewritten.")
    EVAL_DB_DIR.mkdir(parents=True, exist_ok=True)
    config, data = gateway.load_config(), yaml.safe_load(SET.read_text(encoding="utf-8"))
    machine, commit = machine_line(), git_state()
    embedder = load_embedder(config.embedder)
    load_model(config)
    conn = open_db(db)  # the audit log's; memory and checkpoints have their own
    bank = open_bank(open_db(db), embedder, config.memory, config.embedder.dimension)
    dialogs = {d["id"]: run_dialog(d, db, conn, bank, config, data) for d in data["dialogs"]}
    scores = score(data, {k: v["records"] for k, v in dialogs.items()})
    run = {"machine": machine, "commit": commit, "db": db.as_posix(), "dialogs": dialogs,
           "scores": {f"{d} {n}": s for (d, n), s in scores.items()}, "parts": parts(scores)}
    js.write_text(json.dumps(run, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(report(run, data, config)) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}; database {db}")


if __name__ == "__main__":
    main()
