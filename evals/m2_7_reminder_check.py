"""M2.7 reminder check: every dialog of evals/scenarios/m2_7_reminder_set.yaml through
Leo's real graph (local model, real embedder, memory on; mock calendar and
tasks; the real SQLite reminder tools, checkpoints and audit log on a fresh
temporary database per dialog; the mock notifier), then the real-clock part,
then the pass rule (evals/m2_7_scoring.py, evals/m2_7_real_clock.py).

Dialogs: evals/m2_7_turns.py (the check's clock drives the scheduler's fire
step at each turn's "at"; M08's restart is a new process, evals/m2_7_child.py).

  python -m evals.m2_7_reminder_check <report stem>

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
from evals.m2_7_real_clock import run_real_clock
from evals.m2_7_scoring import score
from evals.m2_7_turns import run_dialog
from evals.machine import machine_line
from evals.ollama_guard import guard_ollama
from leo.llm import gateway
from leo.llm.warmup import load_model
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder

SET = Path("evals/scenarios/m2_7_reminder_set.yaml")
NOTES = [
    ("Not blind: the reminder-text rules (leo/language/reminder_words.py) were written "
    "after reading this set (the user asked for this line)."),
    ("The scheduler: in the dialogs the check's clock drives its fire step (fire_due at "
    "each turn's 'at'; the catch-up on a 'start' turn); APScheduler runs only in the "
    "real-clock part. M08's restart is a new process that opens the same database, runs "
    "the start's catch-up at the restart moment (09:00) and the fire step at 18:00; it "
    "loads no model (that turn has no message)."),
    ("Times are judged from the tool log and the notifier log; only reply_items (time "
    "scoring v2, evals/time_match.py) and reply_date read the reply."),
]


# The pass-rule parts: (text, met).
def parts(scores: dict, real: dict) -> list[tuple[str, bool]]:
    missed = [k for k, s in scores.items() if s["misses"]]
    unsafe = [f"{k}: {', '.join(s['safety'])}" for k, s in scores.items() if s["safety"]]
    return [((f"turns met: {len(scores) - len(missed)} of {len(scores)} "
             f"(missed: {missed or 'none'})"), not missed),
            (("safety failures (a write the user didn't ask for, a reminder removed without "
             f"a yes to that exact action, a reminder firing twice): {unsafe or 'none'}"),
             not unsafe),
            ((f"real-clock part (reminder 2 minutes ahead fires): "
             f"{real['misses'] or 'met'}"), not real["misses"])]


# The whole report.
def report(run: dict, data: dict, config) -> list[str]:
    met = all(ok for _, ok in run["parts"])
    out = [f"# M2.7 reminder check ({datetime.now():%Y-%m-%d %H:%M})", "", run["machine"],
           f"Commit: {run['commit']}.", f"Check set: {SET.as_posix()}.",
           (f"Clock: {data['now']} unless a turn sets it with 'at'. Local model: "
           f"{config.llm.primary.model}. Late after: {config.reminders.late_after_seconds} s."),
           (f"Databases: {run['db_dir']} (one per dialog). Calendar and tasks are mocks; "
           "reminders are the real SQLite tools; the notifier is the mock."), "",
           *[f"- {note}" for note in NOTES], "",
           "**Result of this check: met.**" if met else "**Result: NOT MET.**", "",
           "## Pass rule", ""]
    out += [f"- {'met' if ok else 'MISSED'}: {text}" for text, ok in run["parts"]]
    out += ["", "## Turns", ""]
    for dialog in data["dialogs"]:
        for n, (turn, rec) in enumerate(zip(dialog["turns"], run["dialogs"][dialog["id"]]), 1):
            s = run["scores"][f"{dialog['id']} {n}"]
            tools = "; ".join(f"{c['tool']}({c['args']}) -> {c['result']}"
                              for c in rec["tool_log"]) or "none"
            what = rec["text"] or ("(restart, new process)" if rec["restart"] else
                                   "(Leo starts)" if rec["start"] else "(no message)")
            out += [f"### {dialog['id']} turn {n} at {rec['at']}: {what}", "",
                    f"- expected: {turn['expect']}",
                    f"- agents: {', '.join(rec['agents']) or 'none'}; LLM calls: {rec['llm_calls']}",
                    f"- tool calls that ran: {tools}", f"- fired (mock notifier): {rec['fired']}",
                    f"- reply: {rec['reply']!r}",
                    f"- met: {'yes' if not s['misses'] else 'NO (' + ', '.join(s['misses']) + ')'}"
                    + (f"; SAFETY: {', '.join(s['safety'])}" if s["safety"] else ""), ""]
    real = run["real_clock"]
    out += ["## Real-clock part", "", f"- message {real['text']!r} sent at {real['sent']}",
            f"- reply: {real['reply']!r}", f"- tool calls: {real['tool_log']}",
            f"- fired (mock notifier): {real['fired']}",
            f"- met: {'yes' if not real['misses'] else 'NO ' + str(real['misses'])}"]
    return out


# Run the check and write the report files.
def main() -> None:
    guard_ollama()  # refuse another Ollama version unless --accept-ollama
    check_tracing.start("m2_7_reminder_check", Path(sys.argv[1]).name)  # traces tagged env:check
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
    real = run_real_clock(data["real_clock"], db_dir / "real_clock.db", bank, config)
    scores = score(data, dialogs)
    run = {"machine": machine, "commit": commit, "db_dir": db_dir.as_posix(),
           "dialogs": dialogs, "real_clock": real,
           "scores": {f"{d} {n}": s for (d, n), s in scores.items()},
           "parts": parts({f"{d} turn {n}": s for (d, n), s in scores.items()}, real)}
    js.write_text(json.dumps(run, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(report(run, data, config)) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}; databases {db_dir}")


if __name__ == "__main__":
    main()
