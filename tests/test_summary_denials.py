"""False denials in a new summary (leo/graph/summary_denials.py, fix round c);
fake model, no leo_data/."""

import logging

from langchain_core.messages import AIMessage, HumanMessage

from leo.graph.summary import summarize_node
from leo.graph.summary_denials import false_denials, is_denial

CHARGER = ["Added task 'pack the charger'"]
NO_TOOLS = "- No tools used by Leo to save, set, or modify anything."


# A general denial is false when a call ran, and true when none did.
def test_no_tools_used_is_false_when_a_call_ran():
    assert false_denials(NO_TOOLS, CHARGER) == [NO_TOOLS]
    assert false_denials(NO_TOOLS, []) == []
    assert false_denials("- Nothing was added.", CHARGER) == ["- Nothing was added."]
    assert false_denials("- Leo did not act on it.", CHARGER) == ["- Leo did not act on it."]


# A specific denial is false only when the calls that ran name it.
def test_specific_denials():
    assert false_denials("- 'pack the charger' was not added.", CHARGER) == \
        ["- 'pack the charger' was not added."]
    assert false_denials("- 'buy a power bank' was not added.", CHARGER) == []


# Hinglish denials count; plain negated facts are not denials.
def test_hinglish_and_non_denials():
    assert false_denials("- Leo ne kuch add nahi kiya.", CHARGER) == ["- Leo ne kuch add nahi kiya."]
    assert not is_denial("- Tanvi does not like spicy food.")
    assert not is_denial("- I don't need any hotel reminders.")


# A call claimed in the old summary also contradicts a general denial.
def test_old_summary_claim_counts():
    assert false_denials(NO_TOOLS, [], "- Added 'pack the charger' to tasks.") == [NO_TOOLS]


# Thread whose second reply ran add_task; the node removes the denial and logs it.
def test_node_removes_a_false_denial(caplog):
    from tests.graph_fakes import FakeChat

    msgs = []
    for i in range(1, 5):
        meta = {"actions": CHARGER} if i == 2 else {}
        msgs += [HumanMessage(f"q{i}", id=f"h{i}"),
                 AIMessage(f"a{i}", id=f"a{i}", response_metadata=meta)]
    text = "- Added 'pack the charger' to tasks.\n" + NO_TOOLS
    with caplog.at_level(logging.WARNING, logger="leo.graph.summary"):
        update = summarize_node({"messages": msgs}, FakeChat(text, text), keep=2, limit=6)
    assert update["summary"] == "- Added 'pack the charger' to tasks."
    assert f"summary sentence removed: {NO_TOOLS}" in caplog.text
