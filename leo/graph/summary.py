"""The rolling conversation summary (M2.4, architecture section 6.6).

At the end of a turn, when the thread holds more than conversation.summarize_after
messages, the older ones are folded into state["summary"] by one LLM call and
removed from the state; the last conversation.keep_messages stay as they are
(the cut moves forward to a user message, so the recent part starts with one).
Prompts then carry the summary as one system line before the recent messages
(leo/graph/state.py, summary_message). If the call fails, nothing is removed
and the old summary stays. The node runs after the reply has been shown.
Each Leo line goes to the model with the tool calls that ran in that turn
("Tools run: ..."). A summary that claims an action no call did
(leo/graph/summary_check.py) is asked for once more, naming the claim; if the
retry still has one, only those sentences are removed and logged. A claim
never stops the fold, so messages do not pile up.
"""

import logging
from collections.abc import Callable

from langchain_core.messages import AnyMessage, HumanMessage, RemoveMessage

from leo.graph.state import LeoState
from leo.graph.summary_check import remove_sentences, unsupported
from leo.llm.gateway import LLMUnavailable
from leo.llm.prompts import load_prompt

log = logging.getLogger(__name__)
PROMPT = load_prompt("summary")
RETRY_NOTE = ("These sentences say Leo did something that no tool call did. Write the summary "
              "again without them; keep everything else:\n")


# Where the kept recent messages start: `keep` from the end, moved forward to a
# user message (len(messages) when there is none).
def recent_start(messages: list[AnyMessage], keep: int) -> int:
    start = max(len(messages) - keep, 0)
    while start < len(messages) and not isinstance(messages[start], HumanMessage):
        start += 1
    return start


# The tool-call lines saved on a reply (none on user messages or older replies).
def actions_of(message: AnyMessage) -> list[str]:
    return list(getattr(message, "response_metadata", {}).get("actions") or [])


# The messages as "User: ..." / "Leo: ..." lines; each Leo line is followed by
# the tool calls that ran in that turn.
def transcript(messages: list[AnyMessage]) -> str:
    lines = []
    for m in messages:
        if isinstance(m, HumanMessage):
            lines.append(f"User: {m.content}")
        else:
            lines += [f"Leo: {m.content}", "Tools run: " + ("; ".join(actions_of(m)) or "none")]
    return "\n".join(lines)


# The summary call's messages: the prompt, then the old summary and the older
# messages as delimited data.
def summary_request(old_summary: str, older: list[AnyMessage]) -> list[dict]:
    data = (f"<summary>\n{old_summary or '(none yet)'}\n</summary>\n"
            f"<conversation>\n{transcript(older)}\n</conversation>")
    return [{"role": "system", "content": PROMPT.render()}, {"role": "user", "content": data}]


# The new summary with no unsupported claim: as written, from one retry that
# names the bad sentences, or with the remaining bad sentences removed.
def checked_summary(text: str, request: list[dict], chat: Callable, force_cloud: bool,
                    actions: list[str], old_summary: str) -> str:
    bad = unsupported(text, actions, old_summary)
    if not bad:
        return text
    log.warning("summary claims an action that did not run, retrying: %s", bad)
    retry = [*request, {"role": "assistant", "content": text},
             {"role": "system", "content": RETRY_NOTE + "\n".join(bad)}]
    try:
        again = chat(retry, None, force_cloud).text.strip()
    except LLMUnavailable as error:
        log.warning("summary retry failed: %s", error)
        again = ""
    if again and not unsupported(again, actions, old_summary):
        log.warning("summary fixed on retry")
        return again
    again = again or text
    for sentence in unsupported(again, actions, old_summary):
        log.warning("summary sentence removed: %s", sentence)
        again = remove_sentences(again, [sentence])
    return again


# Fold the older messages into the summary when there are more than `limit`
# messages; otherwise (or if the model fails) change nothing.
def summarize_node(state: LeoState, chat: Callable, keep: int, limit: int,
                   force_cloud: bool = False) -> dict:
    messages, old = state.get("messages", []), state.get("summary", "")
    if len(messages) <= limit:
        return {}
    older = messages[:recent_start(messages, keep)]
    if not older:
        return {}
    request = summary_request(old, older)
    try:
        result = chat(request, None, force_cloud)
    except LLMUnavailable as error:
        log.warning("summary call failed, messages kept: %s", error)
        return {}
    text = result.text.strip()
    if not text:
        log.warning("summary call returned nothing, messages kept")
        return {}
    actions = [line for m in older for line in actions_of(m)]
    text = checked_summary(text, request, chat, force_cloud, actions, old).strip()
    if not text:  # every sentence was removed: keep the old summary, still fold
        log.warning("summary empty after removals, old summary kept")
        text = old
    return {"summary": text, "messages": [RemoveMessage(id=m.id) for m in older]}
