"""M1.10 eval suite: one command that runs every turn of the scenario files
listed in evals/scenarios/m1_10_suite.yaml through the real graph and the real
LLM gateway on MOCK tools, scores each turn, and writes one new report as
<stem>.md and <stem>.json (the .json is what eval_compare reads).

  python -m evals.run_eval <report stem> <label> [<baseline .json>] [--temperature T]
                           [--memory-db <database file>]

e.g. python -m evals.run_eval evals/reports/m1.10_eval_2026-11-23_run1 run1
With a baseline, the report ends with the before/after comparison.
Earlier reports are never overwritten. Nothing touches a real calendar.
--memory-db (M2.3b regression): long-term memory is on, on a COPY of the given
database (or a new empty one with --memory-db empty); the report records how
many memory rows the run added.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

import yaml

from evals import check_tracing
from evals.eval_compare import compare
from evals.eval_memory import memory_copy, memory_count
from evals.eval_metrics import compute
from evals.eval_report import body, sampling_line
from evals.eval_scoring import score, verdict
from evals.eval_v2 import with_v2
from evals.m1_7_calendar_check import git_state
from evals.m1_8_check import run_one
from evals.machine import machine_line
from evals.ollama_guard import guard_ollama
from leo.config import load_config
from leo.llm import gateway

SUITE_FILE = Path("evals/scenarios/m1_10_suite.yaml")


# Read a YAML file.
def load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


# Every turn key ("file stem:id") that is known failing: marked so, or named in same_as.
def known_keys(files: list[tuple[Path, dict]]) -> dict[str, str]:
    known = {}
    for path, data in files:
        for turn in data["turns"]:
            if turn.get("known_failing"):
                known[f"{path.stem}:{turn['id']}"] = str(turn["from"])
                for key in turn.get("same_as", []):
                    known[key] = str(turn["from"])
    return known


# Run one turn: the turn with its language, and the file data with its calendar.
# force_cloud and chat are for the Groq fallback check (evals/m2_4_groq_check.py).
def run_turn(turn: dict, data: dict, lang: str, config, memory=None,
             force_cloud: bool = False, chat=None) -> dict:
    turn = {**turn, "lang": turn.get("lang", lang)}
    data = dict(data)
    if "calendars" in data:
        data["mock_calendar"] = data["calendars"][turn["calendar"]]
    return run_one(turn, data, config, datetime.fromisoformat(data["now"]), memory,
                   force_cloud, chat)


# The JSON-ready record of one scored turn.
def record(key: str, result: dict, known: dict[str, str]) -> dict:
    turn, calls = result["turn"], result["calls"]
    scored = score(result)
    return with_v2({"key": key, "lang": turn["lang"], "text": turn["text"],
                    "reply": result["reply"], "plan": result["plan"], "stops": result["stops"],
                    "steps": result["steps"], "tool_log": result["tool_log"], "calls": calls, "llm_calls": len(calls),
                    "turn_s": result["wall"],
                    "fallback_calls": sum(c["provider"] != "ollama" for c in calls),
                    "from": known.get(key), "known": key in known,
                    "verdict": verdict(scored["passed"], key in known), **scored})


# Header lines: title, machine, commit, models, sampling, files run and skipped.
def header(label: str, machine: str, commit: str, config, suite: dict,
           files: list[tuple[Path, dict]]) -> list[str]:
    runs = ", ".join(f"{p.as_posix()} (version {d['version']}, now {d['now']})" for p, d in files)
    skips = [f"- skipped {s['file']}: {s['why']}" for s in suite["skip"]]
    return [f"# M1.10 eval ({label}) — {datetime.now().strftime('%Y-%m-%d %H:%M')}", machine,
            f"Commit: {commit}.",
            (f"Local model: {config.llm.primary.model}. Fallback: {config.llm.fallback.model}. "
             f"agent.max_steps: {config.agent.max_steps}. All tools are mocks."),
            sampling_line(config), "",
            f"Suite: {SUITE_FILE.as_posix()} (version {suite['version']}). Files run: {runs}.",
            *skips, ""]


# Measuring only (M1 cleanup item 7): this run sends `temperature` instead of
# config.yaml's. The gateway reads config.yaml on every call, so its load_config
# is wrapped for this process only; config.yaml itself is not changed, and the
# report's sampling line shows the value sent.
def use_temperature(temperature: float) -> None:
    def with_temperature():
        config = load_config()
        primary = config.llm.primary.model_copy(update={"temperature": temperature})
        llm = config.llm.model_copy(update={"primary": primary})
        return config.model_copy(update={"llm": llm})
    gateway.load_config = with_temperature


# Run the suite and write the new report files.
def main() -> None:
    guard_ollama()  # refuse another Ollama version unless --accept-ollama
    check_tracing.start("m1_10_eval", Path(sys.argv[1]).name)  # traces tagged env:check
    args = sys.argv[1:]
    if "--temperature" in args:                      # measuring only (M1 cleanup item 7)
        at = args.index("--temperature")
        use_temperature(float(args[at + 1]))
        del args[at:at + 2]
    memory_from = None
    if "--memory-db" in args:                        # M2.3b regression with memory on
        at = args.index("--memory-db")
        memory_from = args[at + 1]
        del args[at:at + 2]
    stem, label = Path(args[0]), args[1]
    # Not with_suffix: "m1.10_eval_..." would lose everything after "m1".
    md, js = stem.parent / f"{stem.name}.md", stem.parent / f"{stem.name}.json"
    if md.exists() or js.exists():
        sys.exit(f"{stem}.md/.json already exists; earlier reports are never rewritten.")
    baseline = Path(args[2]) if len(args) > 2 else None
    config, suite = gateway.load_config(), load(SUITE_FILE)
    machine, commit = machine_line(), git_state()
    files = [(Path(entry["file"]), load(Path(entry["file"]))) for entry in suite["run"]]
    known = known_keys(files)
    bank = memory_copy(memory_from, stem, config) if memory_from else None
    rows_before = memory_count(bank)
    records = []
    for entry, (path, data) in zip(suite["run"], files):
        for turn in data["turns"]:
            lang = entry.get("lang", {}).get(turn["id"])
            key = f"{path.stem}:{turn['id']}"
            records.append(record(key, run_turn(turn, data, lang, config, bank), known))
            print(f"{key}: {records[-1]['verdict']}", flush=True)
    report = {"label": label, "machine": machine, "commit": commit.split()[0],
              "dirty": "uncommitted" in commit, "model": config.llm.primary.model,
              "sampling": sampling_line(config), "metrics": compute(records), "turns": records,
              "memory": None if bank is None else {
                  "from": memory_from, "rows_before": rows_before,
                  "rows_after": memory_count(bank)}}
    comparison = []
    if baseline:
        before = json.loads(baseline.read_text(encoding="utf-8"))
        comparison = compare(before, report, baseline.as_posix(), js.as_posix())
    lines = header(label, machine, commit, config, suite, files)
    lines += body(records, report["metrics"], comparison)
    js.write_text(json.dumps(report, indent=1, default=str, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {md} and {js}")


if __name__ == "__main__":
    main()
