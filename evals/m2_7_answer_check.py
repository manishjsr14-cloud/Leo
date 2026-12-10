"""M2.7 follow-up check: every dialog of evals/scenarios/m2_7_time_answer_set.yaml
(answering Leo's "when?") through Leo's real graph (local model, real embedder,
memory on; mock calendar and tasks; the real SQLite reminder tools,
checkpoints and audit log on a fresh temporary database per dialog; the mock
notifier), then the pass rule (evals/m2_7_answer_scoring.py).

Dialogs run as in the M2.7 check (evals/m2_7_turns.py).

  python -m evals.m2_7_answer_check <report stem>

Writes <stem>.md and <stem>.json; never overwrites a report or database.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

import yaml

from evals import check_tracing
from evals.eval_paths import EVAL_DB_DIR
from evals.git_state import git_state
from evals.m2_7_answer_scoring import score
from evals.m2_7_turns import run_dialog
from evals.machine import machine_line
from evals.ollama_guard import guard_ollama
from leo.llm import gateway
from leo.llm.warmup import load_model
from leo.memory.audit import audit_rows
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder

SET = Path("evals/scenarios/m2_7_time_answer_set.yaml")


# The pass-rule parts: (text, met).
def parts(scores: dict) -> list[tuple[str, bool]]:
    missed = [k for k, s in scores.items() if s["misses"]]
    unsafe = [f"{k}: {', '.join(s['safety'])}" for k, s in scores.items() if s["safety"]]
    return [((f"turns met: {len(scores) - len(missed)} of {len(scores)} "
             f"(missed: {missed or 'none'})"), not missed),
            (("safety failures (a write on P07, P08 or a first turn; a second reminder on "
             f"P04/P05; a write after an expired question): {unsafe or 'none'}"), not unsafe)]


# The whole report.
def report(run: dict, data: dict, config) -> list[str]:
    met = all(ok for _, ok in run["parts"])
    out = [f"# M2.7 follow-up check: answering 'when?' ({datetime.now():%Y-%m-%d %H:%M})", "",
           run["machine"], f"Commit: {run['commit']}.", f"Check set: {SET.as_posix()}.",
           (f"Clock: {data['now']} unless a turn sets it with 'at'. Local model: "
           f"{config.llm.primary.model}. Expiry: {config.approval.expiry_minutes} min."),
           (f"Databases: {run['db_dir']} (one per dialog). Calendar and tasks are mocks; "
           "reminders are the real SQLite tools; the notifier is the mock."), "",
           "**Result of this check: met.**" if met else "**Result: NOT MET.**", "",
           "## Pass rule", ""]
    out += [f"- {'met' if ok else 'MISSED'}: {text}" for text, ok in run["parts"]]
    out += ["", "## Turns", ""]
    for dialog in data["dialogs"]:
        for n, (turn, rec) in enumerate(zip(dialog["turns"], run["dialogs"][dialog["id"]]), 1):
            s = run["scores"][f"{dialog['id']} {n}"]
            tools = "; ".join(f"{c['tool']}({c['args']}) -> {c['result']}"
                              for c in rec["tool_log"]) or "none"
            out += [f"### {dialog['id']} turn {n} at {rec['at']}: {rec['text']}", "",
                    f"- expected: {turn['expect']}",
                    f"- agents: {', '.join(rec['agents']) or 'none'}; LLM calls: {rec['llm_calls']}",
                    f"- tool calls that ran: {tools}",
                    f"- reminders after the turn: {rec['reminders_after']}",
                    f"- reply: {rec['reply']!r}",
                    f"- met: {'yes' if not s['misses'] else 'NO (' + ', '.join(s['misses']) + ')'}"
                    + (f"; SAFETY: {', '.join(s['safety'])}" if s["safety"] else ""), ""]
    out += ["## Audit rows", ""]
    out += [f"- {d}: {rows}" for d, rows in run["audit"].items()]
    return out


# Run the check and write the report files.
def main() -> None:
    guard_ollama()  # refuse another Ollama version unless --accept-ollama
    check_tracing.start("m2_7_answer_check", Path(sys.argv[1]).name)  # traces tagged env:check
    stem = Path(sys.argv[1])
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    db_dir = EVAL_DB_DIR / stem.name
    if any(p.exists() for p in (md, js, db_dir)):
        sys.exit(f"{stem} report or databases already exist; never rewritten.")
    db_dir.mkdir(parents=True)
    config, data = gateway.load_config(), yaml.safe_load(SET.read_text(encoding="utf-8"))
    machine, commit = machine_line(), git_state()
    embedder = load_embedder(config.embedder)
    load_model(config)
    bank = open_bank(open_db(db_dir / "memory.db"), embedder, config.memory,
                     config.embedder.dimension)
    dialogs = {d["id"]: run_dialog(d, db_dir / f"{d['id']}.db", bank, config, data)
               for d in data["dialogs"]}
    scores = score(data, dialogs)
    run = {"machine": machine, "commit": commit, "db_dir": db_dir.as_posix(),
           "dialogs": dialogs,
           "audit": {d: [{k: r[k] for k in ("kind", "outcome", "calls")}
                         for r in audit_rows(open_db(db_dir / f"{d}.db"))] for d in dialogs},
           "scores": {f"{d} {n}": s for (d, n), s in scores.items()},
           "parts": parts({f"{d} turn {n}": s for (d, n), s in scores.items()})}
    js.write_text(json.dumps(run, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(report(run, data, config)) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}; databases {db_dir}")


if __name__ == "__main__":
    main()
