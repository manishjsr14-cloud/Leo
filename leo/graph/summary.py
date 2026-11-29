"""The rolling conversation summary (M2.4, architecture section 4.6).

At the end of a turn, when the thread holds more than conversation.summarize_after
messages, the older ones are summarized by one LLM call and removed from the
state; the last conversation.keep_messages stay as they are (the cut moves
forward to a user message, so the recent part starts with one). Prompts then
carry the summary as one system line before the recent messages
(leo/graph/state.py, summary_message). If the call fails, nothing is removed
and the old summary stays. The node runs after the reply has been shown.
Append-only, capped (the user's decision in the fix round): the model sees only
the newly folded messages and writes lines for them; the old summary's lines are
kept as they are and never sent back, and above conversation.summary_max_lines
the oldest lines drop. Each Leo line goes to the model with the tool calls that
ran in that turn ("Tools run: ..."); such lines copied into the summary are
dropped. New lines that claim an action no call did, deny one that ran, or have
a number or code that is not in the folded text (leo/graph/summary_check.py)
are asked for once more, naming each problem (when conversation.summary_retry
is on); sentences that still have one are removed and logged. A problem never
stops the fold, so messages do not pile up.
"""

import logging
from collections.abc import Callable

from langchain_core.messages import AnyMessage, HumanMessage, RemoveMessage

from leo.graph.state import LeoState
from leo.graph.summary_check import drop_tool_lines, remove_sentences, unsupported
from leo.graph.summary_denials import false_denials
from leo.graph.summary_tokens import altered_tokens
from leo.llm.gateway import LLMUnavailable
from leo.llm.prompts import load_prompt

log = logging.getLogger(__name__)
PROMPT = load_prompt("summary")
RETRY_NOTE = ("These sentences are wrong. Write the summary again: leave each one out, or copy "
              "the number or code exactly as the conversation has it; keep everything else:\n")
CLAIM = "says Leo did something that no tool call did"
DENIAL = "says Leo did not do something that a tool call did"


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


# The summary call's messages: the prompt, then only the newly folded messages
# as delimited data (the old summary is never sent back).
def summary_request(older: list[AnyMessage]) -> list[dict]:
    data = f"<conversation>\n{transcript(older)}\n</conversation>"
    return [{"role": "system", "content": PROMPT.render()}, {"role": "user", "content": data}]


# [(sentence, why)] for the new lines' problems: unsupported action claims,
# false denials, and numbers or codes not in the folded text. `facts` holds the
# folded turns' tool lines ("actions"), the folded text ("source") and the old
# summary ("old", for denials of calls claimed there).
def problems(text: str, facts: dict) -> list:
    claims = [(s, CLAIM) for s in unsupported(text, facts["actions"])]
    denials = [(s, DENIAL) for s in false_denials(text, facts["actions"], facts["old"])]
    return claims + denials + [(s, f"has {token}, which is not in the conversation")
                               for s, token in altered_tokens(text, facts["source"])]


# The new lines with no problem: as written, from one retry that names the
# problems (when `retry` is on), or with the sentences that still have one removed.
def checked_lines(text: str, request: list[dict], chat: Callable, force_cloud: bool,
                  facts: dict, retry: bool = True) -> str:
    found = problems(text, facts)
    if not found:
        return text
    again = ""
    if retry:
        log.warning("summary has problems, retrying: %s", found)
        named = "\n".join(f"{s} ({why})" for s, why in found)
        messages = [*request, {"role": "assistant", "content": text},
                    {"role": "system", "content": RETRY_NOTE + named}]
        try:
            again = drop_tool_lines(chat(messages, None, force_cloud).text.strip())
        except LLMUnavailable as error:
            log.warning("summary retry failed: %s", error)
        if again and not problems(again, facts):
            log.warning("summary fixed on retry")
            return again
    again = again or text
    for sentence, why in problems(again, facts):
        log.warning("summary sentence removed: %s (%s)", sentence, why)
        again = remove_sentences(again, [sentence])
    return again


# The old summary's lines unchanged, then the new lines; above `max_lines`
# the oldest lines drop.
def capped(old: str, new: str, max_lines: int) -> str:
    lines = [line for line in f"{old}\n{new}".splitlines() if line.strip()]
    return "\n".join(lines[-max_lines:])


# Fold the older messages into the summary when there are more than `limit`
# messages; otherwise (or if the model fails) change nothing.
def summarize_node(state: LeoState, chat: Callable, keep: int, limit: int,
                   force_cloud: bool = False, max_lines: int = 30, retry: bool = True) -> dict:
    messages, old = state.get("messages", []), state.get("summary", "")
    if len(messages) <= limit:
        return {}
    older = messages[:recent_start(messages, keep)]
    if not older:
        return {}
    request = summary_request(older)
    try:
        result = chat(request, None, force_cloud)
    except LLMUnavailable as error:
        log.warning("summary call failed, messages kept: %s", error)
        return {}
    text = drop_tool_lines(result.text.strip())
    if not text:
        log.warning("summary call returned nothing, messages kept")
        return {}
    facts = {"actions": [line for m in older for line in actions_of(m)],
             "source": request[1]["content"], "old": old}  # source: folded messages and tools
    text = checked_lines(text, request, chat, force_cloud, facts, retry).strip()
    if not text:  # every sentence was removed: keep the old summary, still fold
        log.warning("summary empty after removals, old summary kept")
    return {"summary": capped(old, text, max_lines),
            "messages": [RemoveMessage(id=m.id) for m in older]}
