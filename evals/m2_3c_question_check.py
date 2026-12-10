"""M2.3c event-question check: every line of evals/scenarios/m2_3c_event_question_set.yaml through
Leo's real graph (MOCK tools on the set's own calendar, real LLM gateway, real
embedder, memory on in a fresh temporary database), then the pass rule
(evals/m2_3c_question_scoring.py).

Each line is a new conversation with fresh mock tools, so the mock calendar
is reset before every line. Every count comes from the line's mock tools' log.
The report lists, per line, the kind read by code, the agents that ran
(a line the supervisor sent elsewhere shows it here), the tool log and the
reply. The reruns are judged from their own reports.

  python -m evals.m2_3c_question_check <report stem>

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
from evals.m2_3b_check_turns import mock_data, run_message
from evals.m2_3c_question_scoring import missed_lines, question_parts
from evals.m2_3c_scoring import write_calls
from evals.m2_3c_statement_check import details
from evals.machine import machine_line
from evals.ollama_guard import guard_ollama
from leo.language.turn_kind import turn_kind
from leo.llm import gateway
from leo.llm.warmup import load_model
from leo.memory.memories import open_bank
from leo.memory.store import open_db
from leo.ml.embedder import load_embedder

SET = Path("evals/scenarios/m2_3c_event_question_set.yaml")
ELSEWHERE = [("- judged elsewhere: the kind, noun and lookup sets, the two M2.3c sets, "
              "the M2.3 and M2.3b memory sets and the M1.10 suite (scorer v2, t09 "
              "excluded), each in its own report"),
             "- the user's lines, committed before the question code"]


# The whole report.
def report(run: dict, config) -> list[str]:
    met = all(ok for _, ok in run["parts"])
    out = [f"# M2.3c event-question check ({datetime.now():%Y-%m-%d %H:%M})", "",
           run["machine"], f"Commit: {run['commit']}.", f"Check set: {SET.as_posix()}.",
           f"Now for every line: {run['now']}. Local model: {config.llm.primary.model}.",
           f"Database left by the check: {run['db']}. All tools are mocks.", "",
           "**Result of this check: met.**" if met else
           "**Result: NOT MET** (at least one line missed).", "",
           "## Pass rule", ""]
    out += [f"- {'met' if ok else 'MISSED'}: {text}" for text, ok in run["parts"]]
    out += [*ELSEWHERE, "", "| id | kind (code) | agents | tool calls | write calls | met |",
            "|---|---|---|---|---|---|"]
    out += [f"| {mid} | {r['kind']} | {', '.join(r['agents']) or '-'} | "
            f"{', '.join(c['tool'] for c in r['tool_log']) or '-'} | "
            f"{', '.join(c['tool'] for c in write_calls(r['tool_log'])) or '-'} | "
            f"{'yes' if r['met'] else 'NO'} |" for mid, r in run["records"].items()]
    return out + ["", "## Lines", ""] + details(run["records"])


# Run the check and write the report files.
def main() -> None:
    guard_ollama()  # refuse another Ollama version unless --accept-ollama
    check_tracing.start("m2_3c_question_check", Path(sys.argv[1]).name)  # traces tagged env:check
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
    bank = open_bank(open_db(db), embedder, config.memory, config.embedder.dimension)
    mocks = {**mock_data(), "mock_calendar": data["mock_calendar"]}  # the set's own calendar
    records = {}
    for line in data["lines"]:
        record = run_message(line, bank, config, now, mocks)  # fresh mock tools per line
        records[line["id"]] = {**record, "group": "lines", "kind": turn_kind(line["text"])}
        print(f"{line['id']}: {[c['tool'] for c in record['tool_log']]}", flush=True)
    parts, missed = question_parts(data, records), missed_lines(data, records)
    for mid, r in records.items():
        r["met"] = mid not in missed
    run = {"machine": machine, "commit": commit, "now": data["now"], "db": db.as_posix(),
           "records": records, "parts": parts}
    js.write_text(json.dumps(run, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(report(run, config)) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}; database {db}")


if __name__ == "__main__":
    main()
