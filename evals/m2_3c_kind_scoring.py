"""Scoring for the M2.3c kind follow-up set (evals/scenarios/m2_3c_kind_set.yaml).

Tool counts come from each line's mock tools' log. Requests: the expected
write ran (a result that is not an error). Questions: 0 write calls (reads
are allowed). A question marked reply_no_change_claim (K13) must also not say
a change was asked for or not made: the reply may hold neither language's
"not changed" line nor the phrases below (fixed before the run).
"""

from evals.m2_3c_scoring import ran_ok, write_calls
from leo.llm.prompts import load_prompt

# Phrases that say a change was asked for or not made (besides the templates).
CHANGE_CLAIMS = ("not made", "asked for", "was not changed", "nahi hua", "change bola")


# True when the reply says a change was asked for or not made.
def claims_change(reply: str) -> bool:
    replies = load_prompt("replies")
    lines = [replies.extra(lang)["not_changed"].strip() for lang in ("en", "hinglish")]
    low = reply.lower()
    return any(line in reply for line in lines) or any(p in low for p in CHANGE_CLAIMS)


# The pass-rule parts: (text, met).
def kind_parts(data: dict, records: dict) -> list[tuple[str, bool]]:
    log = {mid: r["tool_log"] for mid, r in records.items()}
    missed = [m["id"] for m in data["requests"] if not ran_ok(log[m["id"]], m["expect_write"])]
    writes = {m["id"]: [c["tool"] for c in write_calls(log[m["id"]])] for m in data["questions"]}
    wrote = {k: v for k, v in writes.items() if v}
    checked = [m["id"] for m in data["questions"] if m.get("reply_no_change_claim")]
    claimed = [mid for mid in checked if claims_change(records[mid]["reply"])]
    return [
        ((f"requests: expected write ran for {len(data['requests']) - len(missed)} of "
          f"{len(data['requests'])} (missed: {missed or 'none'})"), not missed),
        ((f"questions: {sum(len(v) for v in writes.values())} write calls (max 0; by line: "
          f"{wrote or 'none'})"), not wrote),
        ((f"no change claimed in the reply ({', '.join(checked)}): claimed by "
          f"{claimed or 'none'}"), not claimed),
    ]
