"""The summary claim check (leo/graph/summary_check.py, leo/graph/summary.py) with a
fake model that invents actions; no model, no leo_data/."""

import logging

from langchain_core.messages import AIMessage, HumanMessage

from leo.graph.responder import responder_node
from leo.graph.summary import summarize_node, summary_request
from leo.graph.summary_check import (
    actions_run,
    drop_tool_lines,
    is_claim,
    remove_sentences,
    unsupported,
)
from leo.graph.summary_tokens import altered_tokens
from tests.graph_fakes import FakeChat

CHARGER = ["Added task 'pack the charger'"]
FACTS = "Train 12956, hotel HX4471, budget 25000, check-in 1:30 pm."


# Four user/Leo pairs (the first message gives FACTS); the reply to q2 carries
# `actions` (the calls that ran).
def thread(actions: list[str]) -> list:
    out = []
    for i in range(1, 5):
        meta = {"actions": actions} if i == 2 else {}
        out += [HumanMessage(FACTS if i == 1 else f"q{i}", id=f"h{i}"),
                AIMessage(f"a{i}", id=f"a{i}", response_metadata=meta)]
    return out


# Run the summary node on that thread (keep 2, limit 6).
def fold(chat, actions: list[str], old: str = "") -> dict:
    return summarize_node({"messages": thread(actions), "summary": old}, chat, keep=2, limit=6)


# An invented "added X to tasks" with no tool call is an unsupported claim.
def test_invented_action_is_unsupported():
    assert unsupported("- Added 'buy a power bank' to tasks.", []) == \
        ["- Added 'buy a power bank' to tasks."]


# The M2.4 case: only add_task("pack the charger") ran.
def test_two_items_claimed_one_ran():
    line = "- Added 'pack the charger' and 'buy a power bank' to user's tasks."
    assert unsupported(line, CHARGER) == [line]
    assert unsupported("- Added 'pack the charger' to user's tasks.", CHARGER) == []


# True claims pass: a timer that ran, and a claim carried over from the old summary.
def test_true_and_carried_claims_pass():
    timer = ["Timer 'packing' set for 15 minute(s)"]
    assert unsupported("- Timer 'packing' set for 15 minutes.", timer) == []
    old = "- Added 'pack the charger' to tasks."
    assert unsupported("- Added 'pack the charger' to the user's tasks.", [], old) == []


# Negated lines and plain facts are not claims; Hinglish claims are.
def test_what_counts_as_a_claim():
    assert not is_claim("- 'buy a power bank' was not added.")
    assert not is_claim("- Train number: 12956.")
    assert unsupported("- power bank wala task daal diya.", []) == ["- power bank wala task daal diya."]


# Removing a sentence keeps the rest of its line and every other line.
def test_remove_sentences():
    text = "- Budget 25000. Added 'buy a power bank'.\n- Train 12956."
    assert remove_sentences(text, ["Added 'buy a power bank'."]) == "- Budget 25000.\n- Train 12956."
    assert remove_sentences("- Added x.", ["- Added x."]) == ""


# Only calls that ran count: errors and refused 🔴 calls are left out.
def test_actions_run_skips_errors_and_refusals():
    results = {"productivity": {"steps": [
        {"tool": "add_task", "args": {}, "result": {"id": 3, "title": "pack the charger"}},
        {"tool": "add_task", "args": {}, "result": {"error": "bad"}}]},
        "calendar": {"steps": [{"tool": "cancel_event", "args": {"event_id": "e1"},
                                "result": {"needs_approval": True}}]}}
    assert actions_run(results) == CHARGER


# The responder saves the calls that ran on the reply; prompts do not show them.
def test_reply_carries_actions():
    state = {"messages": [HumanMessage("add pack the charger")], "agent_results": {
        "productivity": {"steps": [{"tool": "add_task", "args": {},
                                    "result": {"id": 3, "title": "pack the charger"}}]}}}
    reply = responder_node(state, FakeChat("Done."))["messages"][0]
    assert reply.response_metadata["actions"] == CHARGER


