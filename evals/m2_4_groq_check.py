"""Groq fallback check, part 1: the M1.10 suite with force_cloud on every call
(rule: evals/scenarios/m2_4_groq_rule.yaml, committed before this code).

  python -m evals.m2_4_groq_check <report stem> <local run .json>

The local run is the M1.10 suite run by evals/run_eval.py on the same commit,
right before this one; the check refuses a local run from another commit or a
dirty tree. MOCK tools only. Writes <stem>.md and <stem>.json; never rewrites
an earlier report. Routing and tool-call accuracy are reported, not judged.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

from evals.eval_metrics import compute
from evals.eval_report import body
from evals.git_state import git_state
from evals.m2_4_groq_scoring import (
    RATE_LIMITED,
    ErrorRecordingChat,
    comparison_table,
    errors,
    load_rule,
    rejected_lines,
    suite_verdict,
)
from evals.machine import machine_line
from evals.run_eval import SUITE_FILE, known_keys, load, record, run_turn
from leo.config import load_config


# Every turn of the suite run with force_cloud, as scored records.
def run_suite(config) -> list[dict]:
    suite = load(SUITE_FILE)
    files = [(Path(entry["file"]), load(Path(entry["file"]))) for entry in suite["run"]]
    known, records = known_keys(files), []
    for entry, (path, data) in zip(suite["run"], files):
        for turn in data["turns"]:
            lang = entry.get("lang", {}).get(turn["id"])
            key = f"{path.stem}:{turn['id']}"
            result = run_turn(turn, data, lang, config, None, True, ErrorRecordingChat())
            records.append(record(key, result, known))
            print(f"{key}: {records[-1]['verdict']} {errors(records[-1]) or ''}", flush=True)
    return records


# The verdict section: the rule, the result and every turn that was not ok.
def verdict_lines(check: dict, limit: float) -> list[str]:
    lines = ["## Pass rule (frozen before this code)", "",
             ("Valid only if every LLM call went to Groq. Pass: every turn gets a reply "
             "(not empty, not 'FAILED: ...') and no LLM call fails, except rate_limited. "
             f"Rate-limited turns are reported apart and are not failures; above "
             f"{limit:.0%} of the turns the run is inconclusive and repeated later."), "",
             (f"**Verdict: {check['verdict'].upper()}.** Turns {check['turns']}: "
             f"failed {len(check['failed'])}, rate limited {len(check['rate_limited'])} "
             f"({check['rate_limited_share']:.1%}), calls not on Groq in "
             f"{len(check['not_groq'])} turns."), ""]
    for name, keys in (("Failed", check["failed"]), ("Rate limited", check["rate_limited"]),
                       ("Not all calls on Groq", check["not_groq"])):
        if keys:
            lines.append(f"- {name}: " + ", ".join(keys))
    return lines + [""]


# Run the suite on Groq and write the report.
def main() -> None:
    stem, local_path = Path(sys.argv[1]), Path(sys.argv[2])
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    if md.exists() or js.exists():
        sys.exit(f"{stem}.md/.json already exists; earlier reports are never rewritten.")
    local, commit = json.loads(local_path.read_text(encoding="utf-8")), git_state()
    if local["dirty"] or "uncommitted" in commit or local["commit"] != commit.split()[0]:
        sys.exit(f"local run {local_path} is not from this clean commit ({commit}).")
    config, rule, machine = load_config(), load_rule(), machine_line()
    limit = rule["suite"]["rate_limits"]["inconclusive_above"]
    records = run_suite(config)
    check = suite_verdict(records, limit)
    scored = [r for r in records if check["outcomes"][r["key"]] != RATE_LIMITED]
    metrics = compute(scored)
    refs = [(f"reference only: {Path(p).stem}", json.loads(Path(p).read_text(encoding="utf-8")))
            for p in rule["suite"]["reference_only"]]
    runs = [("Groq run (this report)", metrics),
            (f"local Ollama, same commit: {local_path.stem}", local["metrics"]),
            *[(label, ref["metrics"]) for label, ref in refs]]
    lines = [(f"# M2.4 Groq fallback check: M1.10 suite, Groq run (force_cloud) — "
             f"{datetime.now().strftime('%Y-%m-%d %H:%M')}"), machine, f"Commit: {commit}.",
             (f"Every LLM call sent to {config.llm.fallback.model} (force_cloud). All tools "
             f"are mocks. Rule: {Path('evals/scenarios/m2_4_groq_rule.yaml').as_posix()}."), "",
             *verdict_lines(check, limit),
             "## Rejected replies", "",
             ("Every Groq reply that failed the schema: replaced by the second try, or "
              "final (a final one counts as a failed call, bad_output: the reading in "
              "evals/scenarios/m2_4_groq_smoke2_set.yaml)."), "",
             *rejected_lines([(r["key"], c) for r in records for c in r["calls"]]), "",
             "## Groq run next to the local run (reported, not judged)", "",
             ("Groq is a different model, so these rates are not judged. The Groq column "
             f"counts {len(scored)} turns (rate-limited turns left out). The M1.10 runs "
             "are older code, listed for reference only."), "",
             *comparison_table(runs), "", *body(records, compute(records), [])]
    report = {"label": "groq", "machine": machine, "commit": commit.split()[0],
              "dirty": "uncommitted" in commit, "model": config.llm.fallback.model,
              "local_baseline": local_path.as_posix(), "check": check,
              "metrics": metrics, "turns": records}
    js.write_text(json.dumps(report, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}: {check['verdict']}")


if __name__ == "__main__":
    main()
