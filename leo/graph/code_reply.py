"""Replies written by code, with no LLM call (split out of responder.py, M2.5).

code_reply tries, in order: the calendar notice (M2.6: the calendar can't be
reached, or a change Leo does not make yet; calendar_notice.py), the offer after a statement (offer_reply.py), the
reply for an event looked up by name (lookup_reply.py), the reply for a single
successful step (quick_reply.py), the clear or held-event reply
(calendar_reply.py), and the approval question for calls that wait for the
user's yes (pending.py, M2.5). M2.7: a reminder outcome is answered first,
by reminder_reply.py; before it, the confirmation of an explicit memory
request (memory_reply.py, M2.3 memory paths). M2.9: a birthday outcome is
answered by birthday_reply.py, after the calendar notice. None means the
responder's model answers.
reply_message wraps a reply as the AIMessage every reply node returns.
"""

from datetime import datetime

from langchain_core.messages import AIMessage

from leo.graph.birthday_reply import birthday_reply
from leo.graph.calendar_notice import calendar_notice
from leo.graph.calendar_reply import calendar_reply
from leo.graph.lookup_reply import lookup_reply
from leo.graph.memory_reply import memory_reply
from leo.graph.offer_reply import offer_reply
from leo.graph.pending import approval_reply
from leo.graph.quick_reply import quick_reply
from leo.graph.reminder_reply import reminder_reply
from leo.graph.state import LeoState


# The code-written reply for this turn, or None.
def code_reply(state: LeoState, now: datetime) -> str | None:
    return (memory_reply(state)  # M2.3 memory paths: an explicit memory request
            or reminder_reply(state)  # M2.7: set, list, ask, or a cancel not found
            or calendar_notice(state)  # M2.6: unreachable, or not supported yet
            or birthday_reply(state)  # M2.9: offer, saved, answers
            or offer_reply(state, now)  # M2.3c fix round a
            or lookup_reply(state)  # M2.3c follow-up: an event looked up by name
            or quick_reply(state) or calendar_reply(state)
            or approval_reply(state))  # M2.5: deletes wait for the user's yes


# The reply as an AIMessage, with provider, model, timings and the tool calls
# that ran this turn ("actions", read by the rolling summary) in response_metadata.
def reply_message(text: str, result=None, actions: list[str] | None = None) -> AIMessage:
    metadata = {"provider": "code", "model": None, "total_s": 0.0, "first_token_s": None,
                "fallback_reason": None}
    if result is not None:
        metadata = {"provider": result.provider, "model": result.model,
                    "total_s": result.total_s, "first_token_s": result.first_token_s,
                    "fallback_reason": result.fallback_reason}
    return AIMessage(content=text, response_metadata={**metadata, "actions": actions or []})