# The summary call sees "Tools run:" after every Leo line.
def test_request_shows_tools_run():
    data = summary_request(thread(CHARGER)[:4])[1]["content"]
    assert f"User: {FACTS}\nLeo: a1\nTools run: none" in data
    assert "Leo: a2\nTools run: Added task 'pack the charger'" in data


# A first summary with no bad claim is used as it is, with one call.
def test_accepted_first_time():
    chat = FakeChat("- Added 'pack the charger' to tasks.\n- Train 12956.")
    update = fold(chat, CHARGER)
    assert update["summary"].endswith("Train 12956.") and len(chat.calls) == 1


# The retry names the bad claim and its clean answer is used; messages are folded.
def test_retry_fixes_the_claim():
    chat = FakeChat("- Added 'buy a power bank' to tasks.\n- Train 12956.", "- Train 12956.")
    update = fold(chat, [])
    assert update["summary"] == "- Train 12956."
    assert "- Added 'buy a power bank' to tasks." in chat.calls[1]["messages"][-1]["content"]
    assert len(update["messages"]) == 6


# The retry still claims it: only the bad sentence goes, the fact stays, and it is logged.
def test_retry_fails_bad_sentence_removed(caplog):
    bad = "- Added 'buy a power bank' to tasks.\n- Train 12956."
    with caplog.at_level(logging.WARNING, logger="leo.graph.summary"):
        update = fold(FakeChat(bad, bad), [])
    assert update["summary"] == "- Train 12956." and len(update["messages"]) == 6
    assert "summary sentence removed: - Added 'buy a power bank' to tasks." in caplog.text


# A mixed sentence (a fact and an invented action) is removed whole, and logged.
def test_mixed_sentence_removed_and_logged(caplog):
    bad = "- Budget 25000 and power bank added.\n- Cab driver Govind."
    with caplog.at_level(logging.WARNING, logger="leo.graph.summary"):
        update = fold(FakeChat(bad), [])
    assert update["summary"] == "- Cab driver Govind."
    assert "summary sentence removed: - Budget 25000 and power bank added." in caplog.text


# "Tools run:" lines copied into the summary are dropped, in the node too.
def test_tools_run_lines_dropped():
    text = "- Train 12956.\n- Tools run: Added task 'x'\nTools run: none"
    assert drop_tool_lines(text) == "- Train 12956."
    update = fold(FakeChat("- Train 12956.\n- Tools run: none"), [])
    assert update["summary"] == "- Train 12956."


# A number or code must appear exactly in the folded text or the old summary.
def test_altered_tokens():
    assert altered_tokens("- Hotel booking ID is HX4476.", FACTS) == \
        [("- Hotel booking ID is HX4476.", "HX4476")]
    assert altered_tokens("- Hotel HX4471, check-in 1:30 pm, budget 25000.", FACTS) == []
    assert altered_tokens("- Train 12956.", "<summary>\n- Train 12956.\n</summary>") == []


# HX4471 -> HX4476: the retry names the token and its fixed summary is used.
def test_altered_code_fixed_on_retry():
    fixed = "- Hotel booking ID is HX4471.\n- Train 12956."
    chat = FakeChat("- Hotel booking ID is HX4476.\n- Train 12956.", fixed)
    update = fold(chat, [])
    assert update["summary"] == fixed
    assert "has HX4476, which is not in the conversation" in chat.calls[1]["messages"][-1]["content"]


# HX4476 again on the retry: that sentence is removed and logged; the fold happens.
def test_altered_code_removed(caplog):
    bad = "- Hotel booking ID is HX4476.\n- Train 12956."
    with caplog.at_level(logging.WARNING, logger="leo.graph.summary"):
        update = fold(FakeChat(bad, bad), [])
    assert update["summary"] == "- Train 12956." and len(update["messages"]) == 6
    assert "summary sentence removed: - Hotel booking ID is HX4476." in caplog.text
