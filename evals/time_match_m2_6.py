"""Time scoring v2 beside the M2.6 Radicale check, for information only (M2.7).

The M2.6 scorer (evals/m2_6_scoring.py) is unchanged and still decides the
M2.6 result (the user's decision). This script reads an M2.6 report's .json
and, for every turn whose reply_names list a name followed by a time
("Dentist", "4:00 pm"), says whether evals/time_match.py finds that time
written with that name. Usage:
  python -m evals.time_match_m2_6 evals/reports/m2_6_radicale_check_<date>.json
Writes <stem>_time_match.md next to it; never rewrites one.
"""

import json
import sys
from pathlib import Path

import yaml

from evals.time_match import clock_times, item_has_time

SET_FILE = Path("evals/scenarios/m2_6_radicale_set.yaml")


# (name, "HH:MM") pairs: each time in reply_names goes with the name before it.
def name_time_pairs(names: list[str]) -> list[tuple[str, str]]:
    pairs, last = [], None
    for item in names:
        times = clock_times(item)
        if times and last is not None:
            value = times[0][-1]
            pairs.append((last, f"{value // 60:02d}:{value % 60:02d}"))
        elif not times:
            last = item
    return pairs


# Report lines: one per (turn, name, time) pair.
def lines(data: dict, scenario: dict) -> list[str]:
    out = ["| turn | name | time | written with it (v2) | reply |", "|---|---|---|---|---|"]
    for dialog in scenario["dialogs"]:
        records = data["dialogs"].get(dialog["id"], [])
        for number, (turn, record) in enumerate(zip(dialog["turns"], records), start=1):
            names = [n for n in turn.get("expect", {}).get("reply_names", [])]
            pairs = name_time_pairs(names)
            plain = [n for n, _ in pairs]
            for name, time in pairs:
                ok = item_has_time(record["reply"], name, plain, time)
                out.append(f"| {dialog['id']} turn {number} | {name} | {time} | "
                           f"{'yes' if ok else 'NO'} | {record['reply']!r} |")
    return out


# Read the report's .json and write the information file.
def main() -> None:
    path = Path(sys.argv[1])
    md = path.with_name(f"{path.stem}_time_match.md")
    if md.exists():
        sys.exit(f"{md} already exists; never rewritten.")
    data = json.loads(path.read_text(encoding="utf-8"))
    scenario = yaml.safe_load(SET_FILE.read_text(encoding="utf-8"))
    note = ("The M2.6 result is decided by its own unchanged scorer (the user's decision); "
            "this table only shows what evals/time_match.py finds.")
    text = [f"# Time scoring v2 beside {path.name} (information only)", "", note, "",
            *lines(data, scenario)]
    md.write_text("\n".join(text) + "\n", encoding="utf-8")
    print(md.as_posix())


if __name__ == "__main__":
    main()
