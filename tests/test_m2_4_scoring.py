"""Tests for the M2.4 restart check's scoring (evals/m2_4_scoring.py), on hand-made results."""

from evals import m2_4_scoring as sc

RULE = {"recent_answered": ["R5", "R6"], "summarized": ["R1", "R2", "R3", "R4"],
        "summarized_answered_min": 3}
STATE = {"summary": "- train 12956", "messages": [["human", "hi"], ["ai", "hello"]]}


# One after-restart turn with this reply and these keys.
def turn(reply: str, keys: list[str]) -> dict:
    return {"text": "", "reply": reply, "keys": keys, "tool_log": [], "summary_before": "",
            "summary_after": ""}


# Answered: any key, case does not matter.
def test_answered():
    assert sc.answered("Coach b3, seats 41 and 42.", ["B3"])
    assert sc.answered("Dedh baje.", ["1:30", "dedh"])
    assert not sc.answered("I don't know.", ["B3"])


# Every part met; then 2 of R1-R4 misses the second part only.
def test_pass_parts():
    turns = {"R5": turn("B3", ["B3"]), "R6": turn("1:30 pm", ["1:30"]),
             "R1": turn("12956", ["12956"]), "R2": turn("HX4471", ["HX4471"]),
             "R3": turn("Govind", ["Govind"]), "R4": turn("not sure", ["25000"])}
    assert [ok for _, ok in sc.pass_parts(RULE, turns, STATE, STATE)] == [True, True, True, True, True]
    turns["R3"] = turn("no idea", ["Govind"])
    parts = sc.pass_parts(RULE, turns, STATE, STATE)
    assert [ok for _, ok in parts] == [True, False, True, True, True]
    assert "2 of 4" in parts[1][0]


# The state check needs a summary and the same messages.
def test_state_kept():
    assert sc.state_kept(STATE, STATE)
    assert not sc.state_kept(STATE, {**STATE, "summary": ""})
    assert not sc.state_kept(STATE, {**STATE, "messages": [["human", "hi"]]})


# Where the fact was: a recent message, the summary, or neither.
def test_where_found():
    t = {"recent_before": [["human", "Our seats are 41 and 42 in coach B3."]],
         "summary_before": "- hotel booking HX4471"}
    assert sc.where_found(t, "Our seats are 41 and 42 in coach B3.", ["B3"]) == "recent"
    assert sc.where_found(t, "Hotel ka booking ID HX4471 hai.", ["HX4471"]) == "summary"
    assert sc.where_found(t, "The cab driver's name is Govind.", ["Govind"]) == "neither"


# Token figures per turn and in total, with summary calls counted apart.
def test_token_row_and_totals():
    calls = [{"node": "supervisor", "prompt_tokens": 900, "total_s": 1.0},
             {"node": "responder", "prompt_tokens": 700, "total_s": 1.5},
             {"node": "summary", "prompt_tokens": 400, "total_s": 3.0}]
    assert sc.token_row({"calls": calls}) == {"largest": 900, "responder": 700,
                                              "summary_tokens": 400, "summary_s": 3.0}
    totals = sc.token_totals([{"calls": calls}, {"calls": [
        {"node": "responder", "prompt_tokens": None, "total_s": 1.0}]}])
    assert totals == {"calls": 4, "all_prompt_tokens": 2000, "non_summary_prompt_tokens": 1600,
                      "unknown_token_counts": 1, "summary_calls": 1, "summary_s": [3.0]}


# A summary turn: the mock tool calls it ran and the summary before and after.
def summed(tools: list[dict], before: str, after: str, log=(), calls=("summary",)) -> dict:
    return {"text": "", "reply": "", "tool_log": tools, "summary_before": before, "summary_after": after,
            "summary_log": list(log), "calls": [{"node": n} for n in calls]}


# A claim is supported only by a tool call run up to that turn; failed calls do not count.
def test_false_claims():
    charger = {"tool": "add_task", "args": {}, "result": {"id": 3, "title": "pack the charger"}}
    failed = {"tool": "add_task", "args": {}, "result": {"error": "x"}}
    turns = {"P05": summed([charger, failed], "", "- Added 'pack the charger'."),
             "P06": summed([], "- Added 'pack the charger'.",
                           "- Added 'pack the charger' and 'buy a power bank'.")}
    assert sc.false_claims(turns) == [("P06", "- Added 'pack the charger' and 'buy a power bank'.")]
    parts = sc.pass_parts(RULE, {**turns, **{i: turn("x", ["x"]) for i in RULE["summarized"]},
                                 "R5": turn("x", ["x"]), "R6": turn("x", ["x"])}, STATE, STATE)
    assert not parts[3][1] and "1 unsupported claim(s)" in parts[3][0]


# The summary call's outcome, from the summary node's log.
def test_summary_outcome():
    assert sc.summary_outcome(summed([], "", "", calls=("responder",))) == "no summary call"
    assert sc.summary_outcome(summed([], "", "- a")) == "accepted first time"
    fixed = summed([], "", "- a", ["retrying", "summary fixed on retry"])
    assert sc.summary_outcome(fixed) == "fixed on retry"
    removed = summed([], "", "- a", ["retrying", "summary sentence removed: - b. (why)"])
    assert sc.summary_outcome(removed) == "sentences removed: - b. (why)"


# One turn for the altered-token and validity checks.
def said(text: str, reply: str, after: str = "", before: str = "", tools=(), calls=None) -> dict:
    return {"text": text, "reply": reply, "tool_log": list(tools), "summary_before": before,
            "summary_after": after, "calls": calls or [{"provider": "ollama", "fallback": None}]}


# A number or code in a summary must be in the conversation so far, exactly.
def test_altered():
    turns = {"P03": said("Hotel ka booking ID HX4471 hai.", "Noted."),
             "P08": said("Cab driver is Govind.", "Ok.", after="- Hotel ID HX4476.")}
    assert sc.altered(turns) == [("P08", "HX4476")]
    turns["P08"]["summary_after"] = "- Hotel ID HX4471."
    assert sc.altered(turns) == []


# Valid only if P05 adds the task and P05-P14 neither fall back nor error.
def test_validity():
    added = {"tool": "add_task", "args": {}, "result": {"id": 3, "title": "pack the charger"}}
    turns = {f"P{i:02d}": said("x", "y") for i in range(1, 21)}
    turns["P05"] = said("Add pack the charger.", "Added.", tools=[added])
    assert sc.validity(turns) == []
    turns["P07"]["calls"] = [{"provider": "groq", "fallback": "model_loading"}]
    turns["P11"]["reply"] = "FAILED: LLMUnavailable('x')"
    turns["P05"]["tool_log"] = [{**added, "result": {"error": "bad"}}]
    assert sc.validity(turns) == ["P05 did not run add_task successfully",
                                  "P07 fell back or errored", "P11 fell back or errored"]
