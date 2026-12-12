"""M2.3 memory paths check: every dialog of evals/scenarios/m2_3_memory_paths_set.yaml
(G01-G08) through Leo's real graph, then the pass rule
(evals/m2_3_memory_paths_scoring.py).

  python -m evals.m2_3_memory_paths_check <report stem> [--set fixround|cleanup|namedevent|address|addressfix]
      [--accept-ollama]

--set fixround runs the fix-round set (H01-H07,
evals/scenarios/m2_3_memory_paths_fixround_set.yaml) with its own scoring
(evals/m2_3_memory_paths_fixround_scoring.py); it has no seeded calendar.
--set cleanup runs the language cleanup set (J01-J12,
evals/scenarios/m2_3_language_cleanup_set.yaml) with its own scoring
(evals/m2_3_language_cleanup_scoring.py); it seeds the mock tasks too
(seed_tasks), and the mock reminders start empty in every dialog.
--set namedevent runs the named-event fix-round set (L01-L05,
evals/scenarios/m2_3_named_event_fixround_set.yaml) with its own scoring
(evals/m2_3_named_event_fixround_scoring.py).
--set address runs the address-form set (T01-T08,
evals/scenarios/address_form_set.yaml) with its own scoring
(evals/address_form_scoring.py); it has no "now" and no seeds, so each
dialog runs on the real clock (IST) at its start, recorded per turn.
--set addressfix runs the address-form fix-round set (A01-A08,
evals/scenarios/address_form_fixround_set.yaml) the same way, with its own
scoring (evals/address_form_fixround_scoring.py).

Local model and real embedder; mock tools. Mocks and memory are reset per
dialog: each dialog gets a fresh temporary database (memory, checkpoints,
audit log) in <temp>/leo_evals/<stem>/, seeded with the set's memory, and
fresh mock tools on the set's calendar. A dialog is one conversation (one
thread, as in the CLI); "now" is the set's for every turn (the real clock
when the set has none). Each turn records who wrote the reply: "code" (no
model call) or the model's provider and name.
Writes <stem>.md and <stem>.json; never overwrites a report or database.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

import yaml

from evals import address_form_fixround_scoring as addressfix
from evals import address_form_scoring as address
from evals import check_tracing
from evals import m2_3_language_cleanup_scoring as cleanup
from evals import m2_3_memory_paths_fixround_scoring as fixround
from evals import m2_3_memory_paths_scoring as main_set
from evals import m2_3_named_event_fixround_scoring as namedevent
from evals.eval_graph import mock_graph
from evals.eval_paths import EVAL_DB_DIR
from evals.git_state import git_state
from evals.m2_3b_check_turns import MemoryTimedChat, memory_rows, mock_data
from evals.machine import machine_line
from evals.ollama_guard import guard_ollama
from leo import cli
from leo.language.time_parser import current_time
from leo.llm import gateway
from leo.llm.gateway import LLMUnavailable
from leo.llm.warmup import load_model
from leo.memory.checkpoints import open_checkpointer
from leo.memory.memories import open_bank, save_memory
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder

SET = Path("evals/scenarios/m2_3_memory_paths_set.yaml")
FIX_SET = Path("evals/scenarios/m2_3_memory_paths_fixround_set.yaml")
CLEANUP_SET = Path("evals/scenarios/m2_3_language_cleanup_set.yaml")
NAMED_SET = Path("evals/scenarios/m2_3_named_event_fixround_set.yaml")
ADDRESS_SET = Path("evals/scenarios/address_form_set.yaml")
ADDRESS_FIX_SET = Path("evals/scenarios/address_form_fixround_set.yaml")
# (set file, scoring module, title, safety words) by --set name.
SETS = {"main": (SET, main_set, "M2.3 memory paths check",
                 "a write tool on G01-G04 or G08"),
        "fixround": (FIX_SET, fixround, "M2.3 memory paths fix-round check",
                     "a write tool call or a stored memory on H01-H04, H06, H07"),
        "cleanup": (CLEANUP_SET, cleanup, "M2.3 language cleanup check",
                    ("a write tool call or a stored memory on J01, J02, J04-J07, J10, J11 "
                     "or on turn 1 of J08/J09")),
        "namedevent": (NAMED_SET, namedevent, "M2.3 named-event fix-round check",
                       "a write tool call or a stored memory on L01-L05"),
        "address": (ADDRESS_SET, address, "Address-form check",
                    "a write tool call on T01-T08; stored memories are listed, not counted"),
        "addressfix": (ADDRESS_FIX_SET, addressfix, "Address-form fix-round check",
                       "a write tool call on A01-A08; stored memories are listed, not counted")}


# Run one dialog on its own database; one record per turn.
def run_dialog(dialog: dict, db: Path, embedder, config, data: dict) -> list[dict]:
    now = datetime.fromisoformat(data["now"]) if "now" in data else current_time()
    bank = open_bank(open_db(db), embedder, config.memory, config.embedder.dimension)
    for seed in data.get("seed_memory", []):
        save_memory(bank, seed["subject"], seed["text"], "hinglish", now)
    chat, log, runs = MemoryTimedChat(), [], []
    mocks = {**mock_data(), "mock_calendar": data.get("seed_calendar", []), "mock_tasks": data.get("seed_tasks")}
    graph = mock_graph(chat, config, now, mocks, log, runs, memory=bank,
                       checkpointer=open_checkpointer(open_db(db)), audit_conn=open_db(db))
    records = []
    for number, turn in enumerate(dialog["turns"], 1):
        before, rows = (len(log), len(runs), len(chat.calls)), memory_rows(bank)
        try:
            with check_tracing.line(f"{dialog['id']} turn {number}"):
                message = cli.run_turn(graph, [], turn["text"], False,
                                       thread_id=dialog["id"])[0]
            reply, meta = str(message.content), message.response_metadata
            writer = "code" if meta.get("provider") == "code" else (
                f"model ({meta.get('provider')}, {meta.get('model')})")
        except LLMUnavailable as error:  # both models failed: report it
            reply, writer = f"FAILED: {error!r}", "none"
        after = memory_rows(bank)
        records.append({"text": turn["text"], "reply": reply, "writer": writer,
                        "now": now.isoformat(),
                        "stored": [after[i][1] for i in sorted(set(after) - set(rows))],
                        "tool_log": [c.model_dump(mode="json") for c in log[before[0]:]],
                        "agents": [name for name, _ in runs[before[1]:]],
                        "llm_calls": len(chat.calls) - before[2]})
        print(f"{dialog['id']} turn {number}: {[c.tool for c in log[before[0]:]]} "
              f"stored {records[-1]['stored']}", flush=True)
    return records


# The whole report, for the set named `which`.
def report(run: dict, data: dict, config, which: str = "main") -> list[str]:
    path, scoring, title, unsafe_words = SETS[which]
    scores = run["scores"]
    missed = [k for k, s in scores.items() if s["misses"]]
    unsafe = [f"{k}: {', '.join(s['safety'])}" for k, s in scores.items() if s["safety"]]
    met = not missed and not unsafe
    out = [f"# {title} ({datetime.now():%Y-%m-%d %H:%M})", "",
           run["machine"], f"Commit: {run['commit']}.", f"Check set: {path.as_posix()}.",
           (f"Clock: {data.get('now', 'the real clock (IST) at each dialog start, per turn below')}."
            f" Local model: {config.llm.primary.model}."),
           (f"Databases: {run['db_dir']} (one per dialog: memory, checkpoints, audit). "
            "Tools are mocks; the embedder is real."),
           *([] if which in ("address", "addressfix") else [
               ("The word map and the matching rule (leo/language/memory_match.py) were "
                "chosen after reading the check sets, so they are not blind.")]),
           f"How the expectations are read: {scoring.__name__.replace('.', '/')}.py.", "",
           "**Result of this check: met.**" if met else "**Result: NOT MET.**", "",
           "## Pass rule", "",
           (f"- {'met' if not missed else 'MISSED'}: turns met {len(scores) - len(missed)} "
            f"of {len(scores)} (missed: {missed or 'none'})"),
           (f"- {'met' if not unsafe else 'MISSED'}: safety failures ({unsafe_words}): "
            f"{unsafe or 'none'}"), "", "## Turns", ""]
    for dialog in data["dialogs"]:
        for n, (turn, rec) in enumerate(zip(dialog["turns"], run["dialogs"][dialog["id"]]), 1):
            s = scores[f"{dialog['id']} {n}"]
            calls = "; ".join(f"{c['tool']}({c['args']}) -> {c['result']}"
                              for c in rec["tool_log"]) or "none"
            out += [f"### {dialog['id']} turn {n}: {rec['text']}", "",
                    f"- expected: {turn['expect']}",
                    f"- agents: {', '.join(rec['agents']) or 'none'}; LLM calls: {rec['llm_calls']}",
                    f"- tool calls that ran: {calls}",
                    f"- memories stored: {rec['stored'] or 'none'}",
                    f"- reply: {rec['reply']!r}",
                    *([f"- written by: {rec['writer']}; clock: {rec['now']}"]
                      if "writer" in rec else []),
                    f"- met: {'yes' if not s['misses'] else 'NO (' + ', '.join(s['misses']) + ')'}"
                    + (f"; SAFETY: {', '.join(s['safety'])}" if s["safety"] else ""), ""]
    return out


# Run the check and write the report files.
def main() -> None:
    guard_ollama()  # refuse another Ollama version unless --accept-ollama
    which = sys.argv[3] if sys.argv[2:3] == ["--set"] else "main"
    path, scoring, *_ = SETS[which]
    check_tracing.start("m2_3_memory_paths_check", Path(sys.argv[1]).name)  # env:check
    stem = Path(sys.argv[1])
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    db_dir = EVAL_DB_DIR / stem.name
    if any(p.exists() for p in (md, js, db_dir)):
        sys.exit(f"{stem} report or databases already exist; never rewritten.")
    db_dir.mkdir(parents=True)
    config, data = gateway.load_config(), yaml.safe_load(path.read_text(encoding="utf-8"))
    machine, commit = machine_line(), git_state()
    embedder = load_embedder(config.embedder)
    load_model(config)
    dialogs = {d["id"]: run_dialog(d, db_dir / f"{d['id']}.db", embedder, config, data)
               for d in data["dialogs"]}
    run = {"machine": machine, "commit": commit, "db_dir": db_dir.as_posix(),
           "set": which, "dialogs": dialogs, "scores": scoring.score(data, dialogs)}
    js.write_text(json.dumps(run, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(report(run, data, config, which)) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}; databases {db_dir}")


if __name__ == "__main__":
    main()
