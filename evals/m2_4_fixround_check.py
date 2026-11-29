"""M2.4 summary fix-round check: the restart check on the fix-round set, retry on and off.

  python -m evals.m2_4_fixround_check <report stem>

For each variant ("retry_on", then "retry_off": conversation.summary_retry) it
runs evals/m2_4_child.py on evals/scenarios/m2_4_fixround_set.yaml with a fresh
database in <temp>/leo_evals/ (never leo_data/): part 1 runs P01-P20 and is
hard-killed while waiting for input; part 2 runs on the same database and
thread and asks R1-R8. The pass rule and run validity come from the set
(evals/m2_4_checks.py); the rule is judged on retry_on, retry_off is reported
with the correct facts each variant lost. Memory is off; all tools are mocks.

Writes <stem>.md and <stem>.json; never overwrites a report or database.
"""

import json
import sys
from pathlib import Path

import yaml

from evals import m2_4_checks as ck
from evals.eval_paths import EVAL_DB_DIR
from evals.git_state import git_state
from evals.m2_4_fixround_report import report
from evals.m2_4_restart_check import assemble, run_child
from evals.machine import machine_line
from leo.llm import gateway

SET = Path("evals/scenarios/m2_4_fixround_set.yaml")
VARIANTS = ["retry_on", "retry_off"]


# One variant: part 1, the kill, part 2, then its pass-rule parts (None when a
# part did not finish).
def run_variant(db: Path, variant: str, data: dict) -> dict:
    first, second = run_child(db, variant, "1", SET), run_child(db, variant, "2", SET)
    run = {"db": str(db), **assemble(first, second, data)}
    rule, turns = data["pass_rule"], run["turns"]
    done = run["before_kill"] is not None and run["after_restart"] is not None and \
        all(i in turns for i in rule["recent_answered"] + rule["summarized"])
    run["parts"] = ck.pass_parts(rule, turns, run["before_kill"], run["after_restart"]) \
        if done else None
    return run


# Run the check and write the report files.
def main() -> None:
    stem = Path(sys.argv[1])
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    dbs = {v: EVAL_DB_DIR / f"{stem.name}_{v}.db" for v in VARIANTS}
    if any(p.exists() for p in (md, js, *dbs.values())):
        sys.exit(f"{stem} report or database already exists; never rewritten.")
    EVAL_DB_DIR.mkdir(parents=True, exist_ok=True)
    config, data = gateway.load_config(), yaml.safe_load(SET.read_text(encoding="utf-8"))
    machine, commit = machine_line(), git_state()
    runs = {v: run_variant(dbs[v], v, data) for v in VARIANTS}
    result = {"machine": machine, "commit": commit, "set": SET.as_posix(), "now": data["now"],
              "model": config.llm.primary.model,
              "conversation": config.conversation.model_dump(), "runs": runs}
    js.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    md.write_text("\n".join(report(result, data)) + "\n", encoding="utf-8")
    print(f"Wrote {md} and {js}")


if __name__ == "__main__":
    main()
