"""The append-only, capped summary (M2.4 fix round, leo/graph/summary.py) with a
fake model; no model, no leo_data/."""

from langchain_core.messages import AIMessage, HumanMessage

from leo.graph.summary import capped, summarize_node
from tests.graph_fakes import FakeChat

FACTS = "Hotel HX4471, budget 25000."
OLD = "- Train number: 12956.\n- Added 'pack the charger' to tasks."


# Four user/Leo pairs; the first message gives FACTS.
def thread() -> list:
    out = []
    for i in range(1, 5):
        out += [HumanMessage(FACTS if i == 1 else f"q{i}", id=f"h{i}"),
                AIMessage(f"a{i}", id=f"a{i}")]
    return out


# Run the summary node on that thread with OLD as the old summary (keep 2, limit 6).
def fold(chat, old: str = OLD, **options) -> dict:
    return summarize_node({"messages": thread(), "summary": old}, chat, keep=2, limit=6, **options)


# The old line with 12956 survives a retry unchanged: it is never sent to the
# model, the retry sees only the new lines, and the old lines come first.
def test_old_line_survives_a_retry_unchanged():
    chat = FakeChat("- Hotel booking ID is HX4476.", "- Hotel booking ID is HX4471.")
    update = fold(chat)
    assert update["summary"] == OLD + "\n- Hotel booking ID is HX4471."
    assert len(chat.calls) == 2
    assert all("12956" not in m["content"] for c in chat.calls for m in c["messages"])


# Old lines are not checked again: a claim there (no call ran in these turns) stays.
def test_only_new_lines_are_checked():
    update = fold(FakeChat("- Hotel HX4471."))
    assert update["summary"] == OLD + "\n- Hotel HX4471."


# The cap drops the oldest lines and leaves every other line as it was.
def test_cap_drops_the_oldest_lines():
    old = "- one 1.\n- two 2.\n- three 3."
    assert capped(old, "- four.\n- five.", 4) == "- two 2.\n- three 3.\n- four.\n- five."
    update = fold(FakeChat("- Hotel HX4471.\n- Budget 25000."), old=old, max_lines=3)
    assert update["summary"] == "- three 3.\n- Hotel HX4471.\n- Budget 25000."


# Retry off: a problem sentence is removed at once, with one model call.
def test_retry_off_removes_at_once():
    chat = FakeChat("- Hotel booking ID is HX4476.\n- Budget 25000.")
    update = fold(chat, retry=False)
    assert update["summary"] == OLD + "\n- Budget 25000." and len(chat.calls) == 1


# Every new sentence removed: the old summary stays as it was, and the fold happens.
def test_all_new_lines_removed_keeps_old():
    update = fold(FakeChat("- Hotel HX4476."), retry=False)
    assert update["summary"] == OLD and len(update["messages"]) == 6
