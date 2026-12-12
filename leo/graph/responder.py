"""The responder node: turns the conversation and agent results into one reply.

The responder only sees results from tool calls that succeeded, written out
by code as plain facts (leo/graph/result_words.py): no raw JSON, so the model
cannot echo it (M1.5 showed a raw JSON reply) or misread ISO times. Tools whose
results have no short wording (web search, read page) are passed as JSON.
Agent summaries (written by the LLM) and failed calls are left out. If an agent
ran but no tool call succeeded, the code adds NO_ACTION_NOTE, so the reply
cannot claim that something was done.
Also written by code: a question the agent must ask (stopped "ask"), every 🔴
call refused for lack of approval, named by event (several asked together),
after a cancel or clear request the events still on the calendar (M1.7 t10),
and an event held back by its condition (M1 exit check), whose reply is
then written by code (leo/graph/calendar_reply.py), as is the reply after a clear.
The reply language comes from the language tag in the state (M1.8), as the
last line the model reads (for Hinglish it also says to address the user as
"aap" or "tum", never "tu"); today's date is written in by code. A
Devanagari reply to a Roman-script message is asked for again once, in Roman
letters. A single successful write gets a code-written reply instead, with no
LLM call (leo/graph/quick_reply.py). After a plain statement (M2.3c) the code
adds STATEMENT_NOTE: nothing was added; the reply may offer, never claim.
A statement that names a coming event gets a code-written offer or the time
parser's question instead (leo/graph/offer_reply.py, M2.3c fix round a);
`now` is the graph's current time (evals pass a fixed one).
M2.5: the code-written replies are tried in leo/graph/code_reply.py; a 🔴 call
waiting for the user's yes gets the approval question, and the reply leaves
the pending action for the next message (leo/graph/pending.py).
"""

import json
import re
from collections.abc import Callable
from datetime import date, datetime

from langchain_core.messages import convert_to_openai_messages

from leo.agents.calendar_condition import hold_words
from leo.graph.code_reply import code_reply, reply_message
from leo.graph.memory_hints import memory_hints
from leo.graph.pending import pending_from
from leo.graph.pending_end import with_ended_line
from leo.graph.result_words import refused_words, result_in_words, still_on_calendar
from leo.graph.state import LeoState, latest_user_text, summary_message
from leo.graph.summary_check import actions_run
from leo.language.calendar_words import asks_to_cancel
from leo.language.time_parser import current_time
from leo.llm.prompts import load_prompt

PROMPT = load_prompt("responder")
NO_ACTION_NOTE = "nothing was done and no result is available"
# M2.3c: after a plain statement no agent ran; the reply may offer, never claim.
STATEMENT_NOTE = ("The user made a statement; nothing was added, saved or changed. "
                  "You may offer to add it, but never say that it was done.")
LANGUAGES = {
    "en": "English",
    # The address rule is for Hinglish replies only (address-form fix round):
    # in the shared prompt (v3) it made English replies say "aap".
    "hinglish": "Hinglish (Hindi and English mixed, written only in Roman letters, never "
                "Devanagari). Address the user as \"aap\" (or \"tum\"), never \"tu\": "
                "never write tu, tera, tere, teri, tujhe or tujhse, even when the user does",
    "hi": "Hindi",
}
RETRY_NOTE = "Write that reply again in Roman (English) letters only, with no Devanagari."
DEVANAGARI = re.compile(r"[ऀ-ॿ]")


# True when a tool step succeeded (its result is not an {"error": ...} dict).
def succeeded(step: dict) -> bool:
    result = step.get("result")
    return not (isinstance(result, dict) and "error" in result)


# One fact for a successful step: its words, or the tool name and JSON result.
def step_fact(step: dict) -> str:
    words = result_in_words(step["tool"], step["result"])
    if words is not None:
        return words
    return f"{step['tool']} -> {json.dumps(step['result'], ensure_ascii=False)}"


# One line per fact, by agent: successful results, refusals, questions, notes.
def fact_lines(agent_results: dict, asked_cancel: bool = False) -> list[str]:
    lines = []
    for agent, outcome in agent_results.items():
        steps = outcome.get("steps", []) if isinstance(outcome, dict) else []
        good = [s for s in steps if succeeded(s)]
        if not good:
            lines.append(f"- {agent}: {NO_ACTION_NOTE}.")
        lines += [f"- {agent}: {step_fact(s)}" for s in good]
        lines += [f"- {agent}: {line}" for line in refused_words(steps)]
        still = still_on_calendar(steps, asked_cancel) if agent == "calendar" else None
        if still:
            lines.append(f"- {agent}: {still}")
        if isinstance(outcome, dict) and outcome.get("held"):
            lines.append(f"- {agent}: {hold_words(outcome['held'])}")
        if isinstance(outcome, dict) and outcome.get("stopped") == "ask":
            lines.append(f"- {agent}: ask the user this question: {outcome.get('summary', '')}")
    return lines


# Today's date: the one an agent worked with (a check can fix it), else today in IST.
def today_of(agent_results: dict) -> date:
    for outcome in agent_results.values():
        if isinstance(outcome, dict) and outcome.get("today"):
            return date.fromisoformat(outcome["today"])
    return current_time().date()


# The messages for the LLM: prompt with today's date, the summary of older
# turns (M2.4), facts (only if an agent ran), recalled memories as hints (M2.3),
# the conversation, and last the reply language (M1.8 fix round: a 4B model
# follows the last line best).
def responder_messages(state: LeoState) -> list[dict]:
    results = state.get("agent_results") or {}
    today = today_of(results)
    system = f"{PROMPT.render()}\nToday is {today:%A} {today.day} {today:%b %Y}."
    messages = [{"role": "system", "content": system}, *summary_message(state)]
    lines = fact_lines(results, asks_to_cancel(latest_user_text(state)))
    if lines:
        messages.append({"role": "system", "content": "Facts:\n" + "\n".join(lines)})
    hints = memory_hints(state)
    if hints:
        messages.append(hints)
    if state.get("turn_kind") == "statement":
        messages.append({"role": "system", "content": STATEMENT_NOTE})
    language = LANGUAGES.get(state.get("language") or "", "the same language as the user")
    return [*messages, *convert_to_openai_messages(state.get("messages", [])),
            {"role": "system", "content": f"Reply in {language}."}]


# The reply: code-written when code can write it (code_reply.py), else from the
# LLM, asked once more in Roman letters if it came back in Devanagari for Roman
# text. M2.5: the update also sets the pending action for the next message
# (pending.py; None clears it), with `minutes` as an offered event's length;
# a pending action this message ended unrun adds one line (pending_end.py).
def responder_node(state: LeoState, chat: Callable, force_cloud: bool = False,
                   now: datetime | None = None, minutes: int = 60) -> dict:
    now = now or current_time()
    pending = {"pending_action": pending_from(state, now, minutes)}
    text = code_reply(state, now)
    actions = actions_run(state.get("agent_results") or {})
    if text is not None:
        return {"messages": [reply_message(with_ended_line(text, state), actions=actions)],
                **pending}
    messages = responder_messages(state)
    result = chat(messages, None, force_cloud)
    if state.get("language") in ("en", "hinglish") and DEVANAGARI.search(result.text):
        retry = [*messages, {"role": "assistant", "content": result.text},
                 {"role": "system", "content": RETRY_NOTE}]
        result = chat(retry, None, force_cloud)
    return {"messages": [reply_message(with_ended_line(result.text, state), result, actions)],
            **pending}
