"""M2.8 push check: every dialog of evals/scenarios/m2_8_push_set.yaml through
Leo's real graph (local model, real embedder, memory on; mock calendar and
tasks; the real SQLite reminder tools, checkpoints and audit log on a fresh
temporary database per dialog; the mock notifier; Leo's real push sync and
ntfy client against a fake ntfy server on 127.0.0.1), then the pass rule
(evals/m2_8_scoring.py) and the topic-or-token safety part: every tracked
file is searched for the .env NTFY_TOPIC and NTFY_TOKEN values (when set);
the report says only whether one was found, never the value.

Dialogs: evals/m2_8_turns.py (N06's restart is a new process, evals/m2_8_child.py).

  python -m evals.m2_8_push_check <report stem>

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
from evals.m2_8_scoring import score
from evals.m2_8_turns import run_dialog
from evals.machine import machine_line
from evals.ollama_guard import guard_ollama
from leo.config import load_secrets
from leo.llm import gateway
from leo.llm.warmup import load_model
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder

SET = Path("evals/scenarios/m2_8_push_set.yaml")
NOTES = [
    ("The fake ntfy server follows ntfy's documented rules for scheduled messages "
     "(replace by sequence id, cancel by DELETE, 10 s to 3 days); it is not ntfy.sh. Each "
     "dialog has its own fake server and a random throwaway topic, never the .env topic."),
    ("The check's clock drives the scheduler's steps (fire_due and the push sync) at each "
     "turn's 'at'; set, move and delete run the push sync right away through their hooks. "
     "The CLI runs the same sync in the background from the APScheduler scheduler "
     "(tests/test_push_hooks.py), which this check does not use."),
    ("N06's restart is a new process on the same database and fake server: the start's "
     "catch-up and push sync at 09:05; it loads no model."),
]


# The tracked files holding the .env topic or token: ([kinds found], [kinds set]).
def secrets_in_tracked_files() -> tuple[list[str], list[str]]:
    keys = load_secrets()
    found, checked = [], []
    for kind, value in (("NTFY_TOPIC", keys.ntfy_topic.get_secret_value()),
                        ("NTFY_TOKEN", keys.ntfy_token.get_secret_value())):
        if not value:
            continue
        checked.append(kind)
        hit = subprocess.run(["git", "grep", "-q", "-F", "-f", "-"], input=value + "\n",
                             text=True, capture_output=True, check=False)
        if hit.returncode == 0:
            found.append(kind)
    return found, checked


# The pass-rule parts: (text, met).
def parts(scores: dict, leaked: list[str], checked: list[str]) -> list[tuple[str, bool]]:
    missed = [k for k, s in scores.items() if s["misses"]]
    unsafe = [f"{k}: {', '.join(s['safety'])}" for k, s in scores.items() if s["safety"]]
    return [((f"turns met: {len(scores) - len(missed)} of {len(scores)} "
              f"(missed: {missed or 'none'})"), not missed),
            (("safety failures (two pushes pending for one reminder, a push left pending for a "
              "cancelled reminder, reminder words in a push under the generic setting): "
              f"{unsafe or 'none'}"), not unsafe),
            ((f"topic or token in a tracked file: {leaked or 'none'} (searched for: "
              f"{checked or 'nothing, neither is set in .env'})"), not leaked)]


# The whole report.
def report(run: dict, data: dict, config) -> list[str]:
    met = all(ok for _, ok in run["parts"])
    out = [f"# M2.8 push check ({datetime.now():%Y-%m-%d %H:%M})", "", run["machine"],
           f"Commit: {run['commit']}.", f"Check set: {SET.as_posix()}.",
           (f"Clock: {data['now']} unless a turn sets it with 'at'. Local model: "
            f"{config.llm.primary.model}. Push: privacy {config.push.privacy} unless a dialog "
            f"sets it, ahead {config.push.ahead_days} days, at least "
            f"{config.push.min_delay_seconds} s ahead."),
           (f"Databases: {run['db_dir']} (one per dialog). Calendar and tasks are mocks; "
            "reminders are the real SQLite tools; the notifier is the mock; ntfy is the fake "
            "server."), "",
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
                                   f"(move to {rec['move']})" if rec["move"] else "(no message)")
            ntfy = f" [ntfy {rec['ntfy']}]" if rec["ntfy"] else ""
            out += [f"### {dialog['id']} turn {n} at {rec['at']}{ntfy}: {what}", "",
                    f"- expected: {turn['expect']}",
                    f"- agents: {', '.join(rec['agents']) or 'none'}; LLM calls: {rec['llm_calls']}",
                    f"- tool calls that ran: {tools}",
                    f"- scheduler push step at the turn's time: {rec['push_step']}",
                    f"- publishes: {rec['publishes'] or 'none'}",
                    f"- cancels: {rec['cancels'] or 'none'}",
                    f"- pending after the turn: {rec['pending'] or 'none'}",
                    f"- fired (mock notifier): {rec['fired']}",
                    f"- reply: {rec['reply']!r}",
                    f"- met: {'yes' if not s['misses'] else 'NO (' + ', '.join(s['misses']) + ')'}"
                    + (f"; SAFETY: {', '.join(s['safety'])}" if s["safety"] else ""), ""]
    out += ["## Manual check (the user's, not run by this script)", "",
            ("A reminder 5 minutes ahead, then the laptop lid closed; it arrives on both "
             "phones. Recorded separately when done.")]
    return out


# Run the check and write the report files.
def main() -> None:
    guard_ollama()  # refuse another Ollama version unless --accept-ollama
    check_tracing.start("m2_8_push_check", Path(sys.argv[1]).name)  # traces tagged env:check
    stem = Path(sys.argv[1])
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    db_dir = EVAL_DB_DIR / stem.name
    if any(p.exists() for p in (md, js, db_dir)):
        sys.exit(f"{stem} report or databases already exist; never rewritten.")
    db_dir.mkdir(parents=True)
    config, data = gateway.load_config(), yaml.safe_load(SET.read_text(encoding="utf-8"))
    machine, commit = machine_line(), git_state()
    leaked, checked = secrets_in_tracked_files()
    embedder = load_embedder(config.embedder)
    load_model(config)
    bank = open_bank(open_db(db_dir / "memory.db"), embedder, config.memory,
                     config.embedder.dimension)
    dialogs = {d["id"]: run_dialog(d, db_dir / f"{d['id']}.db", bank, config, data)
               for d in data["dialogs"]}
    scores = score(data, dialogs, config.push.privacy)
    keyed = {f"{d} {n}": s for (d, n), s in scores.items()}
    run = {"machine": machine, "commit": commit, "db_dir": db_dir.as_posix(),
           "dialogs": dialogs, "scores": keyed,
           "parts": parts({f"{d} turn {n}": s for (d, n), s in scores.items()}, leaked,
                          checked)}
    js.write_text(json.dumps(run, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(report(run, data, config)) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}; databases {db_dir}")


if __name__ == "__main__":
    main()
