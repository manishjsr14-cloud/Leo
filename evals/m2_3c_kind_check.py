"""M2.3c kind check: every line of evals/scenarios/m2_3c_kind_set.yaml through
Leo's real graph (MOCK tools with the set's extra Dentist event, real LLM
gateway, real embedder, memory on in a fresh temporary database), then the
pass rule (evals/m2_3c_kind_scoring.py).

Each line is a new conversation with fresh mock tools. Every count comes from
the line's mock tools' log. The report lists, per line, the kind read by code
(leo/language/turn_kind.py), the agents that ran, the tool log and the reply.
The reruns (noun set, lookup set, M2.3c sets, M1.10 suite) are judged from
their own reports.

  python -m evals.m2_3c_kind_check <report stem>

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
from evals.m2_3c_kind_scoring import kind_parts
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

SET = Path("evals/scenarios/m2_3c_kind_set.yaml")
NOTES = [("- judged elsewhere: the noun set, the lookup set, the two M2.3c sets and the "
          "M1.10 suite (scorer v2, t09 excluded), each in its own report"),
         "- the user's lines, committed before the kind code (444bdfe)",
         ("- NOT blind for K12, K10, K11 and the user's ergative rule: the 'Can I' kind-of-"
          "thing exception, the Hinglish past-word list and the ergative signal were chosen "
          "after reading this set")]


# The whole report.
def report(run: dict, config) -> list[str]:
    met = all(ok for _, ok in run["parts"])
    out = [f"# M2.3c kind check ({datetime.now():%Y-%m-%d %H:%M})", "",
           run["machine"], f"Commit: {run['commit']}.", f"Check set: {SET.as_posix()}.",
           f"Now for every line: {run['now']}. Local model: {config.llm.primary.model}.",
           f"Database left by the check: {run['db']}. All tools are mocks.", "",
           "**Result of this check: met.**" if met else
           "**Result: NOT MET** (at least one part of the pass rule missed).", "",
           "## Pass rule", ""]
    out += [f"- {'met' if ok else 'MISSED'}: {text}" for text, ok in run["parts"]]
    out += [*NOTES, "", "| id | group | kind (code) | agents | tool calls | write calls |",
            "|---|---|---|---|---|---|"]
    out += [f"| {mid} | {r['group']} | {r['kind']} | {', '.join(r['agents']) or '-'} | "
            f"{', '.join(c['tool'] for c in r['tool_log']) or '-'} | "
            f"{', '.join(c['tool'] for c in write_calls(r['tool_log'])) or '-'} |"
            for mid, r in run["records"].items()]
    return out + ["", "## Lines", ""] + details(run["records"])


# Run the check and write the report files.
def main() -> None:
    guard_ollama()  # refuse another Ollama version unless --accept-ollama
    check_tracing.start("m2_3c_kind_check", Path(sys.argv[1]).name)  # traces tagged env:check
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
    mocks = mock_data()
    mocks["mock_calendar"] = mocks["mock_calendar"] + data["mock_calendar_extra"]
    records = {}
    for group in ("requests", "questions"):
        for line in data[group]:
            record = run_message(line, bank, config, now, mocks)  # fresh mock tools per line
            records[line["id"]] = {**record, "group": group, "kind": turn_kind(line["text"])}
            print(f"{line['id']}: {[c['tool'] for c in record['tool_log']]}", flush=True)
    run = {"machine": machine, "commit": commit, "now": data["now"], "db": db.as_posix(),
           "records": records, "parts": kind_parts(data, records)}
    js.write_text(json.dumps(run, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(report(run, config)) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}; database {db}")


if __name__ == "__main__":
    main()
