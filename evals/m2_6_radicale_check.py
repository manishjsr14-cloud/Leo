"""M2.6 Radicale check: every dialog of evals/scenarios/m2_6_radicale_set.yaml through
Leo's real graph (local model; the Radicale calendar tools on a throwaway
server, every other tool a mock; memory, checkpoints and the audit log in a
fresh temporary database), then the pass rule (evals/m2_6_scoring.py).

Before each dialog the throwaway calendar is emptied and seeded by the
check's own CalDAV client; each dialog is its own thread at the set's "now".
"restart" runs the dialog's later messages in a new process
(evals/m2_6_child.py); "stop_server" stops Radicale (started and reseeded
before the next dialog). The report lists, per turn, the agents, the tool
calls, the model calls, the reply, the server before and after, and what
missed, then the unreachable reasons the log gave.

  python -m evals.m2_6_radicale_check <report stem>

Writes <stem>.md and <stem>.json; never overwrites a report or database.
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml

from evals import check_tracing
from evals.eval_paths import EVAL_DB_DIR
from evals.git_state import git_state
from evals.m2_3b_check_turns import MemoryTimedChat
from evals.m2_6_report import parts, report
from evals.m2_6_scoring import score
from evals.m2_6_turns import radicale_graph, run_text
from evals.machine import machine_line
from evals.ollama_guard import guard_ollama
from evals.radicale_seed import seed
from evals.radicale_server import answers, start_server
from leo.llm import gateway
from leo.llm.warmup import load_model
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder

SET = Path("evals/scenarios/m2_6_radicale_set.yaml")


# The later messages of a dialog in a new process; returns their records.
def run_child(server, db: Path, thread: str, now: str, texts: list[str], stem: Path) -> list:
    job, out = stem.with_suffix(".job.json"), stem.with_suffix(".child.json")
    job.write_text(json.dumps({"db": str(db), "folder": str(server.folder), "port": server.port,
                               "thread": thread, "now": now, "texts": texts, "out": str(out)}),
                   encoding="utf-8")
    subprocess.run([sys.executable, "-m", "evals.m2_6_child", str(job)], check=True)
    return json.loads(out.read_text(encoding="utf-8"))


# Run one dialog: seed, then each step in order; one record per step.
def run_dialog(dialog: dict, data: dict, server, db: Path, bank, config, stem: Path) -> list:
    if not answers(server.port):
        server.start()
    seed(server, data["seed"])
    now, records = datetime.fromisoformat(data["now"]), []
    chat, log, runs = MemoryTimedChat(), [], []
    graph = radicale_graph(config, db, server, bank, now, chat, log, runs)
    turns = dialog["turns"]
    for i, turn in enumerate(turns):
        if turn.get("action") == "stop_server":
            server.stop()
            records.append({"action": "stop_server"})
        elif turn.get("action") == "restart":
            texts = [t["text"] for t in turns[i + 1:]]
            records.append({"action": "restart"})
            records += run_child(server, db, dialog["id"], data["now"], texts,
                                 stem.parent / f"{stem.name}_{dialog['id']}")
            break
        else:
            records.append(run_text(graph, chat, log, runs, server, dialog["id"], turn["text"]))
    return records


# Run the check and write the report files.
def main() -> None:
    guard_ollama()  # refuse another Ollama version unless --accept-ollama
    check_tracing.start("m2_6_radicale_check", Path(sys.argv[1]).name)  # traces tagged env:check
    stem = Path(sys.argv[1])
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    db, folder = EVAL_DB_DIR / f"{stem.name}.db", EVAL_DB_DIR / f"{stem.name}_radicale"
    if any(p.exists() for p in (md, js, db, folder)):
        sys.exit(f"{stem} report, database or server folder already exists; never rewritten.")
    EVAL_DB_DIR.mkdir(parents=True, exist_ok=True)
    config, data = gateway.load_config(), yaml.safe_load(SET.read_text(encoding="utf-8"))
    machine, commit = machine_line(), git_state()
    embedder = load_embedder(config.embedder)
    load_model(config)
    bank = open_bank(open_db(db), embedder, config.memory, config.embedder.dimension)
    server = start_server(folder)
    try:
        dialogs = {d["id"]: run_dialog(d, data, server, db, bank, config, EVAL_DB_DIR / stem.name)
                   for d in data["dialogs"]}
    finally:
        server.stop()
    scores = score(data, dialogs)
    run = {"machine": machine, "commit": commit, "db": db.as_posix(),
           "server": folder.as_posix(), "dialogs": dialogs,
           "scores": {f"{d} {n}": s for (d, n), s in scores.items()}, "parts": parts(scores)}
    js.write_text(json.dumps(run, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(report(run, data, config)) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}; database {db}; server folder {folder}")


if __name__ == "__main__":
    main()
