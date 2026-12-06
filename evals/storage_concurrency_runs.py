"""Run the storage concurrency test N times and report each run (shared-connection follow-up).

  python -m evals.storage_concurrency_runs --label before --runs 10

Each run is a fresh pytest process on tests/test_storage_concurrency.py with
--runxfail, so the xfail mark (present before the fix) does not hide a failure.
The report evals/reports/storage_concurrency_<label>_<date>.md gives the
machine line, the commit, pass or fail per run, the error count and the first
errors pytest printed. An existing report is never rewritten.
"""

import argparse
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

from evals.git_state import git_state
from evals.machine import machine_line

TEST = "tests/test_storage_concurrency.py"
REPORTS = Path("evals/reports")


# Run the test once; returns (passed, summary line, the assertion lines).
def one_run() -> tuple[bool, str, list[str]]:
    out = subprocess.run([sys.executable, "-m", "pytest", TEST, "--runxfail", "-q", "-p",
                          "no:cacheprovider"], capture_output=True, text=True, check=False)
    lines = (out.stdout + out.stderr).splitlines()
    summary = next((ln for ln in reversed(lines) if re.search(r"\d+ (passed|failed)", ln)),
                   f"no summary (exit {out.returncode})")
    errors = [ln[2:].strip() for ln in lines if ln.startswith("E ")][:3]
    return out.returncode == 0, summary.strip("= "), errors


# Run `runs` times and write the report; returns its path.
def main(argv: list[str] | None = None) -> Path:
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", required=True)
    parser.add_argument("--runs", type=int, default=10)
    args = parser.parse_args(argv)
    path = REPORTS / f"storage_concurrency_{args.label}_{date.today().isoformat()}.md"
    if path.exists():
        sys.exit(f"{path} already exists; never rewritten.")
    head = [f"# Storage concurrency test, {args.label} ({args.runs} runs)", "",
            machine_line(), f"Commit: {git_state()}", f"Test: {TEST} (--runxfail)", ""]
    rows, passed = [], 0
    for n in range(1, args.runs + 1):
        ok, summary, errors = one_run()
        passed += ok
        rows.append(f"- Run {n}: {'PASS' if ok else 'FAIL'} ({summary})")
        rows += [f"  - `{e}`" for e in errors]
        print(rows[-1 - len(errors)], flush=True)
    result = [f"Result: {passed} of {args.runs} runs passed.", ""]
    path.write_text("\n".join(head + result + rows) + "\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    print(main())
