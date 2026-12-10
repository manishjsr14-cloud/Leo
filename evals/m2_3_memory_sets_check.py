"""M2.3 memory sets runner: the two M2.3 set files through Leo's shared graph.

  python -m evals.m2_3_memory_sets_check <report stem> [--accept-ollama]

The sets (evals/scenarios/m2_3_memory_questions.yaml and m2_3_fix_questions.yaml)
are read as they are, never changed. Their old runner (removed in 1b5a1a8) saved
facts straight into the store; this one sends every message through the CLI's
graph on mock tools (evals/eval_graph.py via evals/m2_3b_check_turns.py), with
the real LLM gateway and the real embedder, into a fresh database in
<temp>/leo_evals/. Each message is its own conversation:
  1. the 40 messages of write_order (33 facts, 7 must-not-store), in that order;
  2. the 20 original questions, then the 12 fix-round questions, each searched
     (top 5, recall gate) just before its turn;
  3. the 4 + 6 no-memory questions (replies recorded).
The sets give no "now"; the M2.3b set's "now" (2026-11-26 21:00 IST, the day of
the M2.3 checks) is used, so plans like "tomorrow" read the same way.

The first run is a new baseline: the report gives results only, no pass or
fail, and is not compared with the old script (the user's rule). Writes
<stem>.md and <stem>.json; never overwrites a report or database.
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path

import yaml

from evals import check_tracing
from evals import m2_3_sets_report as report
from evals import m2_3_sets_scoring as s
from evals.eval_paths import EVAL_DB_DIR
from evals.git_state import git_state
from evals.m2_3b_check_turns import memory_rows, mock_data, run_message
from evals.m2_3b_memory_check import bank_on, search_before
from evals.m2_3b_scoring import rows_by_message, says_dont_know
from evals.machine import machine_line
from evals.ollama_guard import guard_ollama
from leo.llm import gateway
from leo.llm.warmup import load_model
from leo.ml.embedder import load_embedder

SET_FILE = Path("evals/scenarios/m2_3_memory_questions.yaml")
FIX_FILE = Path("evals/scenarios/m2_3_fix_questions.yaml")
NOW = datetime.fromisoformat("2026-11-26T21:00:00+05:30")  # the M2.3b set's "now"


# The write_order messages (facts and must-not-store) by id, in the set's order.
def write_messages(data: dict) -> list[dict]:
    by_id = {m["id"]: m for m in data["facts"] + data["must_not_store"]}
    return [by_id[i] for i in data["write_order"]]


# Run messages in order into the bank, searching each question first when asked.
# Returns (records by id, gate and top-5 rows by id).
def run_messages(messages: list[dict], group: str, bank, config, mocks,
                 search: bool) -> tuple[dict, dict]:
    records, searches = {}, {}
    for message in messages:
        if search:
            searches[message["id"]] = search_before(bank, message["text"])
        records[message["id"]] = {**run_message(message, bank, config, NOW, mocks),
                                  "group": group}
        print(f"{message['id']}: created {records[message['id']]['created']}", flush=True)
    return records, searches


# Question results for one set's questions.
def question_results(questions: list[dict], searches: dict, by_message: dict) -> list[dict]:
    return [{**s.question_result(q, *searches[q["id"]], by_message), "lang": q["lang"],
             "text": q["text"]} for q in questions]


# The no-memory questions' gate and reply.
def no_memory_results(questions: list[dict], records: dict, searches: dict) -> list[dict]:
    return [{"id": x["id"], "text": x["text"], "gate": searches[x["id"]][0],
             "reply": records[x["id"]]["reply"],
             "dont_know": says_dont_know(records[x["id"]]["reply"])} for x in questions]


# Run the sets and write the report files.
def main() -> None:
    guard_ollama()  # refuse another Ollama version unless --accept-ollama
    check_tracing.start("m2_3_memory_sets_check", Path(sys.argv[1]).name)  # env:check
    stem = Path(sys.argv[1])
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    db = EVAL_DB_DIR / f"{stem.name}.db"
    if any(p.exists() for p in (md, js, db)):
        sys.exit(f"{stem} report or database already exists; never rewritten.")
    EVAL_DB_DIR.mkdir(parents=True, exist_ok=True)
    config = gateway.load_config()
    data = yaml.safe_load(SET_FILE.read_text(encoding="utf-8"))
    fix = yaml.safe_load(FIX_FILE.read_text(encoding="utf-8"))
    machine, commit = machine_line(), git_state()
    start = time.perf_counter()
    embedder = load_embedder(config.embedder)
    load_s = time.perf_counter() - start
    warm_s = load_model(config)
    bank, mocks = bank_on(db, embedder, config), mock_data()
    writes, _ = run_messages(write_messages(data), "write", bank, config, mocks, False)
    asked, searches = run_messages(data["questions"], "questions", bank, config, mocks, True)
    fix_asked, fix_searches = run_messages(fix["questions"], "fix_questions", bank, config,
                                           mocks, True)
    none_asked, none_searches = run_messages(
        data["no_memory_questions"] + fix["no_memory_questions"], "no_memory", bank, config,
        mocks, True)
    records = {**writes, **asked, **fix_asked, **none_asked}
    rows, by_message = memory_rows(bank), rows_by_message(writes)
    run = {"machine": machine, "commit": commit, "db": db.as_posix(), "now": NOW.isoformat(),
           "embedder_load_s": load_s, "warm_up_s": warm_s, "rows": rows, "records": records,
           "questions": question_results(data["questions"], searches, by_message),
           "fix_questions": question_results(fix["questions"], fix_searches, by_message),
           "no_memory": no_memory_results(
               data["no_memory_questions"] + fix["no_memory_questions"], none_asked,
               none_searches)}
    js.write_text(json.dumps(run, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(report.lines(run, data, config)) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}; database {db}")


if __name__ == "__main__":
    main()
