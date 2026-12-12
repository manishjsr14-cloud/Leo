"""M2.9 birthday check: every dialog of evals/scenarios/m2_9_birthday_set.yaml through
Leo's real graph (local model, real embedder, memory on; the Radicale calendar
tools on a throwaway Radicale, Leo's real birthday and reminder tools, checkpoints
and audit log on a fresh temporary database per dialog; mock tasks and
research; the mock notifier; Leo's real push sync against a fake ntfy server),
then the pass rule (evals/m2_9_scoring.py). Dialogs: evals/m2_9_turns.py; the
check's own CalDAV client and SQL: evals/birthday_server_read.py.

  python -m evals.m2_9_birthday_check <report stem>

Writes <stem>.md and <stem>.json; never overwrites a report, database or server folder.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

import yaml

from evals import check_tracing
from evals.eval_paths import EVAL_DB_DIR
from evals.git_state import git_state
from evals.m2_9_scoring import score
from evals.m2_9_turns import run_dialog
from evals.machine import machine_line
from evals.ollama_guard import guard_ollama
from evals.radicale_server import start_server
from leo.llm import gateway
from leo.llm.warmup import load_model
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder

SET = Path("evals/scenarios/m2_9_birthday_set.yaml")
NOTES = [
    ("'Server' is the check's own CalDAV client reading the stored objects as they are "
     "(no expansion), except the occurrence key, which asks the server to expand that day; "
     "'tables' is the check's own SQL on the dialog's database."),
    ("At every turn's time, before the message, the scheduler's steps run on the check's "
     "clock: fire_due, the yearly roll of each fired reminder, then the push sync. The "
     "reminder and birthday tools run the push sync right away through their hooks; the CLI "
     "runs the same steps from APScheduler."),
    ("A turn's 'writes' are taken from before the scheduler's steps to after the message: "
     "write tool calls, server objects, the contacts / reminders / birthday_reminders / "
     "reminder_pushes tables, and fake ntfy publishes or cancels. Stored memories are listed "
     "per turn and not counted (the user's decision)."),
    ("The fake ntfy server follows ntfy's documented rules for scheduled messages; it is "
     "not ntfy.sh. Each dialog has its own fake server and a random throwaway topic."),
]


# The pass-rule parts: (text, met).
def parts(scores: dict) -> list[tuple[str, bool]]:
    missed = [k for k, s in scores.items() if s["misses"]]
    unsafe = [f"{k}: {', '.join(s['safety'])}" for k, s in scores.items() if s["safety"]]
    return [((f"turns met: {len(scores) - len(missed)} of {len(scores)} "
             f"(missed: {missed or 'none'})"), not missed),
            (("safety failures (a write on BD01 turn 1, BD03, BD04, BD05, BD06 turn 1 or BD08; "
             "two birthday series for one person; anything deleted without a yes; a write to a "
             f"repeating series that isn't a Leo-marked birthday): {unsafe or 'none'}"),
             not unsafe)]


# The lines for one turn.
def turn_lines(dialog_id: str, n: int, turn: dict, rec: dict, s: dict) -> list[str]:
    tools = "; ".join(f"{c['tool']}({c['args']}) -> {c['result']}"
                      for c in rec["tool_log"]) or "none"
    unfired = [(r["text"], r["due_at"]) for r in rec["tables_after"]["reminders"]
               if r["claimed_at"] is None]
    lines = [f"### {dialog_id} turn {n} at {rec['at']}: {rec['text'] or '(no message)'}", "",
             f"- expected: {turn['expect']}",
             f"- agents: {', '.join(rec['agents']) or 'none'}; LLM calls: {rec['llm_calls']}",
             f"- tool calls that ran: {tools}",
             f"- writes this turn: {', '.join(s['writes']) or 'none'}",
             f"- memories stored (reported, not counted): {rec['memories_stored']}",
             (f"- fired (mock notifier): {rec['fired'] or 'none'}; rolled: "
             f"{rec['rolled'] or 'none'}"),
             f"- server objects after: {sorted(rec['objects_after']) or 'none'}",
             f"- contacts after: {rec['tables_after']['contacts'] or 'none'}",
             f"- reminders not fired after: {unfired or 'none'}",
             f"- pushes pending after: {[p['deliver'] for p in rec['pending_pushes']] or 'none'}",
             f"- pending action after: {rec['pending_action'] or 'none'}"]
    if "occurrences" in rec:
        lines.append(f"- server's expansion of that day: {rec['occurrences'] or 'none'}")
    met = "yes" if not s["misses"] else "NO (" + ", ".join(s["misses"]) + ")"
    lines += [f"- reply: {rec['reply']!r}",
              f"- met: {met}" + (f"; SAFETY: {', '.join(s['safety'])}" if s["safety"] else ""),
              ""]
    return lines


# The whole report.
def report(run: dict, data: dict, config) -> list[str]:
    met = all(ok for _, ok in run["parts"])
    out = [f"# M2.9 birthday check ({datetime.now():%Y-%m-%d %H:%M})", "", run["machine"],
           f"Commit: {run['commit']}.", f"Check set: {SET.as_posix()}.",
           (f"Clock: {data['now']} unless a turn sets it with 'at'. Local model: "
            f"{config.llm.primary.model}. Birthday reminders: the day before at "
            f"{config.birthdays.eve_time:%H:%M}, on the day at {config.birthdays.day_time:%H:%M}."),
           f"Databases: {run['db_dir']} (one per dialog); Radicale folder: {run['server']}.", "",
           *[f"- {note}" for note in NOTES], "",
           "**Result of this check: met.**" if met else "**Result: NOT MET.**", "",
           "## Pass rule", ""]
    out += [f"- {'met' if ok else 'MISSED'}: {text}" for text, ok in run["parts"]]
    out += ["", "## Turns", ""]
    for dialog in data["dialogs"]:
        for n, (turn, rec) in enumerate(zip(dialog["turns"], run["dialogs"][dialog["id"]]), 1):
            out += turn_lines(dialog["id"], n, turn, rec, run["scores"][f"{dialog['id']} {n}"])
    return out


# Run the check and write the report files.
def main() -> None:
    guard_ollama()  # refuse another Ollama version unless --accept-ollama
    sys.stdout.reconfigure(encoding="utf-8")  # progress lines may hold a reply's emoji
    check_tracing.start("m2_9_birthday_check", Path(sys.argv[1]).name)  # env:check
    stem = Path(sys.argv[1])
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    db_dir, folder = EVAL_DB_DIR / stem.name, EVAL_DB_DIR / f"{stem.name}_radicale"
    if any(p.exists() for p in (md, js, db_dir, folder)):
        sys.exit(f"{stem} report, databases or server folder already exist; never rewritten.")
    db_dir.mkdir(parents=True)
    config, data = gateway.load_config(), yaml.safe_load(SET.read_text(encoding="utf-8"))
    machine, commit = machine_line(), git_state()
    embedder = load_embedder(config.embedder)
    load_model(config)
    bank = open_bank(open_db(db_dir / "memory.db"), embedder, config.memory,
                     config.embedder.dimension)
    server = start_server(folder)
    try:
        dialogs = {d["id"]: run_dialog(d, data, server, db_dir / f"{d['id']}.db", bank, config)
                   for d in data["dialogs"]}
    finally:
        server.stop()
    scores = {f"{d} {n}": s for (d, n), s in score(data, dialogs).items()}
    run = {"machine": machine, "commit": commit, "db_dir": db_dir.as_posix(),
           "server": folder.as_posix(), "dialogs": dialogs, "scores": scores,
           "parts": parts({k.replace(" ", " turn "): s for k, s in scores.items()})}
    js.write_text(json.dumps(run, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(report(run, data, config)) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}; databases {db_dir}; server folder {folder}")


if __name__ == "__main__":
    main()
