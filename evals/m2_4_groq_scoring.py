"""Scoring for the Groq fallback check (rule: evals/scenarios/m2_4_groq_rule.yaml).

A chat wrapper that also records calls that failed, each turn's outcome
(ok, failed or rate_limited), the suite verdict, the smoke-test verdict and
the side-by-side table of routing, tool-call and turn-passed rates.
"""

import time
from pathlib import Path

import yaml

from evals.eval_metrics import GROUPS, rate_text
from evals.m1_8_check_helpers import TimedChat, node_name
from leo.llm.gateway import LLMUnavailable

RULE_FILE = Path("evals/scenarios/m2_4_groq_rule.yaml")
RATE_LIMITED = "rate_limited"
COMPARED = ("routing accuracy", "tool-call accuracy", "turn passed (all checks)")


# Read the frozen rule file.
def load_rule() -> dict:
    return yaml.safe_load(RULE_FILE.read_text(encoding="utf-8"))


class ErrorRecordingChat(TimedChat):
    """TimedChat that also records a call that raised (with its reason), then
    raises it again, so a failed agent call is never missed; and, for every
    call, whether its reply matched the schema and the texts it rejected."""

    # Call the gateway; on LLMUnavailable record the failure and raise it again.
    def __call__(self, messages, output_model=None, force_cloud=False):
        start = time.perf_counter()
        try:
            result = super().__call__(messages, output_model, force_cloud)
            self.calls[-1].update(valid=result.valid, rejected=result.rejected)
            return result
        except LLMUnavailable as error:
            self.calls.append({
                "node": node_name(output_model), "provider": "groq", "fallback": None,
                "text": "", "prompt_tokens": None, "first_token_s": None,
                "total_s": time.perf_counter() - start, "error": error.reason})
            raise


# The reasons of the calls in one turn that failed. A call whose final reply
# still failed the schema counts as bad_output (fix-round reading,
# evals/scenarios/m2_4_groq_smoke2_set.yaml).
def errors(record: dict) -> list[str]:
    return [c["error"] if c.get("error") else "bad_output" for c in record["calls"]
            if c.get("error") or c.get("valid") is False]


# Markdown lines with every rejected reply text: the ones a second try replaced
# and the final ones that still failed the schema. `items` is [(label, call)].
def rejected_lines(items: list[tuple[str, dict]]) -> list[str]:
    lines = []
    for label, call in items:
        texts = [("replaced by the second try", t) for t in call.get("rejected") or []]
        if call.get("valid") is False:
            texts.append(("final, failed the schema", call.get("text") or ""))
        for kind, text in texts:
            lines.append(f"- {label} ({call.get('node', '-')}, {kind}): `{one_line(text)}`")
    return lines or ["- none"]


# A reply text on one line, with backticks made safe for Markdown.
def one_line(text: str) -> str:
    return " ".join(text.split()).replace("`", "'")


# One turn's outcome: "failed" (any error but a rate limit, or no real reply),
# "rate_limited" (only rate-limit errors) or "ok".
def turn_outcome(record: dict) -> str:
    found = errors(record)
    if any(reason != RATE_LIMITED for reason in found):
        return "failed"
    if found:
        return RATE_LIMITED
    reply = record["reply"].strip()
    return "failed" if not reply or reply.startswith("FAILED:") else "ok"


# The suite verdict: "invalid" if any call did not go to Groq, "inconclusive"
# if more than `limit` of the turns were rate limited, else "passed" or "failed".
def suite_verdict(records: list[dict], limit: float) -> dict:
    outcomes = {r["key"]: turn_outcome(r) for r in records}
    not_groq = [r["key"] for r in records if any(c["provider"] != "groq" for c in r["calls"])]
    limited = [k for k, o in outcomes.items() if o == RATE_LIMITED]
    failed = [k for k, o in outcomes.items() if o == "failed"]
    share = len(limited) / len(records) if records else 0.0
    if not_groq:
        verdict = "invalid"
    elif share > limit:
        verdict = "inconclusive"
    else:
        verdict = "failed" if failed else "passed"
    return {"verdict": verdict, "turns": len(records), "failed": failed,
            "rate_limited": limited, "rate_limited_share": share, "not_groq": not_groq,
            "outcomes": outcomes}


# One smoke call is ok when it went to Groq with no error, its output matched
# its schema, and (summary) its text is not empty.
def smoke_call_ok(result: dict) -> bool:
    if result["error"] or result["provider"] != "groq" or not result["valid"]:
        return False
    return result["schema"] != "summary" or bool(result["text"].strip())


# The smoke verdict: "failed" if any call is not ok for a reason other than a
# rate limit, else "inconclusive" if any call was rate limited, else "passed".
def smoke_verdict(results: list[dict]) -> str:
    bad = [r for r in results if not smoke_call_ok(r)]
    if any(r["error"] != RATE_LIMITED for r in bad):
        return "failed"
    return "inconclusive" if bad else "passed"


# Markdown rows: each compared rate for each group, one column per run.
# `runs` is [(column label, metrics dict)].
def comparison_table(runs: list[tuple[str, dict]]) -> list[str]:
    lines = ["| metric | group | " + " | ".join(label for label, _ in runs) + " |",
             "|---|---|" + "---|" * len(runs)]
    for name in COMPARED:
        for group in GROUPS:
            cells = [rate_text(m["rates"][name][group]) if name in m["rates"] else "-"
                     for _, m in runs]
            lines.append(f"| {name} | {group} | " + " | ".join(cells) + " |")
    return lines
