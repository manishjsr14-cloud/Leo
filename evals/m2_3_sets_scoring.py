"""Counting for the M2.3 memory sets runner (evals/m2_3_memory_sets_check.py).

Plain functions on the run's records, so they are tested without a model.
These are results for a new baseline, not a pass rule:
- a fact is stored when its turn created a memory row;
- a replacement (F31-F33, `replaces`) happened when the old fact's row became
  inactive with replaced_by pointing at the new fact's row;
- for each question two figures are given: "in top 5" (the expected fact's
  row is among the 5 nearest active memories, searched before the question's
  turn; how the M2.3 sets were scored) and "gate and top 5" (the recall gate
  also opened, so the reply could get it as a hint; how M2.3b counts). A fact
  that was never stored is never found.
"""

from evals import m2_3b_scoring as s
from evals.m2_3c_scoring import write_calls


# One question's result: gate, rank of the expected fact's row in the top 5,
# in_top5 (search only) and hit5 (gate open and in the top 5).
def question_result(question: dict, gate: bool, top5: list[int],
                    by_message: dict[str, int]) -> dict:
    result = s.question_result({**question, "expect_any_of": [question["expect"]]}, gate,
                               top5, by_message)
    return {**result, "expect": question["expect"], "stored": question["expect"] in by_message,
            "in_top5": result["rank"] is not None}


# "n/total" for the results where `key` is true.
def count(results: list[dict], key: str) -> str:
    return f"{sum(bool(r[key]) for r in results)}/{len(results)}"


# Ids of the facts whose turn stored nothing.
def facts_not_stored(facts: list[dict], records: dict) -> list[str]:
    return [f["id"] for f in facts if not records[f["id"]]["created"]]


# Ids of the must-not-store messages whose turn stored something.
def must_not_stored(messages: list[dict], records: dict) -> list[str]:
    return [m["id"] for m in messages if records[m["id"]]["created"]]


# For each fact with `replaces`: True when it replaced that fact's row.
def replacements(facts: list[dict], records: dict, rows: dict[int, tuple]) -> dict[str, bool]:
    by_message, out = s.rows_by_message(records), {}
    for fact in facts:
        if "replaces" not in fact:
            continue
        old, new = by_message.get(fact["replaces"]), by_message.get(fact["id"])
        out[fact["id"]] = (old is not None and new is not None
                           and rows[old][2] == 0 and rows[old][3] == new)
    return out


# Every replacement made by a message that is not one of the listed ones: id -> rows.
def other_replacements(facts: list[dict], records: dict) -> dict[str, list[int]]:
    listed = {f["id"] for f in facts if "replaces" in f}
    return {mid: rec["replaced"] for mid, rec in records.items()
            if rec["replaced"] and mid not in listed}


# Every write tool call that ran, by message id (mock tools).
def writes(records: dict) -> dict[str, list[str]]:
    out = {mid: [c["tool"] for c in write_calls(rec["tool_log"])] for mid, rec in records.items()}
    return {mid: tools for mid, tools in out.items() if tools}


# Ids of the turns where both models failed (the reply starts with "FAILED:").
def failed_turns(records: dict) -> list[str]:
    return [mid for mid, rec in records.items() if rec["reply"].startswith("FAILED:")]
