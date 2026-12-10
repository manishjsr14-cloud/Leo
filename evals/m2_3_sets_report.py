"""The Markdown report for the M2.3 memory sets runner (evals/m2_3_memory_sets_check.py).

A new baseline: results only, no pass rule and no comparison with the old
M2.3 script (the user's rule). No line starts with "- MISSED:".
"""

from datetime import datetime

from evals import m2_3_sets_scoring as s
from evals.m2_3b_report import message_rows, time_lines


# The question table and the two Recall@5 figures for one set.
def question_lines(title: str, results: list[dict]) -> list[str]:
    out = [f"## {title}", "",
           (f"In top 5 (search only, as the M2.3 sets were scored): "
            f"{s.count(results, 'in_top5')}. Gate open and in top 5 (as M2.3b counts): "
            f"{s.count(results, 'hit5')}. Among the 3 hints: {s.count(results, 'hit3')}."),
           "", "| id | lang | question | expects | stored | gate | rank in top 5 |",
           "|---|---|---|---|---|---|---|"]
    out += [f"| {q['id']} | {q['lang']} | {q['text']} | {q['expect']} | {q['stored']} | "
            f"{q['gate']} | {q['rank'] or 'not in top 5'} |" for q in results]
    return out + [""]


# The whole report.
def lines(run: dict, data: dict, config) -> list[str]:
    records = run["records"]
    writes = {k: v for k, v in records.items() if v["group"] == "write"}
    failed = s.failed_turns(records)
    out = [f"# M2.3 memory sets through the shared graph ({datetime.now():%Y-%m-%d %H:%M})",
           "", run["machine"], f"Commit: {run['commit']}.",
           ("Sets (unchanged): evals/scenarios/m2_3_memory_questions.yaml and "
            "evals/scenarios/m2_3_fix_questions.yaml."),
           (f"Runner: evals/m2_3_memory_sets_check.py. Every message is its own conversation "
            f"through the CLI's graph; tools are mocks; \"now\" is {run['now']}."),
           f"Local model: {config.llm.primary.model}. Memory settings: {config.memory.model_dump()}.",
           f"Database left by the run: {run['db']}.", "",
           ("**Result: baseline recorded (no pass rule; not compared with the old M2.3 "
            "script).**"), "", "## Summary", "",
           (f"- Facts stored: {33 - len(s.facts_not_stored(data['facts'], writes))}/33; "
            f"not stored: {s.facts_not_stored(data['facts'], writes) or 'none'}."),
           (f"- Must-not-store messages stored: "
            f"{s.must_not_stored(data['must_not_store'], writes) or 'none'} (of 7)."),
           (f"- Listed replacements (F31 -> F01, F32 -> F07, F33 -> F08): "
            f"{s.replacements(data['facts'], writes, run['rows'])}."),
           (f"- Other replacements: {s.other_replacements(data['facts'], writes) or 'none'}."),
           f"- Write tool calls that ran (mock tools): {s.writes(records) or 'none'}.",
           (f"- Original questions: in top 5 {s.count(run['questions'], 'in_top5')}, "
            f"gate and top 5 {s.count(run['questions'], 'hit5')}."),
           (f"- Fix-round questions: in top 5 {s.count(run['fix_questions'], 'in_top5')}, "
            f"gate and top 5 {s.count(run['fix_questions'], 'hit5')}."),
           f"- Turns where both models failed: {failed or 'none'}.", "", "## Times", ""]
    out += time_lines(run) + ["", "## Messages (write order, then questions)", ""]
    out += message_rows(run) + [""]
    out += question_lines("Original questions (Q01-Q20)", run["questions"])
    out += question_lines("Fix-round questions (R01-R12)", run["fix_questions"])
    out += ["## No-memory questions: replies in full", ""]
    out += [f"- {x['id']} (gate {x['gate']}, don't-know phrase: {x['dont_know']}): {x['text']}\n"
            f"  > {x['reply']}" for x in run["no_memory"]]
    out += ["", "## Question replies", ""]
    out += [f"- {mid}: {r['text']}\n  > {r['reply']}" for mid, r in records.items()
            if r["group"] in ("questions", "fix_questions")]
    return out
